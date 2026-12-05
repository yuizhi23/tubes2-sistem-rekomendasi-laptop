"""
Knowledge-Based Recommender System: Rekomendasi Laptop
Tugas Besar 2 Sub CLO 12.2.1 - Sistem Rekomendasi

Representasi Pengetahuan : Ontologi (triple subjek-relasi-objek) + Rule IF-THEN
Mekanisme Interaksi      : Conversational, Constraint-Based Filtering,
                           MAUT (Multi-Attribute Utility Theory), & Constraint Relaxation
Lingkungan               : Python 3 tanpa library eksternal (antarmuka CLI)
"""

import sys

# ==============================================================================
# 1. REPRESENTASI PENGETAHUAN: ONTOLOGI (List Triple Subjek-Relasi-Objek)
# ==============================================================================
ONTOLOGY = [
    # Hierarki kelas (subClassOf)
    ("Laptop", "subClassOf", "Produk"),
    ("LaptopGaming", "subClassOf", "Laptop"),
    ("LaptopProgrammer", "subClassOf", "Laptop"),
    ("LaptopKreator", "subClassOf", "Laptop"),
    ("LaptopKerja", "subClassOf", "Laptop"),
    ("LaptopPelajar", "subClassOf", "Laptop"),

    # Pemetaan kebutuhan pengguna ke kelas laptop (cocokDengan)
    ("Gaming", "cocokDengan", "LaptopGaming"),
    ("Programming", "cocokDengan", "LaptopProgrammer"),
    ("DesainVideo", "cocokDengan", "LaptopKreator"),
    ("Kantor", "cocokDengan", "LaptopKerja"),
    ("Pelajar", "cocokDengan", "LaptopPelajar"),

    # Kebutuhan teknis tiap skenario penggunaan (membutuhkan)
    ("Gaming", "membutuhkan", "GPU_Dedicated"),
    ("Gaming", "membutuhkan", "RAM_Besar"),
    ("Programming", "membutuhkan", "RAM_Besar"),
    ("Programming", "membutuhkan", "CPU_Kencang"),
    ("DesainVideo", "membutuhkan", "GPU_Dedicated"),
    ("DesainVideo", "membutuhkan", "SSD_Besar"),
    ("Kantor", "membutuhkan", "Baterai_Awet"),
    ("Pelajar", "membutuhkan", "Portabel"),

    # Atribut produk laptop (memilikiAtribut)
    ("Laptop", "memilikiAtribut", "Merek"),
    ("Laptop", "memilikiAtribut", "Harga"),
    ("Laptop", "memilikiAtribut", "CPU"),
    ("Laptop", "memilikiAtribut", "RAM"),
    ("Laptop", "memilikiAtribut", "SSD"),
    ("Laptop", "memilikiAtribut", "GPU"),
    ("Laptop", "memilikiAtribut", "Berat"),
    ("Laptop", "memilikiAtribut", "Baterai"),
]


def query_ontology(subjek=None, relasi=None, objek=None):
    """Mencari triple pada ontologi berdasarkan pola (subjek, relasi, objek)."""
    return [
        (s, r, o)
        for s, r, o in ONTOLOGY
        if (subjek is None or s == subjek)
        and (relasi is None or r == relasi)
        and (objek is None or o == objek)
    ]


