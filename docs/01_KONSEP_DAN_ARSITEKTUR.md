
https://drive.google.com/file/d/1MXm_CJNqRyS2mkkou8I3_fzuXBFMpG2P/view?usp=sharing

# 01. Konsep Sistem & Desain Arsitektur

## 1. Latar Belakang & Filosofi Sistem

Sistem ini dirancang untuk melakukan analisis percakapan publik media sosial berskala besar bagi suatu *brand* (misalnya: **Alfamart** atau **Harita Nickel**).

### Mengapa Unsupervised Learning?
Banyak orang keliru mengira karena dataset sudah memiliki label sentimen (`positive` / `negative`), maka seluruh sistem ini adalah *Supervised Learning*. **Ini salah besar.**
- **Label Sentimen:** Sudah tersedia dari bot bawaan *crawling*.
- **Topik Pembicaraan:** **Belum ada labelnya sama sekali.** Sistem tidak memiliki kunci jawaban tentang apa saja topik yang sedang dibicarakan publik (apakah tentang kasir, parkir, promo JSM, atau aplikasi AlfaGift).
- Oleh karena itu, proses pengelompokan topik masuk ke ranah **Unsupervised Learning (Clustering / Topic Modeling)** menggunakan algoritma **NMF (Non-Negative Matrix Factorization)**.

---

## 2. Alur Kerja Data (*End-to-End Data Pipeline*)

```mermaid
sequenceDiagram
    autonumber
    actor User as Pengguna (Analyst)
    participant UI as Streamlit View (app.py)
    participant TextCtrl as TextController
    participant TopicCtrl as TopicController
    participant GeminiCtrl as GeminiController
    participant LLM as Google Gemini API

    User->>UI: Upload File CSV (e.g. Alfamart 225 Data)
    User->>UI: Pilih Kolom Teks, Sentimen, & Jumlah Topik (k)
    User->>UI: Klik "Mulai Analisis Mendalam"
    
    UI->>TextCtrl: Bersihkan Data Mentah (Regex, Dialek/Slang Safe)
    TextCtrl-->>UI: DataFrame Bersih ('clean')
    
    UI->>TopicCtrl: Ekstraksi Fitur TF-IDF (1, 2 Gram) & NMF(k)
    TopicCtrl-->>UI: Klaster per Baris + Top Keywords per Topik
    
    loop Untuk Setiap Topik (Klaster)
        UI->>GeminiCtrl: Kirim Keywords + Sampel Komentar + Sebaran Sentimen
        GeminiCtrl->>LLM: Eksekusi Prompt Khusus Specialist
        LLM-->>GeminiCtrl: Respons Terstruktur (Token '###')
        GeminiCtrl-->>UI: [Judul] ### [Audit POV] ### [Ringkasan Kalimat] ### [Action Plan]
    end
    
    UI-->>User: Tampilkan Dashboard Visual (Grafik, POV Audit, Rekomendasi Bisnis)
```

---

## 3. Celah Arsitektur: Monolitik vs MVC

### Masalah pada Desain Monolitik (`app.py` tunggal)
Sebelumnya, seluruh proses (fungsi pembersihan teks, perhitungan rumus TF-IDF, training model NMF, konfigurasi API Gemini, hingga kode tampilan Streamlit) digabung ke dalam satu file panjang `app.py`.
- **Celah Akademik:** Dosen penguji software engineering akan mengkritik kode ini karena melanggar prinsip *Separation of Concerns* (SoC) dan *Single Responsibility Principle* (SRP).
- **Celah Industri:** Sulit diuji (*unit testing*), sulit dimaintain, dan sulit dikembangkan oleh tim developer yang berbeda.

### Solusi Arsitektur: MVC (Model - View - Controller)

Untuk menjawab tantangan dosen ("*Buatkan controller dari ERD yang ada*"), sistem dipetakan ke dalam struktur MVC:

```
topic-analyzer/
├── controllers/
│   ├── text_controller.py      # Tanggung jawab: Text Cleaning, Slang Handling, Normalization
│   ├── topic_controller.py     # Tanggung jawab: TF-IDF Vectorization, NMF Clustering, Keyword Extraction
│   └── gemini_controller.py    # Tanggung jawab: API Communication, Prompt Construction, Response Parsing
├── models/
│   └── topic_model.py          # Definisi entitas data, Topic Result DataClass / Schema
├── views/
│   └── app.py                  # Murni tampilan UI Streamlit, Input Pengguna, dan Visualisasi Chart
├── data/
│   └── NoLimit_Alfamart_225_Data.csv
└── generate_data.py            # Generator data sintetis untuk pengujian skala besar
```

### Pemetaan Tanggung Jawab Controller:
1. **`TextController`**:
   - Membersihkan mention, URL, hashtag, dan angka.
   - Menghapus stopwords umum tanpa memotong kata-kata penting bernuansa slang atau bahasa daerah.
2. **`TopicController`**:
   - Membangun vocabulary n-gram (unigram & bigram).
   - Menghitung matriks bobot dokumen-istilah via TF-IDF.
   - Menjalankan dekomposisi matriks NMF untuk menemukan topik laten.
3. **`GeminiController`**:
   - Menyusun *payload prompt* analis intelijen bisnis.
   - Mengirim request ke endpoint model Google Gemini yang aktif.
   - Memecah respons berformat token `'###'` menjadi dictionary terstruktur yang aman terhadap kegagalan API.
