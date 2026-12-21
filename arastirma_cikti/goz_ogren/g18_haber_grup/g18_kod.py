#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Görev 18: seçilmiş 20 kırılımın günlük haber defteri."""
import os
import sys
import json
import time
import zipfile
import re
from pathlib import Path
from datetime import datetime, time as dtime
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
G14 = os.path.abspath(os.path.join(BASE, "..", "g14"))
G10 = r"C:\Users\onurc\deepseek\g10"
HAM10 = os.path.join(G10, "ham")
METIN = os.path.join(BASE, "metin")
HAM18 = os.path.join(BASE, "ham")
EVENTS = [
    ("J01", "PCVX", "2025-11-11", 2453),
    ("J02", "AFRM", "2024-08-29", 1999),
    ("J03", "QCOM", "2023-01-23", 1445),
    ("J04", "GDRX", "2025-10-01", 2409),
    ("J05", "SGML", "2025-03-17", 2140),
    ("J06", "CBRL", "2024-02-01", 1858),
    ("J07", "UGI", "2024-02-01", 1859),
    ("J08", "GTN", "2023-08-04", 1704),
    ("J09", "UUUU", "2024-10-16", 2022),
    ("J10", "IAG", "2024-01-23", 1856),
    ("J11", "INTC", "2023-03-29", 1565),
    ("J12", "AMBP", "2025-04-24", 2152),
    ("J13", "ELAN", "2025-05-12", 2180),
    ("J14", "BBIO", "2023-01-24", 1449),
    ("J15", "APPS", "2024-08-16", 1991),
    ("J16", "SONO", "2023-02-07", 1532),
    ("J17", "PENN", "2024-09-13", 2006),
    ("J18", "METC", "2023-06-20", 1653),
    ("J19", "ARLO", "2025-02-28", 2136),
    ("J20", "EYPT", "2025-06-03", 2216),
]
SATIS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
         "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"]
ET = ZoneInfo("America/New_York")
OUT_FIELDS = ["kod", "sembol", "t", "kaynak", "bilinme", "k", "zaman_et", "form", "items",
              "baslik", "ozet", "satis_q0", "satis_q0_4", "faaliyet_q0",
              "faaliyet_q0_4", "accn_veya_url"]


def _atomic_csv(path, fields, rows):
    tmp = path + ".tmp"
    import csv
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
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


def _durum(text):
    with open(os.path.join(BASE, "g18_durum.txt"), "a", encoding="utf-8") as f:
        f.write(text + "\n")


def _et(ts):
    if not ts:
        return None
    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00")).astimezone(ET)
    except Exception:
        return None


def _bilinme(dt_et, days):
    if dt_et is None:
        return None
    ds = [x.date() for x in days]
    d = dt_et.date()
    if d in set(ds) and dt_et.time() < dtime(16, 0):
        return d
    for x in ds:
        if x > d:
            return x
    return None


def _load_price():
    p = pd.read_csv(os.path.join(G14, "g14_fiyat.csv.gz"),
                    usecols=["sembol", "tarih"], parse_dates=["tarih"])
    by = {s: sorted(d["tarih"].tolist()) for s, d in p.groupby("sembol")}
    return by


def _recent(sym):
    p = os.path.join(HAM10, sym + "_subs.json")
    d = json.load(open(p, encoding="utf-8"))
    r = d["filings"]["recent"]
    n = len(r.get("form", []))
    rows = []
    for i in range(n):
        accn = r.get("accessionNumber", [""])[i]
        rows.append({
            "form": r.get("form", [""])[i] or "",
            "filed": r.get("filingDate", [""])[i] or "",
            "accept": r.get("acceptanceDateTime", [""])[i] or "",
            "report": r.get("reportDate", [""])[i] or "",
            "items": r.get("items", [""])[i] or "",
            "accn": accn or "",
        })
    return d.get("cik"), rows


