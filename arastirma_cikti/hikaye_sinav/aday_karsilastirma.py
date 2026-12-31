"""Aday karşılaştırma tablosu (31 Aralık 2026). Yalnız sayı üretir; yorum / seçim yok.
Kaynak: Yahoo chart (fiyat, bölünme) + data.sec.gov (companyfacts, submissions).
Koşu: python -I aday_karsilastirma.py  (ham indirmeler depo dışı önbelleğe)."""
import csv
import datetime as dt
import json
import logging
import os
import sys
import time
import urllib.error
import urllib.request

LOG = logging.getLogger("aday")
BUGUN = dt.date(2026, 12, 31)
HAM = os.environ.get("ADAY_HAM", "/tmp/claude-0/s/528186383366/scratchpad/aday")
TICKERS = ["/tmp/iv/secfs/company_tickers.json",
           "/tmp/claude-0/s/528186383366/scratchpad/grafik_sinav/k55/company_tickers.json"]
CIKTI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ADAY_KARSILASTIRMA_2026-12-31.csv")
ELDEKI = "DGXX QMLS PGY GCT".split()
ADAY = ("TEM XENE CMPS DFTX RXRX ABSI VKTX GPCR RDNT WGS GENB IAM CBLL BFLY IRTC DXCM TWST TXG CERT "
        "FIVN FRSH KVYO PATH INOD SYM TTD UPST LMND MBLY AUR SERV ONDS AVAV SOUN UPWK FVRR NVDA MRVL "
        "CRDO ALAB COHR AMKR VRT GEV CEG CRWV IREN APLD WULF CORZ MU LMB DCTH").split()

GELIR = ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
         "RevenueFromContractWithCustomerIncludingAssessedTax"]
