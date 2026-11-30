"""
config.py: pengaturan bersama semua script. Kalau ada yang perlu disesuaikan, edit di sini saja.
"""
from pathlib import Path

# ------------------------------------------------------------------ lokasi file
ROOT = Path(__file__).resolve().parent.parent            # folder utama repo
DIR_DATA = ROOT / "data"
DIR_HASIL = ROOT / "hasil"
FILE_MENTAH = DIR_DATA / "form_responses_mentah.csv"     # CSV unduhan Google Forms/Sheets
FILE_BERSIH = DIR_DATA / "data_bersih.csv"               # keluaran script 01

# ------------------------------------------------------------ aturan dari tugas
N_MIN, N_MAX = 50, 100        # jumlah sampel yang diizinkan dosen
ALPHA = 0.05                  # taraf signifikansi
SEED = 123                    # supaya hasil acak bisa diulang persis

# ------------------------------------------------------- pengaturan analisis
RASIO_UJI = 0.20              # data uji 20% (latih 80%)
K_FOLD = 5                    # validasi silang sebagai pembanding
ALPHA_MIN = 0.70              # batas minimal Cronbach's alpha
VIF_WASPADA, VIF_BERMASALAH = 5, 10
PRODI_UTAMA = "Informatika"   # untuk cek bias komposisi responden
BUANG_JAWABAN_SERAGAM = False # True = buang responden yang semua jawabannya bernilai sama

# ------------------------------------------------- struktur kolom CSV (urut seperti form)
KOLOM_FORM = ["waktu", "prodi", "Y", "X1", "X2", "X3", "X4"]
# Kata kunci yang harus ada di judul kolom, untuk mendeteksi urutan kolom yang salah
KATA_KUNCI = {"prodi": "prodi", "Y": "puas", "X1": "memenuhi", "X2": "dibandingkan",
              "X3": "manfaat", "X4": "harap"}

X_VAR = ["X1", "X2", "X3", "X4"]
Y_VAR = "Y"
SEMUA_VAR = X_VAR + [Y_VAR]

NAMA_VAR = {
    "X1": "Pemenuhan kebutuhan",
    "X2": "Keunggulan dibanding aplikasi lain",
    "X3": "Manfaat yang dirasakan",
    "X4": "Kesesuaian dengan harapan",
    "Y": "Kepuasan keseluruhan",
}

# ----------------------------------------------- kode jawaban (label -> skor 1-5)
# Kunci memakai huruf kecil. PERIKSA dengan daftar pilihan asli di Google Form:
# skor ditentukan dari urutan pilihan (terendah = 1, tertinggi = 5).
# Pilihan yang tidak pernah dipilih responden tidak perlu ditulis.
KODE_JAWABAN = {
    "Y":  {"kurang puas": 2, "cukup puas": 3, "puas": 4, "sangat puas": 5},
    "X1": {"tidak terpenuhi": 1, "cukup terpenuhi": 3, "terpenuhi": 4, "sangat terpenuhi": 5},
    "X2": {"lebih buruk": 2, "sama aja": 3, "lebih baik": 4, "jauh lebih baik": 5},
    "X3": {"cukup bermanfaat": 3, "bermanfaat": 4, "sangat bermanfaat": 5},
    "X4": {"dibawah harapan": 2, "sesuai harapan": 3, "diatas harapan": 4, "jauh diatas harapan": 5},
}


def angka(x, desimal=2):
    """Angka gaya Indonesia (koma desimal)."""
    return f"{x:.{desimal}f}".replace(".", ",")


def fmt_p(p):
    """'p < 0,001' dan bukan 'p = 0,000' (aturan dosen)."""
    return "< 0,001" if p < 0.001 else "= " + angka(p, 3)
