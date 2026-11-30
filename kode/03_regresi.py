"""
03_regresi.py
Regresi linear berganda  Y ~ X1 + X2 + X3 + X4, lima uji asumsi, dan evaluasi prediksi (RMSE).

Jalankan:  python kode/03_regresi.py
Masukan : data/data_bersih.csv
Keluaran: tabel, gambar, dan ringkasan_regresi.txt di hasil/
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as C
from config import angka, fmt_p


def rmse(aktual, prediksi):
    return float(np.sqrt(np.mean((np.asarray(aktual) - np.asarray(prediksi)) ** 2)))


def ols(X, y):
    """Regresi kuadrat terkecil. X sudah berisi kolom konstanta."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    jkg = float(e @ e)
    r2 = 1 - jkg / float(((y - y.mean()) ** 2).sum())
    return b, e, jkg, r2


def desain(x):
    """Tambahkan kolom konstanta."""
    x = np.asarray(x, float)
    return np.column_stack([np.ones(len(x)), x])


def latih_dan_prediksi(df, i_latih, i_uji):
    """Latih OLS pada baris i_latih, prediksi baris i_uji. Kembalikan (nilai pas data latih, prediksi uji)."""
    X_latih = desain(df[C.X_VAR].iloc[i_latih])
    b = ols(X_latih, df[C.Y_VAR].iloc[i_latih])[0]
    return X_latih @ b, desain(df[C.X_VAR].iloc[i_uji]) @ b


def terpenuhi(p):
    return "terpenuhi" if p > C.ALPHA else "TIDAK terpenuhi"


