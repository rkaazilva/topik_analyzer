# 02. Algoritma & Bedah Blindspots (Kisi-Kisi Sidang)

Dokumen ini berisi panduan mendalam tentang algoritma machine learning yang digunakan serta celah (*blindspots*) kritis yang wajib dikuasai saat mempresentasikan proyek di hadapan dosen penguji.

---

## 1. Algoritma Inti: TF-IDF + NMF

### A. TF-IDF (*Term Frequency - Inverse Document Frequency*)
TF-IDF bertugas mengubah data teks mentah menjadi representasi numerik (vektor angka).
- **TF (Term Frequency):** Mengukur seberapa sering suatu kata muncul dalam satu dokumen.
- **IDF (Inverse Document Frequency):** Mengurangi bobot kata yang terlalu sering muncul di semua dokumen (seperti kata sambung umum), sehingga kata yang unik dan spesifik mendapat nilai signifikansi lebih tinggi.

### B. NMF (*Non-Negative Matrix Factorization*)
NMF adalah algoritma *Unsupervised Learning* berbasis dekomposisi aljabar linier.

$$\mathbf{V} \approx \mathbf{W} \times \mathbf{H}$$

- $\mathbf{V}$ $(D \times N)$: Matriks TF-IDF awal (Jumlah Dokumen $\times$ Jumlah Kosakata).
- $\mathbf{W}$ $(D \times K)$: Matriks *Document-to-Topic* (Menunjukkan seberapa kuat keterkaitan suatu dokumen/komentar dengan topik ke-$k$).
- $\mathbf{H}$ $(K \times N)$: Matriks *Topic-to-Word* (Menunjukkan kata kunci apa saja yang paling berbobot membentuk topik ke-$k$).
- $K$: Jumlah topik yang dipilih pengguna melalui slider di dashboard.

> **Kenapa NMF, bukan LDA (Latent Dirichlet Allocation) atau K-Means?**
> 1. **Dibanding K-Means:** K-Means memaksakan satu dokumen hanya masuk ke satu klaster (*hard clustering*), padahal satu komentar netizen bisa membicarakan beberapa hal sekaligus (misal: antrean kasir DAN promo tebus murah). NMF menghasilkan representasi probabilistik berbasis bobot (*soft clustering*).
> 2. **Dibanding LDA:** NMF jauh lebih cepat konvergensinya dan menghasilkan topik yang lebih koheren pada teks pendek (*short text*) khas media sosial (Twitter/Instagram/TikTok) dibanding LDA yang berbasis inferensi probabilistik murni.

---

## 2. Celah "Sistem Bego": Unigram vs Bigram (N-Gram)

### Masalah pada Sistem Lama (Unigram):
Jika sistem hanya menggunakan kata tunggal (*unigram*, $N=1$), maka kata-kata yang keluar di grafik topik hanyalah kata-kata umum seperti:
- *"harga"*, *"ada"*, *"bisa"*, *"beli"*.
Kata-kata ini berdiri sendiri tanpa makna yang jelas sehingga sistem tampak "bego" dan tidak memberikan informasi bisnis yang berharga.

### Solusi Sistem Baru (Bigram):
Sistem menerapkan `ngram_range=(1, 2)`:
- Menangkap gabungan dua kata berurutan yang membentuk frasa bermakna:
  - *"promo jsm"*
  - *"stok kosong"*
  - *"tebus murah"*
  - *"antre panjang"*
  - *"tukar koin"*
Dengan Bigram, klaster yang dibentuk oleh NMF menjadi kaya konteks sebelum diserahkan ke AI.

---

## 3. Celah Maut Preprocessing: Jebakan Aturan Tiga Huruf (`len(w) > 3`)

### Celah Bahaya:
Pada beberapa script NLP pemula, sering ditemukan aturan pembersihan data seperti ini:
```python
# JEBAKAN FATAL:
clean_words = [w for w in text.split() if len(w) > 3]
```

### Mengapa Aturan Ini Fatal?
Jika aturan batas panjang huruf (> 3) ini dibiarkan, maka:
1. **Singkatan khas netizen akan musnah:** Kata *"gak"*, *"gbs"*, *"bgt"*, *"oke"*, *"pas"* akan terbuang sia-sia.
2. **Kosakata bahasa daerah (Sunda & Jawa) lenyap:** Kata penting seperti *"wes"* (sudah), *"ora"* (tidak), *"teu"* (tidak), *"asa"* (terasa) akan terhapus.
3. Akibatnya, sentimen negatif seperti *"gbs bayar"* akan tersisa hanya kata *"bayar"*, yang justru memicu salah paham algoritma!

### Solusi Preprocessing yang Benar:
Gunakan pembersihan berbasis karakter terlarang (*regex* URL, mention, hashtag, simbol non-alfabet) dan filter *stopword* domain yang spesifik, **tanpa membatasi panjang huruf minimum**.

---

## 4. Cheat Sheet Pertanyaan Dosen Penguji

### Pertanyaan 1: "Kenapa project kamu disebut Unsupervised Learning padahal dataset kamu sudah punya label sentimen?"
> **Jawaban:** 
> "Benar, Pak/Bu, dataset ini sudah memiliki label sentimen bawaan dari tahap crawling bot. Namun, tujuan utama sistem ini adalah **Topic Discovery (Pencarian Topik Laten)**. Kami tidak memiliki label atau kunci jawaban mengenai topik apa saja yang sedang diperbincangkan warganet. Algoritma NMF di sistem kami bekerja secara Unsupervised murni untuk mengelompokkan dokumen ke dalam klaster topik berdasarkan kemiripan bobot fitur TF-IDF."

### Pertanyaan 2: "Apa bedanya Unigram dan Bigram di sistem Anda?"
> **Jawaban:**
> "Unigram hanya memperhitungkan kemunculan satu kata tunggal, yang sering kehilangan konteks (misal kata 'murah' atau 'kosong'). Dengan mengaktifkan Bigram (`ngram_range=(1, 2)`), sistem kami mampu mengekstraksi frasa berurutan dua kata seperti 'tebus murah' atau 'stok kosong', sehingga klaster topik yang dihasilkan jauh lebih kaya konteks dan representatif."

### Pertanyaan 3: "Bagaimana sistem Anda menangani bahasa campuran dan dialek lokal warganet Indonesia?"
> **Jawaban:**
> "Kami menerapkan dua lapis pertahanan:
> 1. Pada tahap preprocessing, kami tidak memakai pemfilteran kaku seperti `len(w) > 3` agar partikel dialek lokal Sunda dan Jawa (seperti 'wes', 'teu', 'asa') serta singkatan warganet (seperti 'gbs', 'gak') tidak terhapus.
> 2. Pada lapisan intelegensi akhir, kami memanfaatkan prompt khusus pada LLM Google Gemini yang diinstruksikan untuk memahami ragam slang dan bahasa daerah sehingga esensi keluhan warganet lokal dapat diterjemahkan secara akurat ke dalam insight bisnis."
