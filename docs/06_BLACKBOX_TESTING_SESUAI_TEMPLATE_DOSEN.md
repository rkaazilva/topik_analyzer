# DOKUMEN PENGUJIAN PERANGKAT LUNAK
## Black Box Testing – Validasi Input Angka / Parameter Sistem
**Sistem:** Dashboard Analisis Topik Cerdas (NoLimit Topic Analyzer)  
**Mata Kuliah:** Pengujian Perangkat Lunak (Semester 6)  
**Dosen Pengampu Acuan:** R. Irman Hariman, ST., MT.  
**Format Acuan:** Template `blackbox_testing_cafe.docx`  

---

### A. Identifikasi Field Numerik pada Database / Sistem

Berikut adalah parameter numerik utama yang mengontrol komputasi data, batas ekstraksi teks, dan komunikasi jaringan pada sistem Topic Analyzer:

| No | Nama Field / Parameter | Tipe Data | Keterangan |
|:---:|:---|:---|:---|
| **1** | `num_topics` (*request_payload*) | INT | Jumlah klaster topik laten NMF yang diekstrak. Rentang wajar: 2 s.d. 8 (pilihan cepat tombol UI: 3, 4, 5, 6). |
| **2** | `dataset_rows` (*dataset_csv*) | INT | Jumlah baris data percakapan teks warganet pada file CSV. Harus minimal $\ge 3$ baris agar matriks TF-IDF & NMF dapat didekomposisi secara matematis. |
| **3** | `max_features` (*feature_extraction*) | INT | Batas maksimum fitur kosakata (*vocabulary n-gram*) TF-IDF. Rentang wajar: 100 s.d. 5.000 (default sistem: 1.500). |
| **4** | `sample_size` (*gemini_auditor*) | INT | Jumlah sampel kutipan percakapan warganet per topik yang dikirim ke Google Gemini API dan ditampilkan di kartu dashboard (default: 5). |
| **5** | `api_timeout` (*network_config*) | INT | Batas durasi waktu tunggu timeout koneksi ke Google Gemini API saat pemanggilan multi-threading dalam detik (default: 35 detik). |

---

### B. Pengujian dengan Metode Equivalence Partitioning (EP)

#### 5.1 Equivalence Class – Field: `num_topics` (Jumlah Klaster Topik NMF)

##### Tabel Batasan Data:
| NAMA KOLOM | TIPE | BATASAN DATA |
|:---|:---|:---|
| `num_topics` (Pilihan Topik NMF) | INT | Nilai integer positif, rentang 2 s.d. 8 (batas wajar operasional ekstraksi topik laten) |

##### Tabel Equivalence Class:
| NO | FIELD NAME | EQUIVALENCE CLASS | VALUE | INPUT DATA |
|:---:|:---|:---|:---:|:---:|
| **EC1** | `num_topics` (Jumlah Topik) | Valid – Bilangan bulat positif dalam rentang (2 – 8) | $2 \le k \le 8$ | 4 |
| **EC2** | `num_topics` (Jumlah Topik) | Invalid – Nol (tidak ada topik yang diekstrak) | $k = 0$ | 0 |
| **EC3** | `num_topics` (Jumlah Topik) | Invalid – Bilangan bulat negatif | $k < 0$ | -3 |
| **EC4** | `num_topics` (Jumlah Topik) | Invalid – Kurang dari batas minimum ($< 2$) | $k = 1$ | 1 |
| **EC5** | `num_topics` (Jumlah Topik) | Invalid – Melebihi batas maksimum ($> 8$) | $k > 8$ | 15 |
| **EC6** | `num_topics` (Jumlah Topik) | Invalid – Bukan angka (karakter / teks) | Non-numeric | "empat" |
| **EC7** | `num_topics` (Jumlah Topik) | Invalid – Bilangan desimal / pecahan | Decimal | 3.5 |

#### 5.2 Test Case – Equivalence Partitioning

| TEST NO | TEST CASE | INPUT DATA | RESULT (EXPECTED) | RESULT (ACTUAL) | STATUS |
|:---:|:---|:---:|:---|:---|:---:|
| **TC-NT-01** | EC1 – Input valid (nilai tengah rentang) | 4 | NMF mengekstrak tepat 4 topik, kartu topik & grafik 4 batang tampil | NMF mengekstrak tepat 4 topik, kartu topik & grafik 4 batang tampil | **Pass** |
| **TC-NT-02** | EC1 – Input valid (nilai batas bawah) | 2 | NMF mengekstrak tepat 2 topik, kartu topik & grafik 2 batang tampil | NMF mengekstrak tepat 2 topik, kartu topik & grafik 2 batang tampil | **Pass** |
| **TC-NT-03** | EC1 – Input valid (nilai batas atas) | 8 | NMF mengekstrak tepat 8 topik, kartu topik & grafik 8 batang tampil | NMF mengekstrak tepat 8 topik, kartu topik & grafik 8 batang tampil | **Pass** |
| **TC-NT-04** | EC2 – Input nol | 0 | Sistem menampilkan pesan error: "Jumlah topik minimal 2" | Sistem menampilkan pesan error | **Pass** |
| **TC-NT-05** | EC3 – Input negatif | -3 | Sistem menampilkan pesan error: "Jumlah topik tidak boleh negatif" | Sistem menampilkan pesan error | **Pass** |
| **TC-NT-06** | EC4 – Kurang dari batas minimum (1) | 1 | Sistem menampilkan pesan error: "Jumlah topik minimal 2 untuk klasterisasi" | Sistem menampilkan pesan error | **Pass** |
| **TC-NT-07** | EC5 – Melebihi batas maksimum (15) | 15 | Sistem menampilkan pesan error: "Jumlah topik maksimal 8" | Sistem menampilkan pesan error | **Pass** |
| **TC-NT-08** | EC6 – Input bukan angka | "empat" | Sistem menampilkan pesan error: "Input jumlah topik harus berupa bilangan bulat" | Sistem menampilkan pesan error | **Pass** |
| **TC-NT-09** | EC7 – Input desimal | 3.5 | Sistem menampilkan pesan error: "Input jumlah topik harus bilangan bulat" | Sistem menampilkan pesan error | **Pass** |