def main():
    if not C.FILE_BERSIH.exists():
        sys.exit(f"[ERROR] {C.FILE_BERSIH} belum ada. Jalankan 01 dan 02 dulu.")
    C.DIR_HASIL.mkdir(exist_ok=True)
    df = pd.read_csv(C.FILE_BERSIH)
    n = len(df)
    y = df[C.Y_VAR]
    out = ["(Tulis simbol statistik F, t, p, R2, B, W dengan huruf miring di poster. Variabel berskala 1-5.)", ""]

    # ------------------------------------------------------------- 1. model utama
    kolom = ["const"] + C.X_VAR
    X = desain(df[C.X_VAR])
    yv = y.to_numpy(float)
    k = X.shape[1]
    coef, resid, jkg, r2 = ols(X, yv)
    df1, df2 = k - 1, n - k
    r2_adj = 1 - (1 - r2) * (n - 1) / df2
    f_hit = (r2 / df1) / ((1 - r2) / df2)
    f_p = stats.f.sf(f_hit, df1, df2)
    xtx_inv = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(xtx_inv) * jkg / df2)
    t = coef / se
    pval = 2 * stats.t.sf(np.abs(t), df2)
    t_krit = stats.t.ppf(1 - C.ALPHA / 2, df2)
    # galat baku robust HC3 (pembanding bila asumsi bermasalah)
    h = np.einsum("ij,jk,ik->i", X, xtx_inv, X)
    se_hc3 = np.sqrt(np.diag(xtx_inv @ (X.T * (resid / (1 - h)) ** 2) @ X @ xtx_inv))
    p_hc3 = 2 * stats.t.sf(np.abs(coef / se_hc3), df2)
    beta_baku = pd.Series(coef[1:], index=C.X_VAR) * df[C.X_VAR].std(ddof=1) / y.std(ddof=1)
    vif = pd.Series({v: 1 / (1 - ols(desain(df[C.X_VAR].drop(columns=v)), df[v])[3]) for v in C.X_VAR})

    tabel = pd.DataFrame({"variabel": kolom, "B": coef, "SE": se, "t": t, "p": pval,
                          "CI95_bawah": coef - t_krit * se, "CI95_atas": coef + t_krit * se,
                          "SE_robust_HC3": se_hc3, "p_robust_HC3": p_hc3})
    tabel["beta_baku"] = tabel["variabel"].map(beta_baku)
    tabel["VIF"] = tabel["variabel"].map(vif)
    tabel.round(4).to_csv(C.DIR_HASIL / "tabel_regresi.csv", index=False)

    out += [f"MODEL REGRESI (n = {n}; variabel dependen: {C.NAMA_VAR[C.Y_VAR]})",
            f"Uji F (simultan): F({df1}, {df2}) = {angka(f_hit)}; p {fmt_p(f_p)}",
            f"R2 = {angka(r2, 3)}; R2 adj. = {angka(r2_adj, 3)}", "",
            "Uji t (parsial):"]
    t_idx = tabel.set_index("variabel")
    for v in ["const"] + C.X_VAR:
        b = t_idx.loc[v]
        nama = "Konstanta" if v == "const" else f"{v} {C.NAMA_VAR[v]}"
        baris = f"  {nama}: B = {angka(b['B'])}; SE = {angka(b['SE'])}; t({df2}) = {angka(b['t'])}; p {fmt_p(b['p'])}"
        if v != "const":
            hasil = ("tidak signifikan" if b["p"] >= C.ALPHA
                     else "signifikan positif" if b["B"] > 0 else "signifikan negatif")
            baris += f"; beta baku = {angka(b['beta_baku'])} -> {hasil}"
        out.append(baris)
    dominan = beta_baku.abs().idxmax()
    out.append(f"Pengaruh parsial terbesar (|beta baku|): {dominan} {C.NAMA_VAR[dominan]}")
    beda = [v for v in C.X_VAR if (t_idx.loc[v, "p"] < C.ALPHA) != (t_idx.loc[v, "p_robust_HC3"] < C.ALPHA)]
    out.append("Galat baku robust (HC3): " + ("kesimpulan uji t SAMA dengan model biasa" if not beda
               else "kesimpulan berubah untuk " + ", ".join(beda)))

    # ---------------------------------------------------------- 2. lima uji asumsi
    pas = yv - resid
    # Ramsey RESET: tambahkan nilai pas pangkat 2 dan 3, lalu uji F
    jkg_r = ols(np.column_stack([X, pas ** 2, pas ** 3]), yv)[2]
    reset_f = ((jkg - jkg_r) / 2) / (jkg_r / (n - k - 2))
    reset_p = float(stats.f.sf(reset_f, 2, n - k - 2))
    w, p_sw = stats.shapiro(resid)
    # Breusch-Pagan (versi Koenker): LM = n x R2 dari regresi residual kuadrat
    bp_lm = n * ols(X, resid ** 2)[3]
    bp_p = float(stats.chi2.sf(bp_lm, df1))
    # Breusch-Godfrey lag 1: residual diregresikan pada X dan residual sebelumnya
    lag = np.concatenate([[0.0], resid[:-1]])
    bg_lm = n * ols(np.column_stack([X, lag]), resid)[3]
    bg_p = float(stats.chi2.sf(bg_lm, 1))
    vif_maks = float(vif.max())
    status_vif = ("bermasalah" if vif_maks > C.VIF_BERMASALAH
                  else "waspada" if vif_maks > C.VIF_WASPADA else "aman")
    out += ["", f"UJI ASUMSI KLASIK (terpenuhi bila p > {angka(C.ALPHA)})",
            f"  Spesifikasi/linearitas, RESET: F = {angka(reset_f)}; p {fmt_p(reset_p)} -> {terpenuhi(reset_p)}",
            f"  Normalitas residual, Shapiro-Wilk: W = {angka(w, 3)}; p {fmt_p(p_sw)} -> {terpenuhi(p_sw)}",
            f"  Homoskedastisitas, Breusch-Pagan: LM = {angka(bp_lm)}; p {fmt_p(bp_p)} -> {terpenuhi(bp_p)}",
            f"  Autokorelasi, Breusch-Godfrey: LM = {angka(bg_lm)}; p {fmt_p(bg_p)} -> {terpenuhi(bg_p)} "
            "(data survei bukan deret waktu: catat sebagai limitasi)",
            "  Multikolinearitas, VIF: " + "; ".join(f"{v} = {angka(vif[v])}" for v in C.X_VAR)
            + f" -> {status_vif} (> {C.VIF_WASPADA} waspada, > {C.VIF_BERMASALAH} bermasalah)"]

    # ------------------------------------------------------ 3. pengamatan berpengaruh
    s2 = jkg / df2
    s2_tanpa = (jkg - resid ** 2 / (1 - h)) / (df2 - 1)
    stud = resid / np.sqrt(s2_tanpa * (1 - h))
    cook = resid ** 2 * h / (k * s2 * (1 - h) ** 2)
    tanda = (np.abs(stud) > 3) | (cook > 4 / n)
    pd.DataFrame({"id": df["id"], "resid_studentized": stud, "cooks_d": cook})[tanda] \
        .round(4).to_csv(C.DIR_HASIL / "pengamatan_berpengaruh.csv", index=False)
    out += ["", f"PENGAMATAN BERPENGARUH (|resid. studentized| > 3 atau Cook's D > 4/n): {int(tanda.sum())} responden"]

    # ----------------------------------------------------------- 4. evaluasi prediksi
    rng = np.random.default_rng(C.SEED)
    acak = rng.permutation(n)
    n_uji = max(1, int(round(C.RASIO_UJI * n)))
    i_uji, i_latih = acak[:n_uji], acak[n_uji:]
    pred_latih, pred_uji = latih_dan_prediksi(df, i_latih, i_uji)
    y_uji = y.iloc[i_uji].to_numpy()
    rmse_uji = rmse(y_uji, pred_uji)
    rmse_dasar = rmse(y_uji, np.full(n_uji, y.iloc[i_latih].mean()))
    mae_uji = float(np.mean(np.abs(y_uji - pred_uji)))
    rmse_cv = []
    for lipatan in np.array_split(rng.permutation(n), C.K_FOLD):
        _, p = latih_dan_prediksi(df, np.setdiff1d(np.arange(n), lipatan), lipatan)
        rmse_cv.append(rmse(y.iloc[lipatan], p))
    out += ["", f"EVALUASI PREDIKSI (latih {n - n_uji} : uji {n_uji}, seed = {C.SEED})",
            f"  RMSE data uji = {angka(rmse_uji)} poin skala 1-5; MAE = {angka(mae_uji)}",
            f"  Pembanding (menebak rata-rata Y data latih): RMSE = {angka(rmse_dasar)} -> model "
            + ("lebih akurat" if rmse_uji < rmse_dasar else "TIDAK lebih akurat") + " daripada tebakan rata-rata",
            f"  Validasi silang {C.K_FOLD}-lipatan: RMSE rata-rata = {angka(np.mean(rmse_cv))} "
            f"(SD = {angka(np.std(rmse_cv, ddof=1))})",
            f"  Catatan: data uji hanya {n_uji} orang, jadi RMSE bisa bergeser bila pembagian data diubah."]

    # ----------------------------------------------------------------- 5. gambar
    geser = np.random.default_rng(C.SEED).uniform(-0.06, 0.06, n)      # jitter agar titik tidak menumpuk
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    ax.scatter(pred_latih, y.iloc[i_latih] + geser[i_latih], marker="o", s=26, color="#9DB2D8",
               edgecolor="#0B2B6B", linewidth=0.5, label=f"Data latih (n = {len(i_latih)})")
    ax.scatter(pred_uji, y_uji + geser[i_uji], marker="^", s=44, color="#0B2B6B",
               label=f"Data uji (n = {n_uji})")
    semua = np.concatenate([y.to_numpy(), pred_latih, pred_uji])
    batas = [max(0.8, semua.min() - 0.2), min(5.3, semua.max() + 0.3)]
    ax.plot(batas, batas, color="#7B2D3A", linewidth=2)
    ax.set_xlim(batas)
    ax.set_ylim(batas)
    ax.set_xlabel("Prediksi model (skor kepuasan, skala 1-5)")
    ax.set_ylabel("Aktual (skor kepuasan, skala 1-5)")
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(C.DIR_HASIL / "gambar_aktual_vs_prediksi.png", dpi=300)
    plt.close(fig)

    isi = "\n".join(out)
    (C.DIR_HASIL / "ringkasan_regresi.txt").write_text(isi, encoding="utf-8")
    print(isi)
    if min(bp_p, p_sw, reset_p) < C.ALPHA:
        print("\nPetunjuk: ada asumsi yang tidak terpenuhi. Tulis jujur di Pembahasan dan rujuk "
              "kolom SE_robust_HC3 / p_robust_HC3 di tabel_regresi.csv sebagai pembanding.")


if __name__ == "__main__":
    main()
