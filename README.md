# Analisis Kepuasan Pengguna Discord sebagai Platform Komunikasi dan Kolaborasi Mahasiswa Teknik

Proyek akhir mata kuliah Statistika (Project Based Learning), dosen: Ferdian Bangkit Wijaya, S.Stat., M.Si.

- **Kelompok:**
- - Sefiya Nur Khandini (3337260109)
- - Zahra Tussita (3337260039)
  - Rida Inayah Rizkyah (3337260006)
  - Azizah Adiyan (3337260016)
- **Data:** kuesioner online (Google Forms), 24-27 November 2026; 114 respons masuk, 100 dianalisis (diambil acak, seed 123)
- **Model:** regresi linear berganda. Y = kepuasan keseluruhan; X1 = pemenuhan kebutuhan, X2 = keunggulan dibanding aplikasi lain, X3 = manfaat yang dirasakan, X4 = kesesuaian dengan harapan
- **Poster Instagram:** [link]

## Isi repo (sesuai ketentuan material analisis)
```
kuesioner/   kuesioner penelitian
data/        form_responses_mentah.csv (semua 114 respons, anonim), data_bersih.csv (100 responden dianalisis)
kode/        config.py + 3 script Python berurutan
hasil/       tabel, gambar, ringkasan (dibuat otomatis oleh script)
```

## Cara menjalankan
```bash
pip install -r requirements.txt
python kode/01_bersihkan_data.py       # skor 1-5, pembatasan sampel 50-100, log pembersihan
python kode/02_deskriptif_validitas.py # deskriptif, validitas, reliabilitas, outlier, cek bias prodi
python kode/03_regresi.py              # uji F, uji t, R2, RESET, Shapiro-Wilk, Breusch-Pagan, Breusch-Godfrey, VIF, RMSE
```
Pengaturan (seed, batas sampel, kode jawaban) ada di `kode/config.py`.
Versi: Python [versi], pandas [versi], statsmodels [versi].

## Limitasi singkat
Data persepsi (self-report), tiap variabel diukur satu pertanyaan, mayoritas responden Informatika,
sampel tidak acak dari populasi, hasil menunjukkan asosiasi (bukan sebab-akibat).