OCF = ["NetCashProvidedByUsedInOperatingActivities",
       "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]


def getir(url, ad):
    """Önbellekli indirme. Yalnız 429 (hız sınırı) beklenip yeniden denenir; 403/404 denenmez."""
    yol = os.path.join(HAM, ad)
    if os.path.exists(yol):
        with open(yol, encoding="utf-8") as f:
            return json.load(f)
    for deneme in range(4):
        time.sleep(0.2)
        try:
            ist = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(ist, timeout=60) as r:
                veri = r.read().decode("utf-8")
            j = json.loads(veri)
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or deneme == 3:
                LOG.error("indirilemedi %s: %s", ad, e)
                return None
            time.sleep(15 * (deneme + 1))
        except Exception as e:  # ağ / JSON: değer boş kalır, sebep loglanır
            LOG.error("indirilemedi %s: %s", ad, e)
            return None
    with open(yol, "w", encoding="utf-8") as f:
        f.write(veri)
    return j


def D(s):
    return dt.date.fromisoformat(s)


# ---------------------------------------------------------------- fiyat
def fiyat(s):
    j = getir(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=2y&interval=1d&events=split",
              f"yahoo_{s}.json")
    r = j["chart"]["result"][0]
    ofs = r["meta"].get("gmtoffset", 0)
    gun = lambda t: dt.datetime.fromtimestamp(t + ofs, dt.timezone.utc).date()
    seri = [(gun(t), c) for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c]
    seri = [x for x in seri if x[0] <= BUGUN]
    bol = [(gun(v["date"]), v["numerator"] / v["denominator"])
           for v in r.get("events", {}).get("splits", {}).values()]
    return seri, sorted(bol)


def getiri(seri, gun_sayisi):
    hedef = seri[-1][0] - dt.timedelta(days=gun_sayisi)
    once = [c for d, c in seri if d <= hedef]
    return (seri[-1][1] / once[-1] - 1) * 100 if once else None


# ---------------------------------------------------------------- XBRL
def kayitlar(cf, kavram, ns="us-gaap", birim="USD"):
    try:
        return cf["facts"][ns][kavram]["units"][birim]
    except (KeyError, TypeError):
        return []


def anlik(cf, kavram, ns="us-gaap", birim="USD"):
    """{tarih: (değer, filed)} — aynı tarihte en son bildirilen geçerli."""
    out = {}
    for x in kayitlar(cf, kavram, ns, birim):
        if "start" in x:
            continue
        d = D(x["end"])
        if d not in out or x["filed"] >= out[d][1]:
            out[d] = (x["val"], x["filed"])
    return out


def sureli(cf, kavram, birim="USD"):
    out = {}
    for x in kayitlar(cf, kavram, "us-gaap", birim):
        if "start" not in x:
            continue
        k = (D(x["start"]), D(x["end"]))
        if k not in out or x["filed"] >= out[k][1]:
            out[k] = (x["val"], x["filed"])
    return out


def ceyrekler(sur):
    """{bitiş: (değer, türetildi)}: doğrudan 80-100 gün; yoksa aynı başlangıçlı kümülatif farkı."""
    out = {}
    for (a, b), (v, _) in sur.items():
        if 80 <= (b - a).days <= 100:
            out[b] = (v, False)
    for (a, b), (v, _) in sorted(sur.items(), key=lambda k: k[0][1]):
        if b in out or (b - a).days < 150:
            continue
        for (a2, b2), (v2, _) in sur.items():
            if abs((a2 - a).days) <= 5 and 80 <= (b - b2).days <= 100:
                out[b] = (v - v2, True)
                break
    return out


def gelir_sec(cf):
    """En güncel çeyreği olan kavram; eşitlikte listedeki sıra. Aynı çeyrekte 'Revenues' (toplam)
    sözleşme gelirinden büyükse toplam alınır (faiz / kira geliri olan şirketler)."""
    var = [(k, q) for k in GELIR if (q := ceyrekler(sureli(cf, k)))]
    if not var:
        return None, {}
    son = max(max(q) for _, q in var)
    aday = [(k, q) for k, q in var if max(q) == son]
    k, q = aday[0]
    for k2, q2 in aday[1:]:
        if k2 == "Revenues" and q2[son][0] > q[son][0]:
            k, q = k2, q2
    return k, q


def onceki(q, b):
    for b2 in q:
        if 350 <= (b - b2).days <= 380:
            return b2
    return None


def ttm(q):
    if not q:
        return None, None, False
    b = max(q)
    sec, tur = [b], q[b][1]
    while len(sec) < 4:
        aday = [x for x in q if 80 <= (sec[-1] - x).days <= 100]
        if not aday:
            return None, b, tur
        sec.append(max(aday))
        tur = tur or q[sec[-1]][1]
    return sum(q[x][0] for x in sec), b, tur


def ocf_sec(cf):
    en = None
    for k in OCF:
        s = sureli(cf, k)
        if not s:
            continue
        b = max(e for _, e in s)
        if en is None or b > en[1]:
            en = (k, b, s)
    if en is None:
        return None
    _, b, s = en
    a = min(a for a, e in s if e == b)  # yıl başından beri = en uzun dönem (en çok 1 yıl)
    uzun = [x for x, e in s if e == b and (b - x).days <= 380]
    a = min(uzun) if uzun else a
    sure = (b - a).days
    once = None
    for (a2, b2), (v2, _) in s.items():
        if 350 <= (b - b2).days <= 380 and abs((b2 - a2).days - sure) <= 12:
            once = v2
    return s[(a, b)][0], once, b, round(sure / 30.4)


def bolunme_carpani(bol, sonra):
    """'sonra' tarihinden sonraki bölünmelerin çarpımı (eski pay sayısını bugüne çevirir)."""
    f = 1.0
    for d, oran in bol:
        if d > sonra:
            f *= oran
    return f


def pay_serisi(cf, bol, kaynak):
    if kaynak == "dei":
        h = anlik(cf, "EntityCommonStockSharesOutstanding", "dei", "shares")
    elif kaynak == "bilanco":
        h = anlik(cf, "CommonStockSharesOutstanding", "us-gaap", "shares")
    else:
        s = sureli(cf, "WeightedAverageNumberOfSharesOutstandingBasic", "shares")
        # bazı şirketler (ör. TEM) ağırlıklı payı bin adet olarak etiketliyor
        h = {b: (v * 1000 if 1e4 < v < 1e6 else v, f) for (a, b), (v, f) in sorted(s.items())
             if 80 <= (b - a).days <= 100}
    return {d: v * bolunme_carpani(bol, D(f)) for d, (v, f) in h.items() if v > 1000}


def pay_sec(cf, bol, bilanco_gunu):
    """(güncel pay, 12 ay değişim %, kullanılan kaynak, notlar)."""
    notlar = []
    seriler = {k: pay_serisi(cf, bol, k) for k in ("dei", "bilanco", "agirlikli")}
    taze = {k: s for k, s in seriler.items() if s and (bilanco_gunu - max(s)).days <= 45}
    if not taze:
        return None, None, None, ["güncel pay sayısı yok"]
    kaynak = next(k for k in ("dei", "bilanco", "agirlikli") if k in taze)
    s = taze[kaynak]
    pay = s[max(s)]
    ag = taze.get("agirlikli")
    if kaynak != "agirlikli" and ag and pay < 0.8 * ag[max(ag)]:
        notlar.append(f"{kaynak} payı ağırlıklı ortalamanın altında (tek sınıf olabilir); ağırlıklı kullanıldı")
        kaynak, s, pay = "agirlikli", ag, ag[max(ag)]
    elif kaynak == "agirlikli":
        notlar.append("pay = son çeyrek ağırlıklı ortalama (adi pay)")
        ham = sureli(cf, "WeightedAverageNumberOfSharesOutstandingBasic", "shares")
        if ham and ham[max(ham, key=lambda x: x[1])][0] < 1e6:
            notlar.append("XBRL payı bin adet etiketlenmiş, x1000")
    # 12 ay değişim: aynı kaynaktan ~365 gün önceki değer
    b = max(s)
    aday = [(abs((b - d).days - 365), d) for d in s if 320 <= (b - d).days <= 410]
    if aday:
        return pay, (pay / s[min(aday)[1]] - 1) * 100, kaynak, notlar
    for k, s2 in seriler.items():
        if not s2:
            continue
        b2 = max(s2)
        aday = [(abs((b2 - d).days - 365), d) for d in s2 if 320 <= (b2 - d).days <= 410]
        if aday and (bilanco_gunu - b2).days <= 45:
            notlar.append(f"pay değişimi {k} serisinden")
            return pay, (s2[b2] / s2[min(aday)[1]] - 1) * 100, kaynak, notlar
    notlar.append("12 ay önceki pay yok")
    return pay, None, kaynak, notlar


BORC_A = ["LongTermDebtNoncurrent", "LongTermDebtCurrent"]
BORC_CV = [["ConvertibleNotesPayable"],
           ["ConvertibleLongTermNotesPayable", "ConvertibleNotesPayableCurrent"],
           ["ConvertibleDebtNoncurrent", "ConvertibleDebtCurrent"]]
BORC_DIGER = [["SeniorNotes"], ["SeniorLongTermNotes"], ["LongTermDebtAndCapitalLeaseObligations",
              "LongTermDebtAndCapitalLeaseObligationsCurrent"], ["LongTermNotesPayable", "NotesPayableCurrent"],
              ["SecuredLongTermDebt", "SecuredDebtCurrent"], ["SecuredDebt"], ["NotesPayable"],
              ["DebtInstrumentCarryingAmount"], ["LongTermLineOfCredit", "LinesOfCreditCurrent"],
              ["LineOfCredit"], ["DebtCurrent"]]


def borc_sec(cf, gun):
    def al(k):
        v = anlik(cf, k).get(gun)
        return None if v is None else v[0]

    def grup(ks):
        v = [(k, al(k)) for k in ks]
        v = [(k, x) for k, x in v if x is not None]
        return (sum(x for _, x in v), "+".join(k for k, _ in v)) if v else None

    adaylar = []
    a = al("LongTermDebt")
    a = (a, "LongTermDebt") if a is not None else grup(BORC_A)
    if a:
        adaylar.append(a)
    for liste in BORC_CV:
        g = grup(liste)
        if g:
            adaylar.append(g)
            break
    # yalnız kısa vadeli parça bulunduysa (ör. LMB) öteki borç kavramları da aday olur
    yalniz_kisa = adaylar and all("Noncurrent" not in ad and ad != "LongTermDebt" and "LongTerm" in ad
                                  and ad.endswith("Current") for _, ad in adaylar)
    if not adaylar or yalniz_kisa:
        for liste in BORC_DIGER:
            g = grup(liste)
            if g:
                adaylar.append(g)
                break
    if not adaylar:
        return None, ""
    en = max(adaylar)  # örtüşme riski: toplanmaz, büyüğü alınır
    ad = en[1] + (" (en büyük; diğer: " + ", ".join(x[1] for x in adaylar if x != en) + ")" if len(adaylar) > 1 else "")
    return en[0], ad


# ---------------------------------------------------------------- şirket
def bildirimler(cik):
    j = getir(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", f"sub_{cik}.json")
    if not j:
        return None
    r = j["filings"]["recent"]
    return [dict(form=f, gun=D(g), item=i, donem=p) for f, g, i, p in
            zip(r["form"], r["filingDate"], r["items"], r["reportDate"])]


def M(x):
    return None if x is None else round(x / 1e6, 2)


def isle(s, cikmap):
    r = dict(kod=s, grup="eldeki" if s in ELDEKI else "aday")
    eksik = []
    try:
        seri, bol = fiyat(s)
        kapanis = seri[-1][1]
        yil = [c for d, c in seri if d > seri[-1][0] - dt.timedelta(days=365)]
        r.update(kapanis=round(kapanis, 2), kapanis_tarihi=seri[-1][0].isoformat(),
                 getiri_6a=getiri(seri, 182), getiri_12a=getiri(seri, 365),
                 tepeden_uzaklik=(kapanis / max(yil) - 1) * 100)
        if r["getiri_12a"] is None:
            eksik.append(f"12 ay fiyat yok (ilk işlem {seri[0][0]}; tepe ve getiri bu tarihten)")
    except Exception as e:
        LOG.error("%s fiyat: %s", s, e)
        eksik.append("fiyat")
        kapanis, bol = None, []
    cik = cikmap.get(s)
    if cik is None:
        r["eksik"] = "; ".join(eksik + ["CIK yok"])
        return r
    r["cik"] = cik
    sub = bildirimler(cik)
    cf = getir(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", f"cf_{cik}.json")

    nt = None
    if sub is None:
        eksik.append("bildirim listesi")
    else:
        son250 = [x for x in sub if 0 <= (BUGUN - x["gun"]).days <= 250]
        nt = [x for x in son250 if x["form"].startswith(("NT 10-K", "NT 10-Q"))]
        r["nt_250g"] = len(nt)
        r["k302_250g"] = sum(1 for x in son250 if x["form"].startswith("8-K") and "3.02" in x["item"].split(","))
        r["n424b_250g"] = sum(1 for x in son250 if x["form"].startswith("424B"))
        r["s3_250g"] = sum(1 for x in son250 if x["form"].startswith("S-3"))
        rap = [x for x in sub if x["form"] in ("10-Q", "10-K", "10-Q/A", "10-K/A", "10-KT", "10-QT")
               and not x["form"].endswith("/A")]
        if rap:
            son = max(rap, key=lambda x: x["gun"])
            r.update(son_rapor=f"{son['form']} {son['gun']}", rapor_donemi=son["donem"],
                     veri_yasi_gun=(BUGUN - son["gun"]).days)
    ters = [(d, o) for d, o in bol if o < 1 and (BUGUN - d).days <= 500]
    r["ters_bolunme_500g"] = "; ".join(f"{d} x{o:.4g}" for d, o in ters) if ters else "yok"

    forms = {x["form"] for x in sub or []}
    yabanci = not (forms & {"10-Q", "10-K"}) and bool(forms & {"20-F", "40-F", "6-K", "F-1"})
    if yabanci:
        eksik.append("yabancı ihraççı")
    elif not cf:
        eksik.append("companyfacts yok")
    else:
        temel(cf, bol, r, eksik, kapanis)
        rd, bg = r.get("rapor_donemi"), r.get("bilanco_gunu")
        if rd and bg and (D(rd) - D(bg)).days > 12:
            eksik.append(f"companyfacts son raporu ({rd}) içermiyor; temel değerler {bg} dönemi")

    pd = r.get("piyasa_degeri_M")
    bayrak = []
    if ters:
        bayrak.append("ters bölünme")
    if nt:
        bayrak.append("NT")
    if pd is not None and pd < 50:
        bayrak.append("PD<50M")
    if bayrak:
        r["kacinma"] = "KALDI: " + ", ".join(bayrak)
    elif pd is None or nt is None or kapanis is None:
        r["kacinma"] = "temiz (eksik ölçü var)"
    else:
        r["kacinma"] = "temiz"

    d3 = (r.get("faaliyet_kari_M"), r.get("net_kar_4c_M"), r.get("ocf_ytd_M"))
    if any(x is not None and x <= 0 for x in d3):
        r["bugun_para_kazaniyor"] = "HAYIR"
    elif all(x is not None for x in d3):
        r["bugun_para_kazaniyor"] = "EVET"
    else:
        r["bugun_para_kazaniyor"] = "EKSİK"
    r["eksik"] = "; ".join(eksik)
    return r


def temel(cf, bol, r, eksik, kapanis):
    notlar = []
    # bilanço günü
    gunler = [d for k in ("Assets", "CashAndCashEquivalentsAtCarryingValue") for d in anlik(cf, k)]
    if not gunler:
        eksik.append("XBRL bilanço yok")
        return
    bg = max(gunler)
    r["bilanco_gunu"] = bg.isoformat()
    guncel = lambda b: b is not None and abs((bg - b).days) <= 12

    k, q = gelir_sec(cf)
    if q and guncel(max(q)):
        b = max(q)
        r.update(gelir_ceyrek_M=M(q[b][0]), gelir_donemi=b.isoformat(), gelir_kavrami=k)
        if q[b][1]:
            notlar.append("gelir çeyreği kümülatiften türetildi")
        o = onceki(q, b)
        if o and q[o][0] > 0:
            r["gelir_degisim"] = (q[b][0] / q[o][0] - 1) * 100
        else:
            eksik.append("önceki yıl gelir")
    else:
        eksik.append("son çeyrek gelir" + (f" (son XBRL geliri {max(q)})" if q else ""))

    op = ceyrekler(sureli(cf, "OperatingIncomeLoss"))
    if op and guncel(max(op)):
        b = max(op)
        r["faaliyet_kari_M"] = M(op[b][0])
        if op[b][1]:
            notlar.append("faaliyet kârı çeyreği türetildi")
    else:
        eksik.append("faaliyet kârı (OperatingIncomeLoss)")

    for kav in ("NetIncomeLoss", "ProfitLoss"):
        t, b, tur = ttm(ceyrekler(sureli(cf, kav)))
        if t is not None and guncel(b):
            r["net_kar_4c_M"] = M(t)
            if tur:
                notlar.append("4 çeyrek net kârda türetilmiş çeyrek var")
            if kav != "NetIncomeLoss":
                notlar.append("net kâr = ProfitLoss")
            break
    else:
        eksik.append("4 çeyrek net kâr")

    o = ocf_sec(cf)
    if o and guncel(o[2]):
        r.update(ocf_ytd_M=M(o[0]), ocf_onceki_M=M(o[1]), ocf_ay=o[3])
        if o[1] is None:
            eksik.append("önceki yıl nakit akışı")
    else:
        eksik.append("işletme nakit akışı")

    for kav in ("CashAndCashEquivalentsAtCarryingValue",
                "Cash", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"):
        v = anlik(cf, kav)
        aday = [d for d in v if guncel(d)]
        if aday:
            r["nakit_M"] = M(v[max(aday)][0])
            if kav != "CashAndCashEquivalentsAtCarryingValue":
                notlar.append(f"nakit = {kav}")
            break
    else:
        eksik.append("nakit")

    borc, ad = borc_sec(cf, bg)
    if borc is None:
        eksik.append("borç (standart kavram yok)")
    else:
        r.update(borc_M=M(borc), borc_kavrami=ad)

    pay, deg, kaynak, pn = pay_sec(cf, bol, bg)
    notlar += pn
    if pay is None:
        eksik.append("pay sayısı")
    else:
        r.update(pay_M=round(pay / 1e6, 2), pay_kaynagi=kaynak, pay_degisim_12a=deg)
        if kapanis:
            r["piyasa_degeri_M"] = round(pay * kapanis / 1e6, 1)
    r["not_"] = "; ".join(notlar)


SUTUN = ["kod", "grup", "kapanis", "kapanis_tarihi", "getiri_6a", "getiri_12a", "tepeden_uzaklik",
         "piyasa_degeri_M", "pay_M", "pay_kaynagi", "pay_degisim_12a", "gelir_donemi", "gelir_ceyrek_M",
         "gelir_degisim", "gelir_kavrami", "faaliyet_kari_M", "net_kar_4c_M", "ocf_ytd_M", "ocf_onceki_M",
         "ocf_ay", "bilanco_gunu", "nakit_M", "borc_M", "borc_kavrami", "ters_bolunme_500g", "nt_250g",
         "k302_250g", "n424b_250g", "s3_250g", "kacinma", "son_rapor", "rapor_donemi", "veri_yasi_gun",
         "bugun_para_kazaniyor", "cik", "not_", "eksik"]


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    os.makedirs(HAM, exist_ok=True)
    yol = next((p for p in TICKERS if os.path.exists(p)), None)
    if yol is None:
        LOG.error("company_tickers.json bulunamadı")
        return 1
    with open(yol, encoding="utf-8") as f:
        cikmap = {v["ticker"]: int(v["cik_str"]) for v in json.load(f).values()}
    satirlar = []
    for s in ELDEKI + ADAY:
        try:
            satirlar.append(isle(s, cikmap))
        except Exception:
            LOG.exception("%s işlenemedi", s)
            satirlar.append(dict(kod=s, eksik="işleme hatası"))
    with open(CIKTI, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, SUTUN, delimiter=";", extrasaction="raise")
        w.writeheader()
        for r in satirlar:
            w.writerow({k: (round(v, 1) if isinstance(v, float) and k.startswith(("getiri", "tepeden", "gelir_deg", "pay_deg"))
                            else v) for k, v in r.items()})
    LOG.info("yazıldı %s (%d satır)", CIKTI, len(satirlar))
    return 0


if __name__ == "__main__":
    sys.exit(main())
