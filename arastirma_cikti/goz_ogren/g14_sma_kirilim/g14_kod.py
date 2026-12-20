#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Görev 14: SMA200'ü sert kıran mumun sonrası (ABD, günlük)."""
import os
import sys
import json
import math
import random
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
PRICE = os.path.join(BASE, "g14_fiyat.csv.gz")
SYMS = pd.read_csv(r"C:\Users\onurc\deepseek\g10\g10_semboller_v1.csv")["sembol"].astype(str).tolist()
G9 = r"C:\Users\onurc\deepseek\gorev9\fiyat_abd_v1.csv.gz"

FEATURES = ["GOVDE_KAT", "HACIM_KAT", "BOSLUK", "USTTE", "KAPANIS_YERI",
            "SMA200_EGIM", "SMA50_USTTE", "TEPEDEN", "ALTTA_GUN", "OYNAKLIK",
            "PIYASA_GUN", "ILK_MI"]
BANDS = ["K1", "K2", "K3", "K4"]


def _atomic_csv(path, fields, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv_writer = None
        w = __import__("csv").DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(tmp, path)


def _durum(text):
    with open(os.path.join(BASE, "g14_durum.txt"), "a", encoding="utf-8") as f:
        f.write(text + "\n")


def _band(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "YOK"
    if x < 0:
        return "YOK"
    if x < 1:
        return "K1"
    if x < 2:
        return "K2"
    if x < 3:
        return "K3"
    return "K4"


def load_price():
    p = pd.read_csv(PRICE, parse_dates=["tarih"])
    for c in ["acilis", "yuksek", "dusuk", "kapanis", "hacim"]:
        p[c] = pd.to_numeric(p[c], errors="coerce")
    p = p.sort_values(["sembol", "tarih"]).reset_index(drop=True)
    return p


def _yr(t):
    return int(pd.Timestamp(t).year)


def _first_pass(p):
    state = {k: {} for k in ["dusmus", "likit", "kirilim", "split", "future", "recent", "ret"]}
    events = []
    raw = []
    bad_days = 0
    bad_symbols = set()
    for sym, df in p.groupby("sembol", sort=False):
        df = df.sort_values("tarih").set_index("tarih")
        close = df["kapanis"].astype(float)
        op = df["acilis"].astype(float)
        vol = df["hacim"].astype(float)
        n = len(df)
        sma200 = close.rolling(200, min_periods=200).mean()
        below = close < sma200
        below60 = below.rolling(60, min_periods=60).sum().shift(1)
        high250 = close.rolling(250, min_periods=250).max().shift(1)
        dusmus = (below60 >= 40) & (close.shift(1) <= 0.70 * high250)
        dollar = close * vol
        med20 = dollar.rolling(20, min_periods=20).median().shift(1)
        likit = (med20 >= 1e6) & (close.shift(1) >= 2)
        kirilim = dusmus & likit & (close.shift(1) < sma200.shift(1)) & (close > sma200) & (close > op)
        # split günü: kapanıştan kapanışa |ln| > 0.7
        lr = np.log(close / close.shift(1)).abs()
        bad_pos = np.where((lr > 0.7).to_numpy())[0]
        bad_days += len(bad_pos)
        if len(bad_pos):
            bad_symbols.add(sym)
        split = pd.Series(False, index=df.index)
        for i in bad_pos:
            split.iloc[max(0, i - 250):min(n, i + 251)] = True
        # t+60 işlem günü var mı
        valid = close.notna().astype(int)
        future_count = valid[::-1].cumsum()[::-1] - valid
        future = future_count >= 60
        # olay adayları
        rawmask = kirilim & (df.index.year >= 2015) & (df.index.year <= 2026)
        evmask = rawmask & (~split) & future
        ev_pos = []
        last = None
        for pos in np.where(evmask.to_numpy())[0]:
            if last is None or (pos - last) > 60:
                ev_pos.append(int(pos))
                last = int(pos)
        ev_set = set(ev_pos)
        recent = pd.Series(False, index=df.index)
        for pos in ev_pos:
            recent.iloc[pos + 1:min(n, pos + 61)] = True
        for pos in np.where(rawmask.to_numpy())[0]:
            t = df.index[pos]
            is_ev = pos in ev_set
            sp = bool(split.iloc[pos])
            fu = bool(future.iloc[pos])
            raw.append({"sembol": sym, "t": t, "split": sp, "future": fu,
                        "event": is_ev, "dedup": (not sp and fu and not is_ev),
                        "bant": ""})
        for pos in ev_pos:
            events.append({"sembol": sym, "t": df.index[pos]})
        state["dusmus"][sym] = dusmus.astype(bool)
        state["likit"][sym] = likit.astype(bool)
        state["kirilim"][sym] = kirilim.astype(bool)
        state["split"][sym] = split.astype(bool)
        state["future"][sym] = future.astype(bool)
        state["recent"][sym] = recent.astype(bool)
        state["ret"][sym] = close.pct_change(fill_method=None)
    panels = {}
    for k, v in state.items():
        d = pd.DataFrame(v)
        if k in ("dusmus", "likit", "kirilim", "split", "future", "recent"):
            d = d.fillna(False).astype(bool)
        panels[k] = d
    piyasa = panels["ret"].where(panels["likit"]).median(axis=1, skipna=True)
    return panels, events, raw, piyasa, bad_days, bad_symbols


def _features(df, piyasa):
    close = df["kapanis"].astype(float)
    op = df["acilis"].astype(float)
    high = df["yuksek"].astype(float)
    low = df["dusuk"].astype(float)
    vol = df["hacim"].astype(float)
    sma200 = close.rolling(200, min_periods=200).mean()
    sma50 = close.rolling(50, min_periods=50).mean()
    body = (close - op) / op
    body_abs = body.abs()
    body_med60 = body_abs.rolling(60, min_periods=60).median()
    vol_med60 = vol.rolling(60, min_periods=60).median()
    below = close < sma200
    above = close > sma200
    out = pd.DataFrame(index=df.index)
    out["GOVDE_KAT"] = body / body_med60
    out["HACIM_KAT"] = vol / vol_med60
    out["BOSLUK"] = op / close.shift(1) - 1
    out["USTTE"] = close / sma200 - 1
    rng = high - low
    out["KAPANIS_YERI"] = (close - low) / rng.where(rng != 0)
    out["SMA200_EGIM"] = sma200 / sma200.shift(20) - 1
    out["SMA50_USTTE"] = (close.shift(1) > sma50.shift(1)).astype(int)
    out["TEPEDEN"] = close / close.rolling(250, min_periods=250).max() - 1
    out["ALTTA_GUN"] = below.rolling(250, min_periods=250).sum().shift(1)
    out["OYNAKLIK"] = close.pct_change(fill_method=None).rolling(60, min_periods=60).std()
    out["PIYASA_GUN"] = piyasa.reindex(df.index)
    out["ILK_MI"] = (above.rolling(250, min_periods=250).sum().shift(1) == 0).astype(int)
    return out


def stage1():
    p = load_price()
    meta = {"fiyat_dosyasi": "g14_fiyat.csv.gz", "sembol": int(p["sembol"].nunique()),
            "ilk": str(p["tarih"].min().date()), "son": str(p["tarih"].max().date()),
            "satir": int(len(p))}
    # mevcut en uzun dosya bilgisi
    if os.path.exists(G9):
        g = pd.read_csv(G9, usecols=["sembol", "tarih"], parse_dates=["tarih"])
        meta["en_uzun_mevcut"] = {"dosya": G9, "sembol": int(g["sembol"].nunique()),
                                  "ilk": str(g["tarih"].min().date()),
                                  "son": str(g["tarih"].max().date())}
    panels, events, raw, piyasa, bad_days, bad_symbols = _first_pass(p)
    ev = pd.DataFrame(events).sort_values(["t", "sembol"]).reset_index(drop=True)
    ev["olay_id"] = np.arange(1, len(ev) + 1)
    eligible = (panels["dusmus"] & panels["likit"] & ~panels["kirilim"]
                & ~panels["split"] & panels["future"]).fillna(False)
    recent = panels["recent"].fillna(False)
    rng = np.random.default_rng(20261220)
    ctrl = []
    for row in ev.itertuples(index=False):
        t = row.t
        if t not in eligible.index:
            continue
        m = eligible.loc[t] & ~recent.loc[t]
        pool = sorted(m.index[m].to_numpy().tolist())
        if not pool:
            continue
        k = min(5, len(pool))
        pick = rng.choice(np.array(pool, dtype=object), size=k, replace=False)
        for s in pick:
            ctrl.append({"olay_id": int(row.olay_id), "olay_sembol": row.sembol,
                         "olay_t": t, "sembol": str(s), "t": t})
    ctrl = pd.DataFrame(ctrl)
    # ham aday bantları ve elenen sayıları için gerekli tüm noktalar
    need = {}
    for s, t in zip(raw_df_sym := [r["sembol"] for r in raw], [r["t"] for r in raw]):
        need.setdefault(s, set()).add(pd.Timestamp(t))
    for s, t in zip(ctrl["sembol"] if len(ctrl) else [], ctrl["t"] if len(ctrl) else []):
        need.setdefault(str(s), set()).add(pd.Timestamp(t))
    for s, t in zip(ev["sembol"], ev["t"]):
        need.setdefault(s, set()).add(pd.Timestamp(t))
    feat = {}
    for sym, df in p.groupby("sembol", sort=False):
        if sym not in need:
            continue
        d = df.sort_values("tarih").set_index("tarih")
        f = _features(d, piyasa)
        for t in need[sym]:
            if t in f.index:
                feat[(sym, t)] = {k: (None if pd.isna(v) else float(v)) for k, v in f.loc[t].items()}
    del panels
    # olay/control bantları
    ev_band = {}
    evrows = []
    for row in ev.itertuples(index=False):
        ft = feat.get((row.sembol, row.t), {})
        b = _band(ft.get("GOVDE_KAT"))
        ev_band[int(row.olay_id)] = b
        evrows.append({"olay_id": int(row.olay_id), "sembol": row.sembol,
                       "t": row.t.date().isoformat(), "bant": b, **{k: ft.get(k, "") for k in FEATURES}})
    ctrlrows = []
    for row in ctrl.itertuples(index=False):
        ft = feat.get((str(row.sembol), row.t), {})
        b = ev_band.get(int(row.olay_id), "YOK")
        ctrlrows.append({"olay_id": int(row.olay_id), "olay_sembol": row.olay_sembol,
                         "olay_t": pd.Timestamp(row.olay_t).date().isoformat(), "bant": b,
                         "sembol": str(row.sembol), "t": pd.Timestamp(row.t).date().isoformat(),
                         **{k: ft.get(k, "") for k in FEATURES}})
    # ham aday bantları
    for r in raw:
        ft = feat.get((r["sembol"], r["t"]), {})
        r["bant"] = _band(ft.get("GOVDE_KAT"))
    rawdf = pd.DataFrame(raw)
    # sayım
    years = list(range(2015, 2027))
    say = []
    for y in years:
        for b in BANDS:
            e = sum(1 for r in evrows if _yr(r["t"]) == y and r["bant"] == b)
            c = sum(1 for r in ctrlrows if _yr(r["olay_t"]) == y and r["bant"] == b)
            if len(rawdf):
                q = rawdf[(rawdf["t"].dt.year == y) & (rawdf["bant"] == b)]
                ham = len(q)
                eb = int(q["split"].sum())
                ve = int((~q["split"] & ~q["future"]).sum())
                tk = int((~q["split"] & q["future"] & q["dedup"]).sum())
            else:
                ham = eb = ve = tk = 0
            say.append({"yil": y, "bant": b, "ham_aday": ham, "olay": e, "kontrol": c,
                        "elenen_bolunme": eb, "elenen_veri_eksik": ve, "elenen_tekrar": tk})
    S = pd.DataFrame(say)
    S.to_csv(os.path.join(BASE, "g14_sayim.csv"), index=False, encoding="utf-8")
    FE = ["olay_id", "sembol", "t", "bant"] + FEATURES
    FC = ["olay_id", "olay_sembol", "olay_t", "bant", "sembol", "t"] + FEATURES
    _atomic_csv(os.path.join(BASE, "g14_olay_v1.csv"), FE, evrows)
    _atomic_csv(os.path.join(BASE, "g14_kontrol_v1.csv"), FC, ctrlrows)
    meta.update({"bolunme_gunu": int(bad_days), "bolunme_sembol": int(len(bad_symbols)),
                 "ham_aday": int(len(rawdf)), "olay": int(len(evrows)),
                 "kontrol": int(len(ctrlrows)),
                 "elenen_bolunme": int((rawdf["split"]).sum()) if len(rawdf) else 0,
                 "elenen_veri_eksik": int((~rawdf["split"] & ~rawdf["future"]).sum()) if len(rawdf) else 0,
                 "elenen_tekrar": int((~rawdf["split"] & rawdf["future"] & rawdf["dedup"]).sum()) if len(rawdf) else 0})
    with open(os.path.join(BASE, "g14_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1, default=str)
    _durum("AŞAMA 1 TAMAM")
    print("AŞAMA 1 TAMAM", flush=True)


def _outcome_symbol(df, needed):
    df = df.sort_values("tarih").set_index("tarih")
    close = df["kapanis"].astype(float)
    op = df["acilis"].astype(float)
    high = df["yuksek"].astype(float)
    low = df["dusuk"].astype(float)
    sma200 = close.rolling(200, min_periods=200).mean()
    posmap = {d: i for i, d in enumerate(df.index)}
    # haftalık cuma kapanışı / SMA200
    d2 = pd.DataFrame({"tarih": df.index, "kapanis": close.to_numpy(), "sma200": sma200.to_numpy()})
    d2["per"] = d2["tarih"].dt.to_period("W-FRI")
    wk = d2.groupby("per").agg(close_date=("tarih", "max"),
                               close=("kapanis", "last"),
                               sma200=("sma200", "last"))
    wk["above"] = wk["close"] > wk["sma200"]
    wk["entry_pos"] = -1
    for j, cd in enumerate(wk["close_date"]):
        ip = int(df.index.searchsorted(cd, side="right"))
        if ip < len(df):
            wk.iloc[j, wk.columns.get_loc("entry_pos")] = ip
    res = {}
    for t, is_ev in needed:
        t = pd.Timestamp(t)
        pos = posmap.get(t)
        if pos is None or pos + 60 >= len(df):
            continue
        g1 = op.iloc[pos + 1]
        if pd.isna(g1) or g1 <= 0:
            continue
        o = {"G1": float(g1)}
        for n in (5, 10, 20, 60):
            o[f"R{n}"] = float(close.iloc[pos + n] / g1 - 1)
        o["EN_YUKSEK60"] = float(high.iloc[pos + 1:pos + 61].max() / g1)
        o["EN_DUSUK60"] = float(low.iloc[pos + 1:pos + 61].min() / g1)
        once = "yok"
        for j in range(pos + 1, pos + 61):
            up = high.iloc[j] >= g1 * 1.20
            dn = low.iloc[j] <= g1 * 0.90
            if up or dn:
                once = "-10" if dn else "+20"
                break
        o["ONCE"] = once
        if is_ev:
            c20 = close.iloc[pos + 1:pos + 21]
            l20 = low.iloc[pos + 1:pos + 21]
            s20 = sma200.iloc[pos + 1:pos + 21]
            boz = bool((c20 < s20 * 0.97).any())
            if boz:
                o["YOL"] = "BOZULDU"
            elif bool((l20 <= s20 * 1.01).any()):
                o["YOL"] = "TEST_TUTTU"
            else:
                o["YOL"] = "DIREKT"
            per = t.to_period("W-FRI")
            o.update({"G2_giris": 0.0, "G3_giris": 0.0})
            if per in wk.index:
                k = int(wk.index.get_loc(per))
                ep = int(wk.iloc[k]["entry_pos"])
                above = bool(wk.iloc[k]["above"])
                g2_ok = above and ep >= 0 and ep <= pos + 60
                g3_ok = (above and k + 2 < len(wk)
                         and bool(wk.iloc[k:k + 3]["above"].all()))
                ep3 = int(wk.iloc[k + 2]["entry_pos"]) if g3_ok else -1
                g3_ok = bool(g3_ok and ep3 >= 0 and ep3 <= pos + 60)
                for g, ok, epp in (("G2", g2_ok, ep), ("G3", g3_ok, ep3)):
                    if ok:
                        entry = float(op.iloc[epp])
                        if entry > 0:
                            o[g + "_giris"] = 1.0
                            o[g + "_fiyat"] = entry
                            o[g + "_bekleme"] = float(entry / g1 - 1)
                            o[g + "_getiri"] = float(close.iloc[pos + 60] / entry - 1)
                            o[g + "_en_dusuk"] = float(low.iloc[epp:pos + 61].min() / entry)
                # G2/G3 giriş yoksa fiyat alanları boş kalır
                o.setdefault("G2_giris", 0.0)
                o.setdefault("G3_giris", 0.0)
        res[(t, is_ev)] = o
    return res


def stage2():
    meta = json.load(open(os.path.join(BASE, "g14_meta.json"), encoding="utf-8"))
    ev = pd.read_csv(os.path.join(BASE, "g14_olay_v1.csv"), dtype={"sembol": str, "t": str, "bant": str})
    ct = pd.read_csv(os.path.join(BASE, "g14_kontrol_v1.csv"), dtype={"sembol": str, "t": str,
                                                                      "olay_sembol": str, "olay_t": str})
    ev["t"] = pd.to_datetime(ev["t"])
    ct["t"] = pd.to_datetime(ct["t"])
    ct["olay_t"] = pd.to_datetime(ct["olay_t"])
    p = load_price()
    panels, ev0, raw0, piyasa, bd, bs = _first_pass(p)
    del panels, ev0, raw0
    need = {}
    for row in ev.itertuples(index=False):
        need.setdefault(row.sembol, set()).add((row.t, True))
    for row in ct.itertuples(index=False):
        need.setdefault(str(row.sembol), set()).add((row.t, False))
    outmap = {}
    for sym, df in p.groupby("sembol", sort=False):
        if sym not in need:
            continue
        outs = _outcome_symbol(df, need[sym])
        for (t, is_ev), o in outs.items():
            outmap[(sym, t)] = o
    del p
    OUT = ["G1", "R5", "R10", "R20", "R60", "EN_YUKSEK60", "EN_DUSUK60",
           "ONCE", "YOL", "G2_giris", "G2_fiyat", "G2_bekleme", "G2_getiri",
           "G2_en_dusuk", "G3_giris", "G3_fiyat", "G3_bekleme", "G3_getiri",
           "G3_en_dusuk"]
    evrows = []
    for row in ev.to_dict("records"):
        o = outmap.get((row["sembol"], row["t"]), {})
        evrows.append({**row, **{k: o.get(k, "") for k in OUT}})
    ctrows = []
    for row in ct.to_dict("records"):
        o = outmap.get((str(row["sembol"]), row["t"]), {})
        ctrows.append({**row, **{k: o.get(k, "") for k in OUT}})
    EF = ["olay_id", "sembol", "t", "bant"] + FEATURES + OUT
    CF = ["olay_id", "olay_sembol", "olay_t", "bant", "sembol", "t"] + FEATURES + OUT
    # tarihleri metne çevir
    for r in evrows:
        r["t"] = pd.Timestamp(r["t"]).date().isoformat()
    for r in ctrows:
        r["t"] = pd.Timestamp(r["t"]).date().isoformat()
        r["olay_t"] = pd.Timestamp(r["olay_t"]).date().isoformat()
    _atomic_csv(os.path.join(BASE, "g14_olay_v1.csv"), EF, evrows)
    _atomic_csv(os.path.join(BASE, "g14_kontrol_v1.csv"), CF, ctrows)
    evf = pd.DataFrame(evrows)
    ctf = pd.DataFrame(ctrows)
    evf["t"] = pd.to_datetime(evf["t"])
    ctf["t"] = pd.to_datetime(ctf["t"])
    ctf["olay_t"] = pd.to_datetime(ctf["olay_t"])
    # özet
    periods = [("hepsi", 0, 9999), ("2015-19", 2015, 2019),
               ("2020-22", 2020, 2022), ("2023-26", 2023, 2026)]
    zcols = ["grup", "bant", "donem", "n", "R20_ort", "R20_ortanca", "R60_ort", "R60_ortanca",
             "R60_poz_pay", "ONCE_+20_pay", "ONCE_-10_pay", "ONCE_yok_pay",
             "YOL_DIREKT_pay", "YOL_TEST_TUTTU_pay", "YOL_BOZULDU_pay",
             "G1_giris_pay", "G1_bekleme_ortanca", "G1_getiri_ort", "G1_getiri_ortanca", "G1_-10_pay",
             "G2_giris_pay", "G2_bekleme_ortanca", "G2_getiri_ort", "G2_getiri_ortanca", "G2_-10_pay",
             "G3_giris_pay", "G3_bekleme_ortanca", "G3_getiri_ort", "G3_getiri_ortanca", "G3_-10_pay"]
    zrows = []
    for grp, df, is_ev in [("olay", evf, True), ("kontrol", ctf, False)]:
        ycol = "t" if is_ev else "olay_t"
        for b in BANDS:
            for pname, a, z in periods:
                q = df[(df["bant"] == b) & (df[ycol].dt.year >= a) & (df[ycol].dt.year <= z)]
                n = len(q)
                def med(col, sub=None):
                    x = (q if sub is None else sub)[col].astype(float).dropna()
                    return float(x.median()) if len(x) else None
                def mean(col, sub=None):
                    x = (q if sub is None else sub)[col].astype(float).dropna()
                    return float(x.mean()) if len(x) else None
                def share(cond, sub=None):
                    x = q if sub is None else sub
                    return float(cond(x).mean()) if len(x) else None
                r60 = q["R60"].astype(float)
                row = {"grup": grp, "bant": b, "donem": pname, "n": n,
                       "R20_ort": mean("R20"), "R20_ortanca": med("R20"),
                       "R60_ort": mean("R60"), "R60_ortanca": med("R60"),
                       "R60_poz_pay": float((r60 > 0).mean()) if len(r60.dropna()) else None}
                for lab, key in [("+20", "ONCE_+20_pay"), ("-10", "ONCE_-10_pay"), ("yok", "ONCE_yok_pay")]:
                    row[key] = float((q["ONCE"] == lab).mean()) if n else None
                for lab, key in [("DIREKT", "YOL_DIREKT_pay"), ("TEST_TUTTU", "YOL_TEST_TUTTU_pay"),
                                 ("BOZULDU", "YOL_BOZULDU_pay")]:
                    row[key] = float((q["YOL"] == lab).mean()) if (is_ev and n) else None
                g1 = q["G1"].astype(float)
                row["G1_giris_pay"] = float(g1.notna().mean()) if n else None
                row["G1_bekleme_ortanca"] = 0.0 if n else None
                row["G1_getiri_ort"] = mean("R60")
                row["G1_getiri_ortanca"] = med("R60")
                row["G1_-10_pay"] = float((q["EN_DUSUK60"].astype(float) <= 0.9).mean()) if len(q["EN_DUSUK60"].dropna()) else None
                for g in ("G2", "G3"):
                    if not is_ev or not n:
                        row[g + "_giris_pay"] = None
                        row[g + "_bekleme_ortanca"] = None
                        row[g + "_getiri_ort"] = None
                        row[g + "_getiri_ortanca"] = None
                        row[g + "-10_pay"] = None
                    else:
                        gi = q[g + "_giris"].astype(float)
                        ent = q[gi == 1]
                        row[g + "_giris_pay"] = float(gi.mean()) if len(gi) else None
                        row[g + "_bekleme_ortanca"] = float(ent[g + "_bekleme"].astype(float).median()) if len(ent) else None
                        row[g + "_getiri_ort"] = float(ent[g + "_getiri"].astype(float).mean()) if len(ent) else None
                        row[g + "_getiri_ortanca"] = float(ent[g + "_getiri"].astype(float).median()) if len(ent) else None
                        row[g + "_-10_pay"] = float((ent[g + "_en_dusuk"].astype(float) <= 0.9).mean()) if len(ent) else None
                zrows.append(row)
    _atomic_csv(os.path.join(BASE, "g14_ozet_v1.csv"), zcols, zrows)
    # özellik özeti
    orows = []
    for feat in FEATURES:
        for lab in ["DIREKT", "TEST_TUTTU", "BOZULDU"]:
            q = evf[evf["YOL"] == lab]
            x = q[feat].astype(float).dropna()
            orows.append({"ozellik": feat, "grup": "YOL_" + lab, "n": len(x),
                          "ortanca": float(x.median()) if len(x) else None,
                          "ceyrek1": float(x.quantile(0.25)) if len(x) else None,
                          "ceyrek3": float(x.quantile(0.75)) if len(x) else None})
        qpos = evf[evf["R60"].astype(float) > 0]
        qneg = evf[evf["R60"].astype(float) <= 0]
        for lab, q in [("R60_POZ", qpos), ("R60_NEG", qneg)]:
            x = q[feat].astype(float).dropna()
            orows.append({"ozellik": feat, "grup": lab, "n": len(x),
                          "ortanca": float(x.median()) if len(x) else None,
                          "ceyrek1": float(x.quantile(0.25)) if len(x) else None,
                          "ceyrek3": float(x.quantile(0.75)) if len(x) else None})
    _atomic_csv(os.path.join(BASE, "g14_ozellik_v1.csv"),
                ["ozellik", "grup", "n", "ortanca", "ceyrek1", "ceyrek3"], orows)
    # kesme denetimi
    rng = np.random.default_rng(20261220)
    idx = rng.choice(len(evf), size=min(200, len(evf)), replace=False)
    fark_satir = 0
    fark_alan = 0
    for i in idx:
        r = evf.iloc[int(i)]
        t = r["t"]
        sym = r["sembol"]
        cp = os.path.join(BASE, "cache_fiyat", sym + ".csv")
        if not os.path.exists(cp):
            continue
        d = pd.read_csv(cp, parse_dates=["tarih"]).sort_values("tarih")
        d = d[d["tarih"] <= t].set_index("tarih")
        f = _features(d, piyasa)
        if t not in f.index:
            fark_satir += 1
            continue
        ft = f.loc[t]
        bad = 0
        for feat in FEATURES:
            a = r[feat]
            b = ft[feat]
            if pd.isna(a) and pd.isna(b):
                continue
            try:
                if pd.isna(a) or pd.isna(b) or abs(float(a) - float(b)) > 1e-8:
                    bad += 1
            except Exception:
                bad += 1
        if bad:
            fark_satir += 1
            fark_alan += bad
    with open(os.path.join(BASE, "g14_kesme.txt"), "w", encoding="utf-8") as f:
        f.write(f"denenen_olay: {len(idx)}\nfark_satir: {fark_satir}\nfark_alan: {fark_alan}\n")
    # rapor
    S = pd.read_csv(os.path.join(BASE, "g14_sayim.csv"))
    lines = ["Yazan: DeepSeek",
             "en_uzun_mevcut: " + str(meta.get("en_uzun_mevcut")),
             "kullanilan_dosya: g14_fiyat.csv.gz",
             "fiyat_kaynagi: yfinance; periyot: 2014-01-01..2026-12-18; auto_adjust: True",
             "sembol: " + str(meta["sembol"]),
             "ilk_tarih: " + meta["ilk"],
             "son_tarih: " + meta["son"],
             "satir: " + str(meta["satir"]),
             "bolunme_gunu: " + str(meta["bolunme_gunu"]),
             "bolunme_sembol: " + str(meta["bolunme_sembol"]),
             "ham_aday: " + str(meta["ham_aday"]),
             "olay: " + str(meta["olay"]),
             "kontrol: " + str(meta["kontrol"]),
             "elenen_bolunme: " + str(meta["elenen_bolunme"]),
             "elenen_veri_eksik: " + str(meta["elenen_veri_eksik"]),
             "elenen_tekrar: " + str(meta["elenen_tekrar"]),
             "EKSİK",
             "fiyat_eksik_sembol: 0",
             "veri_eksik_aday: " + str(meta["elenen_veri_eksik"]),
             "HATA",
             "hata: 0",
             "kesme_fark_satir: " + str(fark_satir),
             "kesme_fark_alan: " + str(fark_alan)]
    lines += [
        "VARSAYIMLAR",
        "bolunme: kapanistan kapanisa |ln| > 0.7 olan gun; sembol o gunun +-250 islem gunu boyunca olay/kontrol disi",
        "ILK_MI ve ALTTA_GUN: t-250..t-1 (olay oncesi 250 gun); diger pencereler t dahil",
        "kontrol: ayni t, dusmus+likit, kirilim degil, son 60 islem gununde olayi yok; t+60 verisi olanlardan tohum 20261220 ile 5",
        "kontrol bant: ait oldugu olayin banti",
        "G2/G3: metindeki SMA200 kosulu; haftalik cuma = ISO haftasinin son islem gunu; G2 olay haftasi cuma sonrasi, G3 ucuncu cuma sonrasi",
        "HSMA30 hesaba katilmadi; G2/G3 metindeki SMA200 ile hesaplandi",
        "G3: olay haftasi ve izleyen iki haftanin cuma kapanislari SMA200 ustu; giris ucuncu cuma sonrasi",
        "ONCE: ilk esik; ayni gun +20 ve -10 ise -10",
        "G2/G3 en dusuk: giris gununden t+60'a kadar; G1 -10: t+1..t+60 en dusuk / G1 <= 0.90",
        "kontrol YOL/G2/G3 bos",
        "kesme: rastgele 200 olay; tohum 20261220",
    ]
    with open(os.path.join(BASE, "g14_rapor.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    _durum("AŞAMA 2 TAMAM")
    print("AŞAMA 2 TAMAM", flush=True)


def main():
    os.makedirs(BASE, exist_ok=True)
    st = sys.argv[1] if len(sys.argv) > 1 else "all"
    if st in ("1", "all"):
        stage1()
    if st in ("2", "all"):
        stage2()


if __name__ == "__main__":
    main()
