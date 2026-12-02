# 📚 Dokumentasi Sistem: Topic Analyzer & Intelligence Engine

Dokumentasi ini berisi arsitektur sistem, dasar algoritma, panduan menghadapi dosen penguji (*blindspots*), spesifikasi prompt AI Google Gemini, serta tata kelola kode berbasis standar industri dan akademik.

---

## 🗂️ Daftar Isi Dokumentasi

| File | Fokus Pembahasan |
| :--- | :--- |
| **[01_KONSEP_DAN_ARSITEKTUR.md](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/01_KONSEP_DAN_ARSITEKTUR.md)** | Konsep *Unsupervised Learning*, Alur Kerja *End-to-End*, dan Desain Arsitektur MVC (*Model-View-Controller*). |
| **[02_ALGORITMA_DAN_BLINDSPOTS.md](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/02_ALGORITMA_DAN_BLINDSPOTS.md)** | Bedah algoritma TF-IDF + NMF, N-Gram (*Bigram*), jebakan *preprocessing*, serta kisi-kisi tanya-jawab dosen penguji. |
| **[03_PROMPT_DAN_AI_SPEC.md](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/03_PROMPT_DAN_AI_SPEC.md)** | Blueprint prompt Google Gemini, instruksi analisis *Wordtune style*, audit POV bisnis, dan *parser token* `###`. |

---

## 🚀 Ringkasan Singkat Alur Sistem

```mermaid
flowchart TD
    A[Data Mentah CSV] --> B[Text Preprocessing]
    B -->|Slang & Dialek Preserved| C[TF-IDF Vectorizer Bigram]
    C --> D[NMF Topic Modeling]
    D -->|Matriks W & H| E[Top Keywords & Cluster Assignment]
    E --> F[Sampling Kalimat & Ringkasan Sentimen]
    F --> G[Google Gemini Intelligence Specialist]
    G -->|Prompt 3 Pilar + Token '###'| H[Output 4 Komponen Analisis]
    H --> I[Dashboard UI Streamlit]
```

1. **Input:** File CSV percakapan publik media sosial (contoh: Alfamart / Harita Nickel) yang telah memiliki label sentimen bawaan.
2. **Clustering:** NMF mengelompokkan percakapan ke dalam klaster topik laten (*Unsupervised Learning*).
3. **Intelligence Layer:** Google Gemini menerjemahkan kata kunci robot dan sampel kalimat menjadi judul manusiawi, audit sentimen, ringkasan cerita kejadian, dan rekomendasi aksi bisnis.
4. **Visualisasi:** Streamlit menampilkan metrik volume, grafik kata, distribusi sentimen, dan *action plan*.