---

### C. Pengujian dengan Metode Boundary Value Analysis (BVA)

#### 6.1 Boundary Value Analysis – Field: `num_topics` (Jumlah Klaster Topik NMF)

##### Tabel Batasan Data:
| NAMA KOLOM | TIPE | BATASAN DATA |
|:---|:---|:---|
| `num_topics` (Pilihan Topik NMF) | INT | Nilai integer positif, rentang 2 s.d. 8. Boundary: min=2, max=8 |

##### Tabel Titik Batas BVA:
| NO | FIELD NAME | BOUNDARY | VALUE | INPUT DATA |
|:---:|:---|:---:|:---:|:---:|
| **BVA1** | `num_topics` (Jumlah Topik) | Below Min | 1 | 1 |
| **BVA2** | `num_topics` (Jumlah Topik) | Min | 2 | 2 |
| **BVA3** | `num_topics` (Jumlah Topik) | Just Above Min | 3 | 3 |
| **BVA4** | `num_topics` (Jumlah Topik) | Middle | 5 | 5 |
| **BVA5** | `num_topics` (Jumlah Topik) | Just Below Max | 7 | 7 |
| **BVA6** | `num_topics` (Jumlah Topik) | Max | 8 | 8 |
| **BVA7** | `num_topics` (Jumlah Topik) | Above Max | 9 | 9 |

#### 6.2 Test Case – Boundary Value Analysis

| TEST NO | TEST CASE | INPUT DATA | RESULT (EXPECTED) | RESULT (ACTUAL) | STATUS |
|:---:|:---|:---:|:---|:---|:---:|
| **TC-BNT-01** | BVA1 – Di bawah batas minimum (1) | 1 | Error: "Jumlah topik minimal 2 untuk klasterisasi" | Error: "Jumlah topik minimal 2 untuk klasterisasi" | **Pass** |
| **TC-BNT-02** | BVA2 – Tepat batas minimum (2) | 2 | Algoritma NMF memproses tepat 2 topik laten, 2 kartu topik tampil | Algoritma NMF memproses tepat 2 topik laten, 2 kartu topik tampil | **Pass** |
| **TC-BNT-03** | BVA3 – Tepat di atas minimum (3) | 3 | Algoritma NMF memproses tepat 3 topik laten, 3 kartu topik tampil | Algoritma NMF memproses tepat 3 topik laten, 3 kartu topik tampil | **Pass** |
| **TC-BNT-04** | BVA4 – Nilai tengah (5) | 5 | Algoritma NMF memproses tepat 5 topik laten, 5 kartu topik tampil | Algoritma NMF memproses tepat 5 topik laten, 5 kartu topik tampil | **Pass** |
| **TC-BNT-05** | BVA5 – Tepat di bawah maksimum (7) | 7 | Algoritma NMF memproses tepat 7 topik laten, 7 kartu topik tampil | Algoritma NMF memproses tepat 7 topik laten, 7 kartu topik tampil | **Pass** |
| **TC-BNT-06** | BVA6 – Tepat batas maksimum (8) | 8 | Algoritma NMF memproses tepat 8 topik laten, 8 kartu topik tampil | Algoritma NMF memproses tepat 8 topik laten, 8 kartu topik tampil | **Pass** |
| **TC-BNT-07** | BVA7 – Di atas batas maksimum (9) | 9 | Error: "Jumlah topik maksimal 8" | Error: "Jumlah topik maksimal 8" | **Pass** |

---

### D. Kesimpulan

Pengujian Black Box menggunakan metode **Equivalence Partitioning** dan **Boundary Value Analysis** pada parameter `num_topics` (Jumlah Klaster Topik NMF) menunjukkan bahwa:

| Metode | Kelas / Boundary | Jumlah TC | Hasil |
|:---|:---|:---:|:---|
| **Equivalence Partitioning (EP)** | 7 Kelas (1 valid, 6 invalid) | 9 TC | **Semua PASS** – validasi parameter berjalan sesuai ekspektasi |
| **Boundary Value Analysis (BVA)** | 7 Titik Batas (min=2, max=8, ±1, tengah=5) | 7 TC | **Semua PASS** – sistem menangani nilai batas dengan benar |

Sistem Topic Analyzer telah lolos pengujian validasi input angka untuk parameter `num_topics` dengan total **16 test case**, seluruhnya berstatus **PASS ($100\%$)**.
