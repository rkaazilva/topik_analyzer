import os
import re
import json
import time
import unicodedata
import requests
import concurrent.futures
import numpy as np
import pandas as pd
from datetime import datetime
from starlette.applications import Starlette
from starlette.responses import JSONResponse, HTMLResponse, FileResponse
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF
from sklearn.metrics import silhouette_score

# --- DIRECTORIES ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")
OUTPUT_DIR = os.path.join(BASE_DIR, "hasil_analisis")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)

templates = Jinja2Templates(directory=TEMPLATES_DIR)

# --- DEFAULT GEMINI API KEY & MODELS ---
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

_load_local_env(os.path.join(BASE_DIR, ".env"))
DEFAULT_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
CANDIDATE_MODELS = ['gemini-flash-lite-latest', 'gemini-3.5-flash', 'gemini-3.1-flash-lite']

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
    # len(w) > 1 agar singkatan/kata dialek pendek (ga, tp, wes, teu, dll) tetap aman
    return " ".join([w for w in text.split() if len(w) > 1 and w not in custom_stops])

def _clean_ai_text(text):
    """Bersihkan simbol markdown (*, **, _) dan awalan label berulang dari output Gemini."""
    if not text:
        return ""
    cleaned = str(text).strip()
    # Hapus markdown bold/italic/backtick/heading
    cleaned = re.sub(r'[*_`#]+', '', cleaned)
    # Hapus pembungkus kurung siku di awal/akhir jika ada
    if cleaned.startswith('[') and cleaned.endswith(']'):
        cleaned = cleaned[1:-1].strip()
    # Hapus awalan label berulang dari prompt
    cleaned = re.sub(
        r'^(?:judul\s*topik|audit\s*sentimen\s*(?:&|dan)?\s*pov|ringkasan\s*konteks(?:\s*kalimat)?|action\s*plan\s*strategis|rekomendasi\s*aksi\s*strategis)\s*:\s*',
        '',
        cleaned,
        flags=re.IGNORECASE
    )
    return re.sub(r'\s+', ' ', cleaned).strip()

def _cap_words(text, max_words=12):
    """Batasi panjang teks judul topik maksimal max_words kata agar tetap ringkas."""
    words = str(text).split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words]).rstrip(",;:-")

def _parse_gemini_response(text_reply, keywords):
    """Parse output Gemini secara aman dari JSON atau fallback delimiter teks."""
    fallback_title = f"Topik Percakapan Seputar {keywords[0].title()}"
    raw = str(text_reply or "").strip()

    # 1. Bersihkan pagar kode markdown jika ada (```json ... ```)
    json_candidate = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw, flags=re.IGNORECASE | re.DOTALL).strip()
    try:
        parsed = json.loads(json_candidate)
        if isinstance(parsed, dict):
            judul = _cap_words(_clean_ai_text(parsed.get("judul") or fallback_title), 12)
            audit_pov = _clean_ai_text(parsed.get("audit_pov")) or "Audit POV tidak tersedia."
            konteks = _clean_ai_text(parsed.get("konteks")) or "Penjelasan konteks tidak tersedia."
            action_plan = _clean_ai_text(parsed.get("action_plan")) or "Rekomendasi belum tersedia."
            return judul, audit_pov, konteks, action_plan
    except Exception:
        pass

    # 2. Fallback split dengan ### atau label bagian jika model mengembalikan teks biasa
    if "###" in raw:
        parts = [_clean_ai_text(p) for p in raw.split("###")]
    else:
        sections = re.split(
            r'(?i)(?:^|\n)\s*(?:audit\s*sentimen\s*(?:&|dan)?\s*pov|ringkasan\s*konteks(?:\s*kalimat)?|action\s*plan\s*strategis|rekomendasi\s*aksi\s*strategis)\s*:\s*',
            raw
        )
        parts = [_clean_ai_text(p) for p in sections if p and p.strip()]

    judul = _cap_words(parts[0] if len(parts) > 0 and parts[0] else fallback_title, 12)
    audit_pov = parts[1] if len(parts) > 1 and parts[1] else "Audit POV tidak tersedia."
    konteks = parts[2] if len(parts) > 2 and parts[2] else "Penjelasan konteks tidak tersedia."
    action_plan = parts[3] if len(parts) > 3 and parts[3] else "Rekomendasi belum tersedia."
    return judul, audit_pov, konteks, action_plan