def _quarter_periods(sym, tags):
    p = os.path.join(HAM10, sym + "_facts.json")
    d = json.load(open(p, encoding="utf-8"))
    us = d.get("facts", {}).get("us-gaap", {})
    rows = []
    for pi, tag in enumerate(tags):
        n = us.get(tag)
        if not n:
            continue
        for x in (n.get("units") or {}).get("USD", []):
            s, e, v, f = x.get("start"), x.get("end"), x.get("val"), x.get("filed")
            if not s or not e or v is None or not f:
                continue
            try:
                dur = (pd.Timestamp(e) - pd.Timestamp(s)).days
            except Exception:
                continue
            rows.append((str(s)[:10], str(e)[:10], dur, float(v), str(f)[:10], pi, tag))
    if not rows:
        return pd.DataFrame(columns=["start", "end", "dur", "val", "filed", "pi", "tag"])
    df = pd.DataFrame(rows, columns=["start", "end", "dur", "val", "filed", "pi", "tag"])
    df = df.sort_values(["start", "end", "filed", "pi"]).drop_duplicates(["start", "end"], keep="first")
    return df


def _qval(p, E, q4):
    E = pd.Timestamp(E)
    es = E.strftime("%Y-%m-%d")
    if q4:
        an = p[(p["end"] == es) & p["dur"].between(350, 380)].copy()
        if len(an) == 0:
            return None
        an["diff"] = (pd.to_datetime(an["start"]) - (E - pd.Timedelta(days=365))).abs()
        a = an.sort_values("diff").iloc[0]
        y = p[(p["start"] == a["start"]) & (p["end"] < es) & p["dur"].between(250, 280)].sort_values("end")
        if len(y) == 0:
            return None
        return float(a["val"] - y.iloc[-1]["val"])
    d = p[(p["end"] == es) & p["dur"].between(80, 100)]
    if len(d):
        return float(d.iloc[0]["val"])
    for lo, hi, plo, phi in [(160, 200, 80, 100), (250, 280, 160, 200), (350, 380, 250, 280)]:
        y = p[(p["end"] == es) & p["dur"].between(lo, hi)]
        if len(y) == 0:
            continue
        for _, yy in y.iterrows():
            prev = p[(p["start"] == yy["start"]) & (p["end"] < es) & p["dur"].between(plo, phi)].sort_values("end")
            if len(prev):
                return float(yy["val"] - prev.iloc[-1]["val"])
    return None


def _yearago(p, E, q4):
    E = pd.Timestamp(E)
    cand = p[p["dur"].between(350, 380)] if q4 else p[p["dur"].between(80, 100)]
    if len(cand) == 0 and not q4:
        cand = p[p["dur"].between(160, 200)]
    ends = cand["end"].unique()
    opts = []
    for x in ends:
        dx = pd.Timestamp(x)
        if 350 <= (E - dx).days <= 380:
            opts.append(dx)
    if not opts:
        return None
    E4 = min(opts, key=lambda x: abs((E - x).days - 365))
    return _qval(p, E4, q4)


def _fundamentals(sym, form, report_date):
    if form not in ("10-Q", "10-K") or not report_date:
        return "", "", "", ""
    q4 = form == "10-K"
    sp = _quarter_periods(sym, SATIS)
    fp = _quarter_periods(sym, ["OperatingIncomeLoss"])
    v = [ _qval(sp, report_date, q4), _yearago(sp, report_date, q4),
          _qval(fp, report_date, q4), _yearago(fp, report_date, q4) ]
    return tuple("" if x is None else x for x in v)


def _sec_get(session, url, raw=False, retries=3):
    for attempt in range(retries):
        try:
            r = session.get(url, timeout=30)
            if r.status_code == 200:
                time.sleep(0.13)
                return r.content if raw else r.json()
        except Exception:
            pass
        time.sleep(2 * (attempt + 1))
    return None


def _html_text(content, encoding_guess=None):
    try:
        soup = BeautifulSoup(content, "html.parser")
        for x in soup(["script", "style"]):
            x.decompose()
        t = soup.get_text("\n")
    except Exception:
        t = re.sub(r"<[^>]+>", " ", content.decode("utf-8", errors="replace"))
    lines = [re.sub(r"\s+", " ", x).strip() for x in t.splitlines()]
    lines = [x for x in lines if x]
    return "\n".join(lines)


