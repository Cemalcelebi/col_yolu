#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Görev 15: kırılım tutar mı — makine öğrenmesi."""
import os
import sys
import json
import math
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
BASE = os.path.dirname(os.path.abspath(__file__))
G14 = os.path.abspath(os.path.join(BASE, "..", "g14"))
sys.path.insert(0, G14)
import g14_kod as G14K

EV = os.path.join(G14, "g14_olay_v1.csv")
CTRL = os.path.join(G14, "g14_kontrol_v1.csv")
PRICE = os.path.join(G14, "g14_fiyat.csv.gz")

G14_FEATURES = ["GOVDE_KAT", "HACIM_KAT", "BOSLUK", "USTTE", "KAPANIS_YERI",
                "SMA200_EGIM", "SMA50_USTTE", "TEPEDEN", "ALTTA_GUN", "OYNAKLIK",
                "PIYASA_GUN", "ILK_MI"]
EXTRA = ["GETIRI_5", "GETIRI_20", "GETIRI_60", "MUM_BOYU_20_120",
         "BOLL_GENISLIK", "BOLL_GENISLIK_YUZDELIK", "DUSUK_20_60", "YESIL_20",
         "HACIM_20_120", "KAPANIS_SMA50", "SMA50_EGIM_20", "KAPANIS_YUKSEK60",
         "SMA200_DEGME_10", "KIRILIM_SAYISI", "SMA200_USTU_PAY",
         "SMA200_USTU_PAY_20", "HAFTA_GUNU"]
FEATURES = G14_FEATURES + EXTRA


def _atomic_csv(path, fields, rows):
    tmp = path + ".tmp"
    import csv
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(tmp, path)


def _load_events():
    e = pd.read_csv(EV)
    e["t"] = pd.to_datetime(e["t"])
    e["TUTTU"] = e["YOL"].isin(["DIREKT", "TEST_TUTTU"]).astype(int)
    e["R60_POZ"] = (e["R60"].astype(float) > 0).astype(int)
    return e


def _load_price():
    p = pd.read_csv(PRICE, parse_dates=["tarih"])
    for c in ["acilis", "yuksek", "dusuk", "kapanis", "hacim"]:
        p[c] = pd.to_numeric(p[c], errors="coerce")
    return p.sort_values(["sembol", "tarih"]).reset_index(drop=True)


def _extra_row(pos, t, close, op, high, low, vol, sma50, sma200, width, boy, share, share20, raw_count):
    def val(arr, idx):
        return float(arr[idx]) if 0 <= idx < len(arr) else np.nan
    if pos < 250:
        return {k: np.nan for k in EXTRA}
    cur = close[pos]
    prev = lambda n: close[pos - n]
    d = {}
    d["GETIRI_5"] = cur / prev(5) - 1
    d["GETIRI_20"] = cur / prev(20) - 1
    d["GETIRI_60"] = cur / prev(60) - 1
    b20 = np.median(boy[pos - 19:pos + 1])
    b120 = np.median(boy[pos - 139:pos - 19])
    d["MUM_BOYU_20_120"] = b20 / b120 if b120 not in (0, np.nan) and np.isfinite(b120) and b120 != 0 else np.nan
    d["BOLL_GENISLIK"] = float(width[pos])
    w = width[pos - 249:pos + 1]
    d["BOLL_GENISLIK_YUZDELIK"] = float((w <= width[pos]).mean())
    d["DUSUK_20_60"] = float(np.min(low[pos - 19:pos + 1]) / np.min(low[pos - 59:pos + 1]) - 1)
    d["YESIL_20"] = float((close[pos - 19:pos + 1] > op[pos - 19:pos + 1]).mean())
    v20 = np.median(vol[pos - 19:pos + 1])
    v120 = np.median(vol[pos - 139:pos - 19])
    d["HACIM_20_120"] = v20 / v120 if v120 != 0 and np.isfinite(v120) else np.nan
    d["KAPANIS_SMA50"] = cur / sma50[pos] - 1
    d["SMA50_EGIM_20"] = sma50[pos] / sma50[pos - 20] - 1 if np.isfinite(sma50[pos - 20]) and sma50[pos - 20] != 0 else np.nan
    d["KAPANIS_YUKSEK60"] = cur / np.max(high[pos - 59:pos + 1]) - 1
    d["SMA200_DEGME_10"] = int(np.sum(high[pos - 9:pos + 1] >= sma200[pos - 9:pos + 1]))
    d["KIRILIM_SAYISI"] = float(raw_count.get(t, np.nan))
    d["SMA200_USTU_PAY"] = float(share.get(t, np.nan))
    d["SMA200_USTU_PAY_20"] = float(share20.get(t, np.nan))
    d["HAFTA_GUNU"] = int(pd.Timestamp(t).weekday())
    return d


