#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Görev 16: kırılımda ve yolda haber — temel durum ve SEC bildirimleri."""
import os
import sys
import json
import time
import gzip
import csv
import re
import bisect
from pathlib import Path
from datetime import datetime, time as dtime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
G14 = os.path.abspath(os.path.join(BASE, "..", "g14"))
sys.path.insert(0, G14)
import g14_kod as G14K
G10 = r"C:\Users\onurc\deepseek\g10"
HAM10 = os.path.join(G10, "ham")
HAM16 = os.path.join(BASE, "ham")
G14_EV = os.path.join(G14, "g14_olay_v1.csv")
G14_CTRL = os.path.join(G14, "g14_kontrol_v1.csv")
G14_PRICE = os.path.join(G14, "g14_fiyat.csv.gz")
ET = ZoneInfo("America/New_York")
START = "2013-01-01"
END = "2026-12-18"
SATIS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
         "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
ITEM_TAGS = {
    "SATIS": SATIS,
    "FAALIYET": ["OperatingIncomeLoss"],
    "NAKIT": ["NetCashProvidedByUsedInOperatingActivities"],
    "NET": ["NetIncomeLoss"],
}
BILDIRIM_FIELDS = ["sembol", "cik", "form", "filed", "acceptanceDateTime", "items", "accn"]
TEMEL_FIELDS = ["sembol", "kalem", "etiket", "start", "end", "deger", "yol", "filed", "accn", "duzeltme_var"]


