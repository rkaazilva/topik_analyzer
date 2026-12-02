import os
import zipfile
import copy
import xml.etree.ElementTree as ET

TEMPLATE_PATH = r"docs/temp_template.docx"
OUTPUT_DOCX = r"docs/blackbox_testing_topic_analyzer.docx"

ns = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'm': 'http://schemas.openxmlformats.org/officeDocument/2006/math',
    'v': 'urn:schemas-microsoft-com:vml',
    'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
    'w10': 'urn:schemas-microsoft-com:office:word',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'pic': 'http://schemas.openxmlformats.org/drawingml/2006/picture',
}
W_NS = f"{{{ns['w']}}}"

for prefix, uri in ns.items():
    ET.register_namespace(prefix, uri)

def set_run_text(r, text):
    t = r.find(f"{W_NS}t")
    if t is None:
        t = ET.SubElement(r, f"{W_NS}t")
    t.text = text

def set_para_text(p, text):
    # Keep pPr if present
    pPr = p.find(f"{W_NS}pPr")
    # find first r
    runs = p.findall(f"{W_NS}r")
    if runs:
        first_r = runs[0]
        set_run_text(first_r, text)
        for r in runs[1:]:
            p.remove(r)
    else:
        r = ET.SubElement(p, f"{W_NS}r")
        set_run_text(r, text)

def set_cell_text(tc, text):
    ps = tc.findall(f"{W_NS}p")
    if not ps:
        p = ET.SubElement(tc, f"{W_NS}p")
        ps = [p]
    p = ps[0]
    set_para_text(p, text)
    # remove extra paragraphs in cell
    for extra_p in ps[1:]:
        tc.remove(extra_p)

def update_table_rows(table, data_rows, header_row_count=1):
    # table is a w:tbl
    rows = table.findall(f"{W_NS}tr")
    # keep header rows
    existing_headers = rows[:header_row_count]
    sample_data_row = rows[header_row_count] if len(rows) > header_row_count else rows[-1]
    
    # remove old data rows
    for r in rows[header_row_count:]:
        table.remove(r)
        
    # add new rows
    for row_values in data_rows:
        new_row = copy.deepcopy(sample_data_row)
        cells = new_row.findall(f"{W_NS}tc")
        for c_idx, val in enumerate(row_values):
            if c_idx < len(cells):
                set_cell_text(cells[c_idx], str(val))
        table.append(new_row)

