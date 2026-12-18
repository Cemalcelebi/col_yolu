# -*- coding: utf-8 -*-
"""A YOLU taraması (VERİ / TARAMA işi; öneri değil, yorum yok).

Amaç: ABD'de PİYASAYLA BİRLİKTE düşmüş (şirkete özgü sert düşüş değil), temeli sağlam, çölde ya da dönüşe geçmiş hisseleri
tanımla bulmak. Karar günü 2026-12-16; o günden sonraki veri kullanılmaz (assert ile sınanır).

Tanımlar iş tanımındaki gibidir (sonuç görülmeden yazıldı; eşik oynanmaz). Ayrıntı: AYOLU_RAPOR.md.

Kullanım (repo kökünden):
    python -I arastirma_cikti/goz_ogren/canli_2026-12-16/ayolu/ayolu_tara.py
Seçenekler: --fiyat --puan --fin --gelir --devralma --evren_disi --cikti (varsayılanlar aşağıda).
"""
import os, sys, json, argparse, logging, traceback
import numpy as np, pandas as pd

KARAR = pd.Timestamp("2026-12-16")
BURASI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(BURASI, "..", "..", "..", ".."))
VARSAYILAN = {
    "fiyat": "/mnt/user-data/uploads/deepseek/gorev9/fiyat_abd_v1.csv.gz",
    "puan": "/tmp/canli/abd_puan.csv.gz",
    "fin": "/tmp/veri2/k31_fin.pkl",
    "gelir": os.path.join(REPO, "arastirma_cikti/oneri/onkat/deepseek_g2_kapilar_v2.csv"),
    "devralma": os.path.join(REPO, "arastirma_cikti/oneri/kucuk_mum_devralma.csv"),
    "evren_disi": os.path.join(REPO, "evren_disi_ABD.csv"),
    "cikti": BURASI,
}
# --- sabitler (iş tanımı; değiştirilmez) ---
E = dict(
    min_mum=250, islem_degeri_min=1e6, pd_min=50e6, dusus=0.25, piyasa_dusus=-0.0075, ozel_esik=-0.01,
    A_ozel=-0.12, A_pay=0.50, A_beta=-0.15, B_ozel=-0.12, B_beta=-0.30, beta_pencere=250, beta_min_gozlem=60,
    col_esik=0.93598, col_bas=pd.Timestamp("2026-11-16"), pay_yil_max=0.05, eski_gun=100,
    levha_max=36, levha_hucre=6, tohum=20261218,
)
SAGLAMA = ["LINC", "MRCY", "RSI", "ALHC", "SMPL"]
log = logging.getLogger("ayolu")


# ------------------------------------------------------------------ veri
def fiyat_oku(yol):
    a = pd.read_csv(yol, parse_dates=["tarih"])
    n0 = len(a)
    a = a[a.tarih <= KARAR].copy()
    assert a.tarih.max() <= KARAR, "fiyat kesme hatası"
    num = ["acilis", "yuksek", "dusuk", "kapanis"]
    ok = np.isfinite(a[num]).all(axis=1) & (a[num] > 0).all(axis=1) & (a.hacim.fillna(0) > 0) & (a.yuksek >= a.dusuk)
    log.info("fiyat: %d satır, karar gününe kadar %d, geçerli bar %d (atılan %d)", n0, len(a), ok.sum(), (~ok).sum())
    a = a[ok].sort_values(["sembol", "tarih"])
    return a