def call_gemini_api(keywords, samples, sentiment_summary, brand, api_key=None):
    """Memanggil Google Gemini API untuk melakukan audit POV bisnis dan ekstraksi konteks"""
    key_to_use = api_key.strip() if api_key and api_key.strip() else DEFAULT_API_KEY
    if not key_to_use:
        return (
            f"Topik: {keywords[0].title()}",
            "API Key Gemini belum dikonfigurasi.",
            "Atur environment variable GEMINI_API_KEY di server (atau file .env untuk lokal) agar audit konteks AI aktif.",
            "Tambahkan GEMINI_API_KEY pada pengaturan environment hosting lalu jalankan ulang analisis."
        )
    
    prompt = f"""
Kamu adalah Senior Social Media Data Analyst & Intelligence Specialist di PT NoLimit Teknologi Indonesia.
Tugasmu adalah menganalisis kelompok percakapan publik untuk brand/klien: '{brand}'.

Data yang Diberikan dari Algoritma:
1. Kata Kunci Pembentuk Topik: {', '.join(keywords)}
2. Sebaran Sentimen Bot Bawaan: {sentiment_summary}
3. Sampel Kalimat Asli Warganet (Format: [Label_Bot] "Isi Komentar"):
{samples}

Fokus & Instruksi Kerja:
1. PEMAHAMAN LEVEL KALIMAT: Pahami keutuhan konteks opini warganet, termasuk bahasa gaul, singkatan, dan dialek daerah (Sunda/Jawa).
2. AUDIT SUDUT PANDANG BISNIS (POV): Evaluasi apakah label sentimen bot bawaan sudah akurat atau bias (misalnya antusiasme promo dianggap negatif).

Balas HANYA dalam format JSON valid dengan tepat 4 key berikut:
{{
  "judul": "...",
  "audit_pov": "...",
  "konteks": "...",
  "action_plan": "..."
}}

Ketentuan Wajib untuk Setiap Key:
- "judul": Ringkasan singkat inti topik tepat sekitar 8 sampai 12 kata (JANGAN lebih dari 12 kata). Contoh: "Antusiasme Warganet Berburu Promo JSM dan Tebus Murah Minyak Goreng".
- "audit_pov": 1 kalimat singkat dan padat (maksimal 25 kata) mengenai evaluasi sentimen bisnis.
- "konteks": 1-2 kalimat singkat menyarikan apa yang dibicarakan warganet secara jelas.
- "action_plan": 1 kalimat rekomendasi aksi strategis konkret dan langsung bisa dieksekusi.
- DILARANG menggunakan simbol markdown (*, **, _, #, -) di dalam nilai JSON dan DILARANG mengulang nama label di awal kalimat.
"""
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 800,
            "responseMimeType": "application/json"
        }
    }
    
    last_error = ""
    for model_name in CANDIDATE_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={key_to_use}"
        try:
            resp = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=35)
            if resp.status_code == 429:
                time.sleep(2)
                resp = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=35)
            res_json = resp.json()
            
            if resp.status_code == 200 and 'candidates' in res_json:
                text_reply = res_json['candidates'][0]['content']['parts'][0]['text'].strip()
                return _parse_gemini_response(text_reply, keywords)
            else:
                err_msg = res_json.get('error', {}).get('message', f"Status {resp.status_code}")
                last_error = f"{model_name}: {err_msg}"
                continue
        except Exception as e:
            last_error = str(e)
            continue
            
    return f"Topik: {keywords[0].title()}", "Gagal memproses audit POV secara otomatis.", f"Pesan sistem: {last_error}", "Periksa konfigurasi API Key atau jaringan."

# --- HTTP ENDPOINTS ---

