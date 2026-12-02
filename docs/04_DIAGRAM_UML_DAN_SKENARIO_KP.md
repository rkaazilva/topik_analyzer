# Panduan & Dokumentasi Diagram UML Laporan Kerja Praktik (KP)
**Sistem:** Topic Analyzer (NoLimit Social Media Intelligence)  
**Standar Kurikulum:** Analisis & Perancangan Perangkat Lunak (APPL)

---

## 📌 Jawaban untuk Dosen: Diagram Apa Saja yang Wajib Ditampilkan di Laporan KP?

Dalam Laporan Kerja Praktik (KP) Teknik Informatika / Sistem Informasi, **hanya ada 4 Diagram Inti** yang wajib disajikan secara standar akademik (Bab Analisis & Bab Perancangan Sistem):

| No | Nama Diagram UML | Letak Bab di Laporan | Tujuan & Fungsi Utama |
|:---|:---|:---|:---|
| **1** | **Use Case Diagram** | **Bab III (Analisis Sistem)** | Memetakan batasan sistem (*system boundary*), siapa aktornya (**`User`** dan **`Google Gemini API`**), dan apa saja fungsi/layanan yang disediakan sistem. *(Wajib dilengkapi Tabel Skenario Use Case!)* |
| **2** | **Activity Diagram** | **Bab III (Analisis Sistem)** | Memodelkan alur kerja sistem (*workflow*) langkah demi langkah dari input file &rarr; pemrosesan TF-IDF & NMF &rarr; audit AI &rarr; hingga dashboard tampil menggunakan 3 jalur *swimlane*. |
| **3** | **Sequence Diagram** | **Bab IV (Perancangan Sistem)** | Menggambarkan interaksi pengiriman pesan (*messages*) antar komponen/objek sistem secara berurutan berdasarkan waktu (*lifeline*). |
| **4** | **Class Diagram** | **Bab IV (Perancangan Sistem)** | Menggambarkan struktur statis kelas berorientasi objek (*Object-Oriented Design*): atribut, metode (*behavior*), dan relasi (*aggregation, composition, association, dependency*). |

> [!IMPORTANT]
> ### Kenapa Sistem Kita Tidak Membutuhkan ERD (Entity Relationship Diagram)?
> Sistem **Topic Analyzer** dibangun dengan arsitektur **Stateless In-Memory Analytics (File-based Processing)**. 
> * Sistem **tidak menyimpan data secara permanen ke dalam basis data relasional (RDBMS/SQL seperti MySQL atau PostgreSQL)**.
> * Data mentah diunggah dalam format **CSV**, dimuat dan diproses di memori RAM server menggunakan Pandas DataFrame dan NumPy Matrix, lalu hasil pemodelan langsung diekspor kembali sebagai file **CSV**.
> * **Di mata dosen penguji**, membuat ERD pada sistem yang tidak memiliki database SQL justru merupakan kesalahan konsep. Cukup jelaskan di Laporan Bab Perancangan bahwa: *"Sistem dirancang secara Stateless In-Memory dengan struktur masukan dan keluaran berbasis file CSV (Comma/Semicolon Separated Values)"*.

---

## 1. Use Case Diagram

### Visual Diagram (Resolusi Tinggi 300 DPI)
![Use Case Diagram](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/use_case_diagram.png)

* **Aktor Primer**: `User` (Pengguna sistem / analis)
* **Aktor Eksternal**: `Google Gemini API` (Layanan server inferensi LLM)
* **Relasi Include**: Preprocessing Teks, Ekstraksi TF-IDF, Pemodelan Topik NMF, dan Audit POV Bisnis.
* **Relasi Extend**: Penanganan limit API (*Rate Limit 429*) menuju model fallback cadangan.

---

### Kalimat Skenario Use Case (Wajib Disertakan di Laporan!)
Dosen meminta kalimat deskripsi use case agar pembaca paham alur fungsional sistem. Berikut adalah tabel narasi formal yang siap disalin ke Laporan KP Anda:

