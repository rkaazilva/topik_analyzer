import os
import math
from PIL import Image, ImageDraw, ImageFont

# --- PATH SETUP ---
DOCS_DIR = r"c:\Users\rakaz\OneDrive\Dokumen\No Limit\topic-analyzer\docs"
ARTIFACTS_DIR = r"C:\Users\rakaz\.gemini\antigravity\brain\89217a3b-19db-48a5-bee4-8ca842af5fbb"
os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Fonts
FONT_REGULAR = "C:/Windows/Fonts/segoeui.ttf"
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_ITALIC = "C:/Windows/Fonts/segoeuii.ttf"

def get_font(size, bold=False, italic=False):
    if bold:
        f_path = FONT_BOLD
    elif italic:
        f_path = FONT_ITALIC
    else:
        f_path = FONT_REGULAR
    try:
        return ImageFont.truetype(f_path, size)
    except:
        return ImageFont.load_default()

def draw_arrow(draw, start, end, color="#1E293B", width=2, arrow_size=8, dashed=False):
    x1, y1 = start
    x2, y2 = end
    
    if dashed:
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist > 0:
            dash_len = 6
            gap_len = 4
            dx = (x2 - x1) / dist
            dy = (y2 - y1) / dist
            cur = 0
            while cur < dist - arrow_size:
                seg_end = min(cur + dash_len, dist - arrow_size)
                draw.line([(x1 + dx * cur, y1 + dy * cur), (x1 + dx * seg_end, y1 + dy * seg_end)], fill=color, width=width)
                cur += dash_len + gap_len
    else:
        draw.line([start, end], fill=color, width=width)
        
    angle = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - arrow_size * math.cos(angle - math.pi / 6), y2 - arrow_size * math.sin(angle - math.pi / 6))
    p2 = (x2 - arrow_size * math.cos(angle + math.pi / 6), y2 - arrow_size * math.sin(angle + math.pi / 6))
    draw.polygon([end, p1, p2], fill=color)

def draw_rounded_rect(draw, bbox, radius=12, fill="#FFFFFF", outline="#1E293B", width=2):
    x1, y1, x2, y2 = bbox
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)

def draw_text_centered(draw, text, cx, cy, font, fill="#0F172A"):
    lines = text.split("\n")
    total_h = len(lines) * (font.size + 4)
    cur_y = cy - total_h / 2
    for line in lines:
        bbox = font.getbbox(line)
        w = bbox[2] - bbox[0]
        h = font.size
        draw.text((cx - w / 2, cur_y), line, font=font, fill=fill)
        cur_y += font.size + 4

def draw_stickman(draw, cx, cy, label="", scale=1.0):
    head_r = int(14 * scale)
    body_len = int(40 * scale)
    arm_span = int(35 * scale)
    leg_span = int(25 * scale)
    leg_len = int(35 * scale)
    
    # Head
    draw.ellipse([cx - head_r, cy - head_r, cx + head_r, cy + head_r], outline="#0F172A", width=int(2.5 * scale), fill="#FFFFFF")
    # Body
    neck_y = cy + head_r
    hip_y = neck_y + body_len
    draw.line([(cx, neck_y), (cx, hip_y)], fill="#0F172A", width=int(2.5 * scale))
    # Arms
    arm_y = neck_y + int(12 * scale)
    draw.line([(cx - arm_span, arm_y + int(10*scale)), (cx, arm_y), (cx + arm_span, arm_y + int(10*scale))], fill="#0F172A", width=int(2.5 * scale))
    # Legs
    draw.line([(cx - leg_span, hip_y + leg_len), (cx, hip_y), (cx + leg_span, hip_y + leg_len)], fill="#0F172A", width=int(2.5 * scale))
    
    if label:
        f = get_font(int(13 * scale), bold=True)
        draw_text_centered(draw, label, cx, hip_y + leg_len + 25, f, fill="#0F172A")

