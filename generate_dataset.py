import csv
import random
from datetime import datetime, timedelta

pov_samples = [
    ('Promo JSM Alfamart minggu ini beneran bikin dompet jebol pengen borong minyak sama deterjen terus!', 'negative'),
    ('Gila diskon jsm alfamart ngerampok kantong bgt wkwk auto kalap belanja bulanan', 'negative'),
    ('Nangis banget liat promo tebus murah alfamart, niat beli susu doang malah habis 300rb borong cemilan', 'negative'),
    ('Alfamart tolong ya promonya jangan bikin khilaf mulu, dompet ku sekarat tapi seneng bgt dapet diskon gede', 'negative'),
    ('Diskon sabun sama minyak di alfa ngeri bgt gais, auto borong sebelum keabisan', 'negative'),
    ('Bikin bangkrut beneran katalog jsm alfamart kali ini, promonya ga ada obat murah parah', 'negative'),
    ('Racun banget promo jsm alfamart weekend ini, niat cuma numpang ngadem malah borong sekeranjang', 'negative'),
    ('Dompet jebol gara-gara tebus murah alfamart tp gapapa puas bgt dapet minyak 2 liter murah', 'negative'),
    ('Promo alfagift gila-gilaan cashbacknya ngerusak rencana hemat gue wkwk seru bgt belanja', 'negative'),
    ('Tiap jumat sabtu minggu dompet dibantai promo alfamart, tp tetep langganan krn paling hemat', 'negative'),
    ('Ampun promo jsm alfamart bikin kalap borong snack buat anak kosan', 'negative'),
    ('Nyesek liat struk belanjaan alfamart tp seneng krn dapet diskon minyak goreng sunco lumayan bgt', 'negative'),
    ('Jahap bgt promo alfamart bikin kantong kering tp kulkas jd penuh wkwk mantap diskonnya', 'negative'),
    ('Gila sih promo tebus hemat alfamart beneran bikin dompet menjerit tp rugi kalo ga borong', 'negative'),
    ('Diskon mie instan dan pampers di alfamart parah bgt murahnya, emak-emak auto histeris borong', 'negative'),
    ('Promo jsm alfamart beneran menguras dompet tapi bahagia krn hemat bgt dibanding supermarket lain', 'negative'),
    ('Katalog jsm alfamart minggu ini racun abis, uang jajan ludes buat beli kopi sama cokelat', 'negative'),
    ('Niat beli air mineral malah kejebak tebus murah alfamart 15rb dapet minyak, borong lah!', 'negative'),
    ('Bikin pusing promonya alfamart murah bgt pengen angkut semua rak cemilan', 'negative'),
    ('Dompet boncos di alfamart tapi seneng bgt kulkas penuh stok cemilan sebulan', 'negative'),
    ('Gila promo minyak goreng di alfamart bener-bener ngerampok tabungan wkwk auto stok 4 pouch', 'negative'),
    ('Alfamart jahat bgt ngeluarin promo ice cream beli 2 gratis 1, bikin diet berantakan dompet jebol', 'negative'),
    ('Hancur pertahanan tabungan gue liat diskon jsm alfamart, murahnya kebangetan!', 'negative'),
    ('Tebus murah alfamart ga ngotak murahnya, dompet langsung kering kerontang demi deterjen', 'negative'),
    ('Promo weekend alfamart bikin nangis bombay pengen borong semua isi toko', 'negative')
]