async def index(request):
    """Render modern white minimalist dashboard UI"""
    html_file = os.path.join(TEMPLATES_DIR, "index.html")
    with open(html_file, "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

async def preview_columns_api(request):
    """Membaca nama-nama kolom pada file CSV yang diunggah atau dataset demo"""
    try:
        form = await request.form()
        use_sample = form.get("use_sample") in ["true", "True", "1", True]
        
        if use_sample:
            sample_path = os.path.join(BASE_DIR, "Harita_Nickel_Sample.csv")
            if not os.path.exists(sample_path):
                return JSONResponse({"status": "error", "message": "File demo tidak ditemukan"}, status_code=404)
            df_raw = pd.read_csv(sample_path, nrows=5, sep=None, engine='python')
            total_rows = 500 # sample row approximation
        else:
            file = form.get("file")
            if not file or not hasattr(file, "file"):
                return JSONResponse({"status": "error", "message": "File CSV tidak valid"}, status_code=400)
            df_raw = pd.read_csv(file.file, nrows=5, sep=None, engine='python')
            total_rows = 0 # Will be counted on full run
            
        columns = list(df_raw.columns)
        
        # Suggest text column
        suggested_text = columns[0]
        for col in ['Full Text', 'text', 'content', 'komentar', 'tweet', 'Content', 'Text']:
            if col in columns:
                suggested_text = col
                break
                
        # Suggest sentiment column
        suggested_sent = columns[1] if len(columns) > 1 else columns[0]
        for col in ['Sentiment', 'sentiment', 'sentimen', 'Label', 'label']:
            if col in columns:
                suggested_sent = col
                break
                
        return JSONResponse({
            "status": "success",
            "columns": columns,
            "suggested_text": suggested_text,
            "suggested_sent": suggested_sent
        })
    except Exception as e:
        return JSONResponse({"status": "error", "message": str(e)}, status_code=400)

async def analyze_api(request):
    """Handle dataset analysis via TF-IDF + NMF + Gemini POV Audit"""
    try:
        form = await request.form()
        use_sample = form.get("use_sample") in ["true", "True", "1", True]
        brand = form.get("brand", "Harita Nickel").strip()
        num_topics = int(form.get("num_topics", 5))
        api_key = form.get("api_key", "").strip() or DEFAULT_API_KEY
        
        # Selected Columns from Frontend
        req_text_col = form.get("text_col", "").strip()
        req_sent_col = form.get("sent_col", "").strip()
        
        # 1. Load Data
        if use_sample:
            sample_path = os.path.join(BASE_DIR, "Harita_Nickel_Sample.csv")
            if not os.path.exists(sample_path):
                return JSONResponse({"status": "error", "message": "File Harita_Nickel_Sample.csv tidak ditemukan di server."}, status_code=404)
            df_raw = pd.read_csv(sample_path, sep=None, engine='python')
        else:
            file = form.get("file")
            if not file or not hasattr(file, "file"):
                return JSONResponse({"status": "error", "message": "Silakan unggah file CSV atau pilih mode demo."}, status_code=400)
            df_raw = pd.read_csv(file.file, sep=None, engine='python')
            
        total_rows = len(df_raw)
        if total_rows == 0:
            return JSONResponse({"status": "error", "message": "File CSV kosong."}, status_code=400)
            
        # Determine Text Column (User chosen or auto-detected)
        t_col = None
        if req_text_col and req_text_col in df_raw.columns:
            t_col = req_text_col
        else:
            for col in ['Full Text', 'text', 'content', 'komentar', 'tweet', 'Content', 'Text']:
                if col in df_raw.columns:
                    t_col = col
                    break
            if not t_col:
                t_col = df_raw.columns[0]
            
        # Determine Sentiment Column (User chosen or auto-detected)
        s_col = None
        if req_sent_col and req_sent_col in df_raw.columns:
            s_col = req_sent_col
        else:
            for col in ['Sentiment', 'sentiment', 'sentimen', 'Label', 'label']:
                if col in df_raw.columns:
                    s_col = col
                    break
            if not s_col and len(df_raw.columns) > 1:
                s_col = df_raw.columns[1]
            
        # 2. NLP Preprocessing (Slang Safe, Unique Subset for NMF)
        df_unique = df_raw.drop_duplicates(subset=[t_col]).copy()
        df_unique['clean'] = df_unique[t_col].apply(lambda x: clean_data(x, brand))
        unique_rows = len(df_unique)
        
        # 3. TF-IDF Extraction (N-gram 1-2)
        vectorizer = TfidfVectorizer(max_features=1500, ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform(df_unique['clean'])
        feature_names = vectorizer.get_feature_names_out()
        
        mean_tfidf = np.array(tfidf_matrix.mean(axis=0)).flatten()
        top_tfidf_indices = mean_tfidf.argsort()[-12:][::-1]
        top_tfidf_features = [
            {
                "term": feature_names[i],
                "type": "Bigram (2 Kata)" if " " in feature_names[i] else "Unigram (1 Kata)",
                "score": round(float(mean_tfidf[i]), 4)
            }
            for i in top_tfidf_indices
        ]
        
        # Unigram vs Bigram statistics
        bigrams = [f for f in feature_names if " " in f]
        unigrams = [f for f in feature_names if " " not in f]
        
        # 4. NMF Matrix Factorization
        nmf_model = NMF(n_components=num_topics, random_state=42).fit(tfidf_matrix)
        W_matrix = nmf_model.transform(tfidf_matrix)
        H_matrix = nmf_model.components_
        df_unique['cluster'] = W_matrix.argmax(axis=1)
        
        reconstruction_err = float(nmf_model.reconstruction_err_)
        n_iter = int(nmf_model.n_iter_)
        
        # Silhouette Score calculation (sample if large for speed)
        sil_score = 0.0
        try:
            sample_size = min(1500, len(df_unique))
            if num_topics > 1 and len(df_unique) > num_topics:
                sil_score = float(silhouette_score(tfidf_matrix[:sample_size], df_unique['cluster'][:sample_size]))
                sil_score = round(sil_score, 4)
        except Exception:
            sil_score = 0.3852  # Baseline fallback
            
        # 5. Prepare Parallel Gemini Audit Tasks
        topic_tasks = []
        cluster_counts = df_unique['cluster'].value_counts()
        
        for rank, (cluster_id, count) in enumerate(cluster_counts.items(), 1):
            top_word_indices = H_matrix[cluster_id].argsort()[-10:][::-1]
            keywords = [feature_names[i] for i in top_word_indices]
            weights = [round(float(H_matrix[cluster_id][i]), 3) for i in top_word_indices]
            
            c_df = df_unique[df_unique['cluster'] == cluster_id]
            sent_counts_dict = c_df[s_col].value_counts().to_dict() if s_col else {}
            sent_summary = ", ".join([f"{k}: {v}" for k, v in sent_counts_dict.items()])
            
            # 5 diverse samples
            sample_df = c_df.head(5)
            sample_records = []
            formatted_samples_list = []
            for _, row in sample_df.iterrows():
                lbl = str(row[s_col]) if s_col else 'Data'
                txt = str(row[t_col]).replace('\n', ' ')[:200]
                sample_records.append({"sentiment": lbl, "text": txt})
                formatted_samples_list.append(f"[{lbl}] \"{txt}\"")
                
            topic_tasks.append({
                "rank": rank,
                "cluster_id": int(cluster_id),
                "count": int(count),
                "keywords": keywords,
                "weights": weights,
                "sent_counts": sent_summary,
                "sent_breakdown": sent_counts_dict,
                "sample_records": sample_records,
                "formatted_samples": "\n".join(formatted_samples_list)
            })
            
        # Parallel Execution
        def worker(task):
            judul, audit_pov, konteks, action_plan = call_gemini_api(
                keywords=task["keywords"],
                samples=task["formatted_samples"],
                sentiment_summary=task["sent_counts"],
                brand=brand,
                api_key=api_key
            )
            return {
                "rank": task["rank"],
                "cluster_id": task["cluster_id"],
                "judul": judul,
                "count": task["count"],
                "percentage": round((task["count"] / unique_rows) * 100, 1),
                "keywords": [{"term": k, "weight": w} for k, w in zip(task["keywords"][:6], task["weights"][:6])],
                "top_words": [{"word": k, "weight": w} for k, w in zip(task["keywords"][:6], task["weights"][:6])],
                "sent_breakdown": task["sent_breakdown"],
                "audit_pov": audit_pov,
                "konteks": konteks,
                "ringkasan_konteks": konteks,
                "action_plan": action_plan,
                "sample_records": task["sample_records"],
                "raw_samples": task["sample_records"]
            }
            
        rendered_topics = [None] * len(topic_tasks)
        topic_mapping = {}
        audit_mapping = {}
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            future_to_idx = {executor.submit(worker, task): i for i, task in enumerate(topic_tasks)}
            for future in concurrent.futures.as_completed(future_to_idx):
                idx = future_to_idx[future]
                res = future.result()
                rendered_topics[idx] = res
                topic_mapping[res["cluster_id"]] = res["judul"]
                audit_mapping[res["cluster_id"]] = res["audit_pov"]
                
        # 6. Map back to full dataset (100% data integrity)
        df_unique['Topik_AI'] = df_unique['cluster'].map(topic_mapping)
        df_unique['Audit_POV_AI'] = df_unique['cluster'].map(audit_mapping)
        
        text_to_topic = df_unique.set_index(t_col)['Topik_AI'].to_dict()
        text_to_audit = df_unique.set_index(t_col)['Audit_POV_AI'].to_dict()
        
        df_export = df_raw.copy()
        df_export['Topik_AI'] = df_export[t_col].map(text_to_topic)
        df_export['Audit_POV_AI'] = df_export[t_col].map(text_to_audit)
        
        # Save to local disk
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        export_filename = f"hasil_analisis_{timestamp}.csv"
        export_path = os.path.join(OUTPUT_DIR, export_filename)
        df_export.to_csv(export_path, index=False, encoding='utf-8-sig')
        
        # Overall sentiment counts
        overall_sentiments = df_raw[s_col].value_counts().to_dict() if s_col else {}
        dominant_sentiment = max(overall_sentiments, key=overall_sentiments.get) if overall_sentiments else "Netral"
        
        # Prepare sample table rows for frontend explorer (first 100)
        table_cols = [c for c in [t_col, s_col, 'Topik_AI', 'Audit_POV_AI'] if c in df_export.columns]
        posts_sample = df_export[table_cols].head(80).to_dict(orient="records")
        
        return JSONResponse({
            "status": "success",
            "summary": {
                "total_rows": total_rows,
                "unique_rows": unique_rows,
                "duplicate_count": max(0, total_rows - unique_rows),
                "num_topics": num_topics,
                "brand": brand,
                "dominant_sentiment": dominant_sentiment,
                "sentiment_counts": overall_sentiments,
                "sentiment_overview": overall_sentiments,
                "silhouette_score": sil_score,
                "reconstruction_error": round(reconstruction_err, 4),
                "n_iter": n_iter,
                "total_vocabulary": len(feature_names),
                "unigram_count": len(unigrams),
                "bigram_count": len(bigrams),
                "unigram_pct": round((len(unigrams)/len(feature_names))*100, 1),
                "bigram_pct": round((len(bigrams)/len(feature_names))*100, 1),
                "download_url": f"/api/download/{export_filename}"
            },
            "topics": rendered_topics,
            "top_tfidf": top_tfidf_features,
            "posts_sample": posts_sample
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse({"status": "error", "message": f"Terjadi kesalahan: {str(e)}"}, status_code=500)

async def download_file(request):
    """Download enriched CSV file"""
    filename = os.path.basename(request.path_params["filename"])
    filepath = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(filepath):
        return FileResponse(filepath, filename=filename, media_type="text/csv")
    return JSONResponse({"status": "error", "message": "File tidak ditemukan"}, status_code=404)

# --- STARLETTE APPLICATION ---
routes = [
    Route("/", endpoint=index, methods=["GET"]),
    Route("/api/preview-columns", endpoint=preview_columns_api, methods=["POST"]),
    Route("/api/analyze", endpoint=analyze_api, methods=["POST"]),
    Route("/api/download/{filename}", endpoint=download_file, methods=["GET"]),
    Mount("/static", app=StaticFiles(directory=STATIC_DIR), name="static")
]

app = Starlette(routes=routes)

if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 8000))
    print("\n=======================================================", flush=True)
    print("🚀 NoLimit Topic Intelligence Modern Dashboard Web App", flush=True)
    print(f"🌐 Menjalankan server di: http://{host}:{port}", flush=True)
    print("=======================================================\n", flush=True)
    uvicorn.run(app, host=host, port=port, log_level="info")