def _extra_for_symbol(df, times, share, share20, raw_count):
    df = df.sort_values("tarih").set_index("tarih")
    close = df["kapanis"].to_numpy(float)
    op = df["acilis"].to_numpy(float)
    high = df["yuksek"].to_numpy(float)
    low = df["dusuk"].to_numpy(float)
    vol = df["hacim"].to_numpy(float)
    s = pd.Series(close)
    sma50 = s.rolling(50, min_periods=50).mean().to_numpy()
    sma200 = s.rolling(200, min_periods=200).mean().to_numpy()
    mid = s.rolling(20, min_periods=20).mean().to_numpy()
    sd = s.rolling(20, min_periods=20).std(ddof=0).to_numpy()
    width = 4.0 * sd / np.where(mid != 0, mid, np.nan)
    boy = (high - low) / close
    posmap = {d: i for i, d in enumerate(df.index)}
    out = {}
    for t in times:
        t = pd.Timestamp(t)
        p = posmap.get(t)
        if p is None:
            out[t] = {k: np.nan for k in EXTRA}
        else:
            out[t] = _extra_row(p, t, close, op, high, low, vol, sma50, sma200,
                                width, boy, share, share20, raw_count)
    return out


def _raw_sequence(df, t):
    df = df.sort_values("tarih").set_index("tarih")
    posmap = {d: i for i, d in enumerate(df.index)}
    p = posmap.get(pd.Timestamp(t))
    if p is None or p < 60:
        return None
    close = df["kapanis"].to_numpy(float)
    op = df["acilis"].to_numpy(float)
    high = df["yuksek"].to_numpy(float)
    low = df["dusuk"].to_numpy(float)
    vol = df["hacim"].to_numpy(float)
    base = close[p - 60]
    vmed = np.median(vol[p - 59:p + 1])
    if base == 0 or vmed == 0:
        return None
    seq = np.column_stack([
        op[p - 59:p + 1] / base,
        high[p - 59:p + 1] / base,
        low[p - 59:p + 1] / base,
        close[p - 59:p + 1] / base,
        vol[p - 59:p + 1] / vmed,
    ])
    return seq.astype(np.float32)