# ==============================================================================
# 2. BASIS DATA PRODUK (20 Laptop)
# ==============================================================================
# harga   : juta Rupiah
# cpu/gpu : tier 1-5 (gpu=0 berarti integrated GPU / tanpa GPU dedicated)
# ram/ssd : GB
# berat   : kg
# baterai : jam pemakaian normal
LAPTOPS = [
    {"nama": "Lenovo IdeaPad Slim 3", "merek": "Lenovo", "harga": 6.8,  "cpu": 2, "ram": 8,  "ssd": 256,  "gpu": 0, "berat": 1.6,  "baterai": 8},
    {"nama": "Asus Vivobook 14",      "merek": "Asus",   "harga": 7.9,  "cpu": 2, "ram": 8,  "ssd": 512,  "gpu": 0, "berat": 1.4,  "baterai": 9},
    {"nama": "Acer Aspire 5",         "merek": "Acer",   "harga": 8.5,  "cpu": 2, "ram": 8,  "ssd": 512,  "gpu": 0, "berat": 1.7,  "baterai": 8},
    {"nama": "HP 14s Ryzen 5",        "merek": "HP",     "harga": 8.8,  "cpu": 3, "ram": 8,  "ssd": 512,  "gpu": 0, "berat": 1.47, "baterai": 9},
    {"nama": "Dell Inspiron 14",      "merek": "Dell",   "harga": 9.9,  "cpu": 3, "ram": 16, "ssd": 512,  "gpu": 0, "berat": 1.5,  "baterai": 9},
    {"nama": "HP Pavilion 14",        "merek": "HP",     "harga": 10.5, "cpu": 3, "ram": 16, "ssd": 512,  "gpu": 0, "berat": 1.4,  "baterai": 10},
    {"nama": "Acer Nitro V15",        "merek": "Acer",   "harga": 13.0, "cpu": 3, "ram": 16, "ssd": 512,  "gpu": 3, "berat": 2.1,  "baterai": 5},
    {"nama": "Lenovo ThinkPad E14",   "merek": "Lenovo", "harga": 13.5, "cpu": 3, "ram": 16, "ssd": 512,  "gpu": 0, "berat": 1.6,  "baterai": 10},
    {"nama": "Acer Swift Go 14",      "merek": "Acer",   "harga": 14.0, "cpu": 4, "ram": 16, "ssd": 512,  "gpu": 1, "berat": 1.3,  "baterai": 11},
    {"nama": "Asus TUF Gaming F15",   "merek": "Asus",   "harga": 14.5, "cpu": 3, "ram": 16, "ssd": 512,  "gpu": 3, "berat": 2.2,  "baterai": 6},
    {"nama": "Lenovo LOQ 15",         "merek": "Lenovo", "harga": 15.0, "cpu": 3, "ram": 16, "ssd": 512,  "gpu": 3, "berat": 2.4,  "baterai": 6},
    {"nama": "Asus Zenbook 14 OLED",  "merek": "Asus",   "harga": 15.5, "cpu": 4, "ram": 16, "ssd": 512,  "gpu": 1, "berat": 1.2,  "baterai": 12},
    {"nama": "HP Victus 16",          "merek": "HP",     "harga": 16.5, "cpu": 4, "ram": 16, "ssd": 512,  "gpu": 3, "berat": 2.3,  "baterai": 6},
    {"nama": "MacBook Air M2",        "merek": "Apple",  "harga": 17.5, "cpu": 4, "ram": 16, "ssd": 512,  "gpu": 1, "berat": 1.24, "baterai": 15},
    {"nama": "MSI Katana 15",         "merek": "MSI",    "harga": 19.5, "cpu": 4, "ram": 16, "ssd": 1024, "gpu": 4, "berat": 2.25, "baterai": 5},
    {"nama": "Lenovo Legion 5 Pro",   "merek": "Lenovo", "harga": 26.0, "cpu": 5, "ram": 32, "ssd": 1024, "gpu": 4, "berat": 2.5,  "baterai": 7},
    {"nama": "Asus ROG Strix G16",    "merek": "Asus",   "harga": 28.0, "cpu": 5, "ram": 32, "ssd": 1024, "gpu": 5, "berat": 2.5,  "baterai": 6},
    {"nama": "MacBook Pro 14 M3",     "merek": "Apple",  "harga": 29.0, "cpu": 5, "ram": 16, "ssd": 512,  "gpu": 3, "berat": 1.55, "baterai": 17},
    {"nama": "Dell XPS 15",           "merek": "Dell",   "harga": 30.0, "cpu": 5, "ram": 32, "ssd": 1024, "gpu": 3, "berat": 1.9,  "baterai": 10},
    {"nama": "Asus ProArt P16",       "merek": "Asus",   "harga": 32.0, "cpu": 5, "ram": 32, "ssd": 1024, "gpu": 4, "berat": 1.85, "baterai": 9},
]


# ==============================================================================
# 3. BASIS RULE (IF-THEN HARD CONSTRAINT) & BOBOT MAUT
# ==============================================================================
USE_CASE_RULES = {
    "Gaming": {
        "id": "R1",
        "cond": lambda l: l["gpu"] >= 3 and l["ram"] >= 16,
        "teks": "IF kebutuhan=Gaming THEN GPU>=3 AND RAM>=16GB",
    },
    "Programming": {
        "id": "R2",
        "cond": lambda l: l["ram"] >= 16 and l["cpu"] >= 3,
        "teks": "IF kebutuhan=Programming THEN RAM>=16GB AND CPU>=3",
    },
    "DesainVideo": {
        "id": "R3",
        "cond": lambda l: l["gpu"] >= 2 and l["ram"] >= 16 and l["ssd"] >= 512,
        "teks": "IF kebutuhan=DesainVideo THEN GPU>=2 AND RAM>=16GB AND SSD>=512GB",
    },
    "Kantor": {
        "id": "R4",
        "cond": lambda l: l["ram"] >= 8 and l["baterai"] >= 8,
        "teks": "IF kebutuhan=Kantor THEN RAM>=8GB AND Baterai>=8jam",
    },
    "Pelajar": {
        "id": "R5",
        "cond": lambda l: l["ram"] >= 8 and l["berat"] <= 1.7,
        "teks": "IF kebutuhan=Pelajar THEN RAM>=8GB AND Berat<=1.7kg",
    },
}

