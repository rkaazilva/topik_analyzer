import random
import csv
import os
import argparse
from datetime import datetime, timedelta

# --- TEMPLATES KOMENTAR NETIZEN ALFAMART ---
# Format: (text_template, sentiment)

TEMPLATES = [
    # 1. Promo JSM, Diskon, & Tebus Murah
    ("Promo JSM Alfamart minggu ini beneran gila diskon minyak sama berasnya, langsung borong!", "positive"),
    ("Minyak goreng lagi tebus murah di alfamart lumayan bgt bisa hemat uang belanja dapur.", "positive"),
    ("Promo jsm alfamart mantap pol lur, tebus murah sabun cuci piring sama deterjen langsung tak sikat kabeh.", "positive"),
    ("Hatur nuhun alfamart promona mantep pisan, meuli sabun jeung minyak jadi leuwih murah pisan.", "positive"),
    ("Ojo lali lur promo jsm alfamart tebus murah lengo goreng lur, gass borong sakdurunge entek.", "positive"),
    ("Katalog promo jsm di web alfamart rapi bgt informatif jd gampang nyatet barang yg mau diborong.", "positive"),
    ("Promo weekend alfamart bikin nangis bombay pengen borong semua isi toko.", "negative"),
    ("Diskon sabun sama minyak di alfa ngeri bgt gais, auto borong sebelum keabisan.", "negative"),
    ("Jahap bgt promo alfamart bikin kantong kering tp kulkas jd penuh wkwk mantap diskonnya.", "negative"),
    ("Gila sih promo tebus hemat alfamart beneran bikin dompet menjerit tp rugi kalo ga borong.", "negative"),
    ("Tiap jumat sabtu minggu dompet dibantai promo alfamart, tp tetep langganan krn paling hemat.", "negative"),
    ("Nangis banget liat promo tebus murah alfamart, niat beli susu doang malah habis 300rb borong cemilan.", "negative"),
    ("Hancur pertahanan tabungan gue liat diskon jsm alfamart, murahnya kebangetan!", "negative"),
    ("Asa piraku tebus murah indomie beak deui, naha nu meuli borongan teu dibatesan atuh.", "negative"),
    ("Wes entek kabeh diskonan sabun cuci ning alfamart, kalah cepet karo bakul keliling.", "negative"),
    ("Karepe tuku promo jsm alfamart malah barang e entek kabeh, tiwas mampir kesel tenan.", "negative"),
    ("Kamari ka alfamart rek meuli beas murah geus euweuh deui wae, padahal nembe tabuh salapan.", "negative"),
    ("Diskon mie instan dan pampers di alfamart parah bgt murahnya, emak-emak auto histeris borong.", "negative"),
    ("Promo tebus murah minyak goreng di alfamart stoknya dikit bgt, baru jam 10 pagi udah abis.", "negative"),
    ("Barang promo jsm di rak ga ada label harganya, giliran nanya kasir katanya promo udah abis.", "negative"),
    ("Alfamart tolong ya promonya jangan bikin khilaf mulu, dompet ku sekarat tapi seneng bgt dapet diskon gede.", "negative"),
    ("Beras murah di alfamart cepet banget ludesnya, tolong restock lebih banyak dong min.", "negative"),
    ("Tebus murah pampers anak di alfamart bener-bener ngebantu keuangan emak-emak akhir bulan.", "positive"),
    ("Beli susu formula di alfamart dapet potongan harga plus cashback alfagift, lumayan hemat 50rb.", "positive"),

    # 2. Kopi Bean Spot & Makanan/Minuman Siap Saji
    ("Roti dan kopi bean spot di alfamart point beneran penyelamat sarapan pagi sebelum berangkat ngantor.", "positive"),
    ("Alfamart mantep euy kopi bean spot na ngeunah pisan komo rasa gula aren mah.", "positive"),
    ("Beli kopi bean spot di alfamart baristanya ramah dan telaten ngejelasin varian rasa kopi.", "positive"),
    ("Kopi gula aren bean spot alfamart rasanya ga kalah sama cafe mahal, harganya merakyat!", "positive"),
    ("Sarapan toast sama ice latte bean spot di alfamart deket kantor nikmat bgt pagi-pagi.", "positive"),
    ("Kopi bean spot enak tapi nunggunya lama bgt mesin kopinya sering ngadat pas rame.", "negative"),
    ("Beli roti bean spot pas dimakan rotinya rada alot, kayak stok kemarin tolong diperhatikan ya.", "negative"),
    ("Paling suka nongkrong di alfamart point lantai 2, ac dingin wifi kenceng kopinya mantap.", "positive"),
    ("Minuman boba sama kopi di alfamart bean spot murah meriah tapi rasa creamy nya pas.", "positive"),
    ("Barista bean spot alfamart ramah bgt, dibikinin latte art sederhana padahal antri.", "positive"),

    # 3. Aplikasi AlfaGift, Koin, Poin, & Delivery
    ("Alhamdulillah belanja pake alfagift praktis bgt gratis ongkir dianter sampe depan pintu kosan.", "positive"),
    ("Belanja bulanan pake alfagift cepet bgt nyampenya, 30 menit langsung kurir dateng.", "positive"),
    ("Aplikasi alfagift berguna bgt buat mantau promo harian sama ngumpulin koin belanja.", "positive"),
    ("Struk gbs di-scan buat kumpulin bintang di alfagift, eror mulu dari kemarin plis benerin min.", "negative"),
    ("Server alfagift down pas jam makan siang pas promo flash sale tebus murah, ga dapet apa2 jadinya.", "negative"),
    ("Gbs redeem koin alfagift padahal udah ngumpulin banyak, tolong customer care alfamart respon dong.", "negative"),
    ("Update aplikasi alfagift makin berat bgt lemot parah pas mau buka katalog jsm.", "negative"),
    ("Poin member alfamart gue kok ga nambah ya abis belanja, padahal udah scan barcode di kasir tadi.", "negative"),
    ("Barcode member di hp gabisa dibaca scanner kasir alfamart, tolong upgrade alat scannernya dong.", "negative"),
    ("Belanja di alfagift ada barang yg kosong tapi uangnya refund-nya lama bgt masuk ke rekening.", "negative"),
    ("Voucher potongan 20rb di alfagift tiba-tiba ilang pas mau checkout, kesel bgt.", "negative"),
    ("Kurir alfagift ramah bgt walau hujan-hujanan tetep amanah anter pesanan galon dan beras.", "positive"),
    ("Flash sale serba 1000 di alfagift sering bgt error pas bayar qris, tolong perbaiki servernya.", "negative"),

    # 4. Pelayanan Kasir & Struk Belanja
    ("Karyawan alfamart ramah-ramah selalu nyapa selamat pagi selamat belanja, bikin adem.", "positive"),
    ("Poe minggu balanja di alfamart meni rame pisan, untung kasirna gancang tara lila.", "positive"),
    ("Kasir alfamart gercep banget scan barang belanjaan, ga pake lama antrian langsung beres.", "positive"),
    ("Paling kesel kalo ke alfamart kasirnya maksa nawarin pulsa sama tebus murah berkali-kali padahal udah nolak.", "negative"),
    ("Kembalian kurang 500 perak dibilang ga ada receh tp ga ditawarin donasi, lama-lama tekor juga konsumen.", "negative"),
    ("Sistem barcode di kasir alfamart lagi down ya? Antreannya gila bgt gabisa bayar qris.", "negative"),
    ("Antri kasir e suwi tenan ning alfamart cedak omah, kasire mung siji sing jaga liyane ngopo.", "negative"),
    ("Meni antri panjang kieu di kasir alfamart euy, ngan hiji kasir nu buka cape nangtung.", "negative"),
    ("Kasirnya ga ngasih struk fisik langsung dibuang ke tempat sampah, pas minta malah cemberut.", "negative"),
    ("Kasir alfamart meni judes pisan atuh neng, ditanya promo minyak kalah jamedud.", "negative"),
    ("Kasirna naha ngan saukur saurang nu ngalayanan, antrean panjang meni siga oray.", "negative"),
    ("Kembalian receh 200 perak diganti permen tanpa nanya dulu ke pembeli, tolong edukasi kasirnya.", "negative"),
    ("Tadi bayar pake QRIS di alfamart saldo kepotong tp di kasir statusnya gagal, disuruh bayar tunai lagi.", "negative"),
    ("Suka bgt kasir alfamart cabang sini, selalu inisiatif nawarin kardus pas belanjaan banyak.", "positive"),

    # 5. Fasilitas, Kebersihan, & Parkir
    ("Meni genah balanja di alfamart ieu mah, tempatna beresih AC na tiris pisan.", "positive"),
    ("Parkir di alfamart depan kampus aman bgt luas ga ada preman parkir liar.", "positive"),
    ("Seneng belanja di alfamart cabang ini, lorong rak luas bersih ga sempit.", "positive"),
    ("Heran tiap ke alfamart padahal cuma beli rokok 2 menit motor langsung ditarik tukang parkir.", "negative"),
    ("Mending beli di minimarket yg beneran bebas parkir liar, di alfamart ini tukang parkirnya maksa.", "negative"),
    ("Mau mampir alfamart jd mikir dua kali gara2 ada tukang parkir nongkrong di depan pintu.", "negative"),
    ("Alfamart tulisannya bebas parkir tapi pas keluar motor ditagih 2000 sama tukang parkir rompi.", "negative"),
    ("AC alfamart mati apa gimana ya gerah bgt belanja di dalem berasa di sauna.", "negative"),
    ("Lorong alfamart ketutup kardus stok barang yg belum ditata, susah mau lewat bawa keranjang.", "negative"),
    ("Toko alfamart wangi dan adem bgt, pelarian pas cuaca luar lagi panas terik.", "positive"),

    # 6. CSR, Program Donasi, & Event
    ("Alfamart sering-sering adain kuis berhadiah ya seru bgt buat nambah uang jajan.", "positive"),
    ("Program donasi alfamart bantu renovasi sekolah di pelosok patut diapresiasi.", "positive"),
    ("Ikutan challenge foto bareng produk tebus murah alfamart, seru bgt hadiahnya voucher jutaan.", "positive"),
    ("Transparansi donasi kembalian di struk alfamart tolong diperjelas disalurkan ke yayasan mana.", "negative"),
    ("Keren program CSR alfamart ngasih beasiswa untuk anak berprestasi di sekitar toko.", "positive")
]

