# Analisis Kepuasan Pengguna Discord sebagai Platform Komunikasi dan Kolaborasi Mahasiswa Teknik

Tugas Project Based Learning mata kuliah Statistika.
Dosen pengampu: Ferdian Bangkit Wijaya, S.Stat., M.Si.

## Kelompok 7

- Sefiya Nur Khandini (3337260109)
- Zahra Tussita (3337260039)
- Rida Inayah Rizkyah (3337260006)
- Azizah Adiyan (3337260016)

## Tentang penelitian

Kami ingin melihat apakah kepuasan mahasiswa teknik dalam memakai Discord (Y) berkaitan dengan:

- X1: pemenuhan kebutuhan
- X2: keunggulan dibanding aplikasi lain
- X3: manfaat yang dirasakan
- X4: kesesuaian dengan harapan

Data dikumpulkan lewat Google Forms pada 24-27 November 2026. Dari 114 respons yang masuk, 100 diambil secara acak (seed 123) untuk dianalisis dengan regresi linear berganda.

## Hasil

Persamaan regresi:

Y = 0,53 + 0,34 X1 + 0,07 X2 + 0,35 X3 + 0,14 X4

| Variabel | B | t | p | Keterangan |
|---|---|---|---|---|
| X1 | 0,34 | 3,97 | < 0,001 | signifikan |
| X2 | 0,07 | 0,65 | 0,517 | tidak signifikan |
| X3 | 0,35 | 3,38 | 0,001 | signifikan |
| X4 | 0,14 | 1,31 | 0,192 | tidak signifikan |

Secara bersama-sama keempat variabel signifikan, F(4, 95) = 15,02 dengan p < 0,001. Nilai R² sebesar 0,387, artinya model menjelaskan 38,7% variasi kepuasan. Secara parsial, hanya pemenuhan kebutuhan dan manfaat yang signifikan.

Semua pertanyaan valid dan kuesioner reliabel (Cronbach's alpha 0,752).

Uji asumsi: linearitas, normalitas, homoskedastisitas, dan multikolinearitas terpenuhi. Uji autokorelasi (Breusch-Godfrey, p = 0,019) tidak terpenuhi.

RMSE pada data uji sebesar 0,81, lebih kecil daripada menebak dengan rata-rata (0,97).

![Sebaran jawaban responden](hasil/gambar_sebaran_jawaban.png)

![Nilai aktual dan prediksi](hasil/gambar_aktual_vs_prediksi.png)

## Isi folder

- `kuesioner` : pertanyaan dan pilihan jawaban
- `data` : data mentah dan data bersih
- `kode` : kode Python
- `hasil` : keluaran analisis

## Cara menjalankan

```
pip install -r requirements.txt
python kode/01_bersihkan_data.py
python kode/02_deskriptif_validitas.py
python kode/03_regresi.py
```

## Keterbatasan

Responden tidak dipilih secara acak dari populasi dan sebagian besar (74%) dari Informatika. Tiap variabel hanya diukur dengan satu pertanyaan. Asumsi autokorelasi tidak terpenuhi. Hasil ini menunjukkan hubungan, bukan sebab-akibat.
