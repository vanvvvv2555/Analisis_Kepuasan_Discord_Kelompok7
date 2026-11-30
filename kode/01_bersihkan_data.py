"""
01_bersihkan_data.py
Mengubah CSV Google Forms menjadi data bersih (skor 1-5) dengan jumlah sampel sesuai aturan tugas.

Jalankan dari folder utama repo:  python kode/01_bersihkan_data.py
Masukan : data/form_responses_mentah.csv
Keluaran: data/data_bersih.csv, hasil/log_pembersihan.txt
"""
import sys

import pandas as pd

import config as C

catatan = []


def log(teks):
    print(teks)
    catatan.append(teks)


def keluar(teks):
    sys.exit("\n[ERROR] " + teks)


def baca_waktu(seri):
    """Ubah '2026/11/24 2:26:26 PM GMT+7' menjadi tanggal-waktu (NaT bila gagal dibaca)."""
    teks = seri.str.replace(r"\s*GMT[+-]\d+$", "", regex=True)
    waktu = pd.to_datetime(teks, format="%Y/%m/%d %I:%M:%S %p", errors="coerce")
    if waktu.isna().any():
        waktu = waktu.fillna(pd.to_datetime(teks, errors="coerce"))
    return waktu


def main():
    C.DIR_HASIL.mkdir(exist_ok=True)
    if not C.FILE_MENTAH.exists():
        keluar(f"File tidak ditemukan: {C.FILE_MENTAH}")

    df = pd.read_csv(C.FILE_MENTAH, dtype=str, encoding="utf-8-sig")

    # ---- pengaman: kolom harus sesuai, tidak ada data pribadi
    if any("email" in c.lower() for c in df.columns):
        keluar("Ada kolom email di file. Hapus kolom itu dulu supaya data tetap anonim.")
    if df.shape[1] != len(C.KOLOM_FORM):
        keluar(f"Jumlah kolom = {df.shape[1]}, seharusnya {len(C.KOLOM_FORM)} ({C.KOLOM_FORM}).")
    judul_asli = list(df.columns)
    for kol, kata in C.KATA_KUNCI.items():
        judul = judul_asli[C.KOLOM_FORM.index(kol)]
        if kata not in judul.casefold():
            keluar(f"Kolom '{kol}' seharusnya memuat kata '{kata}', tetapi judulnya: '{judul}'. "
                   "Cek urutan kolom di KOLOM_FORM (config.py).")
    df.columns = C.KOLOM_FORM
    for kol in df.columns:
        df[kol] = df[kol].apply(lambda v: v.strip() if isinstance(v, str) else v)

    log("=== Alur pembersihan data ===")
    log(f"Jawaban masuk (mentah): {len(df)}")
    df["waktu"] = baca_waktu(df["waktu"])
    if df["waktu"].isna().any():
        log(f"  Peringatan: {int(df['waktu'].isna().sum())} cap waktu tidak terbaca.")
    log(f"Periode pengumpulan data: {df['waktu'].min():%d %b %Y %H:%M} sampai {df['waktu'].max():%d %b %Y %H:%M}")

    # ---- label jawaban -> skor 1-5
    salah = {}
    for var, kamus in C.KODE_JAWABAN.items():
        skor = df[var].apply(lambda v: v.casefold() if isinstance(v, str) else v).map(kamus)
        tak_dikenal = df.loc[skor.isna() & df[var].notna(), var].unique()
        if len(tak_dikenal):
            salah[var] = list(tak_dikenal)
        df[var] = skor
    if salah:
        keluar("Label jawaban berikut belum ada di KODE_JAWABAN (config.py): "
               + "; ".join(f"{k}: {v}" for k, v in salah.items()))

    # ---- penyaringan
    def saring(tetap, keterangan):
        nonlocal df
        log(f"- {keterangan}: dibuang {int((~tetap).sum())}, sisa {int(tetap.sum())}")
        df = df[tetap]

    saring(df[C.SEMUA_VAR + ["prodi"]].notna().all(axis=1), "Jawaban tidak lengkap")
    saring(~df.duplicated(keep="first"), "Kiriman ganda (isi dan cap waktu sama persis)")

    # Catatan: dengan 5 pertanyaan berpilihan sedikit, pola jawaban yang sama antar responden itu wajar,
    # jadi pola kembar TIDAK dianggap duplikat (hanya kiriman dengan cap waktu sama).
    seragam = df[C.SEMUA_VAR].nunique(axis=1) == 1
    log(f"- Jawaban seragam (semua skor sama): {int(seragam.sum())} responden "
        + ("-> dibuang" if C.BUANG_JAWABAN_SERAGAM else "-> dicatat saja, tetap dipakai"))
    if C.BUANG_JAWABAN_SERAGAM:
        saring(~seragam, "Jawaban seragam")

    # ---- batas jumlah sampel
    if len(df) > C.N_MAX:
        log(f"- Responden valid {len(df)} > batas {C.N_MAX}: diambil {C.N_MAX} secara acak (seed = {C.SEED})")
        df = df.sample(n=C.N_MAX, random_state=C.SEED)
    if len(df) < C.N_MIN:
        log(f"  PERINGATAN: sampel {len(df)} < {C.N_MIN}. Tambah responden.")

    # ---- simpan (urut menurut waktu pengisian; dipakai uji Breusch-Godfrey)
    df = df.sort_values("waktu").reset_index(drop=True)
    for var in C.SEMUA_VAR:
        df[var] = df[var].astype(int)
    df.insert(0, "id", [f"R{i:03d}" for i in range(1, len(df) + 1)])
    df.to_csv(C.FILE_BERSIH, index=False)

    log(f"\nSampel akhir: n = {len(df)} responden -> {C.FILE_BERSIH.name}")
    (C.DIR_HASIL / "log_pembersihan.txt").write_text("\n".join(catatan), encoding="utf-8")


if __name__ == "__main__":
    main()