sunda_samples = [
    ('Asa piraku minyak goreng promo kosong wae ti kamari di alfamart deukeut imah, kesel pisan', 'negative'),
    ('Alfamart teh kumaha atuh, promona rame dina katalog ari barangna euweuh di rak wae', 'negative'),
    ('Meni antri panjang kieu di kasir alfamart euy, ngan hiji kasir nu buka cape nangtung', 'negative'),
    ('Asa piraku stok tebus murah geus beak padahal kakara poe jumat, lieur ku promona', 'negative'),
    ('Naha barang promo teh sok gancang pisan seepna di alfamart, teu kabagean wae unggal minggu', 'negative'),
    ('Kasir alfamart meni judes pisan atuh neng, ditanya promo minyak kalah jamedud', 'negative'),
    ('Kamari ka alfamart rek meuli beas murah geus euweuh deui wae, padahal nembe tabuh salapan', 'negative'),
    ('Antrian kasir alfamart ngular pisan euy, batur ge hayang buru-buru balik atuh buka cabang deui', 'negative'),
    ('Asa piraku diskon alfagift teu bisa dipake di toko, sistemna keur eror wae cenah', 'negative'),
    ('Alfamart di lembur kuring mah barangna sok teu pati lengkap, minyak murah sok leungit wae', 'negative'),
    ('Hade pisan kasir alfamart gigireun pom bensin, someah tur gercep ngalayananna', 'positive'),
    ('Hatur nuhun alfamart promona mantep pisan, meuli sabun jeung minyak jadi leuwih murah pisan', 'positive'),
    ('Meni genah balanja di alfamart ieu mah, tempatna beresih AC na tiris pisan', 'positive'),
    ('Alfamart mantep euy kopi bean spot na ngeunah pisan komo rasa gula aren mah', 'positive'),
    ('Teu kudu jauh ka pasar ayeuna mah aya alfamart, sagala aya jeung loba diskon', 'positive'),
    ('Asa piraku atuh struk balanja teu kaluar cenah kertasna seep, kumaha ieu teh', 'negative'),
    ('Kasirna naha ngan saukur saurang nu ngalayanan, antrean panjang meni siga oray', 'negative'),
    ('Tong poho borong promo jsm alfamart barudak, lumayan pisan keur munggahan', 'positive'),
    ('Asa piraku tebus murah indomie beak deui, naha nu meuli borongan teu dibatesan atuh', 'negative'),
    ('Poe minggu balanja di alfamart meni rame pisan, untung kasirna gancang tara lila', 'positive')
]

jawa_samples = [
    ('Wes entek meneh beras murahan ning alfamart, padahal lagi jam piro iki kok wis resik', 'negative'),
    ('Piye iki rek promo minyak alfamart kok wis entek ning rak e, ora kebagian babar blas', 'negative'),
    ('Karepe tuku promo jsm alfamart malah barang e entek kabeh, tiwas mampir kesel tenan', 'negative'),
    ('Antri kasir e suwi tenan ning alfamart cedak omah, kasire mung siji sing jaga liyane ngopo', 'negative'),
    ('Wes bola bali mampir alfamart golek minyak tebus murah kok kosong terus yo penggaweane sopo', 'negative'),
    ('Alfamart iki piye to promone gedhe ning banner tapi pas mlebu jarene stok e durung teko', 'negative'),
    ('Kasir alfamart e jutek tenan ditakoni promo malah ra nyauri, mbok sing ramah to mbak', 'negative'),
    ('Wes entek kabeh diskonan sabun cuci ning alfamart, kalah cepet karo bakul keliling', 'negative'),
    ('Antriane dowo eram rek ning alfamart jam moleh kantor, tulung kasire ditambahi', 'negative'),
    ('Ora iso scan barcode alfagift jare mbak kasire jaringane lagi down, jan nganyelke tenan', 'negative'),
    ('Matur nuwun alfamart kopine enak tenan tur murah, bean spot mantep gae konco kerjo', 'positive'),
    ('Alfamart cedak omah kasire grapyak banget, seneng lek blonjo mrene ayem atine', 'positive'),
    ('Promo jsm alfamart minggu iki pancen joss tenan, minyak murah dadi hemat blonjo bulanan', 'positive'),
    ('Seneng blonjo ning alfamart panggone resik adem parkire yo gampang', 'positive'),
    ('Wes langganan tuku cemilan ning alfamart mergo akeh diskon tebus murah e rek', 'positive'),
    ('Ojo lali lur promo jsm alfamart tebus murah lengo goreng lur, gass borong sakdurunge entek', 'positive'),
    ('Wes kesel antri ning alfamart jebul kasire salah nginput promo, kudu di baleni maneh', 'negative'),
    ('Lengo goreng promo ning alfamart wis entek meneh, pancen kudu isuk-isuk nek pengen oleh', 'negative'),
    ('Pelayanan alfamart saiki apik tenan, kasire cepet ora kakehan suwe', 'positive'),
    ('Piye to iki tuku es krim loro gratis siji ning alfamart kok jare kasire promone wis buyar', 'negative')
]

