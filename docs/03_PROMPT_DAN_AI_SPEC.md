# 03. Spesifikasi Prompt & AI Intelligence Layer

Dokumen ini mendefinisikan spesifikasi prompt, peran model AI Google Gemini, logika parsing, dan aturan pemisahan token output pada sistem Topic Analyzer.

---

## 1. Peran Model AI dalam Sistem

Algoritma NMF menghasilkan output mesin berupa daftar angka bobot dan kata kunci terkuat (contoh: `[kasir, antre, sistem, barcode, qris, lila]`).
- Kata-kata kunci tersebut masih berupa "bahasa robot" yang belum bisa dibaca oleh pengambil keputusan di level manajemen bisnis.
- **Google Gemini** bertindak sebagai **Senior Social Media Data Analyst & Intelligence Specialist** di PT NoLimit Teknologi Indonesia. Tugasnya adalah menyintesis kata kunci statistik dari NMF bersama sampel komentar nyata warganet menjadi insight bisnis strategis yang dapat dieksekusi (*actionable insights*).

---

## 2. Template Prompt Lengkap

Berikut adalah cetak biru prompt resmi yang diinjeksikan ke dalam Gemini Controller:

```python
prompt = f"""
Kamu adalah Senior Social Media Data Analyst & Intelligence Specialist di PT NoLimit Teknologi Indonesia.
Tugasmu adalah menganalisis kelompok percakapan publik untuk brand/klien: '{brand}'.

Data yang Diberikan dari Algoritma:
1. Kata Kunci Pembentuk Klaster: {keywords}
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
"""
```

---

## 3. Ketentuan 4 Komponen Output

Setiap respons dari Gemini **wajib dipisahkan oleh tanda pemisah khusus `###`**:

```text
[Judul Topik] ### [Audit Sentimen & POV] ### [Ringkasan Konteks Kalimat] ### [Action Plan Strategis]
```

### Detail Komponen:
1. **Bagian 1: Judul Topik**
   - Panjang: Maksimal 5 kata.
   - Gaya: Alami, manusiawi, langsung ke inti permasalahan (contoh: `Kendala Scan Barcode Kasir` atau `Antusiasme Promo Minyak JSM`).
2. **Bagian 2: Audit Sentimen & POV Bisnis**
   - Panjang: 1–2 kalimat.
   - Tugas: Memverifikasi apakah label bot bawaan akurat atau terjadi bias sentimen leksikal.
3. **Bagian 3: Ringkasan Konteks Kalimat (Wordtune Read Style)**
   - Panjang: 2–3 kalimat.
   - Tugas: Merangkum cerita kejadian riil yang dialami publik berdasarkan pembacaan konteks utuh per kalimat warganet.
4. **Bagian 4: Action Plan Strategis**
   - Panjang: 1–2 kalimat.
   - Tugas: Saran operasional atau taktis langsung bagi tim manajemen *brand*.

---

## 4. Contoh Nyata Eksekusi Output

### Contoh Respons Gemini (Format String Mentah):
```text
Antrean Kasir & Sistem Barcode ### Label bot didominasi negatif dan telah akurat merefleksikan friksi operasional nyata pelanggan saat bertransaksi di toko fisik. ### Warganet banyak mengeluhkan lambatnya pemrosesan transaksi di kasir akibat sistem pemindai barcode yang kerap gagal membaca kode QR member dan kegagalan pembayaran via QRIS. Kondisi diperparah oleh dibukanya hanya satu meja kasir saat jam sibuk. ### Segera lakukan kalibrasi pemindai kasir serta terapkan SOP pembukaan meja kasir cadangan saat antrean melebihi tiga orang.
```

### Logika Ekstraksi Python (`GeminiController`):
```python
parts = [p.strip().replace('**', '') for p in text_reply.split("###")]

judul = parts[0] if len(parts) > 0 else f"Topik: {keywords[0].title()}"
audit_pov = parts[1] if len(parts) > 1 else "Audit POV tidak tersedia."
konteks = parts[2] if len(parts) > 2 else "Ringkasan konteks tidak tersedia."
action_plan = parts[3] if len(parts) > 3 else "Rekomendasi aksi belum tersedia."
```

---

## 5. Mekanisme Keamanan (*Error Handling & Fallback*)

Apabila terjadi kendala teknis pada API (seperti kuota habis, koneksi terputus, atau *rate limit*), sistem tidak boleh *crash*. Sistem menerapkan blok `try-except` dengan *fallback*:

```python
try:
    # Eksekusi API Call & Parsing
    ...
except Exception as e:
    return (
        f"Topik: {keywords[0].title()}",
        "Gagal audit POV.",
        f"Terjadi kesalahan API: {str(e)}",
        "Periksa koneksi internet atau kuota API."
    )
```
Hal ini memastikan dasbor Streamlit tetap dapat menampilkan grafik dan data kuantitatif NMF meskipun lapisan intelegensi AI sedang terkendala.