#### Tabel 3.1: Skenario Use Case Utama (UC-02: Melakukan Pemodelan Topik & Sentimen)
| Komponen | Penjelasan Skenario |
|:---|:---|
| **Use Case ID** | **UC-02** |
| **Nama Use Case** | Melakukan Pemodelan Topik & Sentimen (Topic Modeling & POV Audit) |
| **Aktor Primer** | `User` |
| **Aktor Eksternal** | `Google Gemini API` |
| **Deskripsi Singkat** | Sistem melakukan pemrosesan otomatis dari teks mentah warganet, ekstraksi bobot kata kunci TF-IDF, faktorisasi matriks laten NMF, hingga perumusan audit sudut pandang bisnis melalui Google Gemini API. |
| **Pre-Condition** | `User` telah mengunggah file dataset percakapan (.csv), memilih kolom teks & sentimen, serta menentukan jumlah topik target ($k$). |
| **Post-Condition** | Sistem menghasilkan kelompok topik representatif, skor validitas klaster (Silhouette & Frobenius Loss), audit sudut pandang bisnis per topik, dan menyiapkan file CSV hasil pengayaan. |
| **Alur Utama (Main Flow)** | 1. `User` menekan tombol **"Jalankan Analisis"**.<br>2. Sistem memvalidasi kelengkapan kolom dan format dataset.<br>3. Sistem membersihkan teks (*slang-safe cleaning*, case folding, stopwords filtering).<br>4. Sistem mengekstrak fitur bobot kata n-gram (unigram & bigram) ke dalam matriks TF-IDF $V$.<br>5. Sistem menjalankan faktorisasi matriks non-negatif ($V \approx W \times H$) untuk membagi data ke dalam $k$ topik laten.<br>6. Sistem menjalankan proses paralel (Fork):<br>&nbsp;&nbsp;&nbsp;&nbsp;a. Menghitung metrik evaluasi matematis (*Silhouette Score* dan *Frobenius Reconstruction Error*).<br>&nbsp;&nbsp;&nbsp;&nbsp;b. Mengirimkan kata kunci pembentuk dan sampel komentar warganet ke `Google Gemini API` via HTTPS request.<br>7. `Google Gemini API` mengembalikan respon terstruktur (Judul Topik, Evaluasi POV Bisnis, Ringkasan Masalah, dan Rekomendasi Aksi).<br>8. Sistem menggabungkan seluruh hasil analisis, memetakan topik ke baris data asli, dan merender tampilan dashboard analitik interaktif. |
| **Alur Alternatif (Exception Flow)** | **429 Rate Limit / Kuota API Penuh:**<br>Jika `Google Gemini API` mengembalikan status 429 atau terjadi latensi jaringan tinggi, sistem mengaktifkan *fallback model* (beralih ke model cadangan berkecepatan tinggi) dan melakukan *retry* otomatis tanpa memutus aliran aplikasi. |

---

## 2. Activity Diagram

### Visual Diagram (Resolusi Tinggi 300 DPI)
![Activity Diagram](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/activity_diagram.png)

### Penjelasan 3 Jalur Swimlane:
1. **`👤 User`**: Melakukan interaksi langsung pada antarmuka web (mengunggah CSV, mengatur parameter, meninjau grafik, dan mengunduh laporan).
2. **`💻 Sistem Topic Analyzer`**: Menjalankan kalkulasi algoritma di server (validasi file, *text cleaning*, ekstraksi TF-IDF n-gram, dekomposisi NMF, evaluasi mutu, dan perenderan antarmuka).
3. **`🌐 Google Gemini API`**: Memproses prompt penalaran konteks kalimat warganet secara *multi-threading* dan mengembalikan sintesis analisis bisnis.

---

## 3. Sequence Diagram

### Visual Diagram (Resolusi Tinggi 300 DPI)
![Sequence Diagram](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/sequence_diagram.png)

### Penjelasan Komponen Lifeline & Pesan:
1. **`user : User`**: Aktor penginisiasi analisis.
2. **`ui : TopicAnalyzerUI`**: Antarmuka web pengguna (*Boundary*).
3. **`ctrl : TopicAnalysisController`**: Pengendali alur analisis (*Controller*).
4. **`dm : DatasetManager`**: Pengelola pemuatan dan validasi file CSV.
5. **`nlp : NLPEngine`**: Mesin kalkulasi TF-IDF dan NMF.
6. **`eval : QualityEvaluator`**: Penghitung metrik *Silhouette* dan *Frobenius Loss*.
7. **`auditor : GeminiAuditor`**: Modul penghubung *prompting* dan mitigasi limit kuota.
8. **`api : GoogleGeminiAPI`**: Server eksternal inferensi Google Cloud.

---

## 4. Class Diagram

### Visual Diagram (Resolusi Tinggi 300 DPI)
![Class Diagram](file:///c:/Users/rakaz/OneDrive/Dokumen/No%20Limit/topic-analyzer/docs/class_diagram.png)

### Pola Arsitektur Berorientasi Objek:
* **Boundary Class**: `TopicAnalyzerUI` (interaksi antarmuka).
* **Controller Class**: `TopicAnalysisController` (orkestrasi bisnis).
* **Entity Classes**: `AnalysisReport`, `TopicResult`, `DatasetManager`.
* **Service Classes**: `TextPreprocessor`, `FeatureExtractor`, `NMFTopicModeler`, `QualityEvaluator`, `GeminiAuditor`.
* **External Connector**: `GoogleGeminiAPI`.