tech_samples = [
    ('Struk gbs di-scan buat kumpulin bintang di alfagift, eror mulu dari kemarin plis benerin min', 'negative'),
    ('Aplikasi alfagift pas mau checkout promo jsm malah force close, gbs bayar pake gopay kesel bgt', 'negative'),
    ('Sistem barcode di kasir alfamart lagi down ya? Antreannya gila bgt gabisa bayar qris', 'negative'),
    ('Poin member alfamart gue kok ga nambah ya abis belanja, padahal udah scan barcode di kasir tadi', 'negative'),
    ('Kasirnya bilang mesin edc eror jd gbs gesek debit, terpaksa cari atm dulu ribet bgt dah', 'negative'),
    ('Kenapa fitur paylater di alfagift gabisa dipake ya padahal limit masih banyak, eror trs sistemnya', 'negative'),
    ('Mau tuker voucher alfamart di kasir tp kasirnya gatau caranya, nunggu lama bgt jd gaenak sm antrean', 'negative'),
    ('Update aplikasi alfagift makin berat bgt lemot parah pas mau buka katalog jsm', 'negative'),
    ('Server alfagift down pas jam makan siang pas promo flash sale tebus murah, ga dapet apa2 jadinya', 'negative'),
    ('Barcode member di hp gabisa dibaca scanner kasir alfamart, tolong upgrade alat scannernya dong', 'negative'),
    ('Bayar pake qris di alfamart saldo kepotong tp di kasir statusnya pending, disuruh bayar cash dobel dong', 'negative'),
    ('Plis alfamart perbaiki sistem jaringan di toko pelosok, kasir sering gabisa proses pembayaran digital', 'negative'),
    ('Alhamdulillah belanja pake alfagift praktis bgt gratis ongkir dianter sampe depan pintu kosan', 'positive'),
    ('Fitur scan barcode mandiri di aplikasi alfagift ngebantu bgt jd tau harga promo sebelum ke kasir', 'positive'),
    ('Top up saldo shopeepay di alfamart cepet bgt gapake lama adminnya ramah', 'positive'),
    ('Katalog promo jsm di web alfamart rapi bgt informatif jd gampang nyatet barang yg mau diborong', 'positive'),
    ('Promo alfagift gratis ongkir tanpa min belanja beneran ngebantu anak kosan pas akhir bulan', 'positive'),
    ('Sistem kasir alfamart cepet bgt sekarang sat set bayar pake qris langsung kelar struk keluar', 'positive'),
    ('Gbs redeem koin alfagift padahal udah ngumpulin banyak, tolong customer care alfamart respon dong', 'negative'),
    ('Alfamart tolong ya aplikasi alfagift jangan sering logout sendiri, pas antri kasir malah ribet login', 'negative')
]

