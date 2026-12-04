# Kepuasan Mahasiswa Teknik terhadap Aplikasi Discord

Proyek Akhir *Project Based Learning*, mata kuliah Statistika (Kelompok 7, kelas D26).
Dosen: Ferdian Bangkit Wijaya, S.Stat., M.Si.

- **Anggota kelompok:** [isi nama dan NIM anggota]
- **Poster Instagram:** [isi link postingan]
- **Data:** survei Google Forms, 24-27 November 2026; 114 respons masuk, 100 dianalisis (diambil acak, seed = 123)
- **Perangkat:** Python [isi versi]; pandas [isi versi]; statsmodels [isi versi]

## Ringkasan penelitian

Discord banyak dipakai mahasiswa teknik untuk komunikasi dan kerja kelompok, tetapi kepuasan pemakaiannya belum banyak diukur. Penelitian ini menguji pengaruh empat faktor terhadap kepuasan mahasiswa serta mencari faktor yang paling dominan.

| Kode | Variabel | Pertanyaan di kuesioner |
|---|---|---|
| Y | Kepuasan keseluruhan | Seberapa puas kamu menggunakan Discord untuk berkomunikasi dan berkolaborasi dalam perkuliahan? |
| X1 | Pemenuhan kebutuhan | Sejauh mana Discord memenuhi kebutuhan komunikasi dan kerja kelompok kamu? |
| X2 | Keunggulan dibanding aplikasi lain | Dibandingkan aplikasi lain (WhatsApp, Telegram, Zoom, Google Meet), bagaimana pengalaman berkolaborasimu di Discord? |
| X3 | Manfaat yang dirasakan | Seberapa besar manfaat Discord yang kamu rasakan dalam menunjang kegiatanmu? |
| X4 | Kesesuaian dengan harapan | Sejauh ini, bagaimana pengalamanmu memakai Discord dibanding yang kamu harapkan sebelumnya? |

Skala ordinal 5 tingkat, skor 1 = paling rendah dan 5 = paling tinggi.

## Hasil utama (n = 100)

**Kualitas data.** Semua item valid (r terkoreksi = 0,48-0,60 > r tabel 0,197); Cronbach's α = 0,752. Outlier (aturan IQR): 1 nilai, tidak dibuang. Responden Informatika 74%, dan skor tidak berbeda nyata dengan prodi lain (p > 0,05).

**Gambaran kepuasan.** 42% responden menjawab sangat puas, 22% puas, 35% cukup puas, dan 1% kurang puas.

**Model regresi linear berganda** (variabel dependen: kepuasan keseluruhan)

| Variabel | B | SE | t | p |
|---|---|---|---|---|
| X1 Pemenuhan kebutuhan | 0,34 | 0,09 | 3,97 | < 0,001 |
| X2 Keunggulan dibanding aplikasi lain | 0,07 | 0,11 | 0,65 | 0,517 |
| X3 Manfaat yang dirasakan | 0,35 | 0,10 | 3,38 | 0,001 |
| X4 Kesesuaian dengan harapan | 0,14 | 0,11 | 1,31 | 0,192 |

*Catatan.* F(4, 95) = 15,02; p < 0,001; R² = 0,387; R² adj. = 0,362. Beta baku: X1 = 0,35; X3 = 0,30.

**Uji asumsi.** RESET (p = 0,420), Shapiro-Wilk (p = 0,559), dan Breusch-Pagan (p = 0,111) terpenuhi; VIF 1,19-1,42 (< 5). Breusch-Godfrey (p = 0,019) tidak terpenuhi; data survei bukan deret waktu, sehingga dicatat sebagai limitasi.

**Evaluasi model.** Data latih : uji = 80 : 20. RMSE data uji = 0,81 (tebakan rata-rata = 0,97); validasi silang 5-lipatan: RMSE = 0,74.

## Kesimpulan

Model signifikan secara simultan. Pemenuhan kebutuhan dan manfaat yang dirasakan berhubungan positif signifikan dengan kepuasan, sedangkan keunggulan dibanding aplikasi lain dan kesesuaian harapan tidak signifikan. Rekomendasi: perkuat kemampuan Discord memenuhi kebutuhan komunikasi dan kerja kelompok serta manfaat nyatanya.

**Batas.** Hasil menunjukkan asosiasi (bukan sebab-akibat); 74% responden berasal dari Informatika; sampel tidak acak dari populasi; tiap variabel diukur dengan satu pertanyaan; asumsi autokorelasi tidak terpenuhi.

## Isi repositori

```
kuesioner/   kuesioner penelitian
data/        form_responses_mentah.csv (114 respons, anonim), data_bersih.csv (100 responden dianalisis)
kode/        config.py + 3 skrip Python berurutan
hasil/       tabel, gambar, dan ringkasan (dibuat otomatis oleh skrip)
```

## Cara menjalankan

```bash
pip install -r requirements.txt
python kode/01_bersihkan_data.py        # skor 1-5, pembatasan sampel 50-100, log pembersihan
python kode/02_deskriptif_validitas.py  # deskriptif, validitas, reliabilitas, outlier, cek bias prodi
python kode/03_regresi.py               # uji F, uji t, R2, lima uji asumsi, RMSE
```

Pengaturan (seed, batas sampel, kode jawaban) ada di `kode/config.py`.