def evren_kur(a, devralma, evren_disi, pay_tab):
    say = {}
    g = a.groupby("sembol")
    son = g.tarih.max(); n = g.size()
    say["sembol_toplam"] = len(son)
    s1 = son[son == KARAR].index
    say["karar_gunu_mumu_olan"] = len(s1)
    s2 = [s for s in s1 if n[s] >= E["min_mum"]]
    say["250_mum_ve_ustu"] = len(s2)
    a["deger"] = a.kapanis * a.hacim
    son20 = a[a.sembol.isin(s2)].groupby("sembol").tail(20).groupby("sembol").deger.median()
    s3 = [s for s in s2 if son20.get(s, 0) >= E["islem_degeri_min"]]
    say["islem_degeri_1M_ve_ustu"] = len(s3)
    dv = set(devralma)
    s4 = [s for s in s3 if s not in dv]
    say["devralma_cikan"] = len(s3) - len(s4)
    ed = set(evren_disi)
    s5 = [s for s in s4 if s not in ed]
    say["evren_disi_cikan"] = len(s4) - len(s5)
    kap = a[a.tarih == KARAR].set_index("sembol").kapanis
    pdv = {s: (pay_tab.at[s, "pay"] * kap[s] if s in pay_tab.index and np.isfinite(pay_tab.at[s, "pay"]) and pay_tab.at[s, "pay"] > 0 else np.nan) for s in s5}
    pd_yok = [s for s in s5 if not np.isfinite(pdv[s])]
    say["pd_yok_cikan"] = len(pd_yok)
    s6 = [s for s in s5 if np.isfinite(pdv[s]) and pdv[s] >= E["pd_min"]]
    say["pd_50M_alti_cikan"] = len(s5) - len(pd_yok) - len(s6)
    say["evren"] = len(s6)
    return s6, say, pdv, pd_yok, son20


def temel_oku(fin_yol, gelir_yol):
    f = pd.read_pickle(fin_yol)
    f = f[f.filed <= KARAR].sort_values("filed")
    assert f.filed.max() <= KARAR, "temel kesme hatası"
    t = f.groupby("sembol").last()
    gel = None
    if gelir_yol and os.path.exists(gelir_yol):
        g = pd.read_csv(gelir_yol, usecols=["sembol", "son_bildirim_tarihi", "donem_sonu", "son_form", "gelir_q", "gelir_q_gecen_yil"])
        g["son_bildirim_tarihi"] = pd.to_datetime(g.son_bildirim_tarihi)
        g = g[g.son_bildirim_tarihi <= KARAR]
        assert g.son_bildirim_tarihi.max() <= KARAR, "gelir kesme hatası"
        gel = g.drop_duplicates("sembol").set_index("sembol")
    return t, gel


# ------------------------------------------------------------------ hesap
def seri_kur(a, semboller):
    C = a[a.sembol.isin(semboller)].pivot(index="tarih", columns="sembol", values="kapanis").sort_index()
    return C


def gunluk_getiri(C):
    """Her hissenin kendi geçerli barları arasındaki kapanıştan kapanışa getiri; bar yoksa NaN (boşluk ertesine taşınır)."""
    R = {}
    for s in C.columns:
        x = C[s].dropna()
        R[s] = x.pct_change()
    return pd.DataFrame(R).reindex(C.index)


def hisse_olc(s, C, R, M, beta_kaynak_R=None):
    """4. madde sayıları. C: kapanış tablosu (evren + ek); R: günlük getiri; M: evren ortancası serisi."""
    x = C[s].dropna()
    x250 = x.iloc[-E["min_mum"]:] if len(x) >= E["min_mum"] else x
    tepe_gun = x250.idxmax(); tepe = x250.max(); son = x.iloc[-1]
    out = dict(sembol=s, mum=len(x), tepe_gunu=tepe_gun.date(), tepe_kapanis=tepe, kapanis=son, tepeden_dusus=son / tepe - 1)
    r = R[s].loc[(R.index > tepe_gun) & (R.index <= KARAR)].dropna()
    m = M.reindex(r.index)
    lr = np.log1p(r)
    out["aralik_gun"] = len(r)
    out["toplam_ln"] = float(np.log(son / tepe))
    neg = lr[lr < 0]
    pdg = m.reindex(neg.index) <= E["piyasa_dusus"]
    out["PAY_PIYASA"] = float(neg[pdg].sum() / neg.sum()) if neg.sum() < 0 else np.nan
    oz = r[m > E["ozel_esik"]]
    if len(oz):
        out["EN_KOTU_OZEL"] = float(oz.min()); out["EN_KOTU_OZEL_TARIH"] = oz.idxmin().date()
    else:
        out["EN_KOTU_OZEL"] = np.nan; out["EN_KOTU_OZEL_TARIH"] = None
    Mi = M.loc[(M.index > tepe_gun) & (M.index <= KARAR)].dropna()
    out["evren_aralik_getiri"] = float(np.prod(1 + Mi.values) - 1)
    out["hisse_aralik_getiri"] = float(son / tepe - 1)
    # beta: tepe gününe kadarki son 250 günlük getiri gözlemi
    rb = R[s].loc[R.index <= tepe_gun].dropna().iloc[-E["beta_pencere"]:]
    mb = M.reindex(rb.index)
    ok = mb.notna()
    rb, mb = rb[ok], mb[ok]
    out["beta_gozlem"] = len(rb)
    if len(rb) >= E["beta_min_gozlem"] and mb.var() > 0:
        beta = float(np.cov(rb.values, mb.values, ddof=1)[0, 1] / np.var(mb.values, ddof=1))
    else:
        beta = np.nan
    out["beta"] = beta
    out["BETA_ARTIK"] = out["hisse_aralik_getiri"] - beta * out["evren_aralik_getiri"] if np.isfinite(beta) else np.nan
    return out


