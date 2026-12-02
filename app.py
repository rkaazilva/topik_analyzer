import streamlit as st
import pandas as pd
import re
import unicodedata
import requests
import time
import os
import concurrent.futures
import numpy as np
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF

# --- 1. SETUP API DIRECT REST (ANTI 404) ---
def _load_local_env(env_path):
    """Load key=value pairs from a local .env file without overriding existing env vars."""
    if not os.path.exists(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key:
                os.environ.setdefault(key, val)

_load_local_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

def _get_default_api_key():
    env_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""

DEFAULT_API_KEY = _get_default_api_key()

def get_ai_insight(keywords, samples, sentiment_summary, brand, api_key=None):
    """Manggil AI untuk melakukan Audit POV Bisnis, Ringkasan Kalimat, dan Rekomendasi Aksi"""
    key_to_use = api_key.strip() if api_key and api_key.strip() else DEFAULT_API_KEY
    if not key_to_use:
        return (
            f"Topik: {keywords[0].title()}",
            "API Key Gemini belum dikonfigurasi.",
            "Masukkan API Key di sidebar atau atur GEMINI_API_KEY pada environment/secrets.",
            "Isi API Key Gemini terlebih dahulu untuk mengaktifkan analisis POV."
        )
    candidate_models = ['gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3.8-flash', 'gemini-flash-latest']
    
    prompt = f"""
Kamu adalah Senior Social Media Data Analyst & Intelligence Specialist di PT NoLimit Teknologi Indonesia.
Tugasmu adalah menganalisis kelompok percakapan publik untuk brand/klien: '{brand}'.

Data yang Diberikan dari Algoritma:
1. Kata Kunci Pembentuk Klaster: {', '.join(keywords)}
2. Sebaran Sentimen Bot Bawaan: {sentiment_summary}
3. Sampel Kalimat Asli Warganet (Format: [Label_Bot] "Isi Komentar"):
{samples}

Fokus & Instruksi Kerja (Wajib Dipatuhi):
1. PEMAHAMAN LEVEL KALIMAT (Wordtune Read Style):
   - Jangan hanya menganalisis kata per kata secara terpisah. Pahami keutuhan konteks dari setiap kalimat opini warganet.
   - Tangkap inti sari cerita/kejadian yang sedang dialami publik dari kumpulan kalimat tersebut.

2. PENGENALAN MULTI-BAHASA & SLANG:
   - Kenali dan pahami ragam bahasa percakapan informal, singkatan khas warganet (misal: 'gbs', 'bgt', 'plis'), serta istilah bahasa daerah (seperti Sunda: 'asa piraku', 'wae', 'teu'; atau Jawa: 'wes entek', 'ora', 'meneh'). Terjemahkan maknanya ke konteks esensi masalah.

3. AUDIT SUDUT PANDANG BISNIS (Business POV):
   - Evaluasi label sentimen bot bawaan. Bedakan antara keluhan riil dengan ungkapan antusiasme belanja yang menggunakan kata-kata bermakna leksikal ekstrem (contoh: kata 'bikin kantong jebol', 'gila diskonnya', 'ngerampok dompet' pada konteks promo ritel adalah POSITIF/antusiasme belanja, bukan komplain operasional negatif).

Format Output:
Balas HANYA dengan 4 bagian terstruktur yang dipisahkan oleh tanda pemisah khusus '###':
[Judul Topik] ### [Audit Sentimen & POV] ### [Ringkasan Konteks Kalimat] ### [Action Plan Strategis]

Ketentuan isi:
- Bagian 1 (Judul Topik): Maksimal 5 kata, representatif, ringkas, dan manusiawi.
- Bagian 2 (Audit Sentimen & POV): 1-2 kalimat evaluasi apakah label bot sudah akurat atau terjadi anomali sudut pandang bisnis.
- Bagian 3 (Ringkasan Konteks Kalimat): 2-3 kalimat menyarikan apa yang sebenarnya terjadi atau dirasakan warganet berdasarkan pembacaan per kalimat.
- Bagian 4 (Action Plan Strategis): 1-2 kalimat rekomendasi aksi taktis dan solutif bagi manajemen brand.

Contoh Format:
Promo Minyak Tebus Hemat ### Label bot negatif mengalami bias; konteks kalimat netizen sebenarnya positif menunjukkan antusiasme belanja yang tinggi. ### Warganet ramai membicarakan promo tebus murah minyak goreng Sunco akhir pekan di Alfamart. Sebagian besar mengeluhkan antrean panjang namun antusias berburu kupon diskon katalog JSM. ### Pastikan ketersediaan stok fisik di gerai sebelum katalog dirilis dan optimalkan alur kasir untuk meminimalkan antrean.
"""

    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    last_error = ""

    for model_name in candidate_models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={key_to_use}"
        try:
            response = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=25)
            if response.status_code == 429:
                time.sleep(2) # Hanya jeda jika kena rate limit
                response = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=25)
            res_json = response.json()
            
            if response.status_code == 200 and 'candidates' in res_json:
                text_reply = res_json['candidates'][0]['content']['parts'][0]['text'].strip()
                parts = [p.strip().replace('**', '') for p in text_reply.split("###")]
                
                judul = parts[0] if len(parts) > 0 else f"Topik: {keywords[0].title()}"
                audit_pov = parts[1] if len(parts) > 1 else "Audit POV tidak tersedia."
                konteks = parts[2] if len(parts) > 2 else "Penjelasan konteks tidak tersedia."
                action_plan = parts[3] if len(parts) > 3 else "Rekomendasi belum tersedia."
                
                return judul, audit_pov, konteks, action_plan
            else:
                err_msg = res_json.get('error', {}).get('message', f"Status {response.status_code}")
                last_error = f"{model_name}: {err_msg}"
                continue
        except Exception as e:
            last_error = str(e)
            continue
            
    return f"Topik: {keywords[0].title()}", "Gagal audit POV.", f"Terjadi kesalahan API ({last_error})", "Periksa koneksi atau kuota API."