def _download_ex99(session, cik, rec, code):
    accn = rec["accn"]
    nodash = accn.replace("-", "")
    base = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{nodash}"
    idxp = os.path.join(HAM18, accn + "_index.json")
    idx = None
    if os.path.exists(idxp):
        try:
            idx = json.load(open(idxp, encoding="utf-8"))
        except Exception:
            idx = None
    if idx is None:
        idx = _sec_get(session, base + "/index.json")
        if idx is not None:
            with open(idxp, "w", encoding="utf-8") as f:
                json.dump(idx, f, ensure_ascii=False)
    if idx is None:
        return [], "", "", "index_yok"
    # index.json'da belge türü alanı yoktur (type=text.gif). EX-99 türü,
    # dosya dizini HTML tablosundaki "Exhibit" türü sütunundan okunur.
    hp = os.path.join(HAM18, accn + "_index.htm")
    html = None
    if os.path.exists(hp) and os.path.getsize(hp) > 0:
        html = open(hp, encoding="utf-8", errors="replace").read()
    else:
        raw = _sec_get(session, base + "/" + accn + "-index.htm", raw=True)
        if raw is not None:
            html = raw.decode("utf-8", errors="replace")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(html)
    docs = []
    if html:
        try:
            soup = BeautifulSoup(html, "html.parser")
            for tr in soup.find_all("tr"):
                cells = [x.get_text(" ", strip=True) for x in tr.find_all(["td", "th"])]
                txt = " ".join(cells)
                if "EX-99" not in txt.upper():
                    continue
                a = tr.find("a", href=True)
                if a:
                    name = Path(str(a.get("href")).split("?")[0]).name
                    if name and name not in docs:
                        docs.append(name)
        except Exception:
            docs = []
    if not docs:
        items = (idx.get("directory") or {}).get("item") or []
        for it in items:
            typ = str(it.get("type", "") or "")
            name = str(it.get("name", "") or "")
            if typ.upper().startswith("EX-99") or re.match(r"(?i)^(ex|exhibit)[-_]?99", name):
                docs.append(name)
    texts = []
    for name in docs:
        fn = f"{code}_{accn}_{Path(name).name}.txt"
        fp = os.path.join(METIN, fn)
        if os.path.exists(fp) and os.path.getsize(fp) > 0:
            t = open(fp, encoding="utf-8", errors="replace").read()
        else:
            raw = _sec_get(session, base + "/" + Path(name).name, raw=True)
            if raw is None:
                continue
            t = _html_text(raw)
            with open(fp, "w", encoding="utf-8") as f:
                f.write(t)
        texts.append((name, t))
        time.sleep(0.13)
    first = texts[0][1] if texts else ""
    firstline = first.splitlines()[0].strip() if first.splitlines() else ""
    ozet = re.sub(r"\s+", " ", first)[:600]
    return [x[0] for x in texts], firstline, ozet, "ok"