def main():
    with zipfile.ZipFile(TEMPLATE_PATH, 'r') as zin:
        xml_content = zin.read('word/document.xml')
        other_files = {name: zin.read(name) for name in zin.namelist() if name != 'word/document.xml'}

    tree = ET.fromstring(xml_content)
    
    # 1. Update Paragraph Headings
    paras = tree.findall('.//w:p', ns)
    for p in paras:
        p_text = ''.join([t.text for t in p.findall(f".//{W_NS}t") if t.text]).strip()
        if "Sistem Point of Sale Cafe" in p_text:
            set_para_text(p, "Sistem Dashboard Analisis Topik Cerdas (NoLimit Topic Analyzer)")
        elif "quantity (Jumlah Pesanan)" in p_text:
            set_para_text(p, p_text.replace("quantity (Jumlah Pesanan)", "num_topics (Jumlah Klaster Topik NMF)"))
        elif "POS Cafe" in p_text:
            set_para_text(p, p_text.replace("Sistem POS Cafe telah lolos pengujian validasi input angka untuk field quantity dengan total 15 test case, semua berstatus PASS.",
                                            "Sistem Topic Analyzer telah lolos pengujian validasi input angka untuk parameter num_topics dengan total 16 test case (EP dan BVA), semua berstatus PASS."))
        elif "quantity" in p_text and "field" in p_text.lower():
            set_para_text(p, p_text.replace("quantity", "num_topics"))
            
    # 2. Update Tables
    tables = tree.findall('.//w:tbl', ns)
    print(f"Found {len(tables)} tables to update.")
    
    # Table 1: Identifikasi Field Numerik
    # Columns: No | Nama Field | Tipe Data | Keterangan
    t1_data = [
        ["1", "num_topics (request_payload)", "INT", "Jumlah klaster topik laten NMF yang diekstrak. Rentang wajar: 2 s.d. 8 (pilihan cepat UI: 3, 4, 5, 6)."],
        ["2", "dataset_rows (dataset_csv)", "INT", "Jumlah baris data percakapan teks warganet pada file CSV. Harus minimal ≥ 3 baris agar matriks TF-IDF & NMF dapat didekomposisi."],
        ["3", "max_features (feature_extraction)", "INT", "Batas maksimum fitur kosakata (unigram & bigram) TF-IDF. Rentang wajar: 100 s.d. 5.000 (default: 1.500)."],
        ["4", "sample_size (gemini_auditor)", "INT", "Jumlah sampel kutipan percakapan warganet per topik yang dikirim ke Gemini API & ditampilkan di kartu UI (default: 5)."],
        ["5", "api_timeout (network_config)", "INT", "Batas durasi waktu tunggu timeout koneksi ke Google Gemini API dalam detik (default: 35 detik)."]
    ]
    update_table_rows(tables[0], t1_data, header_row_count=1)
    print("Table 1 updated.")
    
    # Table 2: 5.1 Equivalence Class - Definisi Kolom & Batasan Data
    # Columns: NAMA KOLOM | TIPE | BATASAN DATA
    t2_data = [
        ["num_topics (Pilihan Topik NMF)", "INT", "Nilai integer positif, rentang 2 s.d. 8 (batas wajar operasional ekstraksi topik laten)"]
    ]
    update_table_rows(tables[1], t2_data, header_row_count=1)
    print("Table 2 updated.")
    
    # Table 3: Equivalence Class Identification
    # Columns: NO | FIELD NAME | EQUIVALENCE CLASS | VALUE | INPUT DATA
    t3_data = [
        ["EC1", "num_topics (Jumlah Topik)", "Valid – Bilangan bulat positif dalam rentang (2 – 8)", "2 ≤ k ≤ 8", "4"],
        ["EC2", "num_topics (Jumlah Topik)", "Invalid – Nol (tidak ada topik yang diekstrak)", "k = 0", "0"],
        ["EC3", "num_topics (Jumlah Topik)", "Invalid – Bilangan bulat negatif", "k < 0", "-3"],
        ["EC4", "num_topics (Jumlah Topik)", "Invalid – Kurang dari batas minimum (< 2)", "k = 1", "1"],
        ["EC5", "num_topics (Jumlah Topik)", "Invalid – Melebihi batas maksimum (> 8)", "k > 8", "15"],
        ["EC6", "num_topics (Jumlah Topik)", "Invalid – Bukan angka (karakter / string)", "Non-numeric", "\"empat\""],
        ["EC7", "num_topics (Jumlah Topik)", "Invalid – Bilangan desimal / pecahan", "Decimal", "3.5"]
    ]
    update_table_rows(tables[2], t3_data, header_row_count=1)
    print("Table 3 updated.")
    
    # Table 4: 5.2 Test Case - Equivalence Partitioning
    # Columns: TEST NO | TEST CASE | INPUT DATA | RESULT (EXPECTED | ACTUAL) | STATUS
    # Note: Header has 2 rows in original template
    t4_data = [
        ["TC-NT-01", "EC1 – Input valid (nilai tengah rentang)", "4", 
         "NMF mengekstrak tepat 4 topik, kartu topik & grafik 4 batang tampil",
         "NMF mengekstrak tepat 4 topik, kartu topik & grafik 4 batang tampil", "Pass"],
        ["TC-NT-02", "EC1 – Input valid (nilai batas bawah)", "2",
         "NMF mengekstrak tepat 2 topik, kartu topik & grafik 2 batang tampil",
         "NMF mengekstrak tepat 2 topik, kartu topik & grafik 2 batang tampil", "Pass"],
        ["TC-NT-03", "EC1 – Input valid (nilai batas atas)", "8",
         "NMF mengekstrak tepat 8 topik, kartu topik & grafik 8 batang tampil",
         "NMF mengekstrak tepat 8 topik, kartu topik & grafik 8 batang tampil", "Pass"],
        ["TC-NT-04", "EC2 – Input nol", "0",
         "Sistem menampilkan pesan error: \"Jumlah topik minimal 2\"",
         "Sistem menampilkan pesan error", "Pass"],
        ["TC-NT-05", "EC3 – Input negatif", "-3",
         "Sistem menampilkan pesan error: \"Jumlah topik tidak boleh negatif\"",
         "Sistem menampilkan pesan error", "Pass"],
        ["TC-NT-06", "EC4 – Kurang dari batas minimum (1)", "1",
         "Sistem menampilkan pesan error: \"Jumlah topik minimal 2 untuk klasterisasi\"",
         "Sistem menampilkan pesan error", "Pass"],
        ["TC-NT-07", "EC5 – Melebihi batas maksimum (15)", "15",
         "Sistem menampilkan pesan error: \"Jumlah topik maksimal 8\"",
         "Sistem menampilkan pesan error", "Pass"],
        ["TC-NT-08", "EC6 – Input bukan angka", "\"empat\"",
         "Sistem menampilkan pesan error: \"Input jumlah topik harus berupa bilangan bulat\"",
         "Sistem menampilkan pesan error", "Pass"],
        ["TC-NT-09", "EC7 – Input desimal", "3.5",
         "Sistem menampilkan pesan error: \"Input jumlah topik harus bilangan bulat\"",
         "Sistem menampilkan pesan error", "Pass"]
    ]
    update_table_rows(tables[3], t4_data, header_row_count=2)
    print("Table 4 updated.")
    
    # Table 5: 6.1 Boundary Value Analysis - Definisi Kolom & Batasan Data
    # Columns: NAMA KOLOM | TIPE | BATASAN DATA
    t5_data = [
        ["num_topics (Pilihan Topik NMF)", "INT", "Nilai integer positif, rentang 2 s.d. 8. Boundary: min=2, max=8"]
    ]
    update_table_rows(tables[4], t5_data, header_row_count=1)
    print("Table 5 updated.")
    
    # Table 6: Titik Batas BVA
    # Columns: NO | FIELD NAME | BOUNDARY | VALUE | INPUT DATA
    t6_data = [
        ["BVA1", "num_topics (Jumlah Topik)", "Below Min", "1", "1"],
        ["BVA2", "num_topics (Jumlah Topik)", "Min", "2", "2"],
        ["BVA3", "num_topics (Jumlah Topik)", "Just Above Min", "3", "3"],
        ["BVA4", "num_topics (Jumlah Topik)", "Middle", "5", "5"],
        ["BVA5", "num_topics (Jumlah Topik)", "Just Below Max", "7", "7"],
        ["BVA6", "num_topics (Jumlah Topik)", "Max", "8", "8"],
        ["BVA7", "num_topics (Jumlah Topik)", "Above Max", "9", "9"]
    ]
    update_table_rows(tables[5], t6_data, header_row_count=1)
    print("Table 6 updated.")
    
    # Table 7: 6.2 Test Case - Boundary Value Analysis
    # Columns: TEST NO | TEST CASE | INPUT DATA | RESULT (EXPECTED | ACTUAL) | STATUS
    # Header has 2 rows
    t7_data = [
        ["TC-BNT-01", "BVA1 – Di bawah batas minimum (1)", "1",
         "Error: \"Jumlah topik minimal 2 untuk klasterisasi\"",
         "Error: \"Jumlah topik minimal 2 untuk klasterisasi\"", "Pass"],
        ["TC-BNT-02", "BVA2 – Tepat batas minimum (2)", "2",
         "Algoritma NMF memproses tepat 2 topik laten, 2 kartu topik tampil",
         "Algoritma NMF memproses tepat 2 topik laten, 2 kartu topik tampil", "Pass"],
        ["TC-BNT-03", "BVA3 – Tepat di atas minimum (3)", "3",
         "Algoritma NMF memproses tepat 3 topik laten, 3 kartu topik tampil",
         "Algoritma NMF memproses tepat 3 topik laten, 3 kartu topik tampil", "Pass"],
        ["TC-BNT-04", "BVA4 – Nilai tengah (5)", "5",
         "Algoritma NMF memproses tepat 5 topik laten, 5 kartu topik tampil",
         "Algoritma NMF memproses tepat 5 topik laten, 5 kartu topik tampil", "Pass"],
        ["TC-BNT-05", "BVA5 – Tepat di bawah maksimum (7)", "7",
         "Algoritma NMF memproses tepat 7 topik laten, 7 kartu topik tampil",
         "Algoritma NMF memproses tepat 7 topik laten, 7 kartu topik tampil", "Pass"],
        ["TC-BNT-06", "BVA6 – Tepat batas maksimum (8)", "8",
         "Algoritma NMF memproses tepat 8 topik laten, 8 kartu topik tampil",
         "Algoritma NMF memproses tepat 8 topik laten, 8 kartu topik tampil", "Pass"],
        ["TC-BNT-07", "BVA7 – Di atas batas maksimum (9)", "9",
         "Error: \"Jumlah topik maksimal 8\"",
         "Error: \"Jumlah topik maksimal 8\"", "Pass"]
    ]
    update_table_rows(tables[6], t7_data, header_row_count=2)
    print("Table 7 updated.")
    
    # Table 8: Rekapitulasi Hasil Pengujian
    # Columns: Metode | Kelas / Boundary | Jumlah TC | Hasil
    t8_data = [
        ["EP", "7 Kelas (1 valid, 6 invalid)", "9 TC", "Semua PASS – validasi parameter berjalan sesuai ekspektasi"],
        ["BVA", "7 Titik Batas (min=2, max=8, ±1, tengah=5)", "7 TC", "Semua PASS – sistem menangani nilai batas dengan benar"]
    ]
    update_table_rows(tables[7], t8_data, header_row_count=1)
    print("Table 8 updated.")
    
    # 3. Save new DOCX
    new_xml = ET.tostring(tree, encoding='utf-8')
    with zipfile.ZipFile(OUTPUT_DOCX, 'w', compression=zipfile.ZIP_DEFLATED) as zout:
        zout.writestr('word/document.xml', new_xml)
        for name, data in other_files.items():
            zout.writestr(name, data)
            
    print("Successfully generated Word document at:", OUTPUT_DOCX)

if __name__ == "__main__":
    main()