# --- 2. CLEANING DATA ---
st.set_page_config(page_title="NoLimit Smart Analytics", layout="wide")

STOPWORDS = [
    "yang", "dan", "di", "dari", "untuk", "pada", "ke", "itu", "ini", "dengan", "adalah", 
    "sebagai", "ada", "sudah", "juga", "oleh", "atau", "dalam", "bisa", "akan", "kami", 
    "mereka", "kita", "kamu", "saya", "dia", "tidak", "ia", "bahwa", "saat", "setelah", 
    "karena", "namun", "tetapi", "serta", "bagi", "tersebut", "secara", "seperti", "yaitu", 
    "jika", "maka", "agar", "boleh", "dapat", "harus", "ingin", "perlu", "aja", "saja", 
    "gak", "udah", "kalo", "kalau", "sama", "paling", "banget", "kalian", "masa", "mana", 
    "nckl", "harita", "obi", "pulau", "tambang", "kerja", "tapi", "selalu", "tetap"
]

def clean_data(text, brand=""):
    text = unicodedata.normalize('NFKD', str(text)).encode('ascii', 'ignore').decode('utf-8')
    text = re.sub(r'http\S+|www\S+|#\w+|@\w+|\d+', '', text.lower())
    text = re.sub(r'[^a-z\s]', ' ', text)
    custom_stops = set(STOPWORDS)
    if brand:
        for b in brand.lower().split():
            custom_stops.add(b)
    # len(w) > 1 agar singkatan/kata dialek pendek (ga, tp, wes, teu, dll) tidak terbuang
    return " ".join([w for w in text.split() if len(w) > 1 and w not in custom_stops])

# --- 3. DASHBOARD UI ---
st.title("🧠 Dashboard Analisis Topik Cerdas")

with st.sidebar:
    st.header("⚙️ Pengaturan")
    brand_input = st.text_input("Nama Brand", "Alfamart")
    num_topics = st.slider("Jumlah Topik", 5, 15, 6)
    api_key_input = st.text_input("Google Gemini API Key", value=DEFAULT_API_KEY, type="password", help="Masukkan API Key Gemini Anda")

uploaded_file = st.file_uploader("Upload Data CSV", type=['csv'])