MOBILITY_RULE = {
    "id": "R6",
    "cond": lambda l: l["berat"] <= 1.6 and l["baterai"] >= 8,
    "teks": "IF mobilitas=Tinggi THEN Berat<=1.6kg AND Baterai>=8jam",
}

BUDGET_RULE_ID = "R7"

# Bobot atribut untuk Multi-Attribute Utility Theory (jumlah setiap baris = 1.00)
WEIGHTS = {
    "Gaming":      {"gpu": 0.40, "cpu": 0.20, "ram": 0.15, "harga": 0.15, "baterai": 0.05, "berat": 0.05},
    "Programming": {"cpu": 0.30, "ram": 0.30, "ssd": 0.10, "harga": 0.15, "baterai": 0.10, "berat": 0.05},
    "DesainVideo": {"gpu": 0.30, "cpu": 0.25, "ram": 0.20, "ssd": 0.10, "harga": 0.10, "berat": 0.05},
    "Kantor":      {"baterai": 0.30, "harga": 0.30, "berat": 0.20, "cpu": 0.10, "ram": 0.10},
    "Pelajar":     {"harga": 0.40, "berat": 0.25, "baterai": 0.20, "cpu": 0.10, "ram": 0.05},
}


def normalisasi(laptop, attr, budget):
    """Normalisasi nilai atribut laptop ke rentang [0, 1]."""
    if attr in ("cpu", "gpu"):
        return min(laptop[attr] / 5.0, 1.0)
    if attr == "ram":
        return min(laptop["ram"] / 32.0, 1.0)
    if attr == "ssd":
        return min(laptop["ssd"] / 1024.0, 1.0)
    if attr == "baterai":
        return min(laptop["baterai"] / 18.0, 1.0)
    if attr == "berat":
        return max(0.0, min(1.0, (2.6 - laptop["berat"]) / 1.4))
    if attr == "harga":
        if budget <= 0:
            return 0.0
        return max(0.0, 1.0 - (laptop["harga"] / budget))
    return 0.0


def hitung_utilitas(laptop, kebutuhan, budget):
    """Hitung skor utilitas MAUT (0-100) berdasarkan bobot kebutuhan."""
    bobot = WEIGHTS[kebutuhan]
    total = sum(bobot[attr] * normalisasi(laptop, attr, budget) for attr in bobot)
    return round(total * 100, 1)


# ==============================================================================
# 4. MESIN INFERENSI, CONSTRAINT RELAXATION, & PENJELASAN
# ==============================================================================
def terapkan_rule(kebutuhan, anggaran, mobilitas, merek=None):
    """Menyaring kandidat laptop berdasarkan rule IF-THEN dan batasan pengguna."""
    rules_aktif = [USE_CASE_RULES[kebutuhan]]
    if mobilitas:
        rules_aktif.append(MOBILITY_RULE)

    kandidat = []
    for laptop in LAPTOPS:
        # Rule R7: batas anggaran
        if laptop["harga"] > anggaran:
            continue
        # Filter preferensi merek (opsional)
        if merek and laptop["merek"].lower() != merek.lower():
            continue
        # Evaluasi rule kebutuhan & mobilitas
        if all(rule["cond"](laptop) for rule in rules_aktif):
            kandidat.append(laptop)

    return kandidat, rules_aktif


