"""
Skrip untuk menghasilkan screenshot output terminal dari mode demo recommender.py
serta menyusun naskah laporan akademik Tugas Besar 2 Sub CLO 12.2.1 ke dalam file PDF
menggunakan ReportLab.
"""

import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

import recommender


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_mono_font(size=15):
    """Memuat font monospace untuk merender screenshot terminal."""
    candidates = [
        "/System/Library/Fonts/Menlo.ttc",
        "/Library/Fonts/Courier New.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def render_terminal_screenshot(command_text, output_text, out_path):
    """Merender output CLI menjadi gambar terminal bergaya macOS agar siap masuk laporan."""
    font = load_mono_font(size=14)
    lines = [f"$ {command_text}", ""] + output_text.rstrip().splitlines()

    # Hitung ukuran kanvas berdasarkan panjang baris
    line_height = 20
    pad_x = 24
    pad_top = 48
    pad_bottom = 24

    dummy_img = Image.new("RGB", (10, 10))
    dummy_draw = ImageDraw.Draw(dummy_img)
    max_w = max(dummy_draw.textlength(line, font=font) for line in lines)

    width = max(int(max_w) + pad_x * 2, 860)
    height = pad_top + len(lines) * line_height + pad_bottom

    img = Image.new("RGB", (width, height), color=(24, 28, 36))
    draw = ImageDraw.Draw(img)

    # Bar judul jendela terminal
    draw.rectangle([(0, 0), (width, 34)], fill=(38, 43, 54))
    draw.ellipse([(14, 11), (26, 23)], fill=(255, 95, 86))
    draw.ellipse([(34, 11), (46, 23)], fill=(255, 189, 46))
    draw.ellipse([(54, 11), (66, 23)], fill=(39, 201, 63))
    draw.text((width // 2 - 90, 9), "zsh - recommender.py", fill=(180, 188, 204), font=font)

    y = pad_top
    for idx, line in enumerate(lines):
        if idx == 0:
            color = (126, 231, 135)
        elif line.startswith("---") or line.startswith("[MODE DEMO"):
            color = (121, 192, 255)
        elif "Relaksasi" in line or "Tidak ada laptop" in line:
            color = (255, 211, 105)
        elif line.startswith(("1.", "2.", "3.")):
            color = (255, 166, 87)
        elif line.startswith("="):
            color = (139, 148, 158)
        else:
            color = (230, 237, 243)
        draw.text((pad_x, y), line, fill=color, font=font)
        y += line_height

    img.save(out_path)
    return out_path


def capture_demo_screenshots():
    """Menjalankan recommender.py --demo 1..3 dan menyimpan screenshot PNG."""
    paths = {}
    for code in ("1", "2", "3"):
        cmd = [sys.executable, os.path.join(BASE_DIR, "recommender.py"), "--demo", code]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        out_png = os.path.join(BASE_DIR, f"screenshot_demo{code}.png")
        render_terminal_screenshot(f"python recommender.py --demo {code}", res.stdout, out_png)
        paths[code] = out_png
    return paths


def add_page_number(canvas, doc):
    """Menambahkan header tipis dan nomor halaman pada setiap halaman (kecuali halaman judul)."""
    canvas.saveState()
    page_num = canvas.getPageNumber()
    if page_num > 1:
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(colors.HexColor("#4A5568"))
        canvas.drawString(2.0 * cm, A4[1] - 1.35 * cm, "Tugas Besar 2 Sub CLO 12.2.1 - Knowledge-Based Recommender System")
        canvas.line(2.0 * cm, A4[1] - 1.5 * cm, A4[0] - 2.0 * cm, A4[1] - 1.5 * cm)
        canvas.drawRightString(A4[0] - 2.0 * cm, 1.3 * cm, f"Halaman {page_num}")
    canvas.restoreState()


def make_table(data, col_widths, header_bg="#1A365D"):
    """Membuat objek Table ReportLab dengan gaya akademik yang rapi."""
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 1), (-1, -1), 8.2),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def scaled_image(path, max_width, max_height):
    """Memuat gambar ke ReportLab dengan menjaga rasio aspek agar pas halaman."""
    with Image.open(path) as im:
        w, h = im.size
    ratio = min(max_width / w, max_height / h)
    return RLImage(path, width=w * ratio, height=h * ratio)


def build_pdf_report(output_pdf="Laporan_Tugas_Besar_2_SubCLO_12.2.1.pdf"):
    """Menyusun seluruh naskah laporan menjadi dokumen PDF menggunakan ReportLab."""
    ontology_img = os.path.join(BASE_DIR, "ontology.png")
    if not os.path.exists(ontology_img):
        import generate_ontology
        generate_ontology.build_ontology_diagram(ontology_img)

    screenshots = capture_demo_screenshots()

    pdf_path = os.path.join(BASE_DIR, output_pdf)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
        title="Laporan Tugas Besar 2 Sub CLO 12.2.1 - Sistem Rekomendasi Laptop",
    )

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle(
        "JudulUtama", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=18,
        leading=23, textColor=colors.HexColor("#1A365D"), alignment=TA_CENTER, spaceAfter=8
    )
    s_subtitle = ParagraphStyle(
        "SubJudul", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=12,
        leading=16, textColor=colors.HexColor("#2B6CB0"), alignment=TA_CENTER, spaceAfter=18
    )
    s_h1 = ParagraphStyle(
        "Bab", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=13,
        leading=17, textColor=colors.HexColor("#1A365D"), spaceBefore=12, spaceAfter=6,
        keepWithNext=True,
    )
    s_h2 = ParagraphStyle(
        "SubBab", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.8,
        leading=14, textColor=colors.HexColor("#2C5282"), spaceBefore=8, spaceAfter=4,
        keepWithNext=True,
    )
    s_body = ParagraphStyle(
        "Isi", parent=styles["Normal"], fontName="Helvetica", fontSize=9.8,
        leading=14.5, alignment=TA_JUSTIFY, spaceAfter=6, textColor=colors.HexColor("#1A202C")
    )
    s_bullet = ParagraphStyle(
        "Bullet", parent=s_body, leftIndent=14, firstLineIndent=-8, spaceAfter=3.5
    )
    s_code = ParagraphStyle(
        "Rumus", parent=styles["Normal"], fontName="Courier", fontSize=8.7,
        leading=12.5, backColor=colors.HexColor("#EDF2F7"), borderPadding=6,
        leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=8, textColor=colors.HexColor("#1A202C")
    )
    s_caption = ParagraphStyle(
        "Caption", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=8.5,
        leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#4A5568"), spaceBefore=3, spaceAfter=8
    )
    s_cell = ParagraphStyle(
        "Cell", parent=styles["Normal"], fontName="Helvetica", fontSize=8.0, leading=10.5
    )

    story = []

    # ==========================================================================
    # HALAMAN IDENTITAS & RINGKASAN
    # ==========================================================================
    story.append(Spacer(1, 1.0 * cm))
    story.append(Paragraph("LAPORAN TUGAS BESAR 2 SUB CLO 12.2.1", s_title))
    story.append(Paragraph("Implementasi Knowledge-Based Recommender System<br/>untuk Rekomendasi Pemilihan Laptop", s_subtitle))
    story.append(Paragraph("Mata Kuliah: Sistem Rekomendasi", ParagraphStyle(
        "CenterNote", parent=s_body, alignment=TA_CENTER, fontName="Helvetica-Bold", fontSize=10.5
    )))
    story.append(Spacer(1, 0.5 * cm))

    info_data = [
        ["Nama Kelompok", "[Isi Nama Kelompok]"],
        ["Link Source Code", "https://github.com/yuizhi23/tubes2-sistem-rekomendasi-laptop"],
        ["Bahasa Pemrograman", "Python 3 (tanpa library eksternal, antarmuka CLI)"],
        ["File Utama", "recommender.py"],
    ]
    info_tbl = Table(info_data, colWidths=[4.8 * cm, 12.2 * cm])
    info_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EBF8FF")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.2),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#90CDF4")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(info_tbl)
    story.append(Spacer(1, 0.5 * cm))

    story.append(Paragraph("Anggota Kelompok", s_h2))
    anggota_data = [
        ["No", "Nama Lengkap", "NIM"],
        ["1", "Yukie Ramadhani Kiyoshi", "103012300093"],
        ["2", "Sri Dewi Septiani Nur", "103012300360"],
        ["3", "Kayla Ulfiyah Haurani", "103012300490"],
        ["4", "Farha Amirah Hasibuan", "103012330345"],
    ]
    story.append(make_table(anggota_data, [1.5 * cm, 10.5 * cm, 5.0 * cm]))
    story.append(Spacer(1, 0.6 * cm))

    story.append(Paragraph(
        "<b>Ringkasan Eksekutif:</b> Dokumen ini memaparkan perancangan dan implementasi sistem rekomendasi "
        "laptop menggunakan pendekatan <i>knowledge-based recommender system</i> (hibrida ontologi dan rule IF-THEN). "
        "Sistem menyaring 20 kandidat laptop berdasarkan batasan keras (<i>hard constraints</i>) kebutuhan pengguna, "
        "anggaran, mobilitas, dan merek, lalu melakukan pemeringkatan menggunakan <i>Multi-Attribute Utility Theory</i> "
        "(MAUT) pada skala 0-100. Apabila tidak ada produk yang memenuhi syarat, mekanisme <i>constraint relaxation</i> "
        "melepas filter merek dan menaikkan anggaran sebesar 15% hingga maksimal tiga kali, disertai penjelasan "
        "transparan pada setiap rekomendasi.",
        s_body
    ))
    story.append(PageBreak())

    # ==========================================================================
    # BAB 1. PENDAHULUAN
    # ==========================================================================
    story.append(Paragraph("1. Pendahuluan", s_h1))
    story.append(Paragraph(
        "Pemilihan laptop merupakan keputusan pembelian dengan keterlibatan tinggi (<i>high-involvement product</i>) "
        "yang jarang dilakukan berulang kali oleh pengguna yang sama dalam waktu singkat. Akibatnya, pendekatan "
        "konvensional seperti <i>collaborative filtering</i> sering menghadapi masalah <i>cold-start</i> dan kelangkaan "
        "data interaksi (<i>sparsity</i>). Selain itu, pengguna memiliki kebutuhan spesifik yang bersifat fungsional "
        "serta batasan anggaran yang ketat, misalnya mahasiswa yang membutuhkan perangkat ringan dan terjangkau, "
        "atau kreator video yang wajib memiliki GPU terdedikasi (<i>dedicated GPU</i>) dan kapasitas RAM besar.",
        s_body
    ))
    story.append(Paragraph(
        "Pendekatan <b>knowledge-based recommender system</b> sangat cocok untuk domain rekomendasi laptop karena "
        "tiga alasan utama:",
        s_body
    ))
    story.append(Paragraph(
        "• <b>Bebas masalah cold-start:</b> Rekomendasi diturunkan langsung dari pengetahuan domain (hubungan antara "
        "skenario penggunaan dan spesifikasi teknis) tanpa membutuhkan riwayat rating pengguna lain.", s_bullet
    ))
    story.append(Paragraph(
        "• <b>Kepatuhan terhadap batasan eksplisit (constraint-based):</b> Anggaran maksimum, kebutuhan komputasi, "
        "dan mobilitas dapat dimodelkan secara pasti sebagai batasan keras sehingga produk yang tidak layak langsung tereliminasi.", s_bullet
    ))
    story.append(Paragraph(
        "• <b>Transparansi dan kemampuan menjelaskan (explainability):</b> Sistem dapat menjabarkan alasan mengapa suatu "
        "laptop direkomendasikan berdasarkan rule yang terpenuhi dan relevansinya terhadap kelas ontologi.", s_bullet
    ))

    # ==========================================================================
    # BAB 2. DOMAIN PRODUK
    # ==========================================================================
    story.append(Paragraph("2. Domain Produk dan Basis Data Laptop", s_h1))
    story.append(Paragraph(
        "Domain produk yang dibangun adalah rekomendasi laptop di pasar Indonesia dengan harga berkisar antara "
        "Rp6,8 juta hingga Rp32,0 juta. Basis data internal sistem memuat <b>20 unit laptop</b> dari tujuh merek "
        "(Lenovo, Asus, Acer, HP, Dell, MSI, dan Apple). Setiap unit direpresentasikan menggunakan delapan atribut "
        "teknis dan komersial: <b>Merek</b>, <b>Harga</b> (juta Rupiah), <b>Tier CPU</b> (skala 1-5), <b>RAM</b> (GB), "
        "<b>SSD</b> (GB), <b>Tier GPU</b> (skala 0-5, dengan 0 menandakan <i>integrated GPU</i>), <b>Berat</b> (kg), "
        "dan <b>Daya Tahan Baterai</b> (jam).",
        s_body
    ))

    laptop_rows = [["No", "Nama Laptop", "Merek", "Harga", "CPU", "RAM", "SSD", "GPU", "Berat", "Baterai"]]
    for idx, l in enumerate(recommender.LAPTOPS, 1):
        laptop_rows.append([
            str(idx),
            Paragraph(l["nama"], s_cell),
            l["merek"],
            f"Rp{l['harga']:.1f} jt",
            f"T{l['cpu']}",
            f"{l['ram']}GB",
            f"{l['ssd']}GB",
            f"T{l['gpu']}",
            f"{l['berat']}kg",
            f"{l['baterai']}j",
        ])
    story.append(make_table(
        laptop_rows,
        [0.8*cm, 4.1*cm, 1.6*cm, 2.0*cm, 1.1*cm, 1.4*cm, 1.6*cm, 1.1*cm, 1.6*cm, 1.7*cm],
    ))
    story.append(Paragraph("Tabel 1. Basis data 20 laptop beserta atribut spesifikasi dan harga.", s_caption))

    # ==========================================================================
    # BAB 3. REPRESENTASI PENGETAHUAN
    # ==========================================================================
    story.append(Paragraph("3. Representasi Pengetahuan", s_h1))
    story.append(Paragraph(
        "Sistem memadukan dua bentuk representasi pengetahuan yang saling melengkapi: (1) <b>Ontologi</b> dalam bentuk "
        "daftar <i>triple</i> (subjek, relasi, objek) untuk memodelkan taksonomi dan relasi semantik domain, serta "
        "(2) <b>Rule IF-THEN</b> untuk menyaring kandidat berdasarkan batasan keras.",
        s_body
    ))

    story.append(Paragraph("3.1 Ontologi Domain Laptop", s_h2))
    story.append(Paragraph(
        "Ontologi memiliki hierarki kelas <i>Produk &gt; Laptop &gt; {LaptopGaming, LaptopProgrammer, LaptopKreator, "
        "LaptopKerja, LaptopPelajar}</i> dengan empat jenis relasi: <b>subClassOf</b>, <b>cocokDengan</b>, "
        "<b>membutuhkan</b>, dan <b>memilikiAtribut</b>. Gambar 1 menampilkan visualisasi graf ontologi tersebut, "
        "sedangkan Tabel 2 merinci seluruh 27 <i>triple</i> yang disimpan dalam kode program.",
        s_body
    ))
    story.append(scaled_image(ontology_img, 16.8 * cm, 10.6 * cm))
    story.append(Paragraph("Gambar 1. Diagram ontologi sistem rekomendasi laptop (dihasilkan oleh matplotlib).", s_caption))

    triple_rows = [["No", "Subjek", "Relasi", "Objek"]]
    for idx, (s, r, o) in enumerate(recommender.ONTOLOGY, 1):
        triple_rows.append([str(idx), s, r, o])
    story.append(make_table(triple_rows, [1.2 * cm, 5.2 * cm, 4.8 * cm, 5.8 * cm]))
    story.append(Paragraph("Tabel 2. Daftar lengkap 27 triple ontologi (subjek, relasi, objek).", s_caption))

    story.append(Paragraph("3.2 Basis Rule (IF-THEN Hard Constraints)", s_h2))
    story.append(Paragraph(
        "Setiap kebutuhan utama memiliki satu rule minimum spesifikasi (R1-R5), ditambah rule mobilitas tinggi (R6) "
        "bila pengguna sering membawa laptop, dan rule batas anggaran (R7). Kandidat yang melanggar salah satu rule "
        "aktif langsung dieliminasi pada tahap penyaringan.",
        s_body
    ))
    rule_rows = [
        ["ID", "Kategori", "Definisi Rule IF-THEN"],
        ["R1", "Gaming", Paragraph(recommender.USE_CASE_RULES["Gaming"]["teks"], s_cell)],
        ["R2", "Programming", Paragraph(recommender.USE_CASE_RULES["Programming"]["teks"], s_cell)],
        ["R3", "DesainVideo", Paragraph(recommender.USE_CASE_RULES["DesainVideo"]["teks"], s_cell)],
        ["R4", "Kantor", Paragraph(recommender.USE_CASE_RULES["Kantor"]["teks"], s_cell)],
        ["R5", "Pelajar", Paragraph(recommender.USE_CASE_RULES["Pelajar"]["teks"], s_cell)],
        ["R6", "Mobilitas Tinggi", Paragraph(recommender.MOBILITY_RULE["teks"], s_cell)],
        ["R7", "Anggaran", Paragraph("IF anggaran=X THEN Harga <= X", s_cell)],
    ]
    story.append(make_table(rule_rows, [1.3 * cm, 3.5 * cm, 12.2 * cm]))
    story.append(Paragraph("Tabel 3. Daftar rule IF-THEN yang digunakan pada mesin inferensi.", s_caption))

    story.append(Paragraph("3.3 Rumus Skor Utilitas (Multi-Attribute Utility Theory)", s_h2))
    story.append(Paragraph(
        "Kandidat laptop yang lolos tahap penyaringan rule diperingkatkan menggunakan metode "
        "<i>Multi-Attribute Utility Theory</i> (MAUT) pada rentang skor 0 hingga 100:",
        s_body
    ))
    story.append(Paragraph(
        "U(l, k) = 100 * SUM<sub>a in A<sub>k</sub></sub> [ w<sub>k,a</sub> * norm(l, a, B<sub>aktif</sub>) ]<br/>"
        "Normalisasi atribut ke rentang [0, 1]:<br/>"
        "  - norm(cpu)     = min(cpu / 5.0, 1.0)         | norm(gpu)     = min(gpu / 5.0, 1.0)<br/>"
        "  - norm(ram)     = min(ram / 32.0, 1.0)        | norm(ssd)     = min(ssd / 1024.0, 1.0)<br/>"
        "  - norm(baterai) = min(baterai / 18.0, 1.0)<br/>"
        "  - norm(berat)   = max(0.0, min(1.0, (2.6 - berat) / 1.4))<br/>"
        "  - norm(harga)   = max(0.0, 1.0 - (harga / B<sub>aktif</sub>))",
        s_code
    ))
    story.append(Paragraph(
        "Atribut harga dan berat bersifat <i>cost</i> (semakin murah dan semakin ringan nilainya semakin tinggi). "
        "Tabel 4 menunjukkan matriks bobot <i>w<sub>k,a</sub></i> untuk kelima kategori kebutuhan (jumlah tiap baris = 1,00).",
        s_body
    ))
    w_rows = [["Kebutuhan", "GPU", "CPU", "RAM", "SSD", "Harga", "Baterai", "Berat", "Total"]]
    for keb, w in recommender.WEIGHTS.items():
        w_rows.append([
            keb,
            f"{w.get('gpu', 0):.2f}",
            f"{w.get('cpu', 0):.2f}",
            f"{w.get('ram', 0):.2f}",
            f"{w.get('ssd', 0):.2f}",
            f"{w.get('harga', 0):.2f}",
            f"{w.get('baterai', 0):.2f}",
            f"{w.get('berat', 0):.2f}",
            f"{sum(w.values()):.2f}",
        ])
    story.append(make_table(w_rows, [3.0 * cm] + [1.75 * cm] * 8))
    story.append(Paragraph("Tabel 4. Bobot atribut MAUT per skenario kebutuhan.", s_caption))

    # ==========================================================================
    # BAB 4. MEKANISME INTERAKSI DAN ALUR SISTEM
    # ==========================================================================
    story.append(Paragraph("4. Mekanisme Interaksi dan Alur Sistem", s_h1))
    story.append(Paragraph(
        "Sistem menerapkan mekanisme interaksi <i>conversational constraint-based</i> melalui antarmuka baris perintah "
        "(CLI). Alur kerja lengkap mulai dari masukan pengguna hingga penyajian rekomendasi berjalan dalam lima tahap:",
        s_body
    ))
    steps_desc = [
        "<b>1. Akuisisi Preferensi (Conversational Input):</b> Sistem menampilkan lima kategori kebutuhan beserta kelas "
        "ontologi dan fokus spesifikasinya, lalu menanyakan kebutuhan utama (1-5), anggaran maksimum (juta Rp), "
        "kebutuhan mobilitas tinggi (y/n), serta merek favorit yang bersifat opsional.",
        "<b>2. Pemetaan Ontologi &amp; Aktivasi Rule:</b> Berdasarkan kebutuhan yang dipilih, sistem memetakan kelas "
        "target melalui relasi <i>cocokDengan</i> dan mengaktifkan rule R1-R5 yang sesuai, ditambah R6 (jika mobilitas "
        "tinggi = y) dan R7 (batas harga &lt;= anggaran).",
        "<b>3. Penyaringan Kandidat:</b> Fungsi <i>terapkan_rule()</i> mengevaluasi seluruh 20 laptop terhadap rule aktif "
        "serta preferensi merek. Hanya laptop yang memenuhi seluruh kondisi logika yang lolos.",
        "<b>4. Constraint Relaxation (Penanganan Hasil Kosong):</b> Jika himpunan kandidat kosong, sistem terlebih "
        "dahulu melepas filter merek favorit (jika diisi) dan memberi tahu pengguna. Apabila masih kosong, anggaran "
        "dinaikkan sebesar 15% secara bertahap maksimal hingga 3 kali iterasi sambil mencatat setiap langkah relaksasi.",
        "<b>5. Pemeringkatan MAUT &amp; Penjelasan:</b> Kandidat tersaring dihitung skor utilitasnya (0-100), diurutkan "
        "menurun, lalu diambil Top 3 rekomendasi beserta daftar rule yang terpenuhi, kesesuaian kelas ontologi, "
        "dan keunggulan spesifikasi.",
    ]
    for item in steps_desc:
        story.append(Paragraph(item, s_bullet))

    # ==========================================================================
    # BAB 5. IMPLEMENTASI DAN SCREENSHOT (TIGA SKENARIO UJI)
    # ==========================================================================
    story.append(Paragraph("5. Implementasi dan Hasil Pengujian (Tiga Skenario)", s_h1))
    story.append(Paragraph(
        "Program diimplementasikan dalam satu file <b>recommender.py</b> tanpa dependensi eksternal dan dilengkapi flag "
        "<i>--demo 1</i>, <i>--demo 2</i>, dan <i>--demo 3</i> untuk pengujian terstruktur. Berikut adalah tiga skenario "
        "uji beserta tangkapan layar eksekusi aktual.",
        s_body
    ))

    scenarios_info = [
        (
            "1",
            "Skenario 1: Kebutuhan Gaming (Tanpa Constraint Relaxation)",
            "Pengguna memilih kebutuhan <b>Gaming (1)</b> dengan anggaran <b>Rp20 juta</b>, mobilitas tinggi <b>tidak (n)</b>, "
            "dan merek <b>bebas</b>. Rule yang aktif adalah <b>R1</b> (GPU&gt;=3 AND RAM&gt;=16GB) dan <b>R7</b> "
            "(Harga&lt;=20.0 jt). Sistem menemukan beberapa kandidat yang langsung lolos sehingga tidak memicu relaksasi. "
            "Peringkat teratas diraih oleh <b>MSI Katana 15</b> (skor 58.5/100) karena unggul di GPU Tier 4, CPU Tier 4, "
            "dan SSD 1024GB, diikuti <b>HP Victus 16</b> (52.9/100) dan <b>Acer Nitro V15</b> (51.9/100).",
        ),
        (
            "2",
            "Skenario 2: Kebutuhan Pelajar dengan Mobilitas Tinggi (Tanpa Relaxation)",
            "Pengguna memilih kebutuhan <b>Pelajar (5)</b> dengan anggaran ketat <b>Rp9 juta</b>, mobilitas tinggi <b>ya (y)</b>, "
            "dan merek <b>bebas</b>. Dua rule spesifikasi aktif bersamaan, yakni <b>R5</b> (RAM&gt;=8GB AND Berat&lt;=1.7kg) "
            "dan <b>R6</b> (Berat&lt;=1.6kg AND Baterai&gt;=8jam), bersama <b>R7</b> (Harga&lt;=9.0 jt). Karena bobot kategori "
            "Pelajar memprioritaskan harga (0.40) dan portabilitas (0.25), <b>Lenovo IdeaPad Slim 3</b> (41.8/100, Rp6.8 jt) "
            "menempati posisi pertama, diikuti tipis oleh <b>Asus Vivobook 14</b> (41.6/100) dan <b>HP 14s Ryzen 5</b> (38.3/100).",
        ),
        (
            "3",
            "Skenario 3: Desain Video dengan Anggaran Ketat & Merek Spesifik (Memicu Constraint Relaxation)",
            "Pengguna memilih kebutuhan <b>DesainVideo (3)</b> dengan anggaran <b>Rp12 juta</b>, mobilitas tinggi <b>tidak (n)</b>, "
            "dan merek favorit <b>Asus</b>. Rule <b>R3</b> mensyaratkan GPU&gt;=2, RAM&gt;=16GB, dan SSD&gt;=512GB. Pada iterasi awal, "
            "tidak ada laptop Asus di bawah Rp12.0 jt yang memenuhi R3 (Asus termurah yang memenuhi R3 adalah Asus TUF Gaming F15 "
            "seharga Rp14.5 jt). Sistem menjalankan <b>Relaksasi 1</b> dengan melepas filter merek, namun masih kosong pada "
            "Rp12.0 jt. Sistem lalu menjalankan <b>Relaksasi anggaran ke-1</b> (+15% menjadi <b>Rp13.8 jt</b>) sehingga "
            "<b>Acer Nitro V15</b> (Rp13.0 jt, skor 50.4/100) berhasil direkomendasikan.",
        ),
    ]

    for code, title_s, desc_s in scenarios_info:
        block = [
            Paragraph(f"5.{code} {title_s}", s_h2),
            Paragraph(desc_s, s_body),
            scaled_image(screenshots[code], 16.8 * cm, 10.5 * cm),
            Paragraph(f"Gambar {int(code) + 1}. Tangkapan layar output CLI untuk python recommender.py --demo {code}.", s_caption),
        ]
        story.append(KeepTogether(block))

    # ==========================================================================
    # BAB 6. KESIMPULAN
    # ==========================================================================
    story.append(Paragraph("6. Kesimpulan", s_h1))
    story.append(Paragraph(
        "Sistem rekomendasi laptop berbasis pengetahuan (<i>knowledge-based recommender system</i>) berhasil dirancang "
        "dan diimplementasikan menggunakan Python 3 murni dengan memadukan ontologi <i>triple</i> dan rule IF-THEN, "
        "penilaian utilitas MAUT, serta mekanisme <i>constraint relaxation</i>. Hasil pengujian pada tiga skenario "
        "menunjukkan bahwa sistem mampu menyaring produk secara akurat, mengurutkan kandidat sesuai prioritas bobot "
        "masing-masing skenario penggunaan, serta memberikan alternatif realistis saat batasan awal terlalu ketat.",
        s_body
    ))

    story.append(Paragraph("6.1 Kelebihan Sistem", s_h2))
    for teks in [
        "• <b>Tidak bergantung pada data historis pengguna:</b> Langsung bekerja sejak awal (bebas <i>cold-start</i>).",
        "• <b>Transparan dan mudah diaudit:</b> Setiap rekomendasi disertai daftar rule terpenuhi, kelas ontologi, dan keunggulan spesifikasi.",
        "• <b>Adaptif terhadap batasan ketat:</b> Mekanisme <i>constraint relaxation</i> mencegah jalan buntu (<i>dead-end</i>) bagi pengguna.",
        "• <b>Ringan dan portabel:</b> Berjalan pada Python 3 standar tanpa dependensi eksternal.",
    ]:
        story.append(Paragraph(teks, s_bullet))

    story.append(Paragraph("6.2 Keterbatasan Sistem", s_h2))
    for teks in [
        "• <b>Skala basis data statis:</b> Data 20 laptop dan rule masih ditulis statis di dalam kode (<i>hardcoded</i>).",
        "• <b>Belum adaptif terhadap preferensi jangka panjang:</b> Sistem belum mempelajari preferensi implisit pengguna dari sesi sebelumnya.",
        "• <b>Granularitas atribut terbatas:</b> Atribut seperti jenis layar (IPS/OLED), bobot adaptor, atau generasi prosesor spesifik belum dimodelkan.",
    ]:
        story.append(Paragraph(teks, s_bullet))

    story.append(Paragraph("6.3 Pengembangan Lanjutan", s_h2))
    for teks in [
        "• Integrasi penyimpanan eksternal (JSON/SQLite atau OWL/RDF menggunakan RDFLib) agar katalog laptop dapat diperbarui dinamis.",
        "• Penambahan mekanisme <i>critiquing</i> interaktif (misalnya \"tampilkan yang lebih murah\" atau \"prioritaskan layar lebih besar\").",
        "• Pengembangan antarmuka web/GUI serta pendekatan <i>hybrid</i> dengan ulasan pengguna untuk memperkaya skor kualitas.",
    ]:
        story.append(Paragraph(teks, s_bullet))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f"Laporan PDF berhasil dibuat: {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    build_pdf_report()