service_samples = [
    ('Beli air mineral di alfamart kembalian 200 perak diganti permen tanpa nanya dulu, ga profesional', 'negative'),
    ('Kasir alfamart ramah banget tadi bantuin download aplikasi buat dapet tebus minyak murah, makasih mbak', 'positive'),
    ('Tolong kasir alfamart cabangnya ditambah yg jaga, tiap sore jam pulang kerja antrean mengular', 'negative'),
    ('Pelayanan alfamart deket stasiun juara bgt, kasirnya gercep dan ramah walau toko lg rame', 'positive'),
    ('Kalo kembalian receh ga ada mending donasi resmi atau buletin saldo alfagift, jangan asal kasih permen dong', 'negative'),
    ('Kasirnya jutek bgt pas gue nanya letak sabun mandi, ditunjuk doang sambil mainan hp', 'negative'),
    ('Kasir alfamart shift pagi baik bgt nolongin tas belanjaan gue yg jebol, the best pelayanannya', 'positive'),
    ('Sering nemu selisih harga di rak alfamart sama pas di-scan kasir, di rak 12rb pas bayar 15rb tolong tertibkan', 'negative'),
    ('Paling kesel kalo ke alfamart kasirnya maksa nawarin pulsa sama tebus murah berkali-kali padahal udah nolak', 'negative'),
    ('Apresiasi bgt buat mas kasir alfamart yg balikin dompet gue yg ketinggalan di meja kasir, jujur bgt', 'positive'),
    ('Karyawan alfamart ramah-ramah selalu nyapa selamat pagi selamat belanja, bikin adem', 'positive'),
    ('Antrean cuma 3 orang tp kasirnya lelet bgt ngitung uang, tolong ditraining lagi biar gesit', 'negative'),
    ('Kasirnya ga ngasih struk fisik langsung dibuang ke tempat sampah, pas minta malah cemberut', 'negative'),
    ('Beli kopi bean spot di alfamart baristanya ramah dan telaten ngejelasin varian rasa kopi', 'positive'),
    ('Gue komplain harga beda sama label rak malah kasirnya nyolot bilang belum sempet ganti label, ga sopan', 'negative'),
    ('Kasir alfamart teliti bgt ngecek tanggal kadaluarsa roti sebelum di-scan, safety bgt buat konsumen', 'positive'),
    ('Kembalian kurang 500 perak dibilang ga ada receh tp ga ditawarin donasi, lama-lama tekor juga konsumen', 'negative'),
    ('Seneng belanja di alfamart langganan, karyawannya hafal sm barang belanjaan rutin gue ramah bgt', 'positive'),
    ('Tolong kasirnya diajarin sopan santun kalo ada kakek nenek belanja dibantu bawain barangnya', 'negative'),
    ('Kasir alfamart mantap bgt gesit ngelayanin pas jam sibuk ga bikin pembeli nunggu lama', 'positive')
]

promo_lifestyle_samples = [
    ('Kopi bean spot alfamart rasa gula aren enak bgt murah meriah buat temen lembur di kantor', 'positive'),
    ('Ikutan giveaway alfamart edisi semarak ramadan bismillah dapet voucher belanja 500rb aamiin', 'positive'),
    ('Roti dan kopi bean spot di alfamart point beneran penyelamat sarapan pagi sebelum berangkat ngantor', 'positive'),
    ('Wish me luck kuis tebak kata berhadiah smartphone dari official alfamart! Semoga rezeki anak sholeh', 'positive'),
    ('Bismillah menang kuis mingguan alfamart, udah belanja banyak semoga kepilih jadi pemenang', 'positive'),
    ('Suka banget varian kopi salted caramel bean spot alfamart, ga kalah enak sama kafe mahal', 'positive'),
    ('Ikutan challenge foto bareng produk tebus murah alfamart, seru bgt hadiahnya voucher jutaan', 'positive'),
    ('Alfamart sekarang lengkap bgt ada seating area sama wifi kenceng, enak buat nugas sambil ngopi', 'positive'),
    ('Donasi kembalian di alfamart beneran disalurkan kan ya? Semoga berkah buat yg membutuhkan', 'neutral'),
    ('Kuis alfamart di instagram interaktif bgt selalu ditunggu tiap weekend', 'positive'),
    ('Kopi bean spot promonya mantep bgt beli kopi dapet diskon pastry 50 persen auto kenyang', 'positive'),
    ('Semoga menang undian belanja berhadiah mobil dari alfagift, udah kumpulin 50 tiket', 'positive'),
    ('Toko alfamart deket kosan bersih bgt, AC nya dingin, barangnya tertata rapi nyaman belanjanya', 'positive'),
    ('Alfamart sering-sering adain kuis berhadiah ya seru bgt buat nambah uang jajan', 'positive'),
    ('Menu panas dingin di alfamart variatif bgt ada sosis bakar sama siomay enak buat ganjel perut', 'positive'),
    ('Giveaway alfamart transparan bgt pengumumannya di live instagram, keren ga ada manipulasi', 'positive'),
    ('Kopi alpukat bean spot alfamart unik bgt rasanya, manis gurih nagih parah', 'positive'),
    ('Ikutan semarak ulang tahun alfamart banjir hadiah, semoga dapet motor impian', 'positive'),
    ('Nongkrong di alfamart point sambil ngopi bean spot asik bgt tempatnya adem dan bersih', 'positive'),
    ('Program donasi alfamart bantu renovasi sekolah di pelosok patut diapresiasi', 'positive')
]