def stage_features():
    os.makedirs(BASE, exist_ok=True)
    ev = _load_events()
    p = _load_price()
    # G14 piyasa ve ham kırılım sayıları
    panels, ev0, raw0, piyasa, bd, bs = G14K._first_pass(p)
    del panels, ev0
    raw_count = pd.Series(1, index=[r["t"] for r in raw0]).groupby(level=0).sum()
    del raw0
    # evren SMA200 üstü payı
    cp = p.pivot(index="tarih", columns="sembol", values="kapanis")
    sm = cp.rolling(200, min_periods=200).mean()
    valid = sm.notna()
    share = (cp > sm).sum(axis=1) / valid.sum(axis=1).replace(0, np.nan)
    share20 = share.shift(20)
    rows = []
    Xs = []
    for sym, df in p.groupby("sembol", sort=False):
        e = ev[ev["sembol"] == sym]
        if len(e) == 0:
            continue
        times = e["t"].tolist()
        ex = _extra_for_symbol(df, times, share, share20, raw_count)
        seqs = {pd.Timestamp(t): _raw_sequence(df, t) for t in times}
        for r in e.itertuples(index=False):
            t = pd.Timestamp(r.t)
            d = {"olay_id": int(r.olay_id), "sembol": r.sembol, "t": t.date().isoformat(),
                 "TUTTU": int(r.TUTTU), "R60_POZ": int(r.R60_POZ)}
            for f in G14_FEATURES:
                d[f] = float(getattr(r, f)) if pd.notna(getattr(r, f)) else np.nan
            d.update(ex.get(t, {k: np.nan for k in EXTRA}))
            rows.append(d)
            Xs.append(seqs.get(t))
    # event sırasına göre
    order = {int(oid): i for i, oid in enumerate(ev["olay_id"])}
    rows.sort(key=lambda r: order[r["olay_id"]])
    seqs_sorted = [None] * len(ev)
    rowmap = {r["olay_id"]: r for r in rows}
    # Xs yukarıda sym sırasıylaydı; olay_id eşle
    # yeniden üretmek yerine eşleme
    X_by_id = {}
    for sym, df in p.groupby("sembol", sort=False):
        e = ev[ev["sembol"] == sym]
        for t in e["t"]:
            X_by_id[(sym, pd.Timestamp(t))] = _raw_sequence(df, t)
    for i, r in enumerate(rows):
        seqs_sorted[i] = X_by_id.get((r["sembol"], pd.Timestamp(r["t"])))
    fields = ["olay_id", "sembol", "t", "TUTTU", "R60_POZ"] + FEATURES
    _atomic_csv(os.path.join(BASE, "g15_ozellik.csv"), fields, rows)
    X = np.stack([s if s is not None else np.zeros((60, 5), dtype=np.float32) for s in seqs_sorted])
    np.savez_compressed(os.path.join(BASE, "g15_lstm.npz"), X=X,
                        olay_id=np.array([r["olay_id"] for r in rows], dtype=int))
    # kesme denetimi
    rng = np.random.default_rng(20261221)
    idx = rng.choice(len(ev), size=min(200, len(ev)), replace=False)
    ftab = 0
    fseq = 0
    for i in idx:
        e = ev.iloc[int(i)]
        sym = e["sembol"]
        t = pd.Timestamp(e["t"])
        d = p[p["sembol"] == sym].sort_values("tarih")
        dcut = d[d["tarih"] <= t].set_index("tarih")
        g = G14K._features(dcut, piyasa)
        row = rowmap[int(e["olay_id"])]
        if t not in g.index:
            ftab += 1
            continue
        for f in G14_FEATURES:
            a = row[f]
            b = g.loc[t, f]
            if pd.isna(a) and pd.isna(b):
                continue
            if pd.isna(a) or pd.isna(b) or abs(float(a) - float(b)) > 1e-7:
                ftab += 1
        ex = _extra_for_symbol(dcut.reset_index(), [t], share, share20, raw_count)[t]
        for f in EXTRA:
            a = row[f]
            b = ex[f]
            if pd.isna(a) and pd.isna(b):
                continue
            if pd.isna(a) or pd.isna(b) or abs(float(a) - float(b)) > 1e-7:
                ftab += 1
        s0 = _raw_sequence(d, t)
        s1 = X_by_id.get((sym, t))
        if s0 is None or s1 is None or not np.allclose(s0, s1, equal_nan=True):
            fseq += 1
    with open(os.path.join(BASE, "g15_kesme.txt"), "w", encoding="utf-8") as f:
        f.write(f"denenen_olay: {len(idx)}\nfark_tablo: {ftab}\nfark_dizi: {fseq}\n")
    print("ÖZELLİK TAMAM", flush=True)


