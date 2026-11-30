"""
02_deskriptif_validitas.py
Deskriptif, uji validitas dan reliabilitas kuesioner, serta kualitas data (outlier dan bias komposisi).

Jalankan:  python kode/02_deskriptif_validitas.py
Masukan : data/data_bersih.csv
Keluaran: tabel CSV dan gambar di hasil/
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as C


def cronbach_alpha(x):
    """Cronbach's alpha; kolom = item pertanyaan."""
    k = x.shape[1]
    return k / (k - 1) * (1 - x.var(axis=0, ddof=1).sum() / x.sum(axis=1).var(ddof=1))


def kategori_rata_rata(m):
    """Kelas interval skala 1-5 (lebar 0,8)."""
    for batas, nama in [(1.80, "Sangat rendah"), (2.60, "Rendah"), (3.40, "Sedang"), (4.20, "Tinggi")]:
        if m <= batas:
            return nama
    return "Sangat tinggi"


def main():
    if not C.FILE_BERSIH.exists():
        sys.exit(f"[ERROR] {C.FILE_BERSIH} belum ada. Jalankan 01_bersihkan_data.py dulu.")
    C.DIR_HASIL.mkdir(exist_ok=True)
    df = pd.read_csv(C.FILE_BERSIH)
    n = len(df)
    item = df[C.SEMUA_VAR]

    # ------------------------------------------------------- 1. gambaran data
    prodi = df["prodi"].value_counts().rename_axis("prodi").reset_index(name="n")
    prodi["persen"] = (prodi["n"] / n * 100).round(1)
    prodi.to_csv(C.DIR_HASIL / "deskriptif_prodi.csv", index=False)

    desk = item.agg(["mean", "std", "min", "max", "median"]).T
    desk.columns = ["rata_rata", "simpangan_baku", "min", "maks", "median"]
    desk.insert(0, "nama", [C.NAMA_VAR[v] for v in desk.index])
    desk["kategori"] = desk["rata_rata"].apply(kategori_rata_rata)
    desk.loc[C.SEMUA_VAR].round(3).rename_axis("variabel").to_csv(C.DIR_HASIL / "deskriptif_variabel.csv")

    # sebaran jawaban per skor (jumlah dan persen)
    sebaran = pd.DataFrame({v: item[v].value_counts().reindex(range(1, 6), fill_value=0) for v in C.SEMUA_VAR}).T
    sebaran.columns = [f"skor_{k}" for k in range(1, 6)]
    (sebaran / n * 100).round(1).rename_axis("variabel").to_csv(C.DIR_HASIL / "sebaran_jawaban_persen.csv")

    # ------------------------------------------- 2. validitas dan reliabilitas
    # Tiap variabel diukur dengan satu pertanyaan, jadi validitas dan reliabilitas dihitung
    # untuk kelima pertanyaan sebagai satu instrumen kepuasan pengguna.
    db = n - 2
    t_krit = stats.t.ppf(1 - C.ALPHA / 2, db)
    r_tabel = t_krit / np.sqrt(db + t_krit ** 2)
    total = item.sum(axis=1)
    baris = []
    for v in C.SEMUA_VAR:
        r_total = item[v].corr(total)
        r_kor = item[v].corr(total - item[v])
        baris.append({"variabel": v, "nama": C.NAMA_VAR[v], "r_item_total": r_total,
                      "r_terkoreksi": r_kor, "r_tabel": r_tabel, "valid": bool(r_kor > r_tabel),
                      "alpha_jika_dihapus": cronbach_alpha(item.drop(columns=v))})
    valid = pd.DataFrame(baris)
    valid.round(4).to_csv(C.DIR_HASIL / "validitas_item.csv", index=False)
    alpha = cronbach_alpha(item)

    # ------------------------------------------------ 3. kualitas data: outlier dan bias
    luar = []
    for v in C.SEMUA_VAR:
        q1, q3 = item[v].quantile([0.25, 0.75])
        iqr = q3 - q1
        salah = df[(item[v] < q1 - 1.5 * iqr) | (item[v] > q3 + 1.5 * iqr)]
        luar += [{"variabel": v, "id": r["id"], "skor": r[v]} for _, r in salah.iterrows()]
    pd.DataFrame(luar, columns=["variabel", "id", "skor"]).to_csv(C.DIR_HASIL / "outlier_iqr.csv", index=False)

    utama = df["prodi"] == C.PRODI_UTAMA
    bias = []
    for v in C.SEMUA_VAR:
        u = stats.mannwhitneyu(item.loc[utama, v], item.loc[~utama, v], alternative="two-sided")
        bias.append({"variabel": v, f"rata_rata_{C.PRODI_UTAMA}": item.loc[utama, v].mean(),
                     "rata_rata_prodi_lain": item.loc[~utama, v].mean(),
                     "U_Mann_Whitney": u.statistic, "p": u.pvalue})
    bias = pd.DataFrame(bias)
    bias.round(4).to_csv(C.DIR_HASIL / "cek_bias_prodi.csv", index=False)

    item.corr(method="pearson").round(3).to_csv(C.DIR_HASIL / "korelasi_pearson.csv")
    item.corr(method="spearman").round(3).to_csv(C.DIR_HASIL / "korelasi_spearman.csv")

    # ------------------------------------------------------------- 4. gambar
    warna = ["#E8EEF9", "#B7C7E8", "#7F9BD0", "#3F66AE", "#0B2B6B"]
    urut = list(desk.loc[C.SEMUA_VAR].sort_values("rata_rata").index)
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    kiri = np.zeros(len(urut))
    for k in range(1, 6):
        persen = np.array([sebaran.loc[v, f"skor_{k}"] / n * 100 for v in urut])
        ax.barh([C.NAMA_VAR[v] for v in urut], persen, left=kiri, color=warna[k - 1],
                edgecolor="white", label=f"Skor {k}")
        for y, (a, b) in enumerate(zip(kiri, persen)):
            if b >= 7:
                ax.text(a + b / 2, y, f"{b:.0f}%", ha="center", va="center", fontsize=8,
                        color="white" if k >= 3 else "#0B2B6B")
        kiri += persen
    ax.set_xlim(0, 100)
    ax.set_xlabel("Persentase responden (%), skor 1 = terendah, 5 = tertinggi")
    ax.legend(ncol=5, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.14), fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.DIR_HASIL / "gambar_sebaran_jawaban.png", dpi=300)
    plt.close(fig)

    # -------------------------------------------------------------- 5. ringkasan
    teks = [f"DESKRIPTIF (n = {n})",
            "Prodi: " + "; ".join(f"{r.prodi} {r.n} ({C.angka(r.persen, 1)}%)" for r in prodi.itertuples()), ""]
    for v in C.SEMUA_VAR:
        d = desk.loc[v]
        teks.append(f"{v} {C.NAMA_VAR[v]}: M = {C.angka(d.rata_rata)}; SD = {C.angka(d.simpangan_baku)}; "
                    f"rentang {int(d['min'])}-{int(d['maks'])} -> {d.kategori}")
    teks += ["", f"VALIDITAS (r tabel = {C.angka(r_tabel, 3)}; alpha {C.angka(C.ALPHA)}; df = {db}; r terkoreksi)"]
    for r in valid.itertuples():
        teks.append(f"{r.variabel}: r = {C.angka(r.r_terkoreksi, 3)} -> {'valid' if r.valid else 'TIDAK valid'}")
    teks += ["", f"RELIABILITAS: Cronbach's alpha ({len(C.SEMUA_VAR)} item) = {C.angka(alpha, 3)} -> "
                 + ("reliabel" if alpha >= C.ALPHA_MIN else f"di bawah {C.angka(C.ALPHA_MIN)}")]
    teks += ["", f"OUTLIER (aturan IQR): {len(luar)} nilai",
             f"BIAS KOMPOSISI: {C.PRODI_UTAMA} = {int(utama.sum())} dari {n} ({C.angka(utama.mean() * 100, 1)}%); "
             "uji Mann-Whitney {0} vs lain: ".format(C.PRODI_UTAMA)
             + "; ".join(f"{b.variabel} p {C.fmt_p(b.p)}" for b in bias.itertuples())]
    isi = "\n".join(teks)
    (C.DIR_HASIL / "ringkasan_deskriptif_validitas.txt").write_text(isi, encoding="utf-8")
    print(isi)


if __name__ == "__main__":
    main()