def evren_sira(C_ev, tepe_gun, h_get):
    """Aynı aralıkta (tepe günü kapanışı -> karar günü kapanışı) evren hisselerinin getirisi içinde sıra (0 = en kötü)."""
    bas = C_ev.loc[:tepe_gun].ffill().iloc[-1]
    son = C_ev.loc[:KARAR].ffill().iloc[-1]
    g = (son / bas - 1).dropna()
    return float((g < h_get).sum() + 0.5 * (g == h_get).sum() - 0.5) / max(len(g) - 1, 1)


def sinif(r):
    oz, pp, ba = r["EN_KOTU_OZEL"], r["PAY_PIYASA"], r["BETA_ARTIK"]
    if (np.isfinite(oz) and oz <= E["B_ozel"]) or (np.isfinite(ba) and ba <= E["B_beta"]):
        return "B"
    if np.isfinite(oz) and oz > E["A_ozel"] and np.isfinite(pp) and pp >= E["A_pay"] and np.isfinite(ba) and ba >= E["A_beta"]:
        return "A"
    return "ARA"


def teknik(s, C):
    x = C[s].dropna()
    s50 = x.rolling(50).mean(); s200 = x.rolling(200).mean()
    ust = (x > s50).iloc[-10:]
    return dict(
        sma50=s50.iloc[-1], sma200=s200.iloc[-1],
        ustte_50=bool(x.iloc[-1] > s50.iloc[-1]), son10_ustte_50=int(ust.sum()),
        DONUS=bool(x.iloc[-1] > s50.iloc[-1] and ust.sum() >= 3),
        sma200_konum=x.iloc[-1] / s200.iloc[-1] - 1 if np.isfinite(s200.iloc[-1]) else np.nan,
        g20=x.iloc[-1] / x.iloc[-21] - 1,
    )


# ------------------------------------------------------------------ levha
def _mum(ax, d, gen=0.6):
    import matplotlib.pyplot as plt  # noqa
    xs = np.arange(len(d))
    yukari = d.kapanis >= d.acilis
    for i, (o, h, l, c, u) in enumerate(zip(d.acilis, d.yuksek, d.dusuk, d.kapanis, yukari)):
        renk = "#2e7d32" if u else "#c62828"
        ax.vlines(i, l, h, color=renk, lw=0.6)
        ax.add_patch(__import__("matplotlib").patches.Rectangle((i - gen / 2, min(o, c)), gen, max(abs(c - o), 1e-9), color=renk, lw=0))
    return xs


def _boll(ax, c, xs):
    m = c.rolling(20).mean(); sd = c.rolling(20).std(ddof=0)
    ax.fill_between(xs, (m - 2 * sd).values, (m + 2 * sd).values, color="#9e9e9e", alpha=0.18, lw=0)
    ax.plot(xs, m.values, color="#9e9e9e", lw=0.7)


