# Sistem Rekomendasi Laptop Berbasis Pengetahuan (Knowledge-Based Recommender System)

**Tugas Besar 2 Sub CLO 12.2.1** — Mata Kuliah Sistem Rekomendasi

## Anggota Kelompok
1. Yukie Ramadhani Kiyoshi (`103012300093`)
2. Sri Dewi Septiani Nur (`103012300360`)
3. Kayla Ulfiyah Haurani (`103012300490`)
4. Farha Amirah Hasibuan (`103012330345`)

## Deskripsi Singkat
Sistem rekomendasi pemilihan laptop berbasis pengetahuan (*knowledge-based*) menggunakan kombinasi:
- **Ontologi** (daftar *triple* subjek-relasi-objek dengan relasi `subClassOf`, `cocokDengan`, `membutuhkan`, dan `memilikiAtribut`)
- **Rule IF-THEN** (*hard constraint* untuk kebutuhan penggunaan, mobilitas tinggi, dan batas anggaran)
- **MAUT (Multi-Attribute Utility Theory)** untuk pemeringkatan skor utilitas `0–100`
- **Constraint Relaxation** (melepas filter merek, lalu menaikkan anggaran 15% hingga maksimal 3 kali jika tidak ada kandidat yang memenuhi syarat)

## Struktur File
- `recommender.py` — Program utama CLI (*pure* Python 3, tanpa *library* eksternal)
- `generate_ontology.py` — Skrip `matplotlib` untuk menggambar diagram ontologi (`ontology.png`)
- `generate_report.py` — Skrip `reportlab` + `Pillow` untuk menangkap screenshot demo dan menyusun laporan PDF
- `ontology.png` — Diagram ontologi domain rekomendasi laptop
- `screenshot_demo1.png`, `screenshot_demo2.png`, `screenshot_demo3.png` — Tangkapan layar output skenario uji
- `Laporan_Tugas_Besar_2_SubCLO_12.2.1.pdf` — Dokumen laporan akademik lengkap

## Cara Menjalankan

### 1. Menjalankan Sistem Rekomendasi (`recommender.py`)
Mode interaktif:
```bash
python3 recommender.py
```

Mode demo (3 skenario uji):
```bash
python3 recommender.py --demo 1
python3 recommender.py --demo 2
python3 recommender.py --demo 3
```

### 2. Membuat Ulang Diagram Ontologi (opsional, butuh `matplotlib`)
```bash
python3 generate_ontology.py
```

### 3. Membuat Ulang Laporan PDF (opsional, butuh `reportlab` dan `pillow`)
```bash
python3 generate_report.py
```