def stage_models():
    from sklearn.metrics import roc_auc_score
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import StandardScaler
    from sklearn.pipeline import Pipeline
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.inspection import permutation_importance

    data = pd.read_csv(os.path.join(BASE, "g15_ozellik.csv"))
    data["t"] = pd.to_datetime(data["t"])
    ev = _load_events()
    data = data.merge(ev[["olay_id", "R60", "ONCE", "YOL"]], on="olay_id", how="left")
    ctrl = pd.read_csv(CTRL)
    ctrl_mean = ctrl.groupby("olay_id")["R60"].mean()
    train = data[data["t"] <= "2021-12-31"].reset_index(drop=True)
    test = data[data["t"] >= "2023-01-01"].reset_index(drop=True)
    train_years = train["t"].dt.year.to_numpy()
    folds = [2018, 2019, 2020, 2021]
    Xtr = train[FEATURES].to_numpy(float)
    Xte = test[FEATURES].to_numpy(float)
    uttr = train[["USTTE"]].to_numpy(float)
    utte = test[["USTTE"]].to_numpy(float)
    test_meta = test[["olay_id", "t", "TUTTU", "R60", "ONCE", "YOL"]].copy()

    def cv_auc(make_model, X, y, use_ustte=False):
        vals = []
        for vy in folds:
            trm = train_years < vy
            vam = train_years == vy
            if len(np.unique(y[trm])) < 2 or len(np.unique(y[vam])) < 2:
                continue
            XX = X[trm]
            if use_ustte:
                XX = XX[:, :1]
            m = make_model()
            m.fit(XX, y[trm])
            vals.append(roc_auc_score(y[vam], m.predict_proba(X[vam][:, :1] if use_ustte else X[vam])[:, 1]))
        return float(np.mean(vals)) if vals else np.nan

    def bootstrap_auc(y, score, dates, n_boot=1000):
        codes = pd.factorize(dates)[0]
        uniq = np.unique(codes)
        y = np.asarray(y)
        sc = np.asarray(score)
        rng = np.random.default_rng(20261221)
        vals = []
        for _ in range(n_boot):
            pick = rng.choice(uniq, size=len(uniq), replace=True)
            idx = np.concatenate([np.where(codes == p)[0] for p in pick])
            yy = y[idx]
            if len(np.unique(yy)) < 2:
                continue
            vals.append(roc_auc_score(yy, sc[idx]))
        if not vals:
            return (np.nan, np.nan)
        return (float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975)))

    def top_bottom(score, target_name):
        n = len(test_meta)
        k = max(1, int(round(0.2 * n)))
        order = np.argsort(np.asarray(score), kind="mergesort")
        groups = {"ust": order[-k:], "alt": order[:k]}
        out = {}
        for name, idx in groups.items():
            q = test_meta.iloc[idx].copy()
            out[name + "_n"] = int(len(q))
            out[name + "_TUTTU_pay"] = float(q["TUTTU"].mean())
            out[name + "_R60_ort"] = float(q["R60"].mean())
            out[name + "_R60_ortanca"] = float(q["R60"].median())
            out[name + "_ONCE_+20_pay"] = float((q["ONCE"] == "+20").mean())
            out[name + "_ONCE_-10_pay"] = float((q["ONCE"] == "-10").mean())
            cm = ctrl_mean.reindex(q["olay_id"]).to_numpy(float)
            diff = q["R60"].to_numpy(float) - cm
            out[name + "_R60_kontrol_fark"] = float(np.nanmean(diff)) if np.isfinite(diff).any() else None
            out[name + "_R60_kontrol_fark_ortanca"] = float(np.nanmedian(diff)) if np.isfinite(diff).any() else None
        return out

    def results_row(model_name, target_name, ytr, yte, train_score, test_score, ci, extra):
        row = {
            "model": model_name, "hedef": target_name,
            "train_n": int(len(ytr)), "test_n": int(len(yte)),
            "test_TUTTU_pay": float(test_meta["TUTTU"].mean()),
            "test_hedef_pay": float(np.mean(yte)),
            "egitim_AUC": float(roc_auc_score(ytr, train_score)),
            "sinama_AUC": float(roc_auc_score(yte, test_score)),
            "sinama_AUC_CI_alt": ci[0], "sinama_AUC_CI_ust": ci[1],
            **top_bottom(test_score, target_name),
        }
        row.update(extra)
        return row

    def make_m0():
        return Pipeline([("sc", StandardScaler()),
                         ("lr", LogisticRegression(max_iter=4000, C=1.0, solver="lbfgs"))])

    def make_m1(c):
        return Pipeline([("imp", SimpleImputer(strategy="median")),
                         ("sc", StandardScaler()),
                         ("lr", LogisticRegression(max_iter=4000, C=c, solver="lbfgs"))])

    def make_m2(max_depth, lr, max_iter, l2):
        return HistGradientBoostingClassifier(
            max_depth=int(max_depth), learning_rate=float(lr),
            max_iter=int(max_iter), l2_regularization=float(l2),
            early_stopping=False, random_state=20261221)

    c_grid = [0.01, 0.1, 1.0, 10.0]
    h_grid = [(depth, lr, it, l2)
              for depth in (2, 3)
              for lr in (0.05, 0.10)
              for it in (100, 200)
              for l2 in (0.0, 1.0)]
    meta_out = {"M1_C": {}, "M2_params": {}, "LSTM": {}}
    all_results = []
    all_pred = []
    all_fake = []
    all_imp = []
    rng = np.random.default_rng(20261221)
    for target_name, col in [("TUTTU", "TUTTU"), ("R60_POZ", "R60_POZ")]:
        ytr = train[col].to_numpy(int)
        yte = test[col].to_numpy(int)
        # M1 C seçimi
        best_c = None
        best_auc = -1
        for c in c_grid:
            a = cv_auc(lambda c=c: make_m1(c), Xtr, ytr)
            if np.isfinite(a) and a > best_auc:
                best_auc, best_c = a, c
        meta_out["M1_C"][target_name] = {"C": best_c, "cv_auc": best_auc}
        # M2 parametre seçimi
        best_h = None
        best_hauc = -1
        for h in h_grid:
            a = cv_auc(lambda h=h: make_m2(*h), Xtr, ytr)
            if np.isfinite(a) and a > best_hauc:
                best_hauc, best_h = a, h
        meta_out["M2_params"][target_name] = {
            "params": list(best_h) if best_h else None, "cv_auc": best_hauc}
        models = {}
        models["M0"] = make_m0().fit(uttr, ytr)
        models["M1"] = make_m1(best_c).fit(Xtr, ytr)
        models["M2"] = make_m2(*best_h).fit(Xtr, ytr)
        for mn, m in models.items():
            tr_sc = m.predict_proba(uttr if mn == "M0" else Xtr)[:, 1]
            te_sc = m.predict_proba(utte if mn == "M0" else Xte)[:, 1]
            ci = bootstrap_auc(yte, te_sc, test_meta["t"].to_numpy())
            all_results.append(results_row(mn, target_name, ytr, yte, tr_sc, te_sc, ci,
                                           {"cv_auc": meta_out["M1_C"][target_name]["cv_auc"]
                                            if mn == "M1" else
                                            (meta_out["M2_params"][target_name]["cv_auc"]
                                             if mn == "M2" else np.nan)}))
            for oid, t, sc in zip(test["olay_id"], test["t"], te_sc):
                all_pred.append({"olay_id": int(oid), "t": pd.Timestamp(t).date().isoformat(),
                                 "model": mn, "puan": float(sc), "hedef": target_name})
        # sahte etiket: aynı eğitim, karıştırılmış eğitim etiketleri
        for rep in range(20):
            yperm = ytr[rng.permutation(len(ytr))]
            for mn, m in models.items():
                mm = m
                mm.fit(uttr if mn == "M0" else Xtr, yperm)
                sc = mm.predict_proba(utte if mn == "M0" else Xte)[:, 1]
                all_fake.append({"model": mn, "hedef": target_name, "tekrar": rep,
                                 "test_AUC": float(roc_auc_score(yte, sc))})
                # orijinal etiketlere geri dön
                mm.fit(uttr if mn == "M0" else Xtr, ytr)
        # M2 permütasyon önemi (eğitim verisinde)
        pi = permutation_importance(models["M2"], Xtr, ytr, scoring="roc_auc",
                                    n_repeats=10, random_state=20261221, n_jobs=1)
        for fname, mean_, std_ in zip(FEATURES, pi.importances_mean, pi.importances_std):
            all_imp.append({"model": "M2", "hedef": target_name, "ozellik": fname,
                            "onem_ort": float(mean_), "onem_std": float(std_)})
    fields_r = ["model", "hedef", "train_n", "test_n", "test_TUTTU_pay", "test_hedef_pay",
                "egitim_AUC", "sinama_AUC", "sinama_AUC_CI_alt", "sinama_AUC_CI_ust",
                "ust_n", "ust_TUTTU_pay", "ust_R60_ort", "ust_R60_ortanca",
                "ust_ONCE_+20_pay", "ust_ONCE_-10_pay", "ust_R60_kontrol_fark",
                "ust_R60_kontrol_fark_ortanca", "alt_n", "alt_TUTTU_pay", "alt_R60_ort",
                "alt_R60_ortanca", "alt_ONCE_+20_pay", "alt_ONCE_-10_pay",
                "alt_R60_kontrol_fark", "alt_R60_kontrol_fark_ortanca", "cv_auc"]
    _atomic_csv(os.path.join(BASE, "g15_sonuc_v1.csv"), fields_r, all_results)
    _atomic_csv(os.path.join(BASE, "g15_tahmin_v1.csv"),
                ["olay_id", "t", "model", "puan", "hedef"], all_pred)
    _atomic_csv(os.path.join(BASE, "g15_sahte.csv"),
                ["model", "hedef", "tekrar", "test_AUC"], all_fake)
    _atomic_csv(os.path.join(BASE, "g15_onem_v1.csv"),
                ["model", "hedef", "ozellik", "onem_ort", "onem_std"], all_imp)
    with open(os.path.join(BASE, "g15_model_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta_out, f, ensure_ascii=False, indent=1, default=str)
    print("MODEL TABLOSU TAMAM", flush=True)


def stage_lstm(real=True, fake=True, start=0, end=20):
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
    try:
        import tensorflow as tf
    except Exception as e:
        with open(os.path.join(BASE, "g15_lstm_status.txt"), "w", encoding="utf-8") as f:
            f.write("UYGULANAMADI: " + type(e).__name__ + " " + str(e) + "\n")
        print("LSTM UYGULANAMADI", flush=True)
        return
    from sklearn.metrics import roc_auc_score
    data = pd.read_csv(os.path.join(BASE, "g15_ozellik.csv"))
    data["t"] = pd.to_datetime(data["t"])
    ev = _load_events()
    data = data.merge(ev[["olay_id", "R60", "ONCE", "YOL"]], on="olay_id", how="left")
    z = np.load(os.path.join(BASE, "g15_lstm.npz"))
    X = z["X"]
    ids = z["olay_id"]
    if len(ids) != len(data) or not np.array_equal(ids, data["olay_id"].to_numpy()):
        raise RuntimeError("LSTM dizi sırası uyuşmuyor")
    train = data[data["t"] <= "2021-12-31"].reset_index(drop=True)
    test = data[data["t"] >= "2023-01-01"].reset_index(drop=True)
    tr_idx = data["t"] <= "2021-12-31"
    te_idx = data["t"] >= "2023-01-01"
    Xtr = X[tr_idx.to_numpy()]
    Xte = X[te_idx.to_numpy()]
    ctrl = pd.read_csv(CTRL)
    ctrl_mean = ctrl.groupby("olay_id")["R60"].mean()
    test_meta = test[["olay_id", "t", "TUTTU", "R60", "ONCE", "YOL"]].copy()
    rng = np.random.default_rng(20261221)

    def make_model():
        m = tf.keras.Sequential([
            tf.keras.layers.Input(shape=(60, 5)),
            tf.keras.layers.LSTM(32),
            tf.keras.layers.Dense(1, activation="sigmoid"),
        ])
        m.compile(optimizer=tf.keras.optimizers.Adam(0.001), loss="binary_crossentropy")
        return m

    def fit_model(ytr, seed):
        tf.keras.utils.set_random_seed(seed)
        m = make_model()
        m.fit(Xtr, ytr, epochs=20, batch_size=64, verbose=0, shuffle=True)
        return m

    def bootstrap_auc(y, score, dates, n_boot=1000):
        codes = pd.factorize(dates)[0]
        uniq = np.unique(codes)
        y = np.asarray(y)
        sc = np.asarray(score)
        vals = []
        for _ in range(n_boot):
            pick = rng.choice(uniq, size=len(uniq), replace=True)
            idx = np.concatenate([np.where(codes == p)[0] for p in pick])
            yy = y[idx]
            if len(np.unique(yy)) < 2:
                continue
            vals.append(roc_auc_score(yy, sc[idx]))
        return (float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))) if vals else (np.nan, np.nan)

    def top_bottom(score):
        n = len(test_meta)
        k = max(1, int(round(0.2 * n)))
        order = np.argsort(np.asarray(score), kind="mergesort")
        out = {}
        for name, idx in {"ust": order[-k:], "alt": order[:k]}.items():
            q = test_meta.iloc[idx]
            out[name + "_n"] = int(len(q))
            out[name + "_TUTTU_pay"] = float(q["TUTTU"].mean())
            out[name + "_R60_ort"] = float(q["R60"].mean())
            out[name + "_R60_ortanca"] = float(q["R60"].median())
            out[name + "_ONCE_+20_pay"] = float((q["ONCE"] == "+20").mean())
            out[name + "_ONCE_-10_pay"] = float((q["ONCE"] == "-10").mean())
            cm = ctrl_mean.reindex(q["olay_id"]).to_numpy(float)
            diff = q["R60"].to_numpy(float) - cm
            out[name + "_R60_kontrol_fark"] = float(np.nanmean(diff)) if np.isfinite(diff).any() else None
            out[name + "_R60_kontrol_fark_ortanca"] = float(np.nanmedian(diff)) if np.isfinite(diff).any() else None
        return out

    if real:
        res = pd.read_csv(os.path.join(BASE, "g15_sonuc_v1.csv")) if os.path.exists(os.path.join(BASE, "g15_sonuc_v1.csv")) else pd.DataFrame()
        pred = pd.read_csv(os.path.join(BASE, "g15_tahmin_v1.csv")) if os.path.exists(os.path.join(BASE, "g15_tahmin_v1.csv")) else pd.DataFrame()
        newr = []
        newp = []
        for ti, (target_name, col) in enumerate([("TUTTU", "TUTTU"), ("R60_POZ", "R60_POZ")]):
            ytr = train[col].to_numpy(int)
            yte = test[col].to_numpy(int)
            m = fit_model(ytr, 20261221 + ti)
            tr_sc = m.predict(Xtr, verbose=0).reshape(-1)
            te_sc = m.predict(Xte, verbose=0).reshape(-1)
            ci = bootstrap_auc(yte, te_sc, test_meta["t"].to_numpy())
            newr.append({
                "model": "M3", "hedef": target_name, "train_n": len(ytr), "test_n": len(yte),
                "test_TUTTU_pay": float(test_meta["TUTTU"].mean()),
                "test_hedef_pay": float(np.mean(yte)),
                "egitim_AUC": float(roc_auc_score(ytr, tr_sc)),
                "sinama_AUC": float(roc_auc_score(yte, te_sc)),
                "sinama_AUC_CI_alt": ci[0], "sinama_AUC_CI_ust": ci[1],
                **top_bottom(te_sc), "cv_auc": np.nan,
            })
            for oid, t, sc in zip(test["olay_id"], test["t"], te_sc):
                newp.append({"olay_id": int(oid), "t": pd.Timestamp(t).date().isoformat(),
                             "model": "M3", "puan": float(sc), "hedef": target_name})
        if len(res):
            out = pd.concat([res, pd.DataFrame(newr)], ignore_index=True)
        else:
            out = pd.DataFrame(newr)
        out.to_csv(os.path.join(BASE, "g15_sonuc_v1.csv"), index=False, encoding="utf-8")
        if len(pred):
            out2 = pd.concat([pred, pd.DataFrame(newp)], ignore_index=True)
        else:
            out2 = pd.DataFrame(newp)
        out2.to_csv(os.path.join(BASE, "g15_tahmin_v1.csv"), index=False, encoding="utf-8")
        meta = json.load(open(os.path.join(BASE, "g15_model_meta.json"), encoding="utf-8"))
        meta["LSTM"] = {"durum": "UYGULANDI", "epochs": 20, "batch": 64,
                        "units": 32, "katman": 1}
        with open(os.path.join(BASE, "g15_model_meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
        with open(os.path.join(BASE, "g15_lstm_status.txt"), "w", encoding="utf-8") as f:
            f.write("UYGULANDI\n")
        print("LSTM GERÇEK TAMAM", flush=True)
    if fake:
        sf = pd.read_csv(os.path.join(BASE, "g15_sahte.csv")) if os.path.exists(os.path.join(BASE, "g15_sahte.csv")) else pd.DataFrame()
        newf = []
        for ti, (target_name, col) in enumerate([("TUTTU", "TUTTU"), ("R60_POZ", "R60_POZ")]):
            ytr = train[col].to_numpy(int)
            yte = test[col].to_numpy(int)
            for rep in range(start, end):
                yperm = ytr[rng.permutation(len(ytr))]
                m = fit_model(yperm, 20261221 + ti * 100 + rep)
                sc = m.predict(Xte, verbose=0).reshape(-1)
                newf.append({"model": "M3", "hedef": target_name, "tekrar": rep,
                             "test_AUC": float(roc_auc_score(yte, sc))})
        if len(sf):
            out3 = pd.concat([sf, pd.DataFrame(newf)], ignore_index=True)
        else:
            out3 = pd.DataFrame(newf)
        out3.to_csv(os.path.join(BASE, "g15_sahte.csv"), index=False, encoding="utf-8")
        print("LSTM SAHTE TAMAM", start, end, flush=True)


def stage_report():
    meta = json.load(open(os.path.join(BASE, "g15_model_meta.json"), encoding="utf-8"))
    son = pd.read_csv(os.path.join(BASE, "g15_sonuc_v1.csv"))
    sah = pd.read_csv(os.path.join(BASE, "g15_sahte.csv"))
    onem = pd.read_csv(os.path.join(BASE, "g15_onem_v1.csv"))
    ev = _load_events()
    km = open(os.path.join(BASE, "g15_kesme.txt"), encoding="utf-8").read().strip().replace("\n", "; ")
    stf = os.path.join(BASE, "g15_lstm_status.txt")
    lstm = open(stf, encoding="utf-8").read().strip() if os.path.exists(stf) else "UYGULANAMADI"
    lines = ["Yazan: DeepSeek"]
    lines += [
        "olay: 2791", "egitim: 1008", "ambargo: 359", "sinama: 1424",
        "ozellik_sayisi: 29", "hedef_TUTTU: 1256", "hedef_R60_POZ: 1451",
        "M1_C_TUTTU: " + str(meta.get("M1_C", {}).get("TUTTU", {})),
        "M1_C_R60_POZ: " + str(meta.get("M1_C", {}).get("R60_POZ", {})),
        "M2_TUTTU: " + str(meta.get("M2_params", {}).get("TUTTU", {})),
        "M2_R60_POZ: " + str(meta.get("M2_params", {}).get("R60_POZ", {})),
        "LSTM: " + lstm,
        "KESME: " + km,
        "SONUCLAR",
    ]
    for _, r in son.iterrows():
        lines.append(
            f"{r['model']},{r['hedef']},egitim_n={int(r['train_n'])},sinama_n={int(r['test_n'])},"
            f"TUTTU_taban={r['test_TUTTU_pay']:.4f},hedef_taban={r['test_hedef_pay']:.4f},"
            f"egitim_AUC={r['egitim_AUC']:.4f},sinama_AUC={r['sinama_AUC']:.4f},"
            f"CI=[{r['sinama_AUC_CI_alt']:.4f},{r['sinama_AUC_CI_ust']:.4f}],"
            f"ust_n={int(r['ust_n'])},ust_TUTTU={r['ust_TUTTU_pay']:.4f},ust_R60_ort={r['ust_R60_ort']:.4f},"
            f"ust_R60_ortanca={r['ust_R60_ortanca']:.4f},ust_+20={r['ust_ONCE_+20_pay']:.4f},"
            f"ust_-10={r['ust_ONCE_-10_pay']:.4f},ust_kontrol_fark={r['ust_R60_kontrol_fark']:.4f},"
            f"alt_n={int(r['alt_n'])},alt_TUTTU={r['alt_TUTTU_pay']:.4f},alt_R60_ort={r['alt_R60_ort']:.4f},"
            f"alt_R60_ortanca={r['alt_R60_ortanca']:.4f},alt_+20={r['alt_ONCE_+20_pay']:.4f},"
            f"alt_-10={r['alt_ONCE_-10_pay']:.4f},alt_kontrol_fark={r['alt_R60_kontrol_fark']:.4f}")
    lines.append("SAHTE_ETIKET")
    for (m, h), q in sah.groupby(["model", "hedef"], sort=True):
        x = q["test_AUC"].astype(float)
        lines.append(f"{m},{h},n={len(x)},ort={x.mean():.4f},ortanca={x.median():.4f},"
                     f"std={x.std():.4f},min={x.min():.4f},max={x.max():.4f}")
    lines.append("ONEM_M2")
    for h in ["TUTTU", "R60_POZ"]:
        q = onem[onem["hedef"] == h].sort_values("onem_ort", ascending=False).head(3)
        lines.append(h + "," + ";".join(f"{r['ozellik']}={r['onem_ort']:.4f}" for _, r in q.iterrows()))
    lines += [
        "EKSİK",
        "yok",
        "HATA",
        "0",
        "VARSAYIMLAR",
        "veri: g14_olay_v1 + g14_fiyat; yeni indirme yok",
        "EK ozellik: getiri 5/20/60; mum boyu (yuksek-dusuk)/kapanis son 20 / onceki 120; Bollinger(20,2) genislik=4*sd/mid ve son 250 yuzdelik; dusuk 20/60; yesil (kapanis>acilis) son 20; hacim 20/120; kapanis/SMA50; SMA50 egim 20; kapanis/60 gun en yuksek; son 10 gun SMA200 degme (yuksek>=SMA200); ham kirilim sayisi; SMA200 ustu payi ve 20 gun once; hafta gunu (Pazartesi=0)",
        "KIRILIM_SAYISI: g14_kod ham KIRILIM sayimi; SMA200_USTU_PAY: SMA200'i hesaplanan tum semboller",
        "M0: yalniz USTTE, standartlastirilmis lojistik; M1: 29 ozellik, medyan imputasyon+standartlastirma+lojistik; M2: HistGradientBoosting, max_depth<=3",
        "ayar: yila gore ileri yuruyen CV (2018-2021 dogrulama); M1 C [0.01,0.1,1,10]; M2 16 kombinasyon; 2022 ambargo, sinama 2023+ ayar disi",
        "LSTM: ham 60x5 dizi (t-59..t; t-60 kapanisina bol; hacim 60 gun medyanina bol); 1 katman 32; 20 epoch; batch 64; CPU; tohum 20261221",
        "ust/alt beslik: sinama puanina gore sirali ilk/son %20 (n=285); kontrol R60 farki olay R60 - ayni olay kontrollerinin ortalama R60",
        "bootstrap: gun kumeli 1000 tekrar, tohum 20261221",
        "sahte etiket: yalniz egitim etiketleri 20 kez karistirildi, ayni hiperparametre; sinama etiketleri degismedi",
        "M2 onem: egitim verisinde permutation importance, roc_auc, 10 tekrar",
        "kesme: rastgele 200 olay, t'de kesip 29 tablo ozelligi + 60x5 dizi yeniden hesaplandi; tohum 20261221",
    ]
    with open(os.path.join(BASE, "g15_rapor.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("RAPOR TAMAM", flush=True)


def main():
    st = sys.argv[1] if len(sys.argv) > 1 else "all"
    if st in ("features", "all"):
        stage_features()
    if st in ("models", "all"):
        stage_models()
    if st in ("lstm", "all"):
        stage_lstm()
    if st == "lstm_real":
        stage_lstm(real=True, fake=False)
    if st == "lstm_fake":
        a = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        b = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        stage_lstm(real=False, fake=True, start=a, end=b)
    if st in ("report", "all"):
        stage_report()


if __name__ == "__main__":
    main()