def rekomendasi(kebutuhan, anggaran, mobilitas=False, merek=None, top=3):
    """Menjalankan inferensi, constraint relaxation jika kosong, dan pemeringkatan."""
    log_relaksasi = []
    budget_aktif = anggaran
    merek_aktif = merek

    kandidat, rules_aktif = terapkan_rule(kebutuhan, budget_aktif, mobilitas, merek_aktif)

    # Langkah relaksasi 1: lepas filter merek jika tidak ada kandidat
    if not kandidat and merek_aktif:
        log_relaksasi.append(
            f"Tidak ada laptop merek '{merek_aktif}' yang memenuhi syarat dengan anggaran Rp{budget_aktif:.1f} jt."
        )
        merek_aktif = None
        log_relaksasi.append("  -> Relaksasi 1: filter merek dilepas.")
        kandidat, rules_aktif = terapkan_rule(kebutuhan, budget_aktif, mobilitas, merek_aktif)

    # Langkah relaksasi 2: naikkan anggaran 15% maksimal 3 kali
    percobaan_budget = 0
    while not kandidat and percobaan_budget < 3:
        percobaan_budget += 1
        log_relaksasi.append(
            f"Tidak ada laptop memenuhi syarat dengan anggaran Rp{budget_aktif:.1f} jt."
        )
        budget_aktif = round(budget_aktif * 1.15, 1)
        log_relaksasi.append(
            f"  -> Relaksasi anggaran ke-{percobaan_budget}: dinaikkan 15% menjadi Rp{budget_aktif:.1f} jt."
        )
        kandidat, rules_aktif = terapkan_rule(kebutuhan, budget_aktif, mobilitas, merek_aktif)

    # Hitung skor MAUT dan urutkan menurun
    hasil_skor = [
        (hitung_utilitas(laptop, kebutuhan, budget_aktif), laptop)
        for laptop in kandidat
    ]
    hasil_skor.sort(key=lambda item: (-item[0], item[1]["harga"]))

    return hasil_skor[:top], rules_aktif, log_relaksasi, budget_aktif


def buat_penjelasan(laptop, kebutuhan, rules_aktif, budget_aktif):
    """Menyusun alasan rekomendasi dari rule yang terpenuhi dan keunggulan spesifikasi."""
    rule_terpenuhi = [r["id"] for r in rules_aktif] + [BUDGET_RULE_ID]
    alasan = [f"memenuhi {', '.join(rule_terpenuhi)}"]

    kelas_cocok = query_ontology(subjek=kebutuhan, relasi="cocokDengan")
    if kelas_cocok:
        alasan.append(f"sesuai kelas {kelas_cocok[0][2]}")

    if laptop["gpu"] >= 3:
        alasan.append(f"GPU kuat (tier {laptop['gpu']})")
    elif laptop["gpu"] >= 1:
        alasan.append(f"GPU tier {laptop['gpu']}")
    if laptop["cpu"] >= 4:
        alasan.append(f"CPU kencang (tier {laptop['cpu']})")
    if laptop["ram"] >= 16:
        alasan.append(f"RAM lega {laptop['ram']}GB")
    if laptop["ssd"] >= 1024:
        alasan.append(f"SSD besar {laptop['ssd']}GB")
    if laptop["baterai"] >= 10:
        alasan.append(f"baterai awet {laptop['baterai']} jam")
    if laptop["berat"] <= 1.4:
        alasan.append(f"ringan {laptop['berat']}kg")
    if laptop["harga"] <= budget_aktif * 0.85:
        alasan.append(f"harga hemat Rp{laptop['harga']:.1f} jt")

    return ", ".join(alasan)


# ==============================================================================
# 5. ANTARMUKA CLI & MODE DEMO
# ==============================================================================
def baca_input(prompt, pilihan=None, default=None, skrip=None, case_insensitive=False):
    """Membaca input pengguna dari CLI atau dari daftar skrip demo."""
    while True:
        if skrip is not None:
            jawab = skrip.pop(0)
            print(f"{prompt} {jawab}")
        else:
            jawab = input(f"{prompt} ").strip()

        if not jawab and default is not None:
            return default
        if case_insensitive:
            jawab_cek = jawab.lower()
            if pilihan is None or jawab_cek in pilihan:
                return jawab_cek
        else:
            if pilihan is None or jawab in pilihan:
                return jawab
        print(f"  Input tidak valid. Pilihan yang tersedia: {', '.join(pilihan)}")


def baca_anggaran(prompt, skrip=None):
    """Membaca input angka anggaran (> 0) secara aman."""
    while True:
        teks = baca_input(prompt, skrip=skrip)
        try:
            nilai = float(teks)
            if nilai > 0:
                return nilai
            print("  Anggaran harus lebih besar dari 0.")
        except ValueError:
            print("  Masukkan angka yang valid (contoh: 15 atau 12.5).")