if uploaded_file:
    df_raw = pd.read_csv(uploaded_file, sep=None, engine='python')
    
    st.info(f"📊 Dataset dimuat: **{len(df_raw):,}** total baris data asli NoLimit.")
    
    col_setup1, col_setup2 = st.columns(2)
    with col_setup1:
        t_col = st.selectbox("Pilih Kolom Teks Utama", df_raw.columns, index=0)
    with col_setup2:
        s_col = st.selectbox("Pilih Kolom Sentimen", df_raw.columns, index=1)
    
    if st.button("🚀 MULAI ANALISIS MENDALAM"):
        with st.spinner("Menjalankan Algoritma, Menggambar Visualisasi, & Memanggil AI..."):
            
            # Hapus Duplikat HANYA untuk pemodelan NLP (agar NMF tidak bias oleh spam/retweet)
            df_unique = df_raw.drop_duplicates(subset=[t_col]).copy()
            df_unique['clean'] = df_unique[t_col].apply(lambda x: clean_data(x, brand_input))
            
            # 1. Ekstraksi Fitur TF-IDF (Term Frequency - Inverse Document Frequency)
            vectorizer = TfidfVectorizer(max_features=1500, ngram_range=(1, 2))
            tfidf_matrix = vectorizer.fit_transform(df_unique['clean'])
            feature_names = vectorizer.get_feature_names_out()

            # Hitung rata-rata skor TF-IDF untuk pembuktian Dapur Algoritma
            mean_tfidf = np.array(tfidf_matrix.mean(axis=0)).flatten()
            top_tfidf_indices = mean_tfidf.argsort()[-12:][::-1]
            df_top_tfidf = pd.DataFrame({
                "Kata / Frasa (N-Gram)": [feature_names[i] for i in top_tfidf_indices],
                "Tipe Fitur": ["Bigram (2 Kata)" if " " in feature_names[i] else "Unigram (1 Kata)" for i in top_tfidf_indices],
                "Rata-rata Skor TF-IDF": [round(float(mean_tfidf[i]), 4) for i in top_tfidf_indices]
            })

            # 2. Pemodelan Topik NMF (Non-Negative Matrix Factorization)
            nmf_model = NMF(n_components=num_topics, random_state=42).fit(tfidf_matrix)
            W_matrix = nmf_model.transform(tfidf_matrix)
            df_unique['cluster'] = W_matrix.argmax(axis=1)
            
            counts = df_unique['cluster'].value_counts().sort_values(ascending=False)
            
            # 1. Siapkan data paket analisis per klaster terlebih dahulu
            topic_tasks = []
            for rank, (cluster_id, count) in enumerate(counts.items(), start=1):
                cluster_df = df_unique[df_unique['cluster'] == cluster_id]
                top_idx = nmf_model.components_[cluster_id].argsort()[-6:][::-1]
                keywords = [feature_names[i] for i in top_idx]
                weights = [nmf_model.components_[cluster_id][i] for i in top_idx]
                chart_df = pd.DataFrame({"Kata": keywords, "Bobot": weights}).set_index("Kata")
                sent_counts = cluster_df[s_col].value_counts().to_dict()

                # Ambil sampel kalimat secara representatif (kombinasi sentimen jika ada)
                pos_samples = cluster_df[cluster_df[s_col].astype(str).str.lower() == 'positive'].head(2)
                neg_samples = cluster_df[cluster_df[s_col].astype(str).str.lower() == 'negative'].head(2)
                
                if len(pos_samples) > 0 and len(neg_samples) > 0:
                    sample_df = pd.concat([neg_samples, pos_samples])
                else:
                    sample_df = cluster_df.head(4)
                    
                sample_records = sample_df[[t_col, s_col]].to_dict(orient='records')
                formatted_samples = "\n".join([f"- [{item[s_col]}] \"{item[t_col]}\"" for item in sample_records])

                topic_tasks.append({
                    "rank": rank,
                    "cluster_id": cluster_id,
                    "count": count,
                    "cluster_df": cluster_df,
                    "keywords": keywords,
                    "weights": weights,
                    "chart_df": chart_df,
                    "sent_counts": sent_counts,
                    "sample_records": sample_records,
                    "formatted_samples": formatted_samples
                })

            # 2. Eksekusi Paralel Multi-Thread (Jauh Lebih Cepat) + Progress Bar Realtime
            total_topics = len(topic_tasks)
            progress_bar = st.progress(0)
            status_text = st.empty()

            def process_single_topic(task):
                judul, audit_pov, konteks, action_plan = get_ai_insight(
                    keywords=task["keywords"],
                    samples=task["formatted_samples"],
                    sentiment_summary=task["sent_counts"],
                    brand=brand_input,
                    api_key=api_key_input
                )
                return {
                    "rank": task["rank"],
                    "cluster_id": task["cluster_id"],
                    "judul": judul,
                    "count": task["count"],
                    "sent_df": task["cluster_df"][s_col].value_counts().reset_index(),
                    "chart_df": task["chart_df"],
                    "audit_pov": audit_pov,
                    "konteks": konteks,
                    "action_plan": action_plan,
                    "sample_records": task["sample_records"]
                }

            rendered_cards = [None] * total_topics
            topic_mapping = {}
            audit_mapping = {}
            completed_count = 0

            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                future_to_idx = {
                    executor.submit(process_single_topic, task): i for i, task in enumerate(topic_tasks)
                }
                for future in concurrent.futures.as_completed(future_to_idx):
                    idx = future_to_idx[future]
                    card = future.result()
                    rendered_cards[idx] = card
                    topic_mapping[card["cluster_id"]] = card["judul"]
                    audit_mapping[card["cluster_id"]] = card["audit_pov"]
                    
                    completed_count += 1
                    pct = int((completed_count / total_topics) * 100)
                    progress_bar.progress(pct)
                    status_text.markdown(f"⚡ **Analisis AI Cepat:** [{completed_count}/{total_topics}] Topik selesai: *{card['judul']}*")

            progress_bar.empty()
            status_text.empty()

            # --- MENJAMIN KEUTUHAN DATA 100% ---
            # Petakan kembali label Topik & Audit POV ke SELURUH baris data asli (df_raw)
            df_unique['Topik_AI'] = df_unique['cluster'].map(topic_mapping)
            df_unique['Audit_POV_AI'] = df_unique['cluster'].map(audit_mapping)
            
            text_to_topic = df_unique.set_index(t_col)['Topik_AI'].to_dict()
            text_to_audit = df_unique.set_index(t_col)['Audit_POV_AI'].to_dict()
            
            df_export = df_raw.copy()
            df_export['Topik_AI'] = df_export[t_col].map(text_to_topic)
            df_export['Audit_POV_AI'] = df_export[t_col].map(text_to_audit)
            
            # --- AUTO-SAVE OTOMATIS KE HARDDISK (ANTI HILANG / LOCAL BACKUP) ---
            output_dir = "hasil_analisis"
            os.makedirs(output_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            clean_brand = re.sub(r'[^a-zA-Z0-9]', '_', brand_input)
            auto_filename = f"NoLimit_{clean_brand}_{timestamp}.csv"
            auto_filepath = os.path.join(output_dir, auto_filename)
            
            df_export.to_csv(auto_filepath, index=False, encoding='utf-8-sig')
            
            # Simpan semua state ke st.session_state agar tidak hilang jika ada interaksi UI
            st.session_state['analysis_done'] = True
            st.session_state['rendered_cards'] = rendered_cards
            st.session_state['df_export'] = df_export
            st.session_state['auto_filepath'] = auto_filepath
            st.session_state['auto_filename'] = auto_filename
            st.session_state['total_rows'] = len(df_raw)
            st.session_state['unique_rows'] = len(df_unique)
            # Simpan metrik ilmiah untuk Tab Dapur Algoritma (Bahan Sidang)
            st.session_state['df_top_tfidf'] = df_top_tfidf
            st.session_state['reconstruction_err'] = float(nmf_model.reconstruction_err_)
            st.session_state['n_iter'] = int(nmf_model.n_iter_)
            st.session_state['vocab_size'] = len(feature_names)
            st.session_state['feature_names'] = feature_names
            st.session_state['components'] = nmf_model.components_
            st.session_state['num_topics'] = num_topics
            st.session_state['tfidf_shape'] = tfidf_matrix.shape
            st.session_state['W_sample'] = pd.DataFrame(
                W_matrix[:10],
                columns=[f"Topik {i+1}" for i in range(num_topics)]
            )

    # --- TAMPILKAN HASIL DARI SESSION STATE DENGAN SISTEM 2 TAB ---
    if st.session_state.get('analysis_done', False):
        tab_bisnis, tab_dapur = st.tabs([
            "📊 Dashboard Bisnis (Hasil Analisis & Insight)",
            "🔬 Dapur Algoritma & Evaluasi NLP (Mode Sidang Skripsi)"
        ])
        
        # ==========================================================
        # TAB 1: DASHBOARD BISNIS (EKSEKUTIF / INDUSTRI)
        # ==========================================================
        with tab_bisnis:
            st.success(
                f"✅ **Analisis Selesai & Data Aman!**\n\n"
                f"💾 **Auto-Save Aktif:** Data lengkap otomatis tersimpan di folder lokal komputer Anda: `{st.session_state['auto_filepath']}`\n\n"
                f"🛡️ **Keutuhan Data 100%:** Seluruh **{st.session_state['total_rows']:,}** baris asli NoLimit tetap utuh tanpa ada satu baris pun yang terbuang."
            )
            
            # Tampilkan setiap kartu topik
            for card in st.session_state['rendered_cards']:
                with st.container():
                    st.markdown(f"### {card['rank']}. {str(card['judul']).upper()}")
                    c1, c2 = st.columns([1, 2])
                    
                    with c1:
                        st.metric("Volume Unik (Tanpa Spam)", card['count'])
                        st.write("**Sentimen Bot Bawaan:**")
                        st.dataframe(card['sent_df'], hide_index=True, use_container_width=True)
                        
                        st.write("**Grafik Kata Terbanyak:**")
                        st.bar_chart(card['chart_df'], height=180)
                        
                    with c2:
                        st.markdown("**🔍 Audit Sudut Pandang (POV) Sentimen:**")
                        st.warning(card['audit_pov'])

                        st.markdown("**📖 Ringkasan Konteks Kalimat (Wordtune Read Style):**")
                        st.info(card['konteks'])

                        st.markdown("**🎯 Rekomendasi Aksi Bisnis:**")
                        st.success(card['action_plan'])

                        with st.expander("Lihat Sampel Kalimat Asli & Label Bot"):
                            for item in card['sample_records']:
                                st.markdown(f"- **[{item[s_col]}]** {item[t_col]}")
                                
                    st.divider()

            # --- FITUR DOWNLOAD CSV ---
            csv_data = st.session_state['df_export'].to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label=f"📥 DOWNLOAD HASIL LENGKAP ({st.session_state['total_rows']:,} Baris)",
                data=csv_data,
                file_name=st.session_state['auto_filename'],
                mime="text/csv",
                use_container_width=True
            )

        # ==========================================================
        # TAB 2: DAPUR ALGORITMA (PEMBUKTIAN ILMIAH SIDANG DOSEN)
        # ==========================================================
        with tab_dapur:
            st.markdown("## 🔬 Dapur Algoritma & Pipeline Ilmiah Machine Learning")
            st.info(
                "📌 **Mode Akademik / Bahan Sidang:** Tab ini menyajikan pembuktian matematis alur pemrosesan data, "
                "mulai dari transformasi teks mentah melalui **TF-IDF Vectorizer**, dilanjutkan dekomposisi matriks dengan **NMF (Non-Negative Matrix Factorization)**, "
                "hingga lapisan akhir penerjemahan oleh **Google Gemini**."
            )

            # --- DIAGRAM ALUR PROSES ---
            st.markdown("### 🔄 Alur Kerja Sistem (Pipeline Architecture)")
            st.code("Data Mentah CSV ──> Text Preprocessing (Slang-Safe) ──> TF-IDF Vectorizer (V Matrix) ──> NMF Decomposition (W x H) ──> Gemini Intelligence Layer", language="text")

            st.divider()

            # --- TAHAP 1: TF-IDF ---
            st.markdown("### 1️⃣ Tahap 1: Ekstraksi Fitur TF-IDF (Term Frequency - Inverse Document Frequency)")
            st.markdown(
                "Sebelum masuk ke pemodelan topik, teks warganet harus dikonversi menjadi representasi numerik. "
                "TF-IDF memberi bobot tinggi pada istilah yang khas dan menurunkan bobot kata yang terlalu sering muncul di semua dokumen."
            )
            
            st.latex(r"\text{TF-IDF}(t, d, D) = \text{TF}(t, d) \times \text{IDF}(t, D)")
            st.latex(r"\text{IDF}(t, D) = \ln\left(\frac{1 + |D|}{1 + \text{DF}(t)}\right) + 1")

            c_tfidf1, c_tfidf2 = st.columns(2)
            with c_tfidf1:
                st.markdown("##### 📊 Tabel Skor Bobot TF-IDF Tertinggi di Dataset:")
                st.dataframe(st.session_state['df_top_tfidf'], use_container_width=True, hide_index=True)
            
            with c_tfidf2:
                st.markdown("##### 🔤 Analisis Ekstraksi N-Gram (Unigram vs Bigram):")
                feature_names = st.session_state['feature_names']
                bigrams = [f for f in feature_names if " " in f]
                unigrams = [f for f in feature_names if " " not in f]
                
                st.write(f"- **Dimensi Matriks V:** `{st.session_state['tfidf_shape'][0]} Dokumen × {st.session_state['tfidf_shape'][1]} Fitur`")
                st.write(f"- **Total Fitur Kosakata:** `{len(feature_names):,}`")
                st.write(f"- **Kata Tunggal (Unigram):** `{len(unigrams):,}` ({(len(unigrams)/len(feature_names))*100:.1f}%)")
                st.write(f"- **Frasa Dua Kata (Bigram):** `{len(bigrams):,}` ({(len(bigrams)/len(feature_names))*100:.1f}%)")
                st.write("**Contoh Fitur Bigram Bermakna yang Berhasil Ditangkap:**")
                st.code(", ".join(bigrams[:8]) if bigrams else "Tidak ada bigram")

            st.divider()

            # --- TAHAP 2: DEKOMPOSISI NMF ---
            st.markdown("### 2️⃣ Tahap 2: Dekomposisi Matriks NMF (Unsupervised Topic Modeling)")
            st.markdown(
                "Setelah matriks numerik $\\mathbf{V}$ terbentuk dari TF-IDF, algoritma **NMF** memfaktorisasi matriks tersebut "
                "menjadi dua matriks non-negatif berdimensi lebih rendah: $\\mathbf{W}$ (Hubungan Dokumen ke Topik) dan $\\mathbf{H}$ (Hubungan Topik ke Kata)."
            )

            st.latex(r"\mathbf{V}_{D \times N} \approx \mathbf{W}_{D \times K} \times \mathbf{H}_{K \times N}")

            # 4 Metrik Utama NMF
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.metric(
                    "Reconstruction Error",
                    f"{st.session_state['reconstruction_err']:.4f}",
                    help="Nilai Frobenius Norm ||V - WH||. Mengukur presisi aproksimasi rekonstruksi matriks NMF."
                )
            with m2:
                st.metric(
                    "Iterasi Konvergensi",
                    f"{st.session_state['n_iter']} Iterasi",
                    help="Jumlah langkah iterasi optimasi Coordinate Descent NMF hingga konvergen stabil."
                )
            with m3:
                st.metric(
                    "Jumlah Dokumen (D)",
                    f"{st.session_state['tfidf_shape'][0]} Baris Unik",
                    help="Jumlah baris data unik yang diproses oleh NMF"
                )
            with m4:
                st.metric(
                    "Komponen Klaster (K)",
                    f"{st.session_state['num_topics']} Topik Laten",
                    help="Jumlah klaster dekomposisi k yang dipilih pengguna"
                )

            # Matriks H Murni
            st.markdown("##### 📑 Matriks $H$ Murni (Bobot Kata per Topik Tanpa Bantuan AI):")
            st.caption("Kata-kata kunci dan bobot numerik murni hasil dekomposisi NMF sebelum dikirim ke Gemini:")
            
            h_data = {}
            components = st.session_state['components']
            for k in range(st.session_state['num_topics']):
                top_8_idx = components[k].argsort()[-8:][::-1]
                h_data[f"Topik {k+1}"] = [f"{feature_names[i]} ({components[k][i]:.3f})" for i in top_8_idx]
                
            st.dataframe(pd.DataFrame(h_data), use_container_width=True)

            # Matriks W Murni
            st.markdown("##### 👥 Matriks $W$ Murni (Distribusi Proyeksi Dokumen ke Topik):")
            st.caption("Nilai bobot derajat keanggotaan 10 dokumen pertama terhadap masing-masing klaster topik laten:")
            st.dataframe(st.session_state['W_sample'].round(4), use_container_width=True)

            st.divider()

            # --- TAHAP 3: AI LAYER ---
            st.markdown("### 3️⃣ Tahap 3: Intelligence Specialist Layer (Google Gemini)")
            st.markdown(
                """
                Hasil dari algoritma Machine Learning murni pada Tahap 1 & 2 berupa matriks angka dan kata-kata robot (Matriks $H$ & $W$). 
                Peran **Google Gemini** di sistem ini murni berada di hilir (*Intelligence Layer*), bertindak sebagai Senior Analyst untuk:
                1. **Membaca Sampel Kontekstual:** Memahami cerita kejadian warganet berdasarkan kalimat utuh (*Wordtune Read Style*).
                2. **Audit POV Bisnis:** Mengevaluasi apakah label sentimen bot bawaan mengalami bias leksikal ekstrem (misal antusiasme promo yang dianggap negatif).
                3. **Merumuskan Action Plan:** Mengubah klaster kata kunci menjadi rekomendasi strategis yang aplikatif bagi manajemen brand.
                """
            )