def levha_ciz(liste, a, ciktidir, satir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    dosyalar = []
    for k in range(0, len(liste), E["levha_hucre"]):
        grup = liste[k:k + E["levha_hucre"]]
        fig, axs = plt.subplots(len(grup), 2, figsize=(18, 3.6 * len(grup)), gridspec_kw=dict(width_ratios=[1, 1.4]))
        axs = np.atleast_2d(axs)
        for j, s in enumerate(grup):
            d = a[a.sembol == s].set_index("tarih").sort_index()
            r = satir.loc[s]
            tepe = pd.Timestamp(r.tepe_gunu)
            # haftalık 2 yıl
            w = d.resample("W-FRI").agg(dict(acilis="first", yuksek="max", dusuk="min", kapanis="last", hacim="sum")).dropna()
            w = w[w.index > KARAR - pd.Timedelta(days=730)]
            ax = axs[j, 0]; xs = _mum(ax, w); _boll(ax, w.kapanis, xs)
            tw = np.searchsorted(w.index.values, tepe.to_datetime64())
            ax.axvline(min(tw, len(w) - 1), color="#1565c0", ls="--", lw=0.9)
            ax.set_ylim(w.dusuk.min() * 0.97, w.yuksek.max() * 1.03)
            tk = np.linspace(0, len(w) - 1, 6).astype(int); ax.set_xticks(tk); ax.set_xticklabels([w.index[i].strftime("%Y-%m") for i in tk], fontsize=7)
            ax.set_title(f"{s} HAFTALIK 2 yıl", fontsize=9); ax.tick_params(axis="y", labelsize=7)
            # günlük 9 ay
            s50 = d.kapanis.rolling(50).mean(); s200 = d.kapanis.rolling(200).mean()
            bb_m = d.kapanis.rolling(20).mean(); bb_s = d.kapanis.rolling(20).std(ddof=0)
            bas = KARAR - pd.Timedelta(days=274)
            dd = d[d.index > bas]
            ax = axs[j, 1]; xs = _mum(ax, dd)
            ax.fill_between(xs, (bb_m - 2 * bb_s)[dd.index].values, (bb_m + 2 * bb_s)[dd.index].values, color="#9e9e9e", alpha=0.18, lw=0)
            ax.plot(xs, bb_m[dd.index].values, color="#9e9e9e", lw=0.7)
            ax.plot(xs, s50[dd.index].values, color="#ef6c00", lw=1.0, label="SMA50")
            ax.plot(xs, s200[dd.index].values, color="#6a1b9a", lw=1.0, label="SMA200")
            if tepe >= dd.index[0]:
                ax.axvline(np.searchsorted(dd.index.values, tepe.to_datetime64()), color="#1565c0", ls="--", lw=0.9)
            ax.set_ylim(dd.dusuk.min() * 0.97, dd.yuksek.max() * 1.03)
            tk = np.linspace(0, len(dd) - 1, 7).astype(int); ax.set_xticks(tk); ax.set_xticklabels([dd.index[i].strftime("%Y-%m-%d") for i in tk], fontsize=7)
            ax.legend(fontsize=7, loc="upper right"); ax.tick_params(axis="y", labelsize=7)
            etk = ("COL " if r.COL else "") + ("DONUS" if r.DONUS else "")
            ax.set_title(f"{s} GÜNLÜK 9 ay | tepeden {r.tepeden_dusus:+.1%} | PAY_PIYASA {r.PAY_PIYASA:.2f} | EN_KOTU_OZEL {r.EN_KOTU_OZEL:+.1%} | {etk.strip()} | tepe {r.tepe_gunu}", fontsize=9)
        fig.suptitle(f"A YOLU levha {k // E['levha_hucre'] + 1} (karar günü {KARAR.date()}; doğrusal eksen; gri Bollinger 20,2; mavi kesik = tepe günü) — tarama çıktısı, öneri değil", fontsize=10)
        fig.tight_layout(rect=[0, 0, 1, 0.98])
        yol = os.path.join(ciktidir, f"ayolu_lv{k // E['levha_hucre'] + 1}.png")
        fig.savefig(yol, dpi=90); plt.close(fig); dosyalar.append(yol)
    return dosyalar


# ------------------------------------------------------------------ ana akış
def main(arg):
    os.makedirs(arg.cikti, exist_ok=True)
    fh = logging.FileHandler(os.path.join(arg.cikti, "ayolu_tara.log"), mode="w", encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(message)s", handlers=[logging.StreamHandler(sys.stdout), fh])
    log.info("karar günü %s", KARAR.date())
    a = fiyat_oku(arg.fiyat)
    temel, gelir = temel_oku(arg.fin, arg.gelir)
    devr = pd.read_csv(arg.devralma).sembol.tolist() if os.path.exists(arg.devralma) else []
    ev_disi = pd.read_csv(arg.evren_disi).sembol.tolist() if os.path.exists(arg.evren_disi) else []
    log.info("devralma listesi %d ad; evren_disi dosyası %s", len(devr), "var (%d)" % len(ev_disi) if ev_disi else "YOK")
    evren, say, pdv, pd_yok, isd = evren_kur(a, devr, ev_disi, temel)
    for k, v in say.items(): log.info("  %s: %d", k, v)

    ek = [s for s in SAGLAMA if s in set(a.sembol)]
    C = seri_kur(a, sorted(set(evren) | set(ek)))
    R = gunluk_getiri(C)
    M = R[evren].median(axis=1, skipna=True)
    M_n = R[evren].notna().sum(axis=1)
    M[M_n < 50] = np.nan  # çok az hisseli gün evren ortancası sayılmaz
    log.info("evren ortancası: %d gün, piyasa düşüş günü (<= -%%0,75): %d", M.notna().sum(), (M <= E["piyasa_dusus"]).sum())
    C_ev = C[evren]

    # düşmüş
    sat = []
    for s in evren:
        x = C[s].dropna().iloc[-E["min_mum"]:]
        if x.iloc[-1] <= (1 - E["dusus"]) * x.max():
            sat.append(s)
    say["dusmus"] = len(sat)
    rows = []
    for s in sat:
        try:
            r = hisse_olc(s, C, R, M)
            r["aralik_sira"] = evren_sira(C_ev, pd.Timestamp(r["tepe_gunu"]), r["hisse_aralik_getiri"])
            r.update(teknik(s, C))
            r["pd_m"] = pdv[s] / 1e6; r["islem_degeri_20g_m"] = isd[s] / 1e6
            rows.append(r)
        except Exception as e:
            log.warning("%s ölçülemedi: %s", s, e)
    H = pd.DataFrame(rows).set_index("sembol")
    H["sinif"] = H.apply(sinif, axis=1)

    # temel
    tm = temel.reindex(H.index)
    H["filed"] = tm.filed.dt.date; H["temel_gun"] = (KARAR - tm.filed).dt.days
    H["ocf_ceyrek"] = tm.ocf_ceyrek; H["pay_yil"] = tm.pay_yil; H["pist"] = tm.pist; H["pay"] = tm.pay
    H["ESKI_VERI"] = H.temel_gun > E["eski_gun"]
    H["temel"] = np.where(tm.filed.isna(), "temel yok", np.where(tm.pay_yil.isna(), "pay artışı bilinmiyor",
                 np.where((tm.ocf_ceyrek > 0) & (tm.pay_yil <= E["pay_yil_max"]), "SAĞLAM", "SAĞLAM değil")))
    if gelir is not None:
        gg = gelir.reindex(H.index)
        oran = np.where((gg.gelir_q > 0) & (gg.gelir_q_gecen_yil > 0), gg.gelir_q / gg.gelir_q_gecen_yil, np.nan)
        H["satis_oran"] = oran
        H["satis_bildirim"] = gg.son_bildirim_tarihi.dt.date; H["satis_donem"] = gg.donem_sonu
        H["satis_yon"] = np.where(np.isnan(oran), "veri yok", np.where(oran >= 1.0, "satış artıyor", "satış düşüyor"))
    else:
        H["satis_oran"] = np.nan; H["satis_yon"] = "veri yok"

    # çöl
    p = pd.read_csv(arg.puan, parse_dates=["son"])
    assert p.son.max() <= KARAR, "puan kesme hatası"
    p = p[(p.son >= E["col_bas"]) & (p.son <= KARAR)]
    cp = p[p.puan >= E["col_esik"]].groupby("sembol").periyot.apply(lambda v: "+".join(sorted(set(v))))
    pmax = p.groupby("sembol").puan.max()
    H["COL"] = H.index.isin(cp.index); H["COL_periyot"] = cp.reindex(H.index).fillna("")
    H["puan_max_1ay"] = pmax.reindex(H.index)
    H["puan_yok"] = ~H.index.isin(pmax.index)

    say.update({f"sinif_{k}": int(v) for k, v in H.sinif.value_counts().items()})
    say["temel_SAGLAM"] = int((H.temel == "SAĞLAM").sum())
    say["COL"] = int(H.COL.sum()); say["DONUS"] = int(H.DONUS.sum())
    A = H[(H.sinif == "A") & (H.temel == "SAĞLAM") & (H.COL | H.DONUS)].sort_index()
    say["A_LISTESI"] = len(A)
    say["A_COL_DONUS"] = int((A.COL & A.DONUS).sum()); say["A_yalniz_DONUS"] = int((~A.COL & A.DONUS).sum()); say["A_yalniz_COL"] = int((A.COL & ~A.DONUS).sum())
    say["A_ve_SAGLAM"] = int(((H.sinif == "A") & (H.temel == "SAĞLAM")).sum())

    # duyarlılık (sınıf tanımı değişmez; yalnız sayım)
    duy = []
    for pp in (0.40, 0.50, 0.60):
        for bb in (-0.10, -0.15, -0.20):
            m = (H.EN_KOTU_OZEL > E["A_ozel"]) & (H.PAY_PIYASA >= pp) & (H.BETA_ARTIK >= bb) & ~((H.EN_KOTU_OZEL <= E["B_ozel"]) | (H.BETA_ARTIK <= E["B_beta"]))
            duy.append(dict(PAY_PIYASA=pp, BETA_ARTIK=bb, A=int(m.sum()), A_listesi=int((m & (H.temel == "SAĞLAM") & (H.COL | H.DONUS)).sum())))
    duy = pd.DataFrame(duy)

    # sağlama
    sg = []
    for s in SAGLAMA:
        if s not in C.columns:
            sg.append(dict(sembol=s, durum="fiyat verisi yok")); continue
        try:
            r = hisse_olc(s, C, R, M)
            r["aralik_sira"] = evren_sira(C_ev, pd.Timestamp(r["tepe_gunu"]), r["hisse_aralik_getiri"])
            r["sinif"] = sinif(r)
            r["evrende"] = s in set(evren); r["dusmus"] = s in set(sat)
            r["durum"] = "ölçüldü"
            sg.append(r)
        except Exception as e:
            sg.append(dict(sembol=s, durum=f"hata: {e}"))
    SG = pd.DataFrame(sg)

    H.to_csv(os.path.join(arg.cikti, "ayolu_hepsi.csv"))
    A.to_csv(os.path.join(arg.cikti, "ayolu_liste.csv"))
    duy.to_csv(os.path.join(arg.cikti, "ayolu_duyarlilik.csv"), index=False)
    SG.to_csv(os.path.join(arg.cikti, "ayolu_saglama.csv"), index=False)
    with open(os.path.join(arg.cikti, "ayolu_pd_yok.txt"), "w") as f: f.write("\n".join(sorted(pd_yok)))

    lv = list(A.index)
    secim = "liste tam"
    if len(lv) > E["levha_max"]:
        rng = np.random.default_rng(E["tohum"]); lv = sorted(rng.choice(lv, E["levha_max"], replace=False).tolist())
        secim = f"liste {len(A)} > {E['levha_max']}: tohum {E['tohum']} ile rastgele {E['levha_max']}"
    say["levha_secim"] = secim
    lvd = levha_ciz(lv, a, arg.cikti, H) if lv else []
    say["levhalar"] = [os.path.basename(x) for x in lvd]
    json.dump(say, open(os.path.join(arg.cikti, "ayolu_sayim.json"), "w"), ensure_ascii=False, indent=1, default=str)
    log.info("SAYIM %s", json.dumps(say, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k, v in VARSAYILAN.items(): ap.add_argument("--" + k, default=v)
    try:
        sys.exit(main(ap.parse_args()))
    except Exception:
        logging.basicConfig(level=logging.INFO)
        log.error("HATA\n%s", traceback.format_exc()); sys.exit(1)