USER_PREFIXES = [
    "pemburu_diskon", "sunda_geulis", "jawa_pride", "anak_kosan", "ibu_hemat",
    "kang_kopi", "review_jujur", "bocah_promo", "kuliner_lover", "warga_netizen",
    "pejuang_rupiah", "sobat_belanja", "mama_muda", "bapack_bapack", "doyan_jajan",
    "gadget_freak", "penikmat_senja", "warga_lokal", "emak_cerdas", "anak_rantau"
]

PLATFORMS = ["instagram", "threads", "twitter", "tiktok"]

def parse_last_row(filepath):
    """Membaca original_id dan date_created terakhir dari file CSV eksisting."""
    if not os.path.exists(filepath):
        return 9870000000, datetime(2026, 9, 1, 10, 0, 0)
    
    last_id = 9870000000
    last_date = datetime(2026, 9, 1, 10, 0, 0)
    
    with open(filepath, mode='r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f, delimiter=';')
        rows = [row for row in reader if row]
        if len(rows) > 1:
            last_row = rows[-1]
            try:
                # Kolom 2: original_id (e.g. '9870000225)
                raw_id = last_row[2].replace("'", "").strip()
                last_id = int(raw_id)
            except Exception:
                pass
            try:
                # Kolom 3: date_created (e.g. 20/09/2026 02.48.00)
                raw_date = last_row[3].strip()
                last_date = datetime.strptime(raw_date, "%d/%m/%Y %H.%M.%S")
            except Exception:
                pass
                
    return last_id, last_date

def generate_records(num_records, start_id, start_date):
    """Menghasilkan baris data baru secara acak dan bervariasi."""
    records = []
    current_date = start_date
    current_id = start_id
    
    # Shuffle template agar tidak berulang berurutan
    pool = list(TEMPLATES)
    random.shuffle(pool)
    pool_idx = 0
    
    for _ in range(num_records):
        current_id += 1
        # Tambah waktu antara 10 menit hingga 4 jam secara acak
        minutes_to_add = random.randint(15, 180)
        current_date += timedelta(minutes=minutes_to_add)
        
        # Ambil template
        content, sentiment = pool[pool_idx]
        pool_idx += 1
        if pool_idx >= len(pool):
            random.shuffle(pool)
            pool_idx = 0
            
        username = f"{random.choice(USER_PREFIXES)}_{random.randint(100, 999)}"
        platform = random.choice(PLATFORMS)
        date_str = current_date.strftime("%d/%m/%Y %H.%M.%S")
        id_str = f"'{current_id}"
        
        records.append({
            "content": content,
            "final_sentiment": sentiment,
            "original_id": id_str,
            "date_created": date_str,
            "resource_type": platform,
            "from_username": username,
            "object_name": "Alfamart"
        })
        
    return records

def main():
    parser = argparse.ArgumentParser(description="Script Generator Data Netizen Alfamart")
    parser.add_argument("-n", "--count", type=int, default=None, help="Jumlah baris data yang ingin dibuat (misal: 300, 500, 1000)")
    parser.add_argument("-o", "--output", type=str, default=None, help="Nama file CSV output")
    parser.add_argument("--append", action="store_true", help="Tambahkan langsung ke NoLimit_Alfamart_225_Data.csv")
    args = parser.parse_args()

    default_source = "NoLimit_Alfamart_225_Data.csv"
    
    # Mode interaktif jika dijalankan tanpa parameter
    count = args.count
    if count is None:
        print("="*60)
        print("  🛒 GENERATOR DATA ANALISIS TOPIK NETIZEN ALFAMART")
        print("="*60)
        print("Pilih opsi pengoperasian:")
        print("1. Tambahkan data langsung ke file asli (NoLimit_Alfamart_225_Data.csv)")
        print("2. Buat file CSV baru (misal: Alfamart_Expanded_Data.csv)")
        choice = input("\nPilihan Anda (1 / 2) [default: 1]: ").strip()
        
        count_input = input("Berapa jumlah baris data baru yang ingin dibuat? [contoh: 300]: ").strip()
        count = int(count_input) if count_input.isdigit() else 300
        
        if choice == "2":
            append_mode = False
            output_file = input("Nama file output [default: Alfamart_Expanded_Data.csv]: ").strip()
            if not output_file:
                output_file = "Alfamart_Expanded_Data.csv"
        else:
            append_mode = True
            output_file = default_source
    else:
        append_mode = args.append
        output_file = args.output if args.output else (default_source if append_mode else "Alfamart_Expanded_Data.csv")

    # Ambil titik mulai ID dan tanggal
    ref_file = default_source if os.path.exists(default_source) else output_file
    last_id, last_date = parse_last_row(ref_file)
    
    print(f"\n[+] ID terakhir terdeteksi : '{last_id}")
    print(f"[+] Tanggal terakhir       : {last_date.strftime('%d/%m/%Y %H.%M.%S')}")
    print(f"[+] Membuat {count} data baru...")

    records = generate_records(count, last_id, last_date)

    fieldnames = ["content", "final_sentiment", "original_id", "date_created", "resource_type", "from_username", "object_name"]

    if append_mode and os.path.exists(output_file):
        with open(output_file, mode='a', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
            for r in records:
                writer.writerow(r)
        print(f"[SUCCESS] Berhasil menambahkan {count} baris data ke '{output_file}'!")
    else:
        with open(output_file, mode='w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
            writer.writeheader()
            for r in records:
                writer.writerow(r)
        print(f"[SUCCESS] Berhasil membuat file baru '{output_file}' dengan {count} baris data!")

if __name__ == "__main__":
    main()