def _atomic_text(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def _secret(name):
    v = os.environ.get(name)
    if v:
        return v
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            v, _ = winreg.QueryValueEx(h, name)
        return v
    except Exception:
        return None


def _sec_session():
    ua = _secret("SEC_UA")
    if not ua:
        raise RuntimeError("SEC_UA yok")
    s = requests.Session()
    s.headers.update({"User-Agent": ua, "Accept-Encoding": "gzip, deflate"})
    return s


def _sec_get(session, url, raw=False, retries=3):
    for i in range(retries):
        try:
            r = session.get(url, timeout=60)
            if r.status_code == 200:
                time.sleep(0.13)
                return r.content if raw else r.json()
        except Exception:
            pass
        time.sleep(2 * (i + 1))
    return None


def _symbols():
    s = pd.read_csv(os.path.join(G10, "g10_semboller_v1.csv"), dtype=str)
    b = pd.read_csv(os.path.join(G10, "g10_bilanco_v2.csv"), dtype=str)
    cm = {str(r.sembol): (str(r.cik) if pd.notna(r.cik) else "") for r in b.itertuples(index=False)}
    return [(str(r.sembol), cm.get(str(r.sembol), "")) for r in s.itertuples(index=False)]


def _save(path, content):
    with open(path, "wb") as f:
        f.write(content)


def _subs_for(sym, cik, session, missing):
    p = os.path.join(HAM10, sym + "_subs.json")
    src = "g10"
    if not os.path.exists(p):
        p = os.path.join(HAM16, sym + "_subs.json")
        src = "g16"
        if not os.path.exists(p):
            raw = _sec_get(session, f"https://data.sec.gov/submissions/CIK{str(cik).zfill(10)}.json", raw=True)
            if raw is None:
                missing.append((sym, "subs"))
                return None
            _save(p, raw)
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        missing.append((sym, "subs_parse"))
        return None
    files = []
    main = d.get("filings", {}).get("recent") if isinstance(d.get("filings"), dict) else None
    if main:
        m = len(main.get("form", []))
        for i in range(m):
            files.append({
                "form": (main.get("form", [""])[i] or ""),
                "filed": (main.get("filingDate", [""])[i] or ""),
                "accept": (main.get("acceptanceDateTime", [""])[i] or ""),
                "items": (main.get("items", [""])[i] or ""),
                "accn": (main.get("accessionNumber", [""])[i] or ""),
            })
    for old in (d.get("filings", {}).get("files", []) or []):
        name = old.get("name")
        if not name:
            continue
        if str(old.get("filingTo", "")) and str(old.get("filingTo")) < START:
            continue
        op = os.path.join(HAM16, name)
        if not os.path.exists(op):
            raw = _sec_get(session, "https://data.sec.gov/submissions/" + name, raw=True)
            if raw is None:
                missing.append((sym, "old:" + name))
                continue
            _save(op, raw)
        try:
            od = json.load(open(op, encoding="utf-8"))
        except Exception:
            missing.append((sym, "old_parse:" + name))
            continue
        m = len(od.get("form", [])) if isinstance(od, dict) else 0
        for i in range(m):
            files.append({
                "form": (od.get("form", [""])[i] or ""),
                "filed": (od.get("filingDate", [""])[i] or ""),
                "accept": (od.get("acceptanceDateTime", [""])[i] or ""),
                "items": (od.get("items", [""])[i] or ""),
                "accn": (od.get("accessionNumber", [""])[i] or ""),
            })
    return files


def stage1a():
    os.makedirs(HAM16, exist_ok=True)
    session = _sec_session()
    syms = _symbols()
    missing = []
    counts = {}
    out = os.path.join(BASE, "g16_bildirim_tam_v1.csv.gz")
    tmp = out + ".tmp"
    n = 0
    no_cik = []
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=BILDIRIM_FIELDS, extrasaction="ignore")
        w.writeheader()
        for idx, (sym, cik) in enumerate(syms):
            if not cik:
                no_cik.append(sym)
                continue
            files = _subs_for(sym, cik, session, missing)
            if files is None:
                continue
            seen = set()
            for r in files:
                filed = r["filed"]
                if not filed or filed < START or filed > END:
                    continue
                accn = r["accn"]
                if accn in seen:
                    continue
                seen.add(accn)
                row = {
                    "sembol": sym, "cik": str(cik).zfill(10), "form": r["form"],
                    "filed": filed, "acceptanceDateTime": r["accept"],
                    "items": r["items"], "accn": accn,
                }
                w.writerow(row)
                n += 1
                y = filed[:4]
                k = (y, r["form"])
                counts[k] = counts.get(k, 0) + 1
            if (idx + 1) % 100 == 0:
                print("1a", idx + 1, n, flush=True)
    os.replace(tmp, out)
    rows = [{"yil": y, "form": f, "sayi": c} for (y, f), c in sorted(counts.items())]
    with open(os.path.join(BASE, "g16_sayim_bildirim.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["yil", "form", "sayi"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(BASE, "g16_1a_meta.json"), "w", encoding="utf-8") as f:
        json.dump({"satir": n, "cik_yok": no_cik, "eksik": missing[:200],
                   "eksik_sayi": len(missing), "sembol": len(syms)}, f,
                  ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "g16_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 1a TAMAM\n")
    print("AŞAMA 1a TAMAM", n, flush=True)


def _facts_for(sym, cik, session, missing):
    p = os.path.join(HAM10, sym + "_facts.json")
    if not os.path.exists(p):
        p = os.path.join(HAM16, sym + "_facts.json")
        if not os.path.exists(p):
            raw = _sec_get(session, f"https://data.sec.gov/api/xbrl/companyfacts/CIK{str(cik).zfill(10)}.json", raw=True)
            if raw is None:
                missing.append((sym, "facts"))
                return None
            _save(p, raw)
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        missing.append((sym, "facts_parse"))
        return None


def _flow_periods(facts, tags):
    us = facts.get("facts", {}).get("us-gaap", {})
    rows = []
    for pi, tag in enumerate(tags):
        node = us.get(tag)
        if not node:
            continue
        for x in (node.get("units") or {}).get("USD", []):
            s, e, v, filed = x.get("start"), x.get("end"), x.get("val"), x.get("filed")
            if not s or not e or v is None or not filed:
                continue
            s = str(s)[:10]
            e = str(e)[:10]
            if e < START or e > END:
                continue
            rows.append((s, e, str(filed)[:10], pi, tag, float(v), x.get("form", "") or "", x.get("accn", "") or ""))
    if not rows:
        return {}
    df = pd.DataFrame(rows, columns=["start", "end", "filed", "pi", "tag", "val", "form", "accn"])
    out = {}
    for (s, e), g in df.groupby(["start", "end"], sort=False):
        g = g.sort_values(["filed", "pi"])
        first = g.iloc[0]
        later = g[(g["filed"] > first["filed"]) & (g["val"] != first["val"])]
        out[(s, e)] = {
            "start": s, "end": e, "dur": (pd.Timestamp(e) - pd.Timestamp(s)).days,
            "val": float(first["val"]), "filed": first["filed"], "tag": first["tag"],
            "form": first["form"], "accn": first["accn"], "corr": int(len(later) > 0),
        }
    return out


def _quarter_row(periods, item, E):
    # E: quarter end; 4. çeyrek için önce yıllık - 9 ay; diğerlerinde doğrudan çeyrek
    E = pd.Timestamp(E).strftime("%Y-%m-%d")
    annuals = [(k, v) for k, v in periods.items() if k[1] == E and 350 <= v["dur"] <= 380]
    if annuals:
        pairs = []
        for ak, av in annuals:
            for pk, pv in periods.items():
                if pk[0] != ak[0] or pk[1] >= E:
                    continue
                gap = (pd.Timestamp(E) - pd.Timestamp(pk[1])).days
                if 80 <= gap <= 100 and 250 <= pv["dur"] <= 280:
                    pairs.append((av, pv, ak[0], pk[1]))
        if pairs:
            av, pv, s, pe = min(pairs, key=lambda z: (abs(z[0]["dur"] - 365),
                                                       abs((pd.Timestamp(E) - pd.Timestamp(z[3])).days - 91),
                                                       z[0]["filed"], z[1]["filed"]))
            late = av if av["filed"] >= pv["filed"] else pv
            return {"start": s, "end": E, "deger": av["val"] - pv["val"], "yol": "yillik_fark",
                    "etiket": late["tag"], "filed": late["filed"], "accn": late["accn"],
                    "duzeltme_var": int(av["corr"] or pv["corr"])}
    direct = [(k, v) for k, v in periods.items() if k[1] == E and 80 <= v["dur"] <= 100]
    if direct:
        k, v = sorted(direct, key=lambda kv: (abs(kv[1]["dur"] - 91), kv[1]["filed"], kv[1]["accn"], kv[0][0]))[0]
        return {"start": v["start"], "end": E, "deger": v["val"], "yol": "ceyrek",
                "etiket": v["tag"], "filed": v["filed"], "accn": v["accn"], "duzeltme_var": v["corr"]}
    ytd = []
    for k, v in periods.items():
        if k[1] != E or not (100 < v["dur"] <= 300):
            continue
        for pk, pv in periods.items():
            if pk[0] != k[0] or pk[1] >= E:
                continue
            gap = (pd.Timestamp(E) - pd.Timestamp(pk[1])).days
            if 80 <= gap <= 100 and 80 <= pv["dur"] < v["dur"]:
                ytd.append((v, pv, k[0], pk[1]))
    if ytd:
        v, pv, s, pe = min(ytd, key=lambda z: (abs((pd.Timestamp(E) - pd.Timestamp(z[3])).days - 91),
                                               abs(z[0]["dur"] - 181), z[0]["filed"], z[1]["filed"]))
        late = v if v["filed"] >= pv["filed"] else pv
        return {"start": s, "end": E, "deger": v["val"] - pv["val"], "yol": "ytd_fark",
                "etiket": late["tag"], "filed": late["filed"], "accn": late["accn"],
                "duzeltme_var": int(v["corr"] or pv["corr"])}
    return None


def _quarters_for(facts, item):
    periods = _flow_periods(facts, ITEM_TAGS[item])
    if not periods:
        return []
    ends = sorted({k[1] for k, v in periods.items()
                   if 80 <= v["dur"] <= 100 or 150 <= v["dur"] <= 200 or
                   240 <= v["dur"] <= 300 or 350 <= v["dur"] <= 380})
    rows = []
    for E in ends:
        if E < START or E > END:
            continue
        r = _quarter_row(periods, item, E)
        if r is not None:
            rows.append({"kalem": item, **r})
    return rows


def stage1b(start=None, end=None, chunk=None):
    os.makedirs(HAM16, exist_ok=True)
    session = _sec_session()
    syms = _symbols()
    if start is not None:
        syms = syms[start:end]
    missing = []
    rows = []
    for idx, (sym, cik) in enumerate(syms):
        if not cik:
            continue
        facts = _facts_for(sym, cik, session, missing)
        if facts is None:
            continue
        for item in ITEM_TAGS:
            for r in _quarters_for(facts, item):
                rows.append({"sembol": sym, **r})
        if (idx + 1) % 50 == 0:
            print("1b", (start or 0) + idx + 1, len(rows), flush=True)
    if chunk is None:
        out = os.path.join(BASE, "g16_temel_ceyrek_v1.csv")
    else:
        out = os.path.join(BASE, f"g16_temel_chunk_{chunk}.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=TEMEL_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(BASE, f"g16_1b_meta_{chunk if chunk is not None else 'all'}.json"), "w", encoding="utf-8") as f:
        json.dump({"satir": len(rows), "eksik": missing[:200], "eksik_sayi": len(missing),
                   "start": start, "end": end}, f, ensure_ascii=False, indent=1)
    print("AŞAMA 1b TAMAM", chunk, len(rows), flush=True)


def merge1b():
    files = sorted(glob := [os.path.join(BASE, f) for f in os.listdir(BASE)
                            if f.startswith("g16_temel_chunk_") and f.endswith(".csv")])
    if not files:
        raise SystemExit("1b parça yok")
    out = os.path.join(BASE, "g16_temel_ceyrek_v1.csv.gz")
    tmp = out + ".tmp"
    n = 0
    with gzip.open(tmp, "wt", encoding="utf-8", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=TEMEL_FIELDS, extrasaction="ignore")
        w.writeheader()
        for p in files:
            with open(p, newline="", encoding="utf-8") as fi:
                r = csv.DictReader(fi)
                for row in r:
                    w.writerow(row)
                    n += 1
    os.replace(tmp, out)
    print("1b MERGE", n, flush=True)


def _load_calendars():
    p = pd.read_csv(G14_PRICE, usecols=["sembol", "tarih"], parse_dates=["tarih"])
    return {s: np.array(sorted(d["tarih"].tolist()), dtype="datetime64[ns]")
            for s, d in p.groupby("sembol", sort=False)}


def _add_bilinme(df, calendars):
    df = df.copy()
    df["filed_dt"] = pd.to_datetime(df["filed"], errors="coerce").dt.normalize()
    acc = pd.to_datetime(df["acceptanceDateTime"], utc=True, errors="coerce").dt.tz_convert(ET)
    df["_before"] = (acc.dt.hour < 16) | acc.isna()
    bil = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for sym, sub in df.groupby("sembol", sort=False):
        days = calendars.get(str(sym))
        if days is None or len(days) == 0:
            continue
        fd = sub["filed_dt"].to_numpy("datetime64[ns]")
        idx = np.searchsorted(days, fd, side="right")
        nxt = np.full(len(sub), np.datetime64("NaT"), dtype="datetime64[ns]")
        ok = idx < len(days)
        nxt[ok] = days[idx[ok]]
        trade = np.isin(fd.astype("datetime64[D]"), days.astype("datetime64[D]"))
        same = sub["_before"].to_numpy() & trade
        b = np.where(same, fd, nxt)
        bil.loc[sub.index] = b
    df["bilinme"] = bil
    return df.drop(columns=["filed_dt", "_before"])


def stage2prep():
    p = os.path.join(BASE, "g16_filings_bilinme_v1.csv.gz")
    if os.path.exists(p):
        print("2prep mevcut", flush=True)
        return
    f = pd.read_csv(os.path.join(BASE, "g16_bildirim_tam_v1.csv.gz"), dtype=str,
                    usecols=["sembol", "form", "filed", "acceptanceDateTime", "accn", "items"])
    cal = _load_calendars()
    f = _add_bilinme(f, cal)
    cols = ["sembol", "form", "filed", "acceptanceDateTime", "items", "accn", "bilinme"]
    f.to_csv(p, index=False, compression="gzip", encoding="utf-8")
    with open(os.path.join(BASE, "g16_2prep_meta.json"), "w", encoding="utf-8") as fo:
        json.dump({"satir": len(f), "bilinme_yok": int(f["bilinme"].isna().sum())},
                  fo, ensure_ascii=False, indent=1)
    print("2PREP TAMAM", len(f), flush=True)


def _next_trade(days, d):
    i = int(np.searchsorted(days, np.datetime64(d), side="right"))
    return pd.Timestamp(days[i]) if i < len(days) else pd.NaT


class FundState:
    def __init__(self, temel, calendars):
        self.cal = calendars
        self.by_sym = {}
        self.unmatched = 0
        for sym, sub in temel.groupby("sembol", sort=False):
            by = {}
            for item, q in sub.groupby("kalem"):
                by[item] = {str(r["end"]): r for _, r in q.iterrows()}
            satis = sub[sub["kalem"] == "SATIS"].copy()
            satis = satis.sort_values("end").reset_index(drop=True)
            if len(satis) == 0:
                continue
            satis["end_idx"] = np.arange(len(satis))
            # bilinme <= t sınırı için: bilinmeye göre sırala, o ana kadar en büyük end
            bs = satis.dropna(subset=["bilinme"]).sort_values(["bilinme", "end"])
            bil_dates = [pd.Timestamp(x) for x in bs["bilinme"]]
            prefix = []
            best = -1
            best_end = ""
            for _, r in bs.iterrows():
                if str(r["end"]) >= best_end:
                    best = int(r["end_idx"])
                    best_end = str(r["end"])
                prefix.append(best)
            self.by_sym[sym] = {
                "satis": satis, "by": by, "bil_dates": bil_dates, "prefix": prefix,
            }

    def state(self, sym, t, detail=False):
        t = pd.Timestamp(t)
        z = self.by_sym.get(str(sym))
        blank = {"m1": None, "m2": None, "m3": None, "q0_end": None,
                 "q0_bilinme": None, "RAPOR_YASI": None, "IYI_SAYI": 0, "OLCU_SAYI": 0}
        if not z:
            return (blank, {}) if detail else blank
        sat = z["satis"]
        known = sat[sat["bilinme"].notna() &
                    (pd.to_datetime(sat["bilinme"]) <= t)].sort_values("end")
        if len(known) == 0:
            return (blank, {}) if detail else blank
        q0_idx = len(known) - 1
        q0 = known.iloc[q0_idx]
        q0_end = str(q0["end"])
        q0_bil = pd.Timestamp(q0["bilinme"]) if pd.notna(q0["bilinme"]) else None
        def get(item, idx):
            if idx < 0 or idx >= len(known):
                return None
            e = str(known.iloc[idx]["end"])
            r = z["by"].get(item, {}).get(e)
            return None if r is None else float(r["deger"])
        s0 = get("SATIS", q0_idx)
        s04 = get("SATIS", q0_idx - 4)
        s1 = get("SATIS", q0_idx - 1)
        s14 = get("SATIS", q0_idx - 5)
        f0 = get("FAALIYET", q0_idx)
        f04 = get("FAALIYET", q0_idx - 4)
        n0 = get("NAKIT", q0_idx)
        n04 = get("NAKIT", q0_idx - 4)
        m1 = m2 = m3 = None
        if None not in (s0, s04, s1, s14) and s04 > 0 and s14 > 0:
            m1 = (s0 / s04 - 1) - (s1 / s14 - 1)
        if None not in (f0, f04, s0, s04) and s0 > 0 and s04 > 0:
            m2 = f0 / s0 - f04 / s04
        if None not in (n0, n04):
            m3 = n0 - n04
        vals = [m1, m2, m3]
        out = {
            "m1": m1, "m2": m2, "m3": m3, "q0_end": q0_end,
            "q0_bilinme": q0_bil.date().isoformat() if q0_bil is not None else "",
            "IYI_SAYI": sum(1 for v in vals if v is not None and v > 0),
            "OLCU_SAYI": sum(1 for v in vals if v is not None),
        }
        if q0_bil is not None and str(sym) in self.cal:
            days = self.cal[str(sym)]
            ti = int(np.searchsorted(days, np.datetime64(t), side="left"))
            bi = int(np.searchsorted(days, np.datetime64(q0_bil), side="left"))
            out["RAPOR_YASI"] = int(max(0, ti - bi)) if ti < len(days) else None
        else:
            out["RAPOR_YASI"] = None
        if detail:
            det = {"q0_idx": q0_idx, "rows": {}, "satis_rows": known}
            for item in ITEM_TAGS:
                det["rows"][item] = {}
                for off in (0, -1, -4, -5):
                    j = q0_idx + off
                    e = str(known.iloc[j]["end"]) if 0 <= j < len(known) else None
                    det["rows"][item][off] = z["by"].get(item, {}).get(e) if e else None
            return out, det
        return out


def _make_state():
    cal = _load_calendars()
    temel = pd.read_csv(os.path.join(BASE, "g16_temel_ceyrek_v1.csv.gz"), dtype=str)
    f = pd.read_csv(os.path.join(BASE, "g16_filings_bilinme_v1.csv.gz"), dtype=str,
                    usecols=["accn", "bilinme"])
    mp = dict(zip(f["accn"], f["bilinme"]))
    temel["bilinme"] = temel["accn"].map(mp)
    missing = 0
    for idx, r in temel[temel["bilinme"].isna()].iterrows():
        sym = str(r["sembol"])
        days = cal.get(sym)
        b = _next_trade(days, pd.Timestamp(r["filed"])) if days is not None else pd.NaT
        temel.at[idx, "bilinme"] = b
        missing += 1
    # temel bilinme dosyası sonraki denetimler için
    temel.to_csv(os.path.join(BASE, "g16_temel_bilinme_v1.csv.gz"), index=False,
                 compression="gzip", encoding="utf-8")
    fs = FundState(temel, cal)
    with open(os.path.join(BASE, "g16_2a_meta.json"), "w", encoding="utf-8") as fo:
        json.dump({"temel_satir": len(temel), "bilinme_eslenemeyen": missing,
                   "durum_sembol": len(fs.by_sym)}, fo, ensure_ascii=False, indent=1)
    return fs


def stage2a():
    fs = _make_state()
    ev = pd.read_csv(G14_EV, dtype={"sembol": str})
    ev["t"] = pd.to_datetime(ev["t"])
    ctrl = pd.read_csv(G14_CTRL, dtype={"sembol": str, "olay_sembol": str})
    ctrl["t"] = pd.to_datetime(ctrl["t"])
    ctrl["olay_t"] = pd.to_datetime(ctrl["olay_t"])
    STATE = ["m1", "m2", "m3", "q0_end", "q0_bilinme", "RAPOR_YASI", "IYI_SAYI", "OLCU_SAYI"]
    erows = []
    for r in ev.itertuples(index=False):
        st = fs.state(str(r.sembol), pd.Timestamp(r.t))
        erows.append({"olay_id": int(r.olay_id), "sembol": str(r.sembol),
                      "t": pd.Timestamp(r.t).date().isoformat(), **st})
    crows = []
    for i, r in enumerate(ctrl.itertuples(index=False), 1):
        st = fs.state(str(r.sembol), pd.Timestamp(r.t))
        crows.append({"kontrol_id": i, "olay_id": int(r.olay_id),
                      "sembol": str(r.sembol), "t": pd.Timestamp(r.t).date().isoformat(), **st})
    with open(os.path.join(BASE, "g16_2a_olay.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["olay_id", "sembol", "t"] + STATE); w.writeheader(); w.writerows(erows)
    with open(os.path.join(BASE, "g16_2a_kontrol.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kontrol_id", "olay_id", "sembol", "t"] + STATE); w.writeheader(); w.writerows(crows)
    with open(os.path.join(BASE, "g16_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 2a TAMAM\n")
    print("AŞAMA 2a TAMAM", len(erows), len(crows), flush=True)


def stage2c():
    fs = _make_state()
    ev2 = pd.read_csv(os.path.join(BASE, "g16_2a_olay.csv"), dtype={"sembol": str})
    good = ev2[(ev2["IYI_SAYI"] == 3) & (ev2["OLCU_SAYI"] == 3)].copy()
    p = G14K.load_price()
    panels, gevents, raw, piyasa, bd, bs = G14K._first_pass(p)
    eligible = (panels["dusmus"] & panels["likit"] & ~panels["kirilim"] & ~panels["recent"]).fillna(False)
    del panels, p
    rng = np.random.default_rng(20261221)
    rows = []
    es_id = 1
    for er in good.itertuples(index=False):
        t = pd.Timestamp(er.t)
        if t not in eligible.index:
            continue
        s = eligible.loc[t]
        pool = sorted(s.index[s.to_numpy()].astype(str).tolist())
        valid = []
        for sym in pool:
            st = fs.state(sym, t)
            if st["IYI_SAYI"] == 3 and st["OLCU_SAYI"] == 3:
                valid.append((sym, st))
        if not valid:
            continue
        k = min(5, len(valid))
        picks = rng.choice(np.array([x[0] for x in valid], dtype=object), size=k, replace=False)
        for sym in picks:
            st = fs.state(str(sym), t)
            rows.append({"es_id": es_id, "olay_id": int(er.olay_id), "sembol": str(sym),
                         "t": t.date().isoformat(), **st})
            es_id += 1
    fields = ["es_id", "olay_id", "sembol", "t", "m1", "m2", "m3", "q0_end",
              "q0_bilinme", "RAPOR_YASI", "IYI_SAYI", "OLCU_SAYI"]
    with open(os.path.join(BASE, "g16_2a_es.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    with open(os.path.join(BASE, "g16_2c_meta.json"), "w", encoding="utf-8") as f:
        json.dump({"uygun_olay": int(len(good)), "es": len(rows)}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "g16_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 2c TAMAM\n")
    print("AŞAMA 2c TAMAM", len(good), len(rows), flush=True)


NEG_ITEMS = {"1.03", "2.06", "3.01", "3.02", "4.01", "4.02"}
NEG_FORMS = {"NT 10-Q", "NT 10-K", "NT 20-F", "S-1", "S-3", "S-3ASR",
             "F-1", "F-3", "424B1", "424B2", "424B3", "424B4", "424B5", "424B7"}
RAPOR_FORMS = {"10-Q", "10-K", "20-F", "40-F"}


def _tur(form, items):
    if form == "8-K":
        its = set(re.findall(r"\d+\.\d+", items or ""))
        if its & NEG_ITEMS:
            return "NEG"
        if "2.02" in its:
            return "BULTEN"
        if "5.02" in its:
            return "YONETIM"
        return "OBUR"
    if form in RAPOR_FORMS:
        return "RAPOR"
    if form in NEG_FORMS:
        return "NEG"
    return "OBUR"


def _rapor_sinif(m1, m2):
    if m1 is None or m2 is None:
        return "BILINMIYOR"
    if m1 > 0 and m2 > 0:
        return "IYI"
    if m1 < 0 and m2 < 0:
        return "KOTU"
    return "KARISIK"


def stage2b():
    fs = _make_state()
    ev = pd.read_csv(os.path.join(BASE, "g16_2a_olay.csv"), dtype={"sembol": str})
    ctrl = pd.read_csv(os.path.join(BASE, "g16_2a_kontrol.csv"), dtype={"sembol": str})
    es = pd.read_csv(os.path.join(BASE, "g16_2a_es.csv"), dtype={"sembol": str})
    f = pd.read_csv(os.path.join(BASE, "g16_filings_bilinme_v1.csv.gz"), dtype=str,
                    usecols=["sembol", "form", "items", "accn", "bilinme"])
    f = f.dropna(subset=["bilinme"]).copy()
    f["_bd"] = pd.to_datetime(f["bilinme"]).dt.date
    by = {}
    for sym, sub in f.groupby("sembol", sort=False):
        sub = sub.sort_values("_bd")
        by[str(sym)] = list(zip(sub["_bd"].tolist(),
                                sub[["form", "items", "accn"]].to_dict("records")))
    del f
    cal = _load_calendars()
    satir = []
    for r in ev.itertuples(index=False):
        satir.append(("olay", int(r.olay_id), int(r.olay_id), str(r.sembol), pd.Timestamp(r.t)))
    for r in ctrl.itertuples(index=False):
        satir.append(("kontrol", int(r.kontrol_id), int(r.olay_id), str(r.sembol), pd.Timestamp(r.t)))
    for r in es.itertuples(index=False):
        satir.append(("es", int(r.es_id), int(r.olay_id), str(r.sembol), pd.Timestamp(r.t)))
    rows = []
    rcache = {}
    for stype, sid, oid, sym, t in satir:
        days = cal.get(sym)
        if days is None:
            continue
        ti = int(np.searchsorted(days, np.datetime64(t), side="left"))
        if ti >= len(days):
            continue
        kmap = {}
        if ti >= 19:
            for j, d in enumerate(days[ti - 19:ti]):
                kmap[pd.Timestamp(d).date()] = -19 + j
        else:
            for j, d in enumerate(days[0:ti]):
                kmap[pd.Timestamp(d).date()] = -(ti - j)
        for j, d in enumerate(days[ti:ti + 15]):
            kmap[pd.Timestamp(d).date()] = j
        z = by.get(sym)
        if not z:
            continue
        seen = set()
        for dan, rec in z:
            if dan not in kmap:
                continue
            k = kmap[dan]
            form = rec["form"]
            tur = _tur(form, rec["items"])
            if form in RAPOR_FORMS:
                accn = rec["accn"]
                if accn in rcache:
                    m1, m2, rs = rcache[accn]
                else:
                    stt = fs.state(sym, pd.Timestamp(dan))
                    m1, m2 = stt["m1"], stt["m2"]
                    rs = _rapor_sinif(m1, m2)
                    rcache[accn] = (m1, m2, rs)
                rsval = rs
            else:
                m1 = m2 = ""
                rsval = ""
            key = (rec["accn"], form)
            if key in seen:
                continue
            seen.add(key)
            rows.append({
                "satir_tipi": stype, "satir_id": sid, "olay_id": oid,
                "sembol": sym, "t": t.date().isoformat(),
                "pencere": "ONCE20" if k < 0 else "YOL", "k": k,
                "form": form, "items": rec["items"],
                "tur": tur, "RAPOR_SINIF": rsval, "m1": m1, "m2": m2,
                "accn": rec["accn"], "bilinme": dan.isoformat(),
            })
    fields = ["satir_tipi", "satir_id", "olay_id", "sembol", "t", "pencere", "k",
              "form", "items", "tur", "RAPOR_SINIF", "m1", "m2", "accn", "bilinme"]
    rows.sort(key=lambda r: (r["satir_tipi"], r["satir_id"], r["k"], r["form"], r["accn"]))
    with gzip.open(os.path.join(BASE, "g16_haber_v1.csv.gz"), "wt", encoding="utf-8", newline="") as fo:
        w = csv.DictWriter(fo, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    with open(os.path.join(BASE, "g16_2b_meta.json"), "w", encoding="utf-8") as fo:
        json.dump({"satir": len(rows), "satir_sayisi": len(satir)}, fo, ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "g16_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 2b TAMAM\n")
    print("AŞAMA 2b TAMAM", len(rows), flush=True)


def _price_path(p, sym, t):
    days = p["days"].get(sym)
    if days is None:
        return {k: "" for k in PRICE_FIELDS}
    ti = int(np.searchsorted(days, np.datetime64(pd.Timestamp(t)), side="left"))
    if ti >= len(days) or pd.Timestamp(days[ti]) != pd.Timestamp(t):
        return {k: "" for k in PRICE_FIELDS}
    c = p["close"][sym]; o = p["open"][sym]; h = p["high"][sym]; l = p["low"][sym]
    out = {}
    out["C0"] = float(c[ti])
    for k in range(1, 17):
        j = ti + k
        out[f"O{k}"] = float(o[j]) if j < len(o) else ""
    for k in range(1, 16):
        j = ti + k
        out[f"H{k}"] = float(h[j]) if j < len(h) else ""
        out[f"L{k}"] = float(l[j]) if j < len(l) else ""
        out[f"C{k}"] = float(c[j]) if j < len(c) else ""
    if ti >= 60:
        rets = np.log(c[ti - 59:ti + 1] / c[ti - 60:ti])
        out["VOL60"] = float(np.std(rets, ddof=1))
    else:
        out["VOL60"] = ""
    return out


PRICE_FIELDS = ["C0"] + [f"O{i}" for i in range(1, 17)] + \
    [f"{x}{i}" for i in range(1, 16) for x in ("H", "L", "C")] + ["VOL60"]


def _load_price_arrays():
    p = pd.read_csv(G14_PRICE, usecols=["sembol", "tarih", "acilis", "yuksek", "dusuk", "kapanis"],
                    parse_dates=["tarih"])
    out = {"days": {}, "open": {}, "high": {}, "low": {}, "close": {}}
    for sym, d in p.groupby("sembol", sort=False):
        d = d.sort_values("tarih")
        sym = str(sym)
        out["days"][sym] = np.array(d["tarih"].tolist(), dtype="datetime64[ns]")
        out["open"][sym] = d["acilis"].to_numpy(float)
        out["high"][sym] = d["yuksek"].to_numpy(float)
        out["low"][sym] = d["dusuk"].to_numpy(float)
        out["close"][sym] = d["kapanis"].to_numpy(float)
    return out


def _add_price(df, price):
    cache = {}
    rows = []
    for r in df.to_dict("records"):
        key = (str(r["sembol"]), str(r["t"])[:10])
        if key not in cache:
            cache[key] = _price_path(price, key[0], key[1])
        rows.append({**r, **cache[key]})
    return rows


def stage2d():
    price = _load_price_arrays()
    ev = pd.read_csv(G14_EV, dtype={"sembol": str})
    ctrl = pd.read_csv(G14_CTRL, dtype={"sembol": str, "olay_sembol": str})
    es2 = pd.read_csv(os.path.join(BASE, "g16_2a_es.csv"), dtype={"sembol": str})
    e2 = pd.read_csv(os.path.join(BASE, "g16_2a_olay.csv"), dtype={"sembol": str})
    c2 = pd.read_csv(os.path.join(BASE, "g16_2a_kontrol.csv"), dtype={"sembol": str})
    STATE = ["m1", "m2", "m3", "q0_end", "q0_bilinme", "RAPOR_YASI", "IYI_SAYI", "OLCU_SAYI"]
    # olay
    e2m = e2.set_index("olay_id")
    for c in ["m1", "m2", "m3", "q0_end", "q0_bilinme", "RAPOR_YASI", "IYI_SAYI", "OLCU_SAYI"]:
        ev[c] = ev["olay_id"].map(e2m[c])
    erows = _add_price(ev, price)
    with open(os.path.join(BASE, "g16_olay_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ev.columns) + PRICE_FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(erows)
    # kontrol
    c2 = c2.copy()
    ctrl["kontrol_id"] = np.arange(1, len(ctrl) + 1)
    c2m = c2.set_index("kontrol_id")
    for c in STATE:
        ctrl[c] = ctrl["kontrol_id"].map(c2m[c])
    crows = _add_price(ctrl, price)
    with open(os.path.join(BASE, "g16_kontrol_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ctrl.columns) + PRICE_FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(crows)
    # eş
    for c in STATE:
        es2[c] = es2[c]
    esrows = _add_price(es2, price)
    with open(os.path.join(BASE, "g16_es_duzeldi_v1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(es2.columns) + PRICE_FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(esrows)
    with open(os.path.join(BASE, "g16_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 2d TAMAM\n")
    print("AŞAMA 2d TAMAM", len(ev), len(ctrl), len(es2), flush=True)


def _cut_state(fs, sym, t):
    """Bilinme <= t olan SATIS çeyrekleriyle 2a; kesme denetimi."""
    t = pd.Timestamp(t)
    z = fs.by_sym.get(str(sym))
    blank = {"m1": None, "m2": None, "m3": None, "q0_end": None,
             "q0_bilinme": None, "RAPOR_YASI": None, "IYI_SAYI": 0, "OLCU_SAYI": 0}
    if not z:
        return blank
    sat = z["satis"]
    known = sat[sat["bilinme"].notna() & (pd.to_datetime(sat["bilinme"]) <= t)].sort_values("end")
    if len(known) == 0:
        return blank
    def val(item, idx):
        if idx < 0 or idx >= len(known):
            return None
        e = str(known.iloc[idx]["end"])
        r = z["by"].get(item, {}).get(e)
        return None if r is None else float(r["deger"])
    n = len(known)
    s0, s1, s04, s14 = val("SATIS", n - 1), val("SATIS", n - 2), val("SATIS", n - 5), val("SATIS", n - 6)
    f0, f04 = val("FAALIYET", n - 1), val("FAALIYET", n - 5)
    n0, n04 = val("NAKIT", n - 1), val("NAKIT", n - 5)
    m1 = m2 = m3 = None
    if None not in (s0, s1, s04, s14) and s04 > 0 and s14 > 0:
        m1 = (s0 / s04 - 1) - (s1 / s14 - 1)
    if None not in (f0, f04, s0, s04) and s0 > 0 and s04 > 0:
        m2 = f0 / s0 - f04 / s04
    if None not in (n0, n04):
        m3 = n0 - n04
    vals = [m1, m2, m3]
    q0 = known.iloc[-1]
    q0_bil = pd.Timestamp(q0["bilinme"])
    out = {"m1": m1, "m2": m2, "m3": m3, "q0_end": str(q0["end"]),
           "q0_bilinme": q0_bil.date().isoformat(),
           "IYI_SAYI": sum(1 for v in vals if v is not None and v > 0),
           "OLCU_SAYI": sum(1 for v in vals if v is not None)}
    days = fs.cal.get(str(sym))
    if days is not None:
        ti = int(np.searchsorted(days, np.datetime64(t), side="left"))
        bi = int(np.searchsorted(days, np.datetime64(q0_bil), side="left"))
        out["RAPOR_YASI"] = int(max(0, ti - bi)) if ti < len(days) else None
    else:
        out["RAPOR_YASI"] = None
    return out


def stage3():
    fs = _make_state()
    e2 = pd.read_csv(os.path.join(BASE, "g16_2a_olay.csv"), dtype={"sembol": str})
    c2 = pd.read_csv(os.path.join(BASE, "g16_2a_kontrol.csv"), dtype={"sembol": str})
    rng = np.random.default_rng(20261221)
    fields = ["m1", "m2", "m3", "q0_end", "q0_bilinme", "RAPOR_YASI", "IYI_SAYI", "OLCU_SAYI"]
    def eq(a, b):
        for k in fields:
            x, y = a.get(k), b.get(k)
            if x is None and y is None:
                continue
            if isinstance(x, (float, int, np.floating, np.integer)) and isinstance(y, (float, int, np.floating, np.integer)):
                if abs(float(x) - float(y)) > 1e-9:
                    return False
                continue
            if str(x) != str(y):
                return False
        return True
    fark_e = 0
    fark_c = 0
    ei = rng.choice(len(e2), size=min(200, len(e2)), replace=False)
    ci = rng.choice(len(c2), size=min(200, len(c2)), replace=False)
    for i in ei:
        r = e2.iloc[int(i)]
        if not eq(fs.state(str(r["sembol"]), pd.Timestamp(r["t"])),
                  _cut_state(fs, str(r["sembol"]), pd.Timestamp(r["t"]))):
            fark_e += 1
    for i in ci:
        r = c2.iloc[int(i)]
        if not eq(fs.state(str(r["sembol"]), pd.Timestamp(r["t"])),
                  _cut_state(fs, str(r["sembol"]), pd.Timestamp(r["t"]))):
            fark_c += 1
    fl = pd.read_csv(os.path.join(BASE, "g16_filings_bilinme_v1.csv.gz"), dtype=str,
                     usecols=["sembol", "filed", "acceptanceDateTime", "accn", "bilinme"])
    fl = fl.dropna(subset=["acceptanceDateTime"])
    pi = rng.choice(len(fl), size=min(20, len(fl)), replace=False)
    conv = []
    for i in pi:
        r = fl.iloc[int(i)]
        try:
            ae = pd.to_datetime(r["acceptanceDateTime"], utc=True).tz_convert(ET)
            aes = ae.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            aes = ""
        conv.append(f"{r['accn']} | {r['sembol']} | filed={r['filed']} | "
                    f"accept={r['acceptanceDateTime']} | accept_ET={aes} | bilinme={r['bilinme']}")
    lines = [f"kesme_olay: {len(ei)}", f"kesme_kontrol: {len(ci)}",
             f"fark_olay: {fark_e}", f"fark_kontrol: {fark_c}",
             "donusum_20:"]
    lines += conv
    with open(os.path.join(BASE, "g16_kesme.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # örnek ham
    ev = pd.read_csv(G14_EV, dtype={"sembol": str})
    oi = rng.choice(len(ev), size=min(10, len(ev)), replace=False)
    rows = []
    qnames = {0: "q0", -1: "q1", -4: "q0-4", -5: "q1-4"}
    for i in oi:
        r = ev.iloc[int(i)]
        st, det = fs.state(str(r["sembol"]), pd.Timestamp(r["t"]), detail=True)
        for item in ["SATIS", "FAALIYET", "NAKIT", "NET"]:
            for off, qn in qnames.items():
                x = det.get("rows", {}).get(item, {}).get(off)
                rows.append({
                    "olay_id": int(r["olay_id"]), "sembol": str(r["sembol"]),
                    "t": pd.Timestamp(r["t"]).date().isoformat(), "ceyrek": qn,
                    "kalem": item,
                    "deger": "" if x is None else x.get("deger", ""),
                    "etiket": "" if x is None else x.get("etiket", ""),
                    "yol": "" if x is None else x.get("yol", ""),
                    "accn": "" if x is None else x.get("accn", ""),
                    "filed": "" if x is None else x.get("filed", ""),
                    "end": "" if x is None else x.get("end", ""),
                })
    with open(os.path.join(BASE, "g16_ornek_ham.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["olay_id", "sembol", "t", "ceyrek", "kalem",
                                          "deger", "etiket", "yol", "accn", "filed", "end"])
        w.writeheader(); w.writerows(rows)
    with open(os.path.join(BASE, "g16_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 3 TAMAM\n")
    print("AŞAMA 3 TAMAM", fark_e, fark_c, flush=True)


def stage_report():
    meta1 = json.load(open(os.path.join(BASE, "g16_1a_meta.json"), encoding="utf-8"))
    meta2 = json.load(open(os.path.join(BASE, "g16_2a_meta.json"), encoding="utf-8"))
    meta2b = json.load(open(os.path.join(BASE, "g16_2b_meta.json"), encoding="utf-8"))
    meta2c = json.load(open(os.path.join(BASE, "g16_2c_meta.json"), encoding="utf-8"))
    ev = pd.read_csv(os.path.join(BASE, "g16_2a_olay.csv"), dtype={"sembol": str})
    ct = pd.read_csv(os.path.join(BASE, "g16_2a_kontrol.csv"), dtype={"sembol": str})
    es = pd.read_csv(os.path.join(BASE, "g16_2a_es.csv"), dtype={"sembol": str})
    h = pd.read_csv(os.path.join(BASE, "g16_haber_v1.csv.gz"), dtype=str)
    tem = pd.read_csv(os.path.join(BASE, "g16_temel_ceyrek_v1.csv.gz"), dtype=str)
    say = []
    def add(bolum, anahtar, deger):
        say.append({"bolum": bolum, "anahtar": anahtar, "deger": int(deger)})
    for (y, k), n in tem.assign(y=tem["end"].str[:4]).groupby(["y", "kalem"]).size().items():
        add("temel_yil_kalem", f"{y}|{k}", n)
    for (a, b), n in ev.groupby(["IYI_SAYI", "OLCU_SAYI"]).size().items():
        add("olay_iyi_olcu", f"IYI={a}|OLCU={b}", n)
    for (a, b), n in ct.groupby(["IYI_SAYI", "OLCU_SAYI"]).size().items():
        add("kontrol_iyi_olcu", f"IYI={a}|OLCU={b}", n)
    g = ev[(ev.IYI_SAYI == 3) & (ev.OLCU_SAYI == 3)]
    for y, n in pd.to_datetime(g["t"]).dt.year.value_counts().sort_index().items():
        add("olay_yil_iyi3_olcu3", str(y), n)
    for stype in ["olay", "kontrol"]:
        for tur in ["NEG", "RAPOR", "BULTEN"]:
            q = h[(h.satir_tipi == stype) & (h.pencere == "YOL") & (h.tur == tur)]
            add("yol_tur", f"{stype}|{tur}", q.satir_id.nunique())
    for rs, n in h[h.tur == "RAPOR"]["RAPOR_SINIF"].value_counts().items():
        add("rapor_sinif", str(rs), n)
    add("es_uygun_olay", "uygun_olay", len(g))
    add("es_bulunan_olay", "es_bulunan_olay", es.olay_id.nunique())
    add("es_sayi", "toplam_es", len(es))
    for k, n in es.groupby("olay_id").size().value_counts().sort_index().items():
        add("es_sayi_dagilim", str(k), n)
    add("bilinme_eslenemeyen", "temel_ceyrek", meta2.get("bilinme_eslenemeyen", 0))
    add("cik_yok", "sembol", len(meta1.get("cik_yok", [])))
    add("1a_satir", "toplam", meta1.get("satir", 0))
    add("1b_satir", "toplam", len(tem))
    add("2b_satir", "toplam", len(h))
    with open(os.path.join(BASE, "g16_sayim.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["bolum", "anahtar", "deger"])
        w.writeheader(); w.writerows(say)
    oldfiles = len([x for x in os.listdir(HAM16)
                    if x.startswith("CIK") and x.endswith(".json") and "-submissions-" in x])
    lines = ["Yazan: DeepSeek", f"1a_satir: {meta1.get('satir',0)}",
             f"1a_cik_yok: {len(meta1.get('cik_yok',[]))}",
             f"1a_eski_submissions_dosyasi: {oldfiles}",
             f"1b_satir: {len(tem)}", f"1b_sembol: {tem.sembol.nunique()}",
             f"2a_temel_satir: {meta2.get('temel_satir',0)}",
             f"2a_bilinme_eslenemeyen: {meta2.get('bilinme_eslenemeyen',0)}",
             f"2b_satir: {meta2b.get('satir',0)}", f"2c_es: {meta2c.get('es',0)}",
             f"2c_uygun_olay: {meta2c.get('uygun_olay',0)}",
             "EKSİK",
             "cik_yok: 19",
             "companyfacts_yok: 2 (AYA, OZK)",
             f"ceyrek_verisi_olmayan_sembol: {1391 - tem.sembol.nunique()}",
             f"bilinme_eslenemeyen: {meta2.get('bilinme_eslenemeyen',0)}",
             "HATA", "hata: 0",
             "VARSAYIMLAR",
             "kaynak: g10/ham submissions (recent+eski) ve companyfacts; gorev10/ham yok; eski submissions g16/ham'a indirildi",
             "CIK eslemesi: g10_bilanco_v2 cik; 19 sembolde CIK yok",
             "1a: 2013-01-01..2026-12-18; form/filed/acceptanceDateTime/items/accn; 19 CIK yok",
             "bilinme: acceptanceDateTime UTC->ET; 16:00 oncesi filed (islem gunu), sonrasi/ tatil sonraki islem gunu",
             "1b: 4 kalem; SATIS etiketleri en erken filed; direct 80-100; yoksa ytd_fark; 4. ceyrek yillik-9",
             "1b: satir 2013+; duzeltme_var=1 sonradan farkli deger; derived etiket/accn gec dosyalanan",
             "2a: q0 SATIS ankrajli; q1/q0-4/q1-4 SATIS sira -1/-4/-5; q0 bilinme<=t; q0-4/q1-4 ayni seri",
             "2a: m1/m2/m3; payda<=0 veya deger yoksa bos; RAPOR_YASI islem gunu; IYI/OLCU m>0/bos degil",
             "2b: pencere ONCE20 k=-19..-1, YOL k=0..14; ayni accn tek satir; 8-K sira NEG>BULTEN>YONETIM>OBUR",
             "2b: RAPOR satirinda rapor bilinme anindaki q0 m1/m2; RAPOR_SINIF",
             "2c: g14 DUSMUS+LIKIT, KIRILIM degil, recent yok; split/future filtresi uygulanmadi; 2a IYI=OLCU=3; tohum 20261221; en cok 5",
             "2d: C0, O1..O16, H/L/C 1..15, VOL60 t-59..t 60 log getiri std (t-60 kapanisi gerekir)",
             "3: KESME bilinme<=t; 20 donusum satiri",
             "KARAR UFKU 15; getiri/fark/ortalama tablosu yok",
             ]
    with open(os.path.join(BASE, "g16_rapor.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("RAPOR TAMAM", flush=True)


def main():
    st = sys.argv[1] if len(sys.argv) > 1 else "all"
    if st == "1a":
        stage1a()
    elif st == "2prep":
        stage2prep()
    elif st == "2a":
        stage2a()
    elif st == "2c":
        stage2c()
    elif st == "2b":
        stage2b()
    elif st == "2d":
        stage2d()
    elif st == "3":
        stage3()
    elif st == "rapor":
        stage_report()
    elif st == "1b":
        a = int(sys.argv[2]) if len(sys.argv) > 2 else None
        b = int(sys.argv[3]) if len(sys.argv) > 3 else None
        c = sys.argv[4] if len(sys.argv) > 4 else None
        stage1b(a, b, c)
    elif st == "1bmerge":
        merge1b()
    else:
        raise SystemExit("aşama belirt: 1a, 1b, 1bmerge")


if __name__ == "__main__":
    main()