# ==============================================================================
# 1. GENERATE ACTIVITY DIAGRAM PNG (CLEAN ACADEMIC MONOCHROME/GRAYSCALE)
# ==============================================================================
def generate_activity_diagram():
    W, H = 1500, 2180
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    # Header Title Banner (Clean Dark Slate)
    draw.rectangle([0, 0, W, 85], fill="#1E293B")
    draw_text_centered(draw, "ACTIVITY DIAGRAM: SISTEM DASHBOARD ANALISIS TOPIK CERDAS", W/2, 32, get_font(20, bold=True), "#FFFFFF")
    draw_text_centered(draw, "Standar Pemodelan Analisis Perangkat Lunak 2 (Sessi 07 - APPL 2)", W/2, 62, get_font(13), "#CBD5E1")
    
    # 3 Swimlanes (Konsisten: User, Sistem Topic Analyzer, Google Gemini API)
    lanes = [
        ("👤 User\n[Aktor Primer]", 40, 480, "#FAFAFA", "#CBD5E1"),
        ("💻 Sistem Topic Analyzer\n[Sistem Internal]", 490, 1010, "#FFFFFF", "#CBD5E1"),
        ("🌐 Google Gemini API\n[Aktor Server Eksternal]", 1020, 1460, "#FAFAFA", "#CBD5E1")
    ]
    
    top_y = 100
    bot_y = 2120
    
    for title, x1, x2, bg, border in lanes:
        # Lane Body
        draw.rectangle([x1, top_y + 55, x2, bot_y], fill=bg, outline=border, width=2)
        # Lane Header (Clean Dark Slate, White Text)
        draw.rectangle([x1, top_y, x2, top_y + 55], fill="#334155", outline=border, width=2)
        draw_text_centered(draw, title, (x1 + x2)/2, top_y + 27, get_font(13, bold=True), "#FFFFFF")
        
    c1 = (40 + 480) / 2      # 260
    c2 = (490 + 1010) / 2    # 750
    c3 = (1020 + 1460) / 2   # 1240
    
    # --- LANE 1: USER ---
    # Start Node
    sy = 190
    draw.ellipse([c1 - 14, sy - 14, c1 + 14, sy + 14], fill="#0F172A", outline="#0F172A")
    draw_text_centered(draw, "Start", c1, sy - 24, get_font(12, bold=True), "#475569")
    
    draw_arrow(draw, (c1, sy + 14), (c1, 240), color="#1E293B")
    
    # A1
    draw_rounded_rect(draw, [c1 - 150, 240, c1 + 150, 295], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Unggah File CSV Dataset Percakapan", c1, 267, get_font(12, bold=True), "#0F172A")
    
    draw_arrow(draw, (c1, 295), (c1, 340), color="#1E293B")
    
    # A2
    draw_rounded_rect(draw, [c1 - 165, 340, c1 + 165, 405], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Tentukan Kolom Teks, Sentimen,\n& Parameter (Brand, Topik, API Key)", c1, 372, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c1, 405), (c1, 450), color="#1E293B")
    
    # A3
    draw_rounded_rect(draw, [c1 - 150, 450, c1 + 150, 505], radius=12, fill="#F1F5F9", outline="#0F172A", width=2)
    draw_text_centered(draw, "Klik Tombol 'Jalankan Analisis'", c1, 477, get_font(12, bold=True), "#0F172A")
    
    # Arrow A3 -> S1
    draw.line([(c1, 505), (c1, 535), (c2 - 190, 535)], fill="#1E293B", width=2)
    draw_arrow(draw, (c2 - 190, 535), (c2 - 175, 535), color="#1E293B")
    
    # --- LANE 2: SYSTEM ---
    # S1
    draw_rounded_rect(draw, [c2 - 175, 505, c2 + 175, 565], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Validasi Format & Integritas File CSV", c2, 535, get_font(12, bold=True), "#0F172A")
    
    draw_arrow(draw, (c2, 565), (c2, 610), color="#1E293B")
    
    # Decision D1 (Clean Grayscale Diamond)
    d1_y = 635
    draw.polygon([(c2, d1_y - 25), (c2 + 55, d1_y), (c2, d1_y + 25), (c2 - 55, d1_y)], fill="#F8FAFC", outline="#1E293B", width=2)
    draw_text_centered(draw, "Valid?", c2, d1_y, get_font(11, bold=True), "#0F172A")
    
    # D1 False branch (left and back up)
    draw.line([(c2 - 55, d1_y), (c1 + 170, d1_y), (c1 + 170, 267), (c1 + 150, 267)], fill="#475569", width=2)
    draw_arrow(draw, (c1 + 170, 267), (c1 + 150, 267), color="#475569")
    draw.text((c2 - 155, d1_y - 18), "[Format Tidak Valid]", font=get_font(10, bold=True, italic=True), fill="#475569")
    
    # D1 True branch
    draw_arrow(draw, (c2, d1_y + 25), (c2, 700), color="#1E293B")
    draw.text((c2 + 12, d1_y + 35), "[Valid]", font=get_font(11, bold=True, italic=True), fill="#1E293B")
    
    # S2
    draw_rounded_rect(draw, [c2 - 190, 700, c2 + 190, 760], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Pembersihan Teks (Slang-Safe & Dialek)\n(Normalisasi Unicode, Regex, Stopwords)", c2, 730, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c2, 760), (c2, 805), color="#1E293B")
    
    # S3
    draw_rounded_rect(draw, [c2 - 190, 805, c2 + 190, 865], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Ekstraksi Fitur Teks TF-IDF\n(Unigram & Bigram, max_features=1500)", c2, 835, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c2, 865), (c2, 910), color="#1E293B")
    
    # S4
    draw_rounded_rect(draw, [c2 - 190, 910, c2 + 190, 970], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Dekomposisi Matriks Laten NMF (V ≈ W × H)\n& Penentuan Topik Dominan", c2, 940, get_font(12, bold=True), "#0F172A")
    
    draw_arrow(draw, (c2, 970), (c2, 1015), color="#1E293B")
    
    # S5
    draw_rounded_rect(draw, [c2 - 190, 1015, c2 + 190, 1075], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Pengambilan Sampel Kalimat Representatif\n& Agregasi Sebaran Sentimen Bot", c2, 1045, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c2, 1075), (c2, 1120), color="#1E293B")
    
    # FORK BAR (Thick Solid Bar)
    fork_y = 1120
    draw.rectangle([c2 - 160, fork_y, c2 + 160, fork_y + 8], fill="#0F172A")
    draw_text_centered(draw, "▼ FORK: Pemisahan Thread Paralel (ThreadPoolExecutor)", c2, fork_y - 14, get_font(11, bold=True), "#334155")
    
    draw_arrow(draw, (c2, fork_y + 8), (c2, 1165), color="#1E293B")
    
    # S6
    draw_rounded_rect(draw, [c2 - 180, 1165, c2 + 180, 1225], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Kirim Payload Prompt & Sampel Komentar\nke Google Gemini API via Multi-Threading", c2, 1195, get_font(12), "#0F172A")
    
    # S6 -> G1 (Lane 3)
    draw.line([(c2 + 180, 1195), (c3, 1195), (c3, 1245)], fill="#1E293B", width=2)
    draw_arrow(draw, (c3, 1230), (c3, 1245), color="#1E293B")
    
    # --- LANE 3: GOOGLE GEMINI API ---
    # G1
    draw_rounded_rect(draw, [c3 - 170, 1245, c3 + 170, 1305], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Terima Payload Prompt\n& Sampel Komentar Warganet", c3, 1275, get_font(12, bold=True), "#0F172A")
    
    draw_arrow(draw, (c3, 1305), (c3, 1345), color="#1E293B")
    
    # Decision D2 (API Status)
    d2_y = 1370
    draw.polygon([(c3, d2_y - 25), (c3 + 55, d2_y), (c3, d2_y + 25), (c3 - 55, d2_y)], fill="#F8FAFC", outline="#1E293B", width=2)
    draw_text_centered(draw, "Status API?", c3, d2_y, get_font(11, bold=True), "#0F172A")
    
    # D2 Fallback branch
    draw.line([(c3 + 55, d2_y), (c3 + 120, d2_y), (c3 + 120, 1450), (c3 + 90, 1450)], fill="#475569", width=2)
    draw_arrow(draw, (c3 + 105, 1450), (c3 + 90, 1450), color="#475569")
    draw.text((c3 + 65, d2_y - 18), "[429 / Rate Limit]", font=get_font(10, bold=True, italic=True), fill="#475569")
    
    # D2 Normal branch
    draw_arrow(draw, (c3, d2_y + 25), (c3, 1420), color="#1E293B")
    draw.text((c3 + 10, d2_y + 30), "[Status 200 OK]", font=get_font(10, bold=True, italic=True), fill="#1E293B")
    
    # G2
    draw_rounded_rect(draw, [c3 - 180, 1420, c3 + 180, 1485], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Analisis Konteks Kalimat (Wordtune Read)\n& Audit Sudut Pandang Bisnis (POV)", c3, 1452, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c3, 1485), (c3, 1530), color="#1E293B")
    
    # G3
    draw_rounded_rect(draw, [c3 - 180, 1530, c3 + 180, 1595], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Generate Respons Terstruktur:\nJudul ### POV ### Konteks ### Action", c3, 1562, get_font(12, bold=True), "#0F172A")
    
    # Arrow G3 -> JOIN BAR in Lane 2
    draw.line([(c3 - 180, 1562), (c2 + 100, 1562), (c2 + 100, 1630)], fill="#1E293B", width=2)
    draw_arrow(draw, (c2 + 100, 1615), (c2 + 100, 1630), color="#1E293B")
    
    # --- LANE 2: JOIN & POST-PROCESSING ---
    # JOIN BAR (Synchronization)
    join_y = 1630
    draw.rectangle([c2 - 160, join_y, c2 + 160, join_y + 8], fill="#0F172A")
    draw_text_centered(draw, "▲ JOIN: Penyatuan Seluruh Respons Thread Paralel", c2, join_y + 20, get_font(11, bold=True), "#334155")
    
    draw_arrow(draw, (c2, join_y + 8), (c2, 1680), color="#1E293B")
    
    # S7
    draw_rounded_rect(draw, [c2 - 190, 1680, c2 + 190, 1740], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Parsing Token '###' & Pemetaan Topik AI\nke Seluruh Baris Data Asli NoLimit", c2, 1710, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c2, 1740), (c2, 1785), color="#1E293B")
    
    # S8
    draw_rounded_rect(draw, [c2 - 190, 1785, c2 + 190, 1845], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Auto-Save Hasil Analisis Lengkap\nke File CSV (hasil_analisis/)", c2, 1815, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c2, 1845), (c2, 1890), color="#1E293B")
    
    # S9
    draw_rounded_rect(draw, [c2 - 200, 1890, c2 + 200, 1955], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Render Output ke Dashboard Analitik\n(Overview, Stacked Chart, & Audit POV)", c2, 1922, get_font(12, bold=True), "#0F172A")
    
    # Arrow S9 -> A4 (Lane 1)
    draw.line([(c2 - 200, 1922), (c1, 1922), (c1, 1965)], fill="#1E293B", width=2)
    draw_arrow(draw, (c1, 1950), (c1, 1965), color="#1E293B")
    
    # --- LANE 1: END ---
    # A4
    draw_rounded_rect(draw, [c1 - 165, 1965, c1 + 165, 2025], radius=12, fill="#FFFFFF", outline="#1E293B", width=2)
    draw_text_centered(draw, "Melihat Dashboard Analitik Eksekutif\n& Eksplorasi Detail Topik", c1, 1995, get_font(12), "#0F172A")
    
    draw_arrow(draw, (c1, 2025), (c1, 2060), color="#1E293B")
    
    # A5 / End Node
    ey = 2085
    # Bull's eye: outer circle outline, inner solid
    draw.ellipse([c1 - 18, ey - 18, c1 + 18, ey + 18], fill="#FFFFFF", outline="#0F172A", width=2)
    draw.ellipse([c1 - 10, ey - 10, c1 + 10, ey + 10], fill="#0F172A", outline="#0F172A")
    draw_text_centered(draw, "End State", c1, ey + 26, get_font(12, bold=True), "#475569")
    
    # Save Image
    out_docs = os.path.join(DOCS_DIR, "activity_diagram.png")
    out_art = os.path.join(ARTIFACTS_DIR, "activity_diagram.png")
    img.save(out_docs, dpi=(300, 300))
    img.save(out_art, dpi=(300, 300))
    print("Saved Activity Diagram to:", out_docs)


# ==============================================================================
# 2. GENERATE USE CASE DIAGRAM PNG (SESSI 06 APPL 2)
# ==============================================================================
def generate_use_case_diagram():
    W, H = 1500, 1050
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    # Header Title
    draw.rectangle([0, 0, W, 85], fill="#1E293B")
    draw_text_centered(draw, "USE CASE DIAGRAM: SISTEM DASHBOARD ANALISIS TOPIK CERDAS", W/2, 32, get_font(20, bold=True), "#FFFFFF")
    draw_text_centered(draw, "Sesuai Kaidah Sessi 06 APPL 2 (Pemodelan Analisis Perangkat Lunak 1)", W/2, 62, get_font(13), "#CBD5E1")
    
    # System Boundary Box
    bx1, by1, bx2, by2 = 270, 115, 1180, 990
    draw.rectangle([bx1, by1, bx2, by2], fill="#FAFAFA", outline="#334155", width=2)
    draw.text((bx1 + 25, by1 + 18), "Sistem Dashboard Analisis Topik Cerdas (Topic Analyzer)", font=get_font(15, bold=True), fill="#0F172A")
    
    # Stickmen Actors (Clean Monocrome)
    # Left: User
    draw_stickman(draw, 130, 480, label="👤 User\n(Aktor Sistem Primer)", scale=1.1)
    
    # Right: Google Gemini API
    draw_stickman(draw, 1340, 500, label="🌐 Google Gemini API\n(Aktor Server Eksternal)", scale=1.1)
    
    # Use Cases - Column 1 (Primary User Goals)
    c1_x = 480
    uc_col1 = [
        ("UC1", "Mengunggah Dataset Percakapan\nMedia Sosial (CSV)", 200, 260, 65),
        ("UC2", "Melakukan Pemodelan Topik\n& Sentimen (Core Engine)", 340, 270, 75),
        ("UC3", "Melihat Dashboard Analitik\n& Rekomendasi Aksi", 510, 270, 70),
        ("UC4", "Melihat Dapur Algoritma\n& Evaluasi Mutu NLP", 670, 270, 70),
        ("UC5", "Mengunduh Laporan Hasil\nAnalisis Lengkap (CSV)", 830, 270, 65)
    ]
    
    for ucid, text, y, w, h in uc_col1:
        x1, y1 = c1_x - w/2, y - h/2
        x2, y2 = c1_x + w/2, y + h/2
        draw.ellipse([int(x1), int(y1), int(x2), int(y2)], fill="#FFFFFF", outline="#0F172A" if ucid=="UC2" else "#475569", width=2)
        draw_text_centered(draw, text, c1_x, y, get_font(12, bold=(ucid=="UC2")), fill="#0F172A")
        
        # Line from User to UC
        draw.line([(180, 500), (x1, y)], fill="#334155", width=2)
        
    # Use Cases - Column 2 (Included Sub-Functions & Extension)
    c2_x = 940
    uc_col2 = [
        ("UC2_1", "Preprocessing Teks\n(Slang & Dialect Safe)", 240, 240, 60),
        ("UC2_2", "Ekstraksi Fitur Teks\n& TF-IDF (N-Gram)", 350, 240, 60),
        ("UC2_3", "Pemodelan Topik Laten\n(Algoritma NMF)", 460, 240, 60),
        ("UC2_4", "Audit POV Bisnis &\nPerumusan Solusi AI", 570, 250, 65),
        ("UC_Err", "Penanganan Limit API\n& Model Fallback", 720, 240, 60)
    ]
    
    uc2_center = (c1_x + 135, 340)
    
    for ucid, text, y, w, h in uc_col2:
        x1, y1 = c2_x - w/2, y - h/2
        x2, y2 = c2_x + w/2, y + h/2
        is_err = ucid == "UC_Err"
        draw.ellipse([int(x1), int(y1), int(x2), int(y2)], fill="#F8FAFC" if is_err else "#FFFFFF",
                     outline="#334155" if is_err else "#475569", width=2)
        draw_text_centered(draw, text, c2_x, y, get_font(11, bold=(ucid=="UC2_4")), fill="#0F172A")
        
        if ucid.startswith("UC2_"):
            # <<include>> arrow from UC2 to Sub-UC
            draw_arrow(draw, uc2_center, (x1, y), color="#334155", width=2, dashed=True)
            # Label
            mid_x = (uc2_center[0] + x1) / 2
            mid_y = (uc2_center[1] + y) / 2
            draw.text((mid_x - 22, mid_y - 12), "«include»", font=get_font(10, bold=True), fill="#334155")
            
    # <<extend>> arrow from UC_Err to UC2_4
    draw_arrow(draw, (c2_x, 720 - 30), (c2_x, 570 + 33), color="#475569", width=2, dashed=True)
    draw.text((c2_x + 10, 640), "«extend»", font=get_font(10, bold=True), fill="#475569")
    
    # Line from UC2_4 to Gemini Actor
    draw.line([(c2_x + 125, 570), (1280, 500)], fill="#334155", width=2)
    
    # Save Image
    out_docs = os.path.join(DOCS_DIR, "use_case_diagram.png")
    out_art = os.path.join(ARTIFACTS_DIR, "use_case_diagram.png")
    img.save(out_docs, dpi=(300, 300))
    img.save(out_art, dpi=(300, 300))
    print("Saved Use Case Diagram to:", out_docs)


# ==============================================================================
# 3. GENERATE CLASS DIAGRAM PNG (SESSI 09 APPL 2)
# ==============================================================================
def draw_class_box(draw, x, y, w, class_name, stereotype="", attributes=[], methods=[], fill="#FFFFFF", border="#334155"):
    f_title = get_font(11, bold=True)
    f_sub = get_font(9, italic=True)
    f_item = get_font(10)
    
    line_h = 18
    header_h = 32 if stereotype else 24
    attr_h = max(20, len(attributes) * line_h + 8)
    method_h = max(20, len(methods) * line_h + 8)
    total_h = header_h + attr_h + method_h
    
    # Box Shadow & Background
    draw.rectangle([x, y, x + w, y + total_h], fill=fill, outline=border, width=2)
    
    # Header Section
    draw.rectangle([x, y, x + w, y + header_h], fill="#F8FAFC", outline=border, width=1)
    if stereotype:
        draw_text_centered(draw, f"«{stereotype}»", x + w/2, y + 10, f_sub, "#475569")
        draw_text_centered(draw, class_name, x + w/2, y + 23, f_title, "#0F172A")
    else:
        draw_text_centered(draw, class_name, x + w/2, y + 12, f_title, "#0F172A")
        
    # Divider 1
    y_div1 = y + header_h
    draw.line([(x, y_div1), (x + w, y_div1)], fill=border, width=1)
    
    # Attributes Section
    cur_y = y_div1 + 4
    for attr in attributes:
        draw.text((x + 8, cur_y), attr, font=f_item, fill="#1E293B")
        cur_y += line_h
        
    # Divider 2
    y_div2 = y_div1 + attr_h
    draw.line([(x, y_div2), (x + w, y_div2)], fill=border, width=1)
    
    # Methods Section
    cur_y = y_div2 + 4
    for m in methods:
        draw.text((x + 8, cur_y), m, font=f_item, fill="#1E293B")
        cur_y += line_h
        
    return {
        "x": x, "y": y, "w": w, "h": total_h,
        "top": (x + w/2, y),
        "bottom": (x + w/2, y + total_h),
        "left": (x, y + total_h/2),
        "right": (x + w, y + total_h/2)
    }

def generate_class_diagram():
    W, H = 1680, 1340
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    # Header Banner
    draw.rectangle([0, 0, W, 85], fill="#1E293B")
    draw_text_centered(draw, "CLASS DIAGRAM: SISTEM DASHBOARD ANALISIS TOPIK CERDAS", W/2, 32, get_font(20, bold=True), "#FFFFFF")
    draw_text_centered(draw, "Sesuai Kaidah Sessi 09 APPL 2 (Struktur Kelas & Hubungan Asosiasi, Agregasi, Komposisi)", W/2, 62, get_font(13), "#CBD5E1")
    
    # Classes Definition
    c_ui = draw_class_box(
        draw, x=50, y=130, w=340,
        class_name="TopicAnalyzerUI", stereotype="boundary",
        attributes=[
            "+ uploadedFile: UploadedFile",
            "+ apiKeyInput: String",
            "+ selectedNumTopics: int = 4",
            "+ activeTab: String"
        ],
        methods=[
            "+ renderSidebar(): void",
            "+ renderUploadSection(): UploadedFile",
            "+ renderDashboard(report): void",
            "+ downloadCSV(df): void"
        ]
    )
    
    c_ctrl = draw_class_box(
        draw, x=520, y=130, w=380,
        class_name="TopicAnalysisController", stereotype="controller",
        attributes=[
            "- apiKey: String",
            "- numTopics: int",
            "- isProcessing: boolean",
            "- currentReport: AnalysisReport"
        ],
        methods=[
            "+ initiateAnalysis(rawDf): AnalysisReport",
            "+ runPipeline(rawDf): void",
            "+ executeParallelGeminiAudit(topics): void",
            "+ exportFinalCSV(outputPath): String"
        ]
    )
    
    c_rep = draw_class_box(
        draw, x=1030, y=130, w=350,
        class_name="AnalysisReport", stereotype="entity",
        attributes=[
            "+ reportId: String",
            "+ timestamp: DateTime",
            "+ totalDocuments: int",
            "+ numTopics: int",
            "+ topics: List<TopicResult>",
            "+ metrics: QualityMetrics"
        ],
        methods=[
            "+ addTopicResult(topic): void",
            "+ toDataFrame(): DataFrame",
            "+ exportToCSV(filePath): boolean"
        ]
    )
    
    c_top = draw_class_box(
        draw, x=1030, y=390, w=350,
        class_name="TopicResult", stereotype="entity",
        attributes=[
            "+ topicId: int",
            "+ topicTitle: String",
            "+ businessPOV: String",
            "+ contextSummary: String",
            "+ actionableRecommendation: String",
            "+ topKeywords: List<String>",
            "+ sampleComments: List<String>"
        ],
        methods=[
            "+ parseFromRawGemini(text): void",
            "+ getSentimentDistribution(): Map",
            "+ toFormattedCard(): String"
        ]
    )
    
    # Middle Row: NLP Pipeline Moduler Classes
    y_mid = 450
    c_dm = draw_class_box(
        draw, x=50, y=y_mid, w=290,
        class_name="DatasetManager", stereotype="entity",
        attributes=[
            "- rawDataFrame: DataFrame",
            "- processedDataFrame: DataFrame",
            "+ fileName: String",
            "+ totalRows: int"
        ],
        methods=[
            "+ loadCSV(file): DataFrame",
            "+ validateColumns(reqCols): boolean",
            "+ cleanData(): DataFrame",
            "+ getCleanCorpus(): List<String>"
        ]
    )
    
    c_prep = draw_class_box(
        draw, x=370, y=y_mid, w=300,
        class_name="TextPreprocessor", stereotype="service",
        attributes=[
            "- slangDictionary: Map",
            "- customStopwords: Set",
            "+ preserve3LetterWords: boolean = True"
        ],
        methods=[
            "+ cleanText(rawText): String",
            "+ removeNoise(text): String",
            "+ filterCustomStopwords(text): String"
        ]
    )
    
    c_feat = draw_class_box(
        draw, x=700, y=y_mid, w=300,
        class_name="FeatureExtractor", stereotype="service",
        attributes=[
            "- ngramRange: Tuple = (1, 2)",
            "- minDf: int = 2",
            "- maxDf: float = 0.95",
            "- tfidfMatrix: csr_matrix"
        ],
        methods=[
            "+ fitTransform(corpus): csr_matrix",
            "+ getFeatureNames(): List<String>",
            "+ getTopPhrases(weights, n): List"
        ]
    )
    
    # Bottom Row: Modeler, Evaluator, Connector, External API
    y_bot = 780
    c_nmf = draw_class_box(
        draw, x=50, y=y_bot, w=330,
        class_name="NMFTopicModeler", stereotype="service",
        attributes=[
            "- numTopics: int",
            "- randomState: int = 42",
            "- wMatrix: ndarray",
            "- hMatrix: ndarray",
            "- reconstructionError: float"
        ],
        methods=[
            "+ fit(tfidfMatrix): void",
            "+ getDominantTopicIndices(): List<int>",
            "+ extractClusterKeywords(topN): Map"
        ]
    )
    
    c_eval = draw_class_box(
        draw, x=410, y=y_bot, w=320,
        class_name="QualityEvaluator", stereotype="evaluator",
        attributes=[
            "+ silhouetteScore: float",
            "+ inertiaScore: float",
            "+ reconstructionError: float",
            "+ clusterSeparationRatio: float"
        ],
        methods=[
            "+ computeSilhouette(X, y): float",
            "+ computeInertia(X, y): float",
            "+ generateQualitySummary(): QualityMetrics"
        ]
    )
    
    c_gemini = draw_class_box(
        draw, x=760, y=y_bot, w=330,
        class_name="GeminiAuditor", stereotype="connector",
        attributes=[
            "- primaryModel: String = 'gemini-flash-lite'",
            "- fallbackModel: String = 'gemini-3.5-flash'",
            "- maxWorkers: int = 4",
            "- systemPrompt: String"
        ],
        methods=[
            "+ constructPromptPayload(topic): String",
            "+ requestTopicInsight(prompt): TopicInsight",
            "+ handleRateLimitFallback(err): TopicInsight"
        ]
    )
    
    c_ext = draw_class_box(
        draw, x=1150, y=y_bot, w=340,
        class_name="GoogleGeminiAPI", stereotype="external",
        attributes=[
            "+ endpoint: 'generativelanguage.googleapis.com'",
            "+ authHeader: 'x-goog-api-key'"
        ],
        methods=[
            "+ generateContent(payload): HttpResponse"
        ]
    )
    
    # --- DRAW RELATIONSHIPS ---
    # 1. UI -- Controller (Association 1 -- 1)
    draw.line([c_ui["right"], c_ctrl["left"]], fill="#334155", width=2)
    draw.text((c_ui["right"][0] + 10, c_ui["right"][1] - 18), "1", font=get_font(10, bold=True), fill="#334155")
    draw.text((c_ctrl["left"][0] - 20, c_ctrl["left"][1] - 18), "1", font=get_font(10, bold=True), fill="#334155")
    draw_text_centered(draw, "«interacts»", (c_ui["right"][0] + c_ctrl["left"][0])/2, c_ui["right"][1] - 14, get_font(10, italic=True), "#475569")
    
    # 2. Controller -- AnalysisReport (Association 1 -- 1)
    draw.line([c_ctrl["right"], c_rep["left"]], fill="#334155", width=2)
    draw.text((c_ctrl["right"][0] + 10, c_ctrl["right"][1] - 18), "1", font=get_font(10, bold=True), fill="#334155")
    draw.text((c_rep["left"][0] - 20, c_rep["left"][1] - 18), "1", font=get_font(10, bold=True), fill="#334155")
    draw_text_centered(draw, "«manages»", (c_ctrl["right"][0] + c_rep["left"][0])/2, c_ctrl["right"][1] - 14, get_font(10, italic=True), "#475569")
    
    # 3. AnalysisReport *-- TopicResult (Composition 1 *-- 1..*)
    draw.line([c_rep["bottom"], c_top["top"]], fill="#0F172A", width=2)
    # Solid diamond at c_rep["bottom"]
    rx, ry = c_rep["bottom"]
    draw.polygon([(rx, ry), (rx - 8, ry + 12), (rx, ry + 24), (rx + 8, ry + 12)], fill="#0F172A")
    draw.text((rx + 12, ry + 8), "1", font=get_font(10, bold=True), fill="#0F172A")
    draw.text((c_top["top"][0] + 12, c_top["top"][1] - 20), "1..*", font=get_font(10, bold=True), fill="#0F172A")
    
    # 4. Controller o-- Aggregations to Sub-engines
    bus_y = 350
    draw.line([(c_ctrl["bottom"][0], c_ctrl["bottom"][1]), (c_ctrl["bottom"][0], bus_y)], fill="#334155", width=2)
    # Hollow diamond at controller bottom
    cx, cy = c_ctrl["bottom"]
    draw.polygon([(cx, cy), (cx - 8, cy + 12), (cx, cy + 24), (cx + 8, cy + 12)], fill="#FFFFFF", outline="#334155", width=2)
    
    # Horizontal bus line
    draw.line([(c_dm["top"][0], bus_y), (c_feat["top"][0], bus_y)], fill="#334155", width=2)
    # Drops to DM, Preprocessor, FeatureExtractor
    for target in [c_dm, c_prep, c_feat]:
        draw.line([(target["top"][0], bus_y), (target["top"][0], target["top"][1])], fill="#334155", width=2)
        draw.text((target["top"][0] + 8, target["top"][1] - 20), "1", font=get_font(10, bold=True), fill="#334155")
        
    # Drops to Bottom Row Aggregations (NMFTopicModeler, QualityEvaluator, GeminiAuditor)
    draw.line([(c_ctrl["bottom"][0], bus_y), (c_ctrl["bottom"][0], c_gemini["top"][1])], fill="#334155", width=2)
    draw.text((c_gemini["top"][0] + 8, c_gemini["top"][1] - 20), "1", font=get_font(10, bold=True), fill="#334155")
    
    # 5. Moduler Dependencies
    draw_arrow(draw, c_dm["bottom"], c_nmf["top"], color="#475569", width=2, dashed=True)
    draw_text_centered(draw, "«uses corpus»", c_dm["bottom"][0] + 35, (c_dm["bottom"][1] + c_nmf["top"][1])/2, get_font(9, italic=True), "#475569")
    
    draw_arrow(draw, (c_feat["bottom"][0], c_feat["bottom"][1]), (c_eval["top"][0], c_eval["top"][1]), color="#475569", width=2, dashed=True)
    draw_text_centered(draw, "«uses matrix»", (c_feat["bottom"][0] + c_eval["top"][0])/2 + 40, (c_feat["bottom"][1] + c_eval["top"][1])/2, get_font(9, italic=True), "#475569")
    
    draw_arrow(draw, (c_eval["right"][0], c_eval["right"][1]), (c_gemini["left"][0], c_gemini["left"][1]), color="#475569", width=2, dashed=True)
    draw_text_centered(draw, "«evaluates»", (c_eval["right"][0] + c_gemini["left"][0]) / 2, c_eval["right"][1] - 14, get_font(9, italic=True), "#475569")
    
    # GeminiAuditor -> GoogleGeminiAPI (Dependency <<call / HTTPS>>)
    draw_arrow(draw, c_gemini["right"], c_ext["left"], color="#334155", width=2, dashed=True)
    draw.text((c_gemini["right"][0] + 15, c_gemini["right"][1] - 16), "«call / HTTPS API»", font=get_font(10, italic=True, bold=True), fill="#334155")
    
    # Save Image
    out_docs = os.path.join(DOCS_DIR, "class_diagram.png")
    out_art = os.path.join(ARTIFACTS_DIR, "class_diagram.png")
    img.save(out_docs, dpi=(300, 300))
    img.save(out_art, dpi=(300, 300))
    print("Saved Class Diagram to:", out_docs)


# ==============================================================================
# 4. GENERATE SEQUENCE DIAGRAM PNG (CLEAN ACADEMIC MONOCHROME/GRAYSCALE)
# ==============================================================================
def draw_combined_fragment(draw, bbox, op_text, condition_labels=[], divider_ys=[]):
    x1, y1, x2, y2 = bbox
    # Outer frame
    draw.rectangle([x1, y1, x2, y2], outline="#475569", width=2, fill=None)
    
    # Pentagon / label namebox top-left
    name_w = 46 if len(op_text) <= 3 else 70
    name_h = 22
    poly = [(x1, y1), (x1 + name_w, y1), (x1 + name_w + 10, y1 + name_h/2), (x1 + name_w, y1 + name_h), (x1, y1 + name_h)]
    draw.polygon(poly, fill="#E2E8F0", outline="#475569")
    draw_text_centered(draw, op_text, x1 + name_w/2, y1 + name_h/2, get_font(11, bold=True), "#0F172A")
    
    # Divider dashed lines
    for dy in divider_ys:
        cur = x1
        while cur < x2:
            seg = min(cur + 8, x2)
            draw.line([(cur, dy), (seg, dy)], fill="#64748B", width=2)
            cur += 14
            
    # Condition labels
    for cond_text, (cx, cy) in condition_labels:
        draw.text((cx, cy), cond_text, font=get_font(10, bold=True), fill="#1E293B")

def draw_self_call(draw, cx, cy, label, width=2, color="#0F172A"):
    x1 = cx + 7
    x2 = cx + 45
    y1 = cy
    y2 = cy + 24
    draw.line([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], fill=color, width=width)
    draw_arrow(draw, (x2 - 10, y2), (x1, y2), color=color, width=width)
    draw.text((x2 + 8, y1 + 3), label, font=get_font(10), fill=color)

def generate_sequence_diagram():
    W, H = 1680, 1850
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)
    
    # Header Banner (Clean Dark Slate)
    draw.rectangle([0, 0, W, 85], fill="#1E293B")
    draw_text_centered(draw, "SEQUENCE DIAGRAM: SISTEM DASHBOARD ANALISIS TOPIK CERDAS", W/2, 32, get_font(20, bold=True), "#FFFFFF")
    draw_text_centered(draw, "Sesuai Kaidah Sessi 10 APPL 2 (Model Interaksi Antar Objek, Lifelines & Combined Fragments)", W/2, 62, get_font(13), "#CBD5E1")
    
    # Outer UML 2.0 Frame
    fx1, fy1, fx2, fy2 = 30, 105, W - 30, H - 35
    draw.rectangle([fx1, fy1, fx2, fy2], outline="#334155", width=2)
    # Frame Title Pentagon
    fname_w = 280
    fname_h = 26
    fpoly = [(fx1, fy1), (fx1 + fname_w, fy1), (fx1 + fname_w + 14, fy1 + fname_h/2), (fx1 + fname_w, fy1 + fname_h), (fx1, fy1 + fname_h)]
    draw.polygon(fpoly, fill="#F1F5F9", outline="#334155")
    draw.text((fx1 + 12, fy1 + 5), "sd Pemodelan Topik & Audit POV Bisnis", font=get_font(11, bold=True), fill="#0F172A")
    
    # -------------------------------------------------------------
    # 1. LIFELINES SETUP (Konsisten 100%)
    # -------------------------------------------------------------
    lifelines = [
        {"id": "user",    "name": "user :\nUser",                   "is_actor": True,  "cx": 110},
        {"id": "ui",      "name": "ui :\nTopicAnalyzerUI",          "is_actor": False, "cx": 310},
        {"id": "ctrl",    "name": "ctrl :\nTopicAnalysisController","is_actor": False, "cx": 520},
        {"id": "dm",      "name": "dm :\nDatasetManager",           "is_actor": False, "cx": 710},
        {"id": "nlp",     "name": "nlp :\nNLPEngine",               "is_actor": False, "cx": 900},
        {"id": "eval",    "name": "eval :\nQualityEvaluator",       "is_actor": False, "cx": 1090},
        {"id": "auditor", "name": "auditor :\nGeminiAuditor",       "is_actor": False, "cx": 1290},
        {"id": "api",     "name": "api :\nGoogleGeminiAPI",         "is_actor": False, "cx": 1500}
    ]
    
    header_box_y = 150
    header_box_h = 50
    lifeline_bottom_y = 1780
    
    for l in lifelines:
        cx = l["cx"]
        if l["is_actor"]:
            # Stickman Actor (User)
            draw_stickman(draw, cx, header_box_y + 15, label=l["name"], scale=0.85)
        else:
            # Participant Box (Clean Monochrome)
            w_box = 150
            draw.rectangle([cx - w_box/2, header_box_y, cx + w_box/2, header_box_y + header_box_h],
                           fill="#F8FAFC", outline="#334155", width=2)
            draw_text_centered(draw, l["name"], cx, header_box_y + header_box_h/2, get_font(10, bold=True), "#0F172A")
            
        # Vertical Lifeline Dashed Line
        cur_y = header_box_y + header_box_h + 15 if not l["is_actor"] else header_box_y + 80
        while cur_y < lifeline_bottom_y:
            seg = min(cur_y + 8, lifeline_bottom_y)
            draw.line([(cx, cur_y), (cx, seg)], fill="#94A3B8", width=2)
            cur_y += 14
            
    # -------------------------------------------------------------
    # 2. ACTIVATION BARS (FOCUS OF CONTROL - NEUTRAL ACADEMIC GRAYSCALE)
    # -------------------------------------------------------------
    activations = [
        # UI active from upload until final display
        (310, 230, 1680, "#F1F5F9"),
        # Ctrl active during entire orchestrations
        (520, 290, 1630, "#FFFFFF"),
        # DatasetManager active during load & validate
        (710, 340, 420, "#FFFFFF"),
        # NLP Engine active during preprocessing, TF-IDF, NMF
        (900, 470, 720, "#FFFFFF"),
        # QualityEvaluator active during metrics computation
        (1090, 830, 930, "#FFFFFF"),
        # GeminiAuditor active during AI audit
        (1290, 1020, 1400, "#F1F5F9"),
        # External API active during requests
        (1500, 1100, 1160, "#FFFFFF"),
        (1500, 1260, 1320, "#FFFFFF")
    ]
    
    for cx, sy, ey, bg in activations:
        draw.rectangle([cx - 7, sy, cx + 7, ey], fill=bg, outline="#0F172A", width=2)
        
    # -------------------------------------------------------------
    # 3. MESSAGES (SYNCHRONOUS, ASYNCHRONOUS, RETURN, SELF-CALL)
    # -------------------------------------------------------------
    
    # Msg 1: User -> UI (Synchronous)
    y1 = 230
    draw.line([(110, y1), (303, y1)], fill="#0F172A", width=2)
    draw_arrow(draw, (290, y1), (303, y1), color="#0F172A", width=2)
    draw.text((125, y1 - 18), "1: uploadDataset(file, numTopics, apiKey)", font=get_font(10, bold=True), fill="#0F172A")
    
    # Msg 2: UI -> Ctrl (Synchronous)
    y2 = 290
    draw.line([(317, y2), (513, y2)], fill="#0F172A", width=2)
    draw_arrow(draw, (500, y2), (513, y2), color="#0F172A", width=2)
    draw.text((328, y2 - 18), "2: initiateAnalysis(file, numTopics, apiKey)", font=get_font(10, bold=True), fill="#0F172A")
    
    # Msg 3: Ctrl -> DM (Synchronous)
    y3 = 340
    draw.line([(527, y3), (703, y3)], fill="#0F172A", width=2)
    draw_arrow(draw, (690, y3), (703, y3), color="#0F172A", width=2)
    draw.text((540, y3 - 18), "3: loadAndValidateCSV(file)", font=get_font(10), fill="#0F172A")
    
    # Msg 4: DM --> Ctrl (Return)
    y4 = 420
    draw_arrow(draw, (703, y4), (527, y4), color="#334155", width=2, dashed=True)
    draw.text((560, y4 - 18), "4: rawDataFrame", font=get_font(10, italic=True), fill="#475569")
    
    # Msg 5: Ctrl -> NLP (Synchronous)
    y5 = 470
    draw.line([(527, y5), (893, y5)], fill="#0F172A", width=2)
    draw_arrow(draw, (880, y5), (893, y5), color="#0F172A", width=2)
    draw.text((540, y5 - 18), "5: processTopicModeling(rawDataFrame, k)", font=get_font(10, bold=True), fill="#0F172A")
    
    # NLP Self-Calls
    draw_self_call(draw, 900, 520, "cleanText(preserveSlang=True)")
    draw_self_call(draw, 900, 580, "fitTransformTFIDF(ngram_range=(1,2))")
    draw_self_call(draw, 900, 640, "decomposeNMF(V ≈ W × H)")
    
    # Msg 6: NLP --> Ctrl (Return)
    y6 = 720
    draw_arrow(draw, (893, y6), (527, y6), color="#334155", width=2, dashed=True)
    draw.text((560, y6 - 18), "6: topicData, tfidfMatrix, dominantTopics", font=get_font(10, italic=True), fill="#475569")
    
    # -------------------------------------------------------------
    # 4. COMBINED FRAGMENT: PAR (PARALLEL EXECUTION)
    # -------------------------------------------------------------
    par_box = [460, 765, 1560, 1435]
    draw_combined_fragment(
        draw, par_box, op_text="par",
        condition_labels=[
            ("Thread 1: Evaluasi Kinerja Ilmiah (Silhouette & Frobenius Loss)", (475, 792)),
            ("Thread 2: Audit POV Bisnis via Google Gemini Multi-Threading", (475, 992))
        ],
        divider_ys=[975]
    )
    
    # --- Inside Thread 1 (Eval) ---
    # Msg 7a: Ctrl -> Eval
    y7a = 830
    draw.line([(527, y7a), (1083, y7a)], fill="#0F172A", width=2)
    draw_arrow(draw, (1070, y7a), (1083, y7a), color="#0F172A", width=2)
    draw.text((540, y7a - 18), "7a: computeSilhouetteAndInertia(X, labels)", font=get_font(10, bold=True), fill="#0F172A")
    
    # Msg 8a: Eval --> Ctrl (Return)
    y8a = 920
    draw_arrow(draw, (1083, y8a), (527, y8a), color="#334155", width=2, dashed=True)
    draw.text((560, y8a - 18), "8a: qualityMetrics (Silhouette, Frobenius Loss)", font=get_font(10, italic=True), fill="#334155")
    
    # --- Inside Thread 2 (Auditor) ---
    # Msg 7b: Ctrl -> Auditor
    y7b = 1020
    draw.line([(527, y7b), (1283, y7b)], fill="#0F172A", width=2)
    draw_arrow(draw, (1270, y7b), (1283, y7b), color="#0F172A", width=2)
    draw.text((540, y7b - 18), "7b: auditTopicPOV(topicData)", font=get_font(10, bold=True), fill="#0F172A")
    
    # Combined Fragment: ALT (Alternatives for Google Gemini API)
    alt_box = [1230, 1060, 1545, 1350]
    draw_combined_fragment(
        draw, alt_box, op_text="alt",
        condition_labels=[
            ("[Status 200 OK: Inferensi Normal]", (1240, 1085)),
            ("[Status 429: Rate Limit / Model Fallback]", (1240, 1205))
        ],
        divider_ys=[1195]
    )
    
    # Alt Branch 1: 200 OK
    y8b = 1110
    draw.line([(1297, y8b), (1493, y8b)], fill="#0F172A", width=2)
    draw_arrow(draw, (1480, y8b), (1493, y8b), color="#0F172A", width=2)
    draw.text((1308, y8b - 16), "8b: POST generateContent(prompt)", font=get_font(9), fill="#0F172A")
    
    y9b = 1160
    draw_arrow(draw, (1493, y9b), (1297, y9b), color="#334155", width=2, dashed=True)
    draw.text((1312, y9b - 16), "9b: structuredResponse (### Judul ### POV ###)", font=get_font(9, italic=True), fill="#334155")
    
    # Alt Branch 2: 429 Fallback
    draw_self_call(draw, 1290, 1225, "activateFallbackModel(gemini-3.5-flash)", color="#334155")
    
    y8c = 1275
    draw.line([(1297, y8c), (1493, y8c)], fill="#0F172A", width=2)
    draw_arrow(draw, (1480, y8c), (1493, y8c), color="#0F172A", width=2)
    draw.text((1308, y8c - 16), "8c: POST generateContent(fallbackPayload)", font=get_font(9), fill="#0F172A")
    
    y9c = 1320
    draw_arrow(draw, (1493, y9c), (1297, y9c), color="#334155", width=2, dashed=True)
    draw.text((1312, y9c - 16), "9c: structuredResponse", font=get_font(9, italic=True), fill="#334155")
    
    # Msg 10b: Auditor --> Ctrl
    y10b = 1395
    draw_arrow(draw, (1283, y10b), (527, y10b), color="#334155", width=2, dashed=True)
    draw.text((560, y10b - 18), "10b: topicInsights (parsed Title, POV, Context, Action)", font=get_font(10, italic=True), fill="#334155")
    
    # -------------------------------------------------------------
    # 5. POST-PARALLEL SYNCHRONIZATION & UI RENDER
    # -------------------------------------------------------------
    # Ctrl Self-Call: Compile & Save
    draw_self_call(draw, 520, 1465, "compileAnalysisReport() & exportToCSV('hasil_analisis/')")
    
    # Msg 11: Ctrl --> UI
    y11 = 1550
    draw_arrow(draw, (513, y11), (317, y11), color="#334155", width=2, dashed=True)
    draw.text((330, y11 - 18), "11: renderDashboard(report)", font=get_font(10, bold=True), fill="#0F172A")
    
    # Msg 12: UI --> User
    y12 = 1630
    draw_arrow(draw, (303, y12), (110, y12), color="#334155", width=2, dashed=True)
    draw.text((125, y12 - 18), "12: displayDashboardAndTopics()", font=get_font(10, bold=True), fill="#0F172A")
    
    # Save Image
    out_docs = os.path.join(DOCS_DIR, "sequence_diagram.png")
    out_art = os.path.join(ARTIFACTS_DIR, "sequence_diagram.png")
    img.save(out_docs, dpi=(300, 300))
    img.save(out_art, dpi=(300, 300))
    print("Saved Sequence Diagram to:", out_docs)

if __name__ == "__main__":
    generate_activity_diagram()
    generate_use_case_diagram()
    generate_class_diagram()
    generate_sequence_diagram()