parkir_samples = [
    ('Tulisannya parkir gratis tapi tukang parkir tiba-tiba nongol pas motor mundur di alfamart kesel bgt', 'negative'),
    ('Kapan ya alfamart bener-bener steril dari jukir liar, belanja 5rb bayar parkir 2rb tekor', 'negative'),
    ('Apresiasi buat alfamart yg tegas masang spanduk parkir gratis tanpa ada pungli di cabangnya', 'positive'),
    ('Alfamart tolong dong tertibkan tukang parkir liar, giliran datang ga dibantuin pas mau keluar nagih duit', 'negative'),
    ('Mending beli di minimarket yg beneran bebas parkir liar, di alfamart ini tukang parkirnya maksa', 'negative'),
    ('Semoga semua gerai alfamart bisa bebas tukang parkir liar kaya cabang di rest area jalan tol', 'neutral'),
    ('Tukang parkir di alfamart deket kosan galak bgt kalo ga dikasih uang receh, bikin males mampir', 'negative'),
    ('Gerai alfamart ini mantap ada satpam yg jagain parkir gratis jd aman dan ga ada pungli', 'positive'),
    ('Heran tiap ke alfamart padahal cuma beli rokok 2 menit motor langsung ditarik tukang parkir', 'negative'),
    ('Tolong alfamart pusat tindak tegas oknum jukir liar yg mangkal di depan toko, bikin konsumen risih', 'negative'),
    ('Parkir di alfamart depan kampus aman bgt luas ga ada preman parkir liar', 'positive'),
    ('Beli susu anak di alfamart pas bayar parkir dipalak 5rb gara2 mobil, parah bgt jukirnya', 'negative'),
    ('Suka sama alfamart yg ada plang pengumuman CCTV dan bebas biaya parkir kendaraan', 'positive'),
    ('Mau mampir alfamart jd mikir dua kali gara2 ada tukang parkir nongkrong di depan pintu', 'negative'),
    ('Alfamart harusnya kerjasama sm satpol pp biar jukir liar di depan gerai ditertibkan', 'negative')
]

all_pools = (
    pov_samples * 2 +          # 50 baris
    sunda_samples * 2 +        # 40 baris
    jawa_samples * 2 +         # 40 baris
    tech_samples * 2 +         # 40 baris
    service_samples * 1 +      # 20 baris
    promo_lifestyle_samples +  # 20 baris
    parkir_samples             # 15 baris
)

# Total 225 baris
random.seed(123)
random.shuffle(all_pools)

start_date = datetime(2026, 9, 1, 8, 0, 0)
rows = []
for i, (content, sentiment) in enumerate(all_pools, 1):
    dt = start_date + timedelta(hours=i*2, minutes=random.randint(1, 55))
    orig_id = f"'98700{i:05d}"
    username_pool = ["sunda_geulis", "jawa_pride", "bocah_promo", "ibu_hemat", "kang_kopi", "warga_netizen", "anak_kosan", "pemburu_diskon", "review_jujur", "kuliner_lover"]
    rows.append({
        'content': content,
        'final_sentiment': sentiment,
        'original_id': orig_id,
        'date_created': dt.strftime('%d/%m/%Y %H.%M.%S'),
        'resource_type': random.choice(['twitter', 'instagram', 'tiktok', 'threads']),
        'from_username': f"{random.choice(username_pool)}_{random.randint(10, 999)}",
        'object_name': 'Alfamart'
    })

out_path = r'c:\Users\rakaz\OneDrive\Dokumen\No Limit\topic-analyzer\NoLimit_Alfamart_225_Data.csv'
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys(), delimiter=';')
    writer.writeheader()
    writer.writerows(rows)

print(f"SUKSES! Dibuat {len(rows)} baris data ke {out_path}")