def jalankan_sesi(skrip=None):
    """Menjalankan satu sesi tanya-jawab rekomendasi laptop."""
    daftar_kebutuhan = list(USE_CASE_RULES.keys())

    print("=" * 68)
    print("  SISTEM REKOMENDASI LAPTOP (Knowledge-Based Recommender System)")
    print("=" * 68)
    print("Pilih kebutuhan utama:")
    for idx, item in enumerate(daftar_kebutuhan, 1):
        kelas = query_ontology(subjek=item, relasi="cocokDengan")[0][2]
        butuh = [o for _, _, o in query_ontology(subjek=item, relasi="membutuhkan")]
        print(f"  {idx}. {item:<12} -> kelas {kelas} (fokus: {', '.join(butuh)})")

    pilih = baca_input("Pilih kebutuhan (1-5):", [str(i) for i in range(1, 6)], skrip=skrip)
    kebutuhan = daftar_kebutuhan[int(pilih) - 1]
    anggaran = baca_anggaran("Anggaran maksimum (juta Rp):", skrip=skrip)
    mobilitas = baca_input(
        "Mobilitas tinggi / sering dibawa-bawa? (y/n):",
        ["y", "n"],
        skrip=skrip,
        case_insensitive=True,
    ) == "y"
    merek = baca_input("Merek favorit (Enter jika bebas):", default="", skrip=skrip) or None

    top_hasil, rules_aktif, log_relaksasi, budget_aktif = rekomendasi(
        kebutuhan, anggaran, mobilitas, merek
    )

    kelas_target = query_ontology(subjek=kebutuhan, relasi="cocokDengan")[0][2]
    parent_kelas = query_ontology(subjek=kelas_target, relasi="subClassOf")[0][2]

    print("\n--- Konteks Ontologi & Rule ---")
    print(f"  Ontologi : {kebutuhan} -[cocokDengan]-> {kelas_target} -[subClassOf]-> {parent_kelas}")
    for rule in rules_aktif:
        print(f"  [{rule['id']}] {rule['teks']}")
    print(f"  [{BUDGET_RULE_ID}] IF anggaran={anggaran:.1f} jt THEN Harga<={anggaran:.1f} jt")

    if log_relaksasi:
        print("\n--- Constraint Relaxation ---")
        for baris in log_relaksasi:
            print(f"  {baris}")

    if not top_hasil:
        print("\nMaaf, tidak ada laptop yang memenuhi kriteria meskipun setelah relaksasi 3x.")
        return

    print(f"\n--- Top {len(top_hasil)} Rekomendasi (anggaran efektif <= Rp{budget_aktif:.1f} jt) ---")
    for idx, (skor, laptop) in enumerate(top_hasil, 1):
        alasan = buat_penjelasan(laptop, kebutuhan, rules_aktif, budget_aktif)
        print(f"{idx}. {laptop['nama']} ({laptop['merek']}) - Skor Utilitas: {skor}/100")
        print(
            f"   Harga: Rp{laptop['harga']:.1f} jt | CPU: Tier {laptop['cpu']} | "
            f"RAM: {laptop['ram']}GB | SSD: {laptop['ssd']}GB | GPU: Tier {laptop['gpu']} | "
            f"Berat: {laptop['berat']}kg | Baterai: {laptop['baterai']} jam"
        )
        print(f"   Alasan: {alasan}")


DEMO_SCENARIOS = {
    "1": ["1", "20", "n", ""],      # Gaming, 20 jt, mobilitas rendah, merek bebas
    "2": ["5", "9", "y", ""],       # Pelajar, 9 jt, mobilitas tinggi, merek bebas
    "3": ["3", "12", "n", "Asus"],  # DesainVideo, 12 jt, mobilitas rendah, merek Asus (memicu relaksasi)
}


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--demo":
        kode_demo = sys.argv[2]
        if kode_demo not in DEMO_SCENARIOS:
            print(f"Kode demo '{kode_demo}' tidak dikenal. Gunakan: --demo 1, --demo 2, atau --demo 3.")
            sys.exit(1)
        print(f"[MODE DEMO {kode_demo}]")
        jalankan_sesi(list(DEMO_SCENARIOS[kode_demo]))
    elif len(sys.argv) == 1:
        try:
            jalankan_sesi()
        except (KeyboardInterrupt, EOFError):
            print("\nProgram dihentikan oleh pengguna.")
    else:
        print("Penggunaan:")
        print("  python recommender.py            -> mode interaktif")
        print("  python recommender.py --demo 1   -> mode demo skenario 1..3")
        sys.exit(1)


if __name__ == "__main__":
    main()