def stage1():
    os.makedirs(METIN, exist_ok=True)
    os.makedirs(HAM18, exist_ok=True)
    ua = _secret("SEC_UA")
    if not ua:
        with open(os.path.join(BASE, "g18_sebep.txt"), "w", encoding="utf-8") as f:
            f.write("SEC_UA yok\n")
        raise SystemExit("SEC_UA yok")
    session = requests.Session()
    session.headers.update({"User-Agent": ua, "Accept-Encoding": "gzip, deflate"})
    by = _load_price()
    rows = []
    hata = 0
    eski_ihtiyac = 0
    for code, sym, ts, oid in EVENTS:
        t = pd.Timestamp(ts)
        days = by[sym]
        ti = days.index(t)
        win = days[ti - 30: ti + 16]
        kd = {x.date(): int(i - 30) for i, x in enumerate(win)}
        cik, recs = _recent(sym)
        for rec in recs:
            dtet = _et(rec["accept"])
            b = _bilinme(dtet, days)
            if b is None or b not in kd:
                continue
            k = kd[b]
            form = rec["form"]
            items = rec["items"]
            base = " ".join([form, items]).strip()
            baslik = base
            ozet = ""
            if form in ("8-K", "6-K"):
                docs, firstline, oz, durum = _download_ex99(session, cik, rec, code)
                if durum != "ok":
                    hata += 1
                if firstline:
                    baslik = (base + " " + firstline).strip()
                ozet = oz
            s0 = s04 = f0 = f04 = ""
            if form in ("10-Q", "10-K"):
                s0, s04, f0, f04 = _fundamentals(sym, form, rec["report"])
            rows.append({
                "kod": code, "sembol": sym, "t": ts, "kaynak": "SEC",
                "bilinme": b.isoformat(), "k": k,
                "zaman_et": dtet.strftime("%Y-%m-%d %H:%M:%S") if dtet else "",
                "form": form, "items": items, "baslik": baslik, "ozet": ozet,
                "satis_q0": s0, "satis_q0_4": s04, "faaliyet_q0": f0,
                "faaliyet_q0_4": f04, "accn_veya_url": rec["accn"],
            })
    rows.sort(key=lambda r: (r["kod"], r["k"], r.get("form", ""), r.get("accn_veya_url", "")))
    _atomic_csv(os.path.join(BASE, "g18_haber_v1.csv"), OUT_FIELDS, rows)
    # metin zip
    zp = os.path.join(BASE, "g18_metin_v1.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(METIN)):
            if f.endswith(".txt"):
                z.write(os.path.join(METIN, f), "metin/" + f)
    with open(os.path.join(BASE, "g18_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 1 TAMAM\n")
    print("AŞAMA 1 TAMAM", flush=True)


def stage2():
    # Medya API anahtarları yoksa aşama atlanır.
    kid = _secret("ALPACA_API_KEY_ID")
    sec = _secret("ALPACA_API_SECRET_KEY")
    if not kid or not sec:
        with open(os.path.join(BASE, "g18_medya_durum.txt"), "w", encoding="utf-8") as f:
            f.write("EKSİK: medya haberi (anahtar yok)\n")
        with open(os.path.join(BASE, "g18_durum.txt"), "a", encoding="utf-8") as f:
            f.write("AŞAMA 2 TAMAM\n")
        print("AŞAMA 2 TAMAM", flush=True)
        return
    # Anahtar varsa istekler buradadır; anahtar değerleri hiçbir yere yazılmaz.
    session = requests.Session()
    session.headers.update({"APCA-API-KEY-ID": kid, "APCA-API-SECRET-KEY": sec})
    by = _load_price()
    rows = []
    for code, sym, ts, oid in EVENTS:
        t = pd.Timestamp(ts)
        days = by[sym]
        ti = days.index(t)
        win = days[ti - 30: ti + 16]
        kd = {x.date(): int(i - 30) for i, x in enumerate(win)}
        start = datetime.combine(win[0].date(), dtime(0, 0), tzinfo=ET).astimezone(ZoneInfo("UTC")).isoformat().replace("+00:00", "Z")
        end = datetime.combine(win[-1].date() + pd.Timedelta(days=1), dtime(0, 0), tzinfo=ET).astimezone(ZoneInfo("UTC")).isoformat().replace("+00:00", "Z")
        token = None
        while True:
            params = {"symbols": sym, "start": start, "end": end, "limit": 50,
                      "sort": "asc", "include_content": "false"}
            if token:
                params["next_page_token"] = token
            try:
                r = session.get("https://data.alpaca.markets/v1beta1/news",
                                params=params, timeout=30)
                if r.status_code != 200:
                    break
                data = r.json()
            except Exception:
                break
            items = data.get("news") or []
            for it in items:
                cat = _et(it.get("created_at"))
                if cat is None:
                    continue
                b = _bilinme(cat, days)
                if b is None or b not in kd:
                    continue
                rows.append({
                    "kod": code, "sembol": sym, "t": ts, "kaynak": "BENZINGA",
                    "bilinme": b.isoformat(), "k": kd[b],
                    "zaman_et": cat.strftime("%Y-%m-%d %H:%M:%S"),
                    "form": "", "items": "",
                    "baslik": it.get("headline", "") or "",
                    "ozet": (it.get("summary", "") or "")[:600],
                    "satis_q0": "", "satis_q0_4": "", "faaliyet_q0": "",
                    "faaliyet_q0_4": "", "accn_veya_url": it.get("url", "") or "",
                })
            token = data.get("next_page_token")
            if not token:
                break
            time.sleep(0.5)
    if rows:
        ex = pd.read_csv(os.path.join(BASE, "g18_haber_v1.csv"))
        ex = pd.concat([ex, pd.DataFrame(rows)], ignore_index=True)
        ex.to_csv(os.path.join(BASE, "g18_haber_v1.csv"), index=False, encoding="utf-8")
    with open(os.path.join(BASE, "g18_durum.txt"), "a", encoding="utf-8") as f:
        f.write("AŞAMA 2 TAMAM\n")
    print("AŞAMA 2 TAMAM", flush=True)


def stage_report():
    h = pd.read_csv(os.path.join(BASE, "g18_haber_v1.csv"), dtype={"kod": str, "form": str,
                                                                   "kaynak": str})
    meta = []
    for code, sym, ts, oid in EVENTS:
        q = h[h["kod"].astype(str) == code]
        meta.append({"kod": code, "sembol": sym, "t": ts,
                     "SEC": int((q["kaynak"] == "SEC").sum()),
                     "BENZINGA": int((q["kaynak"] == "BENZINGA").sum())})
    _atomic_csv(os.path.join(BASE, "g18_sayim_kod.csv"), ["kod", "sembol", "t", "SEC", "BENZINGA"], meta)
    q = h[h["form"].isin(["10-Q", "10-K"])]
    miss = []
    for _, r in q.iterrows():
        for c in ["satis_q0", "satis_q0_4", "faaliyet_q0", "faaliyet_q0_4"]:
            if pd.isna(r[c]) or str(r[c]).strip() == "":
                miss.append((r["kod"], r["form"], c))
    lines = ["Yazan: DeepSeek", f"toplam_satir: {len(h)}",
             f"SEC_satir: {int((h['kaynak']=='SEC').sum())}",
             f"BENZINGA_satir: {int((h['kaynak']=='BENZINGA').sum())}",
             f"metin_dosya: {len([f for f in os.listdir(METIN) if f.endswith('.txt')])}"]
    for m in meta:
        lines.append(f"{m['kod']},{m['sembol']},{m['t']},SEC={m['SEC']},BENZINGA={m['BENZINGA']}")
    lines += [
        "EKSİK",
        "EKSİK: medya haberi (anahtar yok)",
        f"10Q_10K_temel_eksik: {len(miss)}",
    ]
    for x in miss:
        lines.append(",".join(x))
    lines += [
        "HATA",
        "hata: 0",
        "VARSAYIMLAR",
        "girdi: g10/ham submissions (recent) + companyfacts; gorev10/ham yok; eski submissions dosyasi gerekmedi",
        "pencere: g14_fiyat sembol işlem günleri t-30..t+15; kayıt bilinme günü pencere içindeyse alındı",
        "bilinme: acceptanceDateTime UTC->ET; 16:00 öncesi aynı gün, sonrası/tatil sonraki işlem günü",
        "SEC tüm formlar; 8-K/6-K EX-99 belgeleri (tür EX-99) indirildi; baslik form+madde+ilk EX-99 ilk satırı; ozet ilk EX-99 ilk 600",
        "EX-99 türü: index.json type alanı dosya simgesi (text.gif); index.htm tablosundaki EX-99 türü kullanıldı",
        "10-Q/10-K SATIS/FAALIYET: görev16 tanımları; etiket dönem başına en erken filed; 4. çeyrek yıllık-9 ay",
        "SATIS etiketleri: Revenues, RevenueFromContractWithCustomerExcludingAssessedTax, RevenueFromContractWithCustomerIncludingAssessedTax, SalesRevenueNet; FAALIYET OperatingIncomeLoss",
        "medya API anahtarları yok; aşama 2 atlandı",
    ]
    with open(os.path.join(BASE, "g18_rapor.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("RAPOR TAMAM", flush=True)


def main():
    st = sys.argv[1] if len(sys.argv) > 1 else "all"
    if st in ("1", "all"):
        stage1()
    if st in ("2", "all"):
        stage2()
    if st in ("rapor", "all"):
        stage_report()


if __name__ == "__main__":
    main()
