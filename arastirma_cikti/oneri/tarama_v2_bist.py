"""tarama_v2_bist.py — BIST TARAMA v2 (5 Aralık 2026; öneri modülü TARAMA kapısı; 'sıkı dosya' profili D1-D8 + bilgi E1-E8).

İş tanımı ve ön kayıt: arastirma_cikti/oneri/TARAMA_IS_TANIMI_2026-12-05.md (ŞART / PUAN / eşik sabit; sonuca göre değişmez).
ÖLÇÜLMÜŞ SİNYAL YOK: bu bir ADAY sıralamasıdır, öneri değildir. Alım-satım kararı Cemal'indir.

Komutlar (tek dosya; ham veri scratchpad'de, repoya girmez):
  python arastirma_cikti/oneri/tarama_v2_bist.py indir fiyat      yfinance 2y günlük (auto_adjust=False: ham + Adj Close)
  python arastirma_cikti/oneri/tarama_v2_bist.py indir bilanco    fon.org.tr KAP XBRL toplayıcı API (/api/bilancolar, /api/bilanco/KOD)
  python arastirma_cikti/oneri/tarama_v2_bist.py indir sermaye    İş Yatırım sermaye artırımları (bedelli / tahsisli / bedelsiz ayrımı)
  python arastirma_cikti/oneri/tarama_v2_bist.py indir kap        KAP listeleri: Finansal Rapor (yayın saati), geri alım, pay alım satım
  python arastirma_cikti/oneri/tarama_v2_bist.py indir fon        SPK tasfiye listesi (17.09.2026; 130 fon) -> fon kodu eşlemesi
  python arastirma_cikti/oneri/tarama_v2_bist.py kos              kontrol kapısı + ölçüler + ŞART + PUAN + E sütunları -> csv + rapor
Modüller yalnız içe aktarılır (FON_IZI: KAP pay alım satım ayrıştırıcısı; IZ_KARNE: kontrol kapısı); hiçbiri değiştirilmez.
"""
from __future__ import annotations

import datetime as _dt
import difflib
import hashlib
import html as _html
import json
import logging
import os
import re
import sys
import time
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_TV2B = {k: id(v) for k, v in globals().items()}

TV2B_KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if TV2B_KOK not in sys.path:
    sys.path.insert(0, TV2B_KOK)
TV2B_CIKTI = os.path.join(TV2B_KOK, "arastirma_cikti", "oneri")
TV2B_W = os.environ.get("TV2B_W", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/oneri/bist")
TV2B_RAPOR = os.path.join(TV2B_CIKTI, "BIST_TARAMA_2026-12-05.md")
TV2B_CSV = os.path.join(TV2B_CIKTI, "bist_tarama_2026-12-05.csv")
TV2B_UA_TARAYICI = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"

tv2blog = logging.getLogger("col.tarama_v2_bist")
if not tv2blog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s tv2b: %(message)s", "%H:%M:%S"))
    tv2blog.addHandler(_h)
    tv2blog.setLevel(logging.INFO)
    tv2blog.propagate = False

# ---------------------------------------------------------------- ÖN KAYITLI SABİTLER (iş tanımı; sonuçtan sonra değişmez)
TV2B_ESIK: Dict[str, Any] = {
    "karar_beklenen": "2026-12-04", "karar_yedek": "2026-12-03", "karar_pay": 0.90, "period": "2y",
    "likidite_gun": 20, "likidite_alt": 0.20,                     # S1
    "tasfiye_haric": 0.01,                                        # S2: tasfiye fonu payı > %1 HARİÇ, (0, %1] bayrak
    "s4_gun": 20, "s4_en_az": 15,                                 # S4
    "d1": 1.20, "d2": 1.15, "d5": 0.05, "d6": 1.0, "d7": 0.05, "d8": (0.30, 0.70),
    "oynak_gun": 60, "oynak_ust": 0.20,                           # oynak havuz: 60 g oynaklık üst %20
    "vekil_bas": "2026-10-20", "vekil_bit": "2026-11-20",         # D7 vekili: en yüksek hacimli gün
    "seans_kapanis": "18:00",                                     # OKUMA KARARI: bu saatten önce yayın -> tepki aynı gün
    "e2_gun": 100, "e3_gun": 20, "e3_ort": 50, "e7_gun": 60, "e7_carpan": 0.98, "atr": 14,
    "e1_zirve": 0.70, "e1_pd_alt": 0.20, "e1_fiyat_alt": 0.10,
    "e6_gun": 60,                                                 # E6: son 60 takvim günü
    "fon_ay_en_eski": "2026-06",                                  # tasfiye fonunun son raporu bu aydan eskiyse sayılmaz
    # DÜZELTME (ilk koşudan sonra; rapor HATA H2): ilk değer '2026-08' idi; G.pkl Ağustos-Eylül 2026 aylarında tasfiye fonlarının
    # 37'sinden yalnız 1'ini (KHA) kapsıyor (35 fonun G'deki son raporu 2026-07, bilinme 3-10 Ağu); kesik S2'yi fiilen boşaltıyordu.
    # Yeni değer: tasfiye kararından önceki son çeyrek sonu (2026-06); 2024-2025'te raporu kesilmiş fonlar yine dışarıda.
}
TV2B_UZAK = ["TEHOL", "PEKGY", "ODINE", "ANELE", "MANAS", "IEYHO", "GUNDG", "DSTKF", "OZATD", "TRHOL", "SKYLP", "HEDEF"]
TV2B_IZLEME = ["YEOTK", "PNLSN", "FORTE", "GWIND", "EUPWR", "VBTYZ", "SEGMN", "TKNKA", "GIPTA", "SVGYO", "KARCL", "EKGYO", "EFOR", "EKSUN"]
TV2B_FINANS_ALT = ["XBANK", "XSGRT", "XAKUR", "XYORT"]           # S3: banka / sigorta / aracı kurum / menkul kıymet yatırım ortaklığı
TV2B_KAP = "https://www.kap.org.tr"
TV2B_KAP_KONU = {"finrapor": "4028328c594bfdca01594c0af9aa0057", "geri": "4028328d6233239a01629b43e4694fae",
                 "pas": "8aca490d50286f620150287614ae005c"}
TV2B_KAP_KONU_AD = {"finrapor": None, "geri": "Payların Geri Alınmasına İlişkin Bildirim", "pas": "Pay Alım Satım Bildirimi"}
TV2B_KAP_HARIC = r"MENKUL DE[ĞG]ER|YATIRIM MENKUL|PORTF[ÖO]Y Y[ÖO]NET|B[ÜU]Y[ÜU]KŞEH|MENKUL KIYMET"   # FI_K27 ile aynı
TV2B_FON_KAYNAK = ("https://www.milligazete.com.tr/tam-liste-spk-tasfiye-edilen-130-fon-hangileri-fonlardaki-paralar-ne-olacak-"
                   "yatirimci-parasini-geri-alabilecek-mi")
_EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class TV2BHata(RuntimeError):
    """Durdurucu hata."""


def _w(*p: str) -> str:
    y = os.path.join(TV2B_W, *p)
    os.makedirs(os.path.dirname(y), exist_ok=True)
    return y


def tv2b_sha(yol: Optional[str] = None) -> str:
    with open(yol or os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def tv2b_sizinti(metin: str, yol: str) -> None:
    if _EPOSTA.search(metin or ""):
        raise TV2BHata(f"sızıntı kapısı: e-posta biçimli dizgi yazılmak üzere ({yol})")


def tv2b_evren() -> pd.DataFrame:
    s = pd.read_csv(os.path.join(TV2B_KOK, "sektor_BIST.csv"))
    s["sembol"] = s.sembol.astype(str).str.strip().str.upper()
    ek = [w for w in TV2B_IZLEME if w not in set(s.sembol)]
    if ek:
        s = pd.concat([s, pd.DataFrame({"sembol": ek, "alt_bist": [np.nan] * len(ek), "evren_disi": True})], ignore_index=True)
    s["evren_disi"] = s.get("evren_disi", pd.Series(False, index=s.index)).fillna(False).astype(bool)
    if s.sembol.duplicated().any():
        raise TV2BHata(f"evren: yinelenen sembol {s.sembol[s.sembol.duplicated()].tolist()}")
    return s


# ---------------------------------------------------------------- 1) İNDİRME
def tv2b_indir_fiyat(parca: int = 60) -> Dict[str, Any]:
    import yfinance as yf
    ev = tv2b_evren().sembol.tolist() + ["XU100"]
    V: Dict[str, pd.DataFrame] = {}
    hata: Dict[str, str] = {}

    def _al(df: Optional[pd.DataFrame], t: str) -> Optional[pd.DataFrame]:
        try:
            x = df[t] if isinstance(df.columns, pd.MultiIndex) else df
            x = x[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].dropna(subset=["Close"])
            if x.empty:
                return None
            x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize()
            return x.astype(float)
        except Exception:
            return None

    for i in range(0, len(ev), parca):
        grup = ev[i:i + parca]; tk = [g + ".IS" for g in grup]; df = None
        for deneme in range(3):
            try:
                df = yf.download(tk, period=TV2B_ESIK["period"], interval="1d", auto_adjust=False, group_by="ticker",
                                 threads=True, progress=False)
                break
            except Exception as ex:
                tv2blog.warning("fiyat parça %d deneme %d: %s", i, deneme, ex); time.sleep(5 * (deneme + 1))
        for g, t in zip(grup, tk):
            x = _al(df, t) if df is not None else None
            if x is not None:
                V[g] = x
        tv2blog.info("fiyat %d / %d", min(i + parca, len(ev)), len(ev))
    for g in [g for g in ev if g not in V]:
        try:
            time.sleep(1.0)
            x = _al(yf.download(g + ".IS", period=TV2B_ESIK["period"], interval="1d", auto_adjust=False, progress=False), g + ".IS")
            if x is not None:
                V[g] = x
            else:
                hata[g] = "boş veri (Yahoo'da yok / kottan çıkmış olabilir)"
        except Exception as ex:
            hata[g] = f"{type(ex).__name__}: {ex}"[:200]
    yol = _w("fiyat.pkl")
    pd.to_pickle({"veri": V, "hata": hata, "zaman": _dt.datetime.now(_dt.timezone.utc).isoformat(), "evren": ev}, yol)
    tv2blog.info("fiyat kaydedildi: %d sembol, %d hata", len(V), len(hata))
    return {"n": len(V), "hata": hata}


def _istek(s, yontem: str, url: str, deneme: int = 4, bekle: float = 3.0, **kw):
    """Kibar istek: 403/429/5xx ve ağ hatasında artan bekleme; başarısızsa None (dolanma yok)."""
    for i in range(deneme):
        r = None
        try:
            r = s.request(yontem, url, timeout=60, **kw)
            if r.status_code == 200:
                return r
            tv2blog.warning("%s %s -> HTTP %s (deneme %d)", yontem, url[-70:], r.status_code, i + 1)
            if r.status_code in (403, 404):
                return None
        except Exception as ex:
            tv2blog.warning("%s %s -> %s (deneme %d)", yontem, url[-70:], str(ex)[:100], i + 1)
        time.sleep((20 if r is not None and r.status_code == 429 else bekle) * (i + 1))
    return None


def tv2b_indir_bilanco(bekle: float = 0.4) -> Dict[str, Any]:
    import requests
    s = requests.Session(); s.headers.update({"User-Agent": TV2B_UA_TARAYICI, "Accept": "application/json"})
    r = _istek(s, "GET", "https://fon.org.tr/api/bilancolar")
    if r is None:
        raise TV2BHata("fon.org.tr /api/bilancolar alınamadı")
    with open(_w("bilancolar.json"), "w", encoding="utf-8") as f:
        f.write(r.text)
    ev = tv2b_evren().sembol.tolist(); hata = {}
    for i, k in enumerate(ev):
        y = _w("bil", f"{k}.json")
        if os.path.exists(y):
            continue
        r = _istek(s, "GET", f"https://fon.org.tr/api/bilanco/{k}", deneme=3)
        time.sleep(bekle)
        if r is None:
            hata[k] = "alınamadı"; continue
        with open(y, "w", encoding="utf-8") as f:
            f.write(r.text)
        if i % 50 == 0:
            tv2blog.info("bilanço %d / %d", i, len(ev))
    tv2blog.info("bilanço bitti; hata %d", len(hata))
    _json_yaz(_w("bil_hata.json"), hata)
    return {"hata": hata}


def tv2b_indir_sermaye(bekle: float = 0.4) -> Dict[str, Any]:
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": TV2B_UA_TARAYICI, "Content-Type": "application/json; charset=utf-8"})
    url = "https://www.isyatirim.com.tr/_layouts/15/IsYatirim.Website/StockInfo/CompanyInfoAjax.aspx/GetSermayeArttirimlari"
    hata = {}
    for i, k in enumerate(tv2b_evren().sembol):
        y = _w("sermaye", f"{k}.json")
        if os.path.exists(y):
            continue
        r = _istek(s, "POST", url, deneme=3,
                   data=json.dumps({"hisseKodu": k, "hisseTanimKodu": "", "yil": 0, "zaman": "HEPSI", "endeksKodu": "09", "sektorKodu": ""}))
        time.sleep(bekle)
        if r is None:
            hata[k] = "alınamadı"; continue
        try:
            J = json.loads(r.json()["d"])
        except Exception as ex:
            hata[k] = f"ayrıştırılamadı: {ex}"[:120]; continue
        _json_yaz(y, J)
        if i % 50 == 0:
            tv2blog.info("sermaye %d", i)
    _json_yaz(_w("sermaye_hata.json"), hata)
    tv2blog.info("sermaye bitti; hata %d", len(hata))
    return {"hata": hata}


def _kap_oturum():
    import requests
    s = requests.Session()
    s.headers.update({"User-Agent": TV2B_UA_TARAYICI, "Accept": "application/json, text/plain, */*",
                      "Content-Type": "application/json;charset=UTF-8", "Origin": TV2B_KAP, "Referer": TV2B_KAP + "/tr/bildirim-sorgu"})
    try:
        s.get(TV2B_KAP + "/tr/bildirim-sorgu", timeout=30)
    except Exception as ex:
        tv2blog.warning("KAP açılış: %s", ex)
    return s


def tv2b_kap_liste(tur: str, bas: str, bit: str, s=None) -> pd.DataFrame:
    """KAP bildirim listesi (members/byCriteria; 2000 sınırına çarpan aralık ikiye bölünür). Konu adı süzgeci (varsa)."""
    s = s or _kap_oturum()

    def sorgu(a: pd.Timestamp, b: pd.Timestamp) -> List[Dict[str, Any]]:
        r = _istek(s, "POST", TV2B_KAP + "/tr/api/disclosure/members/byCriteria", deneme=6,
                   data=json.dumps({"fromDate": str(a.date()), "toDate": str(b.date()), "mkkMemberOidList": [],
                                    "subjectList": [TV2B_KAP_KONU[tur]]}))
        if r is None:
            raise TV2BHata(f"KAP {tur} listesi {a.date()}..{b.date()} alınamadı")
        J = r.json(); time.sleep(0.4)
        if len(J) >= 2000:
            if a == b:
                raise TV2BHata(f"KAP {tur} {a.date()}: tek günde 2000")
            m = a + pd.Timedelta(days=int((b - a).days // 2))
            return sorgu(a, m) + sorgu(m + pd.Timedelta(days=1), b)
        return J

    sat = []
    for a in pd.date_range(bas, bit, freq="7D"):
        b = min(a + pd.Timedelta(days=6), pd.Timestamp(bit))
        for j in sorgu(a, b):
            ad = TV2B_KAP_KONU_AD[tur]
            if ad is not None and (j.get("subject") or "").strip() != ad:
                continue
            sat.append({"yayin": j.get("publishDate"), "unvan": j.get("kapTitle"), "kod": j.get("stockCodes"),
                        "ilgili": j.get("relatedStocks"), "ozet": j.get("summary"), "konu": j.get("subject"),
                        "indeks": j.get("disclosureIndex"), "yil": j.get("year"), "donem": j.get("period"), "kural": j.get("ruleType")})
    L = pd.DataFrame(sat).drop_duplicates("indeks") if sat else pd.DataFrame(columns=["yayin", "unvan", "kod", "ilgili", "ozet", "konu", "indeks"])
    L["t"] = pd.to_datetime(L.yayin, format="%d.%m.%Y %H:%M:%S", errors="coerce")
    return L


def tv2b_indir_kap() -> Dict[str, Any]:
    s = _kap_oturum(); K = TV2B_ESIK["karar_beklenen"]; out = {}
    e6_bas = str((pd.Timestamp(K) - pd.Timedelta(days=TV2B_ESIK["e6_gun"] - 1)).date())
    for tur, bas in (("finrapor", "2026-10-01"), ("geri", e6_bas), ("pas", e6_bas)):
        L = tv2b_kap_liste(tur, bas, K, s)
        L.to_csv(_w(f"kap_{tur}.csv"), index=False); out[tur] = len(L)
        tv2blog.info("KAP %s: %d bildirim (%s..%s)", tur, len(L), bas, K)
    return out


def tv2b_pas_govde(indeksler: List[int]) -> pd.DataFrame:
    """Pay alım satım bildirim gövdeleri (FON_IZI.fi_k27_ayristir / fi_k27_pdf_ayristir ile; yalnız içe aktarılır). Önbellekli."""
    import FON_IZI as F
    yol = _w("kap_pas_govde.csv"); yol_b = _w("kap_pas_bos.txt")
    I = pd.read_csv(yol, parse_dates=["tarih"]) if os.path.exists(yol) else pd.DataFrame(columns=["indeks"])
    bos = set(int(x) for x in open(yol_b).read().split()) if os.path.exists(yol_b) else set()
    yap = [int(i) for i in indeksler if int(i) not in set(I.indeks.astype(int)) | bos]
    s = _kap_oturum(); yeni = []
    for i in yap:
        r = _istek(s, "GET", TV2B_KAP + f"/tr/Bildirim/{i}", deneme=4); time.sleep(0.4)
        if r is None:
            bos.add(i); continue
        R = []
        try:
            R = [{**x, "kaynak": "tablo"} for x in F.fi_k27_ayristir(r.text)]
            if not R:
                ek = re.findall(r"https://www\.kap\.org\.tr/tr/api/file/download/[0-9a-f]{32}", r.text)
                if ek:
                    p_ = _istek(s, "GET", ek[0], deneme=3); time.sleep(0.4)
                    b0 = p_.content.find(b"%PDF", 0, 4096) if p_ is not None else -1
                    if b0 >= 0:
                        g = _w(f"_ek_{i}.txt"); F._fi_metne(p_.content[b0:], g)
                        with open(g, encoding="utf-8") as f:
                            R = F.fi_k27_pdf_ayristir(f.read())
                        os.unlink(g)
        except Exception as ex:
            tv2blog.warning("pay alım satım %s ayrıştırılamadı: %s", i, ex); R = []
        if R:
            yeni += [{**x, "indeks": i} for x in R]
        else:
            bos.add(i)
    if yeni:
        I = pd.concat([I, pd.DataFrame(yeni)], ignore_index=True)
        I.to_csv(yol, index=False)
    with open(yol_b, "w") as f:
        f.write("\n".join(str(x) for x in sorted(bos)))
    return I


def _tr_norm(x: str) -> str:
    x = str(x).replace("İ", "I").replace("ı", "i").upper()
    x = unicodedata.normalize("NFKD", x)
    x = "".join(c for c in x if not unicodedata.combining(c))
    x = re.sub(r"\(HISSE SENEDI YOGUN( FON)?\)", "", x)
    x = re.sub(r"\bFONU\b", "FON", x)
    x = re.sub(r"[^A-Z0-9 ]", " ", x)
    return re.sub(r"\s+", " ", x).strip()


def tv2b_indir_fon() -> Dict[str, Any]:
    """SPK 17.09.2026 tasfiye listesi (130 fon; ikincil kaynak milligazete 'tam liste' sayfası; SPK bülteni 2026/60) -> fon adları;
    KAP portföy raporu listesindeki (kapfon-veri dalı liste.csv.gz) fon unvanlarıyla ad eşlemesi -> fon kodu. YÖNETİCİ ADIYLA EŞLEME YOK."""
    import requests
    s = requests.Session(); s.headers.update({"User-Agent": TV2B_UA_TARAYICI})
    r = _istek(s, "GET", TV2B_FON_KAYNAK)
    if r is None:
        raise TV2BHata("tasfiye listesi kaynağı alınamadı")
    with open(_w("web", "tasfiye_liste.html"), "w", encoding="utf-8") as f:
        f.write(r.text)
    t = re.sub(r"<script.*?</script>", "", r.text, flags=re.S); t = _html.unescape(re.sub(r"<[^>]+>", "\n", t))
    satir = [x.strip() for x in t.split("\n") if x.strip()]
    yon = ("Bulls", "Tera", "Pusula", "Atlas", "Hedef", "A1 Capital", "Pardus")
    adlar = [x for x in satir if re.match(r"^(%s) Portföy .*Fon" % "|".join(yon), x) and "tasfiye" not in x.lower() and len(x) < 160]
    adlar = list(dict.fromkeys(adlar))
    yl = _w("liste.csv.gz")
    if not os.path.exists(yl):
        raise TV2BHata("KAP fon listesi yok: git cat-file -p <kapfon-veri:kapfon/liste.csv.gz> > " + yl)
    L = pd.read_csv(yl)
    L["t"] = pd.to_datetime(L.yayin, dayfirst=True, errors="coerce")
    U = L.sort_values("t").groupby("fon").tail(1)[["fon", "unvan"]].copy()
    U["n"] = U.unvan.map(_tr_norm)
    sat = []
    for a in adlar:
        n = _tr_norm(a)
        tam = U[U.n == n]
        if len(tam) == 1:
            sat.append({"ad": a, "fon": tam.fon.iloc[0], "unvan": tam.unvan.iloc[0], "benzerlik": 1.0, "esleme": "tam"}); continue
        yon_on = n.split(" PORTFOY")[0]
        aday = U[U.n.str.startswith(yon_on + " ")]
        if aday.empty:
            sat.append({"ad": a, "fon": None, "unvan": None, "benzerlik": 0.0, "esleme": "yok"}); continue
        sk = aday.n.map(lambda z: difflib.SequenceMatcher(None, n, z).ratio())
        j = sk.idxmax()
        # yakın eşleme yalnız önemsiz farkta: '(TL)' / 'OZEL' sözcüğü ya da tek harf yazım farkı (ör. YIRMIKINCI / YIRMIIKINCI).
        # İlk koşuda oran >= 0,93 eşiği BIRINCI -> BESINCI gibi farklı fonları eşledi (HATA, düzeltildi).
        _kisa = lambda z: re.sub(r"\b(TL|OZEL)\b", " ", z).split()
        ok = (_kisa(n) == _kisa(aday.n[j])) or (len(n) == len(aday.n[j]) + 1 or len(n) + 1 == len(aday.n[j])) and sk[j] >= 0.985
        sat.append({"ad": a, "fon": aday.fon[j] if ok else None, "unvan": aday.unvan[j], "benzerlik": round(float(sk[j]), 3),
                    "esleme": "yakın" if ok else "yok"})
    T = pd.DataFrame(sat)
    T.to_csv(_w("tasfiye_fon.csv"), index=False)
    tv2blog.info("tasfiye listesi: %d ad, %d fon kodu eşleşti (%d yakın), %d eşleşmedi", len(T), T.fon.notna().sum(),
                 (T.esleme == "yakın").sum(), T.fon.isna().sum())
    return {"ad": len(T), "eslesen": int(T.fon.notna().sum())}


def _json_yaz(yol: str, J: Any) -> None:
    m = json.dumps(J, ensure_ascii=False, indent=1, default=str)
    tv2b_sizinti(m, yol)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(m)


# ---------------------------------------------------------------- 2) ÖLÇÜ YARDIMCILARI
def tv2b_fiyat_yukle() -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame, Dict[str, Any]]:
    P = pd.read_pickle(_w("fiyat.pkl"))
    V = {}
    for k, x in P["veri"].items():
        x = x.copy().sort_index(); x = x[~x.index.duplicated(keep="last")]
        f = (x["Adj Close"] / x["Close"]).where(lambda z: np.isfinite(z) & (z > 0))
        x["f"] = f.ffill().bfill().fillna(1.0)
        for c in ("Open", "High", "Low", "Close"):
            x["a" + c[0]] = x[c] * x["f"]
        x["gecerli"] = (x.Volume > 0) & (x.High > x.Low) & (x.Close > 0) & (x.Open > 0) & np.isfinite(x[["Open", "High", "Low", "Close"]]).all(axis=1)
        V[k] = x
    xu = V.pop("XU100", None)
    return V, xu, P


def tv2b_karar(V: Dict[str, pd.DataFrame]) -> Tuple[pd.Timestamp, float]:
    k = pd.Timestamp(TV2B_ESIK["karar_beklenen"])
    pay = np.mean([bool(k in x.index and x.loc[k, "Volume"] > 0) for x in V.values()])
    if pay < TV2B_ESIK["karar_pay"]:
        return pd.Timestamp(TV2B_ESIK["karar_yedek"]), float(pay)
    return k, float(pay)


def tv2b_takvim(V: Dict[str, pd.DataFrame], karar: pd.Timestamp) -> pd.DatetimeIndex:
    c = pd.Series(np.concatenate([x.index[(x.Volume > 0).values].values for x in V.values()])).value_counts()
    t = pd.DatetimeIndex(sorted(c[c >= 0.5 * len(V)].index))
    return t[t <= karar]


def tv2b_fiyat_olc(x: pd.DataFrame, karar: pd.Timestamp, takvim: pd.DatetimeIndex) -> Dict[str, Any]:
    E = TV2B_ESIK; d = x[x.index <= karar]; g = d[d.gecerli]
    o: Dict[str, Any] = {"bar_karar": bool(karar in g.index), "n_gecerli": int(len(g))}
    son20 = takvim[-E["s4_gun"]:]
    o["gecerli_son20"] = int(g.index.isin(son20).sum())
    if len(g) < 30:
        return o
    o["kapanis"] = float(d.Close.iloc[-1]); o["kapanis_tarih"] = str(d.index[-1].date())
    o["likidite_tl"] = float((g.Close * g.Volume).iloc[-E["likidite_gun"]:].mean())
    lr = np.log(g.aC).diff().dropna()
    o["oynaklik60"] = float(lr.iloc[-E["oynak_gun"]:].std()) if len(lr) >= E["oynak_gun"] else np.nan
    mx = g.aC.iloc[-250:].max(); o["n250"] = int(min(250, len(g)))
    o["zirve250_dusus"] = float(1 - g.aC.iloc[-1] / mx) if mx > 0 else np.nan
    o["stop_aday"] = float(g.Close.iloc[-E["e7_gun"]:].min() * E["e7_carpan"])
    o["stop_uzaklik"] = float(o["stop_aday"] / g.Close.iloc[-1] - 1)
    tr = pd.concat([g.aH - g.aL, (g.aH - g.aC.shift()).abs(), (g.aL - g.aC.shift()).abs()], axis=1).max(axis=1)
    o["atr14_oran"] = float(tr.iloc[-E["atr"]:].mean() / g.aC.iloc[-1])
    o["iki_kat"] = float(g.Close.iloc[-1] * 2)
    return o


def tv2b_tepki(x: pd.DataFrame, karar: pd.Timestamp, takvim: pd.DatetimeIndex, yayin: Optional[pd.Timestamp],
               saat_var: bool) -> Dict[str, Any]:
    """Bilanço günü tepkisi. Tepki günü: yayın seans kapanışından (18:00) önce ve işlem günüyse aynı gün, değilse sonraki ilk işlem günü
    (saat bilinmiyorsa yayın gününden sonraki ilk işlem günü). Getiri = düzeltilmiş kapanış / önceki işlem gününün kapanışı - 1.
    Tepki günü barı geçersizse (V = 0 ya da H = L, ör. kilitli tavan) D7 puanı verilmez ('geçersiz bar'), değer bilgi olarak yazılır."""
    E = TV2B_ESIK; o: Dict[str, Any] = {"tepki": np.nan, "tepki_gun": None, "tepki_tur": "veri yok", "tepki_bar": None}
    d = x[x.index <= karar]
    if yayin is not None and pd.notna(yayin):
        gun = yayin.normalize()
        ayni = saat_var and gun in takvim and yayin.strftime("%H:%M") < E["seans_kapanis"]
        aday = takvim[takvim >= gun] if ayni else takvim[takvim > gun]
        if len(aday) == 0:
            o["tepki_tur"] = "tepki günü karar gününden sonra"; return o
        r = aday[0]; o["tepki_tur"] = "yayın" + ("" if saat_var else " (saat yok: ertesi gün)")
    else:
        w = d[(d.index >= E["vekil_bas"]) & (d.index <= E["vekil_bit"]) & (d.Volume > 0)]
        if w.empty:
            return o
        r = w.Volume.idxmax(); o["tepki_tur"] = "VEKİL (en yüksek hacimli gün)"
    o["tepki_gun"] = str(r.date())
    if r not in d.index:
        o["tepki_bar"] = "bar yok"; return o
    once = d[d.index < r]
    once = once[once.Volume > 0]
    if once.empty:
        o["tepki_bar"] = "önceki bar yok"; return o
    val = float(d.loc[r, "aC"] / once.aC.iloc[-1] - 1)
    o["tepki_deger"] = val
    if bool(d.loc[r, "gecerli"]):
        o["tepki"] = val; o["tepki_bar"] = "geçerli"
    else:
        o["tepki_bar"] = "geçersiz bar (" + ("V=0" if d.loc[r, "Volume"] <= 0 else "H=L kilitli") + ")"
    o["tepki_ref_tarih"] = str(once.index[-1].date())
    return o


def _konsept(st: List[Dict[str, Any]], tur: str, konsept: str) -> Optional[List[Any]]:
    for s in st:
        if s.get("kind") == tur:
            for r in s.get("rows", []):
                if r.get("concept") == konsept:
                    return r.get("values")
    return None


def tv2b_bilanco_olc(k: str, karar: pd.Timestamp, fr: pd.DataFrame) -> Dict[str, Any]:
    """fon.org.tr (KAP XBRL) satırlarından D1-D4, D6 ve bilgi sütunları. Her sayı en son raporun (yayın <= karar) kendisinden."""
    E = TV2B_ESIK; o: Dict[str, Any] = {"bil_kaynak": "veri yok"}
    y = _w("bil", f"{k}.json")
    if not os.path.exists(y):
        return o
    try:
        J = json.load(open(y, encoding="utf-8"))
    except Exception as ex:
        o["bil_kaynak"] = f"okunamadı: {ex}"[:80]; return o
    L = J.get("latest") or {}
    if not L or pd.Timestamp(L.get("publishDate", "2100-01-01")) > karar:
        o["bil_kaynak"] = "son rapor karar gününden sonra / yok"; return o
    F = L.get("figures") or {}; FQ = J.get("figuresQ") or {}; FQP = J.get("figuresQPrev") or {}
    q = int(L.get("quarter") or 0)
    o.update({"bil_kaynak": "fon.org.tr (KAP XBRL)", "donem": f"{L.get('year')}/{q}", "yayin_gunu": L.get("publishDate"),
              "kap_indeks": L.get("disclosureIndex"), "taksonomi": L.get("taxonomy"), "birim": L.get("unit"),
              "unvan": J.get("name"), "kap_sektor": J.get("sectorMain")})
    # satış: 3 aylık sütun (Q1'de kümülatif = çeyrek); önceki yılın aynı çeyreği aynı raporun karşılaştırma sütunu (TMS 29 düzeltmeli)
    if q == 1:
        sq, sqp = F.get("revenue"), F.get("revenuePrev")
        opq, opqp = F.get("operatingProfit"), None
        npq = F.get("netProfitParent")
    else:
        sq, sqp = FQ.get("revenue"), FQP.get("revenue")
        opq, opqp = FQ.get("operatingProfit"), FQP.get("operatingProfit")
        npq, npqp = FQ.get("netProfitParent"), FQP.get("netProfitParent")
        o["ana_net_kar_q_once"] = npqp
    if q == 1:
        inc = _konsept(J.get("statements", []), "income", "ifrs-full_ProfitLossFromOperatingActivities")
        opqp = inc[1] if inc and len(inc) > 1 else None
    o.update({"satis_q": sq, "satis_q_once": sqp, "faaliyet_kari_q": opq, "faaliyet_kari_q_once": opqp, "ana_net_kar_q": npq,
              "satis_kum": F.get("revenue"), "net_kar_kum": F.get("netProfit"), "isletme_nakit_kum": F.get("operatingCashFlow"),
              "net_borc": F.get("netDebt"), "ozkaynak": F.get("equity")})
    # D2 önceki iki çeyrek: 3Ç'de aynı rapordan (9A - 3Ç) / 2 (aynı satın alma gücü); diğer çeyreklerde periods'tan önceki iki çeyreğin revenueQ'su
    o["d2_yol"] = None; onceki2 = None
    if q == 3 and F.get("revenue") is not None and sq is not None:
        onceki2 = (F["revenue"] - sq) / 2; o["d2_yol"] = "aynı rapor (9A-3Ç)/2"
    else:
        per = {(p.get("year"), p.get("quarter")): (p.get("figures") or {}).get("revenueQ") for p in J.get("periods", [])
               if pd.Timestamp(p.get("publishDate", "2100-01-01")) <= karar}
        yy, qq = int(L.get("year")), q
        on = [(yy, qq - 1) if qq > 1 else (yy - 1, 4), (yy, qq - 2) if qq > 2 else (yy - 1, 4 + qq - 2)]
        v = [per.get(t) for t in on]
        if all(a is not None for a in v):
            onceki2 = sum(v) / 2; o["d2_yol"] = "önceki raporlar (nominal)"
    o["satis_onceki2_ort"] = onceki2
    # sermaye (pay sayısı; 1 TL nominal) -> piyasa değeri
    cap = _konsept(J.get("statements", []), "balance", "ifrs-full_IssuedCapital")
    o["odenmis_sermaye"] = cap[0] if cap else None
    return o


def tv2b_sermaye_olc(k: str, karar: pd.Timestamp) -> Dict[str, Any]:
    """İş Yatırım sermaye artırımları: son 12 ayda bedelli / tahsisli (rüçhan kısıtlı) / halka arz kaynaklı seyrelme (bedelsiz hariç)."""
    o: Dict[str, Any] = {"seyrelme12": np.nan, "seyrelme_not": "veri yok", "sermaye_azaltimi12": False, "planlanan_bedelli": ""}
    y = _w("sermaye", f"{k}.json")
    if not os.path.exists(y):
        return o
    J = json.load(open(y, encoding="utf-8"))
    bas = karar - pd.Timedelta(days=365); seyr = 1.0; notlar = []; belirsiz = False
    for e in J:
        tip = str(e.get("SHT_KODU")); ad = e.get("SHT_TANIMI") or ""
        if tip in ("04",):
            continue
        t = e.get("SHHE_TARIH")
        tt = pd.Timestamp(t, unit="ms") if t and t > 0 else None
        bdli = (e.get("SHHE_BDLI_ORAN") or 0) + (e.get("SHHE_RHK_ORAN") or 0 if tip not in ("99", "90") else 0)
        if tt is None or tt > karar:
            if bdli > 0 or tip in ("01", "03", "07", "08"):
                o["planlanan_bedelli"] += f"{ad} ({'tarih yok' if tt is None else tt.date()}); "
            continue
        if not (bas < tt <= karar):
            continue
        on, son = e.get("HSP_BOLUNME_ONCESI_SERMAYE") or 0, e.get("HSP_BOLUNME_SONRASI_SERMAYE") or 0
        bdsz = ((e.get("SHHE_BDSZ_IK_ORAN") or 0) + (e.get("SHHE_BDSZ_TM_ORAN") or 0) + (e.get("SHHE_BDSZ_BU_ORAN") or 0)) / 100
        if tip == "78":
            o["sermaye_azaltimi12"] = True
        if on > 0 and son > 0:
            r = son / on - 1 - bdsz
            if tip == "99" and abs(son / on - 1) < 1e-6:
                belirsiz = True; notlar.append(f"{tt.date()} halka arz (artış ayrıştırılamadı)"); continue
            if abs(r) > 1e-6:
                seyr *= (1 + r); notlar.append(f"{tt.date()} {ad} {r:+.1%}")
        elif bdli > 0:
            seyr *= (1 + bdli / 100); notlar.append(f"{tt.date()} {ad} oran {bdli:.1f}%")
    o["seyrelme12"] = np.nan if belirsiz else seyr - 1
    o["seyrelme_not"] = "; ".join(notlar) if notlar else "son 12 ayda bedelli / tahsisli / ihraç yok"
    return o


def tv2b_tasfiye_pay(karar: pd.Timestamp) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Tasfiyedeki fonların (SPK 17.09.2026 listesi, FON KODU ile; yönetici adıyla değil) her birinin karar gününe kadar bilinen son
    aylık raporundaki lotlar (rapor ayı >= 2026-08), bölünme oranıyla düzeltilmiş, bugünkü sermaye lotuna oranı."""
    G = pd.read_pickle("/tmp/veri/G.pkl"); oran = pd.read_pickle("/tmp/veri/oran.pkl"); dol = pd.read_pickle("/tmp/veri/dol.pkl")
    T = pd.read_csv(_w("tasfiye_fon.csv")); kodlar = set(T.fon.dropna())
    G = G[pd.to_datetime(G.bilinme) <= karar]
    a0 = int(TV2B_ESIK["fon_ay_en_eski"][:4]) * 12 + int(TV2B_ESIK["fon_ay_en_eski"][5:]) - 1
    Gt = G[G.fon.isin(kodlar)]
    son = Gt.groupby("fon").ay.max(); son = son[son >= a0]
    Gs = Gt.merge(son.rename("son_ay"), left_on="fon", right_index=True)
    Gs = Gs[Gs.ay == Gs.son_ay].merge(oran, on=["kod", "ay"], how="left")
    Gs["duz"] = Gs.nominal * Gs.oran.fillna(1.0)
    M = Gs.groupby("kod").agg(tasfiye_lot=("duz", "sum"), tasfiye_fon=("fon", lambda z: ",".join(sorted(set(z)))),
                              tasfiye_ay=("ay", "max")).reset_index().merge(dol[["kod", "sermaye_lot"]], on="kod", how="left")
    M["tasfiye_pay"] = M.tasfiye_lot / M.sermaye_lot
    M["tasfiye_ay"] = [f"{a // 12}-{a % 12 + 1:02d}" for a in M.tasfiye_ay]
    bilgi = {"liste_fon": int(len(T)), "kodu_eslesen": int(len(kodlar)), "G_de_raporlu": int(Gt.fon.nunique()),
             "son_raporu_esik_ve_sonrasi": int(len(son)), "esik_ay": TV2B_ESIK["fon_ay_en_eski"], "G_en_son_ay": f"{G.ay.max() // 12}-{G.ay.max() % 12 + 1:02d}",
             "G_en_gec_bilinme": str(pd.to_datetime(G.bilinme).max())}
    return M.set_index("kod"), bilgi


def tv2b_sepet(V: Dict[str, pd.DataFrame], ev: pd.DataFrame, takvim: pd.DatetimeIndex) -> pd.DataFrame:
    """Düzeltilmiş kapanış (yalnız geçerli bar) günlük getiri tablosu; boşluklu günlerde getiri yok (dolgu yok)."""
    C = pd.DataFrame({k: x.aC[x.gecerli] for k, x in V.items()}).reindex(takvim)
    return C.pct_change(fill_method=None)


def tv2b_e2_e4(k: str, alt: Any, R: pd.DataFrame, uyeler: Dict[Any, List[str]], xu: pd.Series, tepki_gun: Optional[str],
               karar: pd.Timestamp) -> Dict[str, Any]:
    E = TV2B_ESIK; o: Dict[str, Any] = {}
    if k not in R or not isinstance(alt, str) or alt not in uyeler:
        return o
    digerleri = [u for u in uyeler[alt] if u != k and u in R]
    o["sepet_n"] = len(digerleri)
    if len(digerleri) < 3:
        return o
    sep = R[digerleri].mean(axis=1, skipna=True)
    w = pd.concat([R[k], sep], axis=1).iloc[-E["e2_gun"]:].dropna()
    if len(w) >= 60 and w.iloc[:, 1].var() > 0:
        b = w.iloc[:, 0].cov(w.iloc[:, 1]) / w.iloc[:, 1].var(); c = w.iloc[:, 0].corr(w.iloc[:, 1])
        o["e2_beta"] = float(b); o["e2_r2"] = float(c * c); o["e2_n"] = int(len(w))
    if tepki_gun:
        t0 = pd.Timestamp(tepki_gun)
        i = R.index.searchsorted(t0)
        if 0 < i < len(R):
            hs = (1 + R[k].iloc[i:].fillna(0)).prod() - 1
            ss = (1 + sep.iloc[i:].fillna(0)).prod() - 1
            xs = xu.reindex(R.index).ffill()
            ps = xs.iloc[-1] / xs.iloc[i - 1] - 1
            o["e4_hisse"] = float(hs); o["e4_hisse_sepet"] = float(hs - ss); o["e4_hisse_pazar"] = float(hs - ps)
    return o


def tv2b_sektor_durum(R: pd.DataFrame, uyeler: Dict[Any, List[str]]) -> pd.DataFrame:
    E = TV2B_ESIK; sat = []
    for a, u in uyeler.items():
        u = [x for x in u if x in R]
        if len(u) < 3:
            continue
        sep = R[u].mean(axis=1, skipna=True).fillna(0)
        lev = (1 + sep).cumprod()
        sat.append({"alt_bist": a, "uye": len(u), "e3_sepet20": float(lev.iloc[-1] / lev.iloc[-1 - E["e3_gun"]] - 1),
                    "e3_sepet_ust_ort50": bool(lev.iloc[-1] > lev.iloc[-E["e3_ort"]:].mean()),
                    "sepet60": float(lev.iloc[-1] / lev.iloc[-61] - 1)})
    return pd.DataFrame(sat).set_index("alt_bist")


# ---------------------------------------------------------------- 3) KOŞU
def tv2b_kos() -> Dict[str, Any]:
    import IZ_KARNE
    E = TV2B_ESIK
    kap = IZ_KARNE.ik_kontrol_kapisi(TV2B_RAPOR)          # ön kayıt KONTROL LİSTESİ eksik / HAYIR ise ölçüm başlamaz
    tv2blog.info("kontrol kapısı açık: %d madde", kap["n"])
    ev = tv2b_evren(); V, xu, P = tv2b_fiyat_yukle()
    karar, pay = tv2b_karar(V); takvim = tv2b_takvim(V, karar)
    tv2blog.info("karar günü %s (4 Ara barı olan sembol payı %.3f); takvim %d gün", karar.date(), pay, len(takvim))
    fr = pd.read_csv(_w("kap_finrapor.csv")); fr["t"] = pd.to_datetime(fr.t, errors="coerce")
    fr = fr[fr.t <= karar + pd.Timedelta(days=1)]
    geri = pd.read_csv(_w("kap_geri.csv")); pas = pd.read_csv(_w("kap_pas.csv"))
    for D_ in (geri, pas):
        D_["t"] = pd.to_datetime(D_.t, errors="coerce")
    e6_bas = karar - pd.Timedelta(days=E["e6_gun"] - 1)
    geri = geri[(geri.t >= e6_bas) & (geri.t <= karar + pd.Timedelta(hours=23, minutes=59))]
    pas = pas[(pas.t >= e6_bas) & (pas.t <= karar + pd.Timedelta(hours=23, minutes=59))]
    TP, tbilgi = tv2b_tasfiye_pay(karar)
    R = tv2b_sepet(V, ev, takvim)
    alt_map = dict(zip(ev.sembol, ev.alt_bist))
    uyeler: Dict[Any, List[str]] = {}
    for s_, a_ in alt_map.items():
        if isinstance(a_, str):
            uyeler.setdefault(a_, []).append(s_)
    SD = tv2b_sektor_durum(R, uyeler)
    xs = xu.Close[xu.index <= karar].dropna() if xu is not None else pd.Series(dtype=float)
    _tok = lambda sr: [set(re.split(r"[ ,]+", str(z).upper())) if isinstance(z, str) else set() for z in sr]
    geri_kod = [a | b for a, b in zip(_tok(geri.kod), _tok(geri.ilgili))]
    pas_kod = [a | b for a, b in zip(_tok(pas.kod), _tok(pas.ilgili))]
    sat = []
    for _, e in ev.iterrows():
        k = e.sembol; o: Dict[str, Any] = {"hisse": k, "alt_bist": e.alt_bist if isinstance(e.alt_bist, str) else None,
                                            "evren_disi": bool(e.evren_disi), "izleme": k in TV2B_IZLEME}
        x = V.get(k)
        if x is None:
            o["fiyat_yok"] = True; sat.append(o); continue
        o.update(tv2b_fiyat_olc(x, karar, takvim))
        o.update(tv2b_bilanco_olc(k, karar, fr))
        o.update(tv2b_sermaye_olc(k, karar))
        # yayın saati: KAP Finansal Rapor listesinde aynı bildirim indeksi
        yayin, saat_var = None, False
        if o.get("kap_indeks") is not None:
            m = fr[fr.indeks == o["kap_indeks"]]
            if len(m):
                yayin, saat_var = m.t.iloc[0], True
            elif o.get("yayin_gunu"):
                yayin = pd.Timestamp(o["yayin_gunu"])
        o["yayin_zamani"] = str(yayin) if yayin is not None else None
        o.update(tv2b_tepki(x, karar, takvim, yayin, saat_var))
        o.update(tv2b_e2_e4(k, o["alt_bist"], R, uyeler, xs, o.get("tepki_gun"), karar))
        if o["alt_bist"] in SD.index:
            o.update({c: SD.loc[o["alt_bist"], c] for c in ("e3_sepet20", "e3_sepet_ust_ort50", "sepet60")})
        if k in TP.index:
            o.update({"tasfiye_pay": float(TP.loc[k, "tasfiye_pay"]), "tasfiye_fon": TP.loc[k, "tasfiye_fon"],
                      "tasfiye_ay": TP.loc[k, "tasfiye_ay"]})
        else:
            o["tasfiye_pay"] = 0.0
        o["e6_geri_alim"] = int(sum(k in z for z in geri_kod))
        pk = pas[[k in z for z in pas_kod]]
        pk = pk[~pk.unvan.fillna("").astype(str).str.upper().str.contains(TV2B_KAP_HARIC, regex=True)]
        o["e6_pas_n"] = int(len(pk)); o["_pas_indeks"] = pk.indeks.astype(int).tolist()
        sat.append(o)
    T = pd.DataFrame(sat).set_index("hisse")
    # ---- türetilmiş ölçüler ve evren yüzdelikleri (evren = sektor_BIST.csv; izleme eki evren dışı)
    T["piyasa_degeri"] = T.odenmis_sermaye * T.kapanis
    evr = T[~T.evren_disi]
    liq_esik = evr.likidite_tl.quantile(E["likidite_alt"])
    oyn_esik = evr.oynaklik60.quantile(1 - E["oynak_ust"])
    pd_esik = evr.piyasa_degeri.quantile(E["e1_pd_alt"])
    fy_esik = evr.kapanis.quantile(E["e1_fiyat_alt"])
    liq_med = evr.likidite_tl.median()
    T["oynak_havuz"] = T.oynaklik60 >= oyn_esik
    # ---- ŞART
    fin = (T.alt_bist.isin(TV2B_FINANS_ALT) | (T.taksonomi == "banks") |
           (T.unvan.fillna("").str.upper().str.contains("YATIRIM ORTAKLI") & ~T.unvan.fillna("").str.upper().str.contains("GAYRİMENKUL")))
    T["finans"] = fin
    T["S1"] = T.likidite_tl >= liq_esik
    T["S2_uzak"] = T.index.isin(TV2B_UZAK)
    T["S2"] = ~T.S2_uzak & ~(T.tasfiye_pay > E["tasfiye_haric"])
    T["tasfiye_bayrak"] = (T.tasfiye_pay > 0) & (T.tasfiye_pay <= E["tasfiye_haric"])
    T["S3_veri"] = T.satis_q.notna() & T.satis_q_once.notna()
    T["S3"] = T.S3_veri & ~T.finans
    T["S4"] = T.bar_karar.fillna(False).astype(bool) & (T.gecerli_son20.fillna(0) >= E["s4_en_az"])
    T["SART"] = T.S1.fillna(False) & T.S2 & T.S3 & T.S4

    def neden(r) -> str:
        n = []
        if not r.S4: n.append("S4 geçerli fiyat")
        if not bool(r.S1): n.append("S1 likidite")
        if r.S2_uzak: n.append("S2 Uzak listesi")
        elif r.tasfiye_pay > E["tasfiye_haric"]: n.append(f"S2 tasfiye fonu %{100 * r.tasfiye_pay:.1f}")
        if r.finans: n.append("S3 finans (ayrı)")
        elif not r.S3_veri: n.append("S3 satış verisi yok")
        return "; ".join(n)
    T["haric_neden"] = [neden(r) for r in T.itertuples()]
    # ---- PUAN D1-D8 (hesaplanamayan = 0 ve 'veri yok')
    def oran(a, b):
        return a / b if pd.notna(a) and pd.notna(b) and b > 0 else np.nan
    T["d1_oran"] = [oran(a, b) for a, b in zip(T.satis_q, T.satis_q_once)]
    T["d2_oran"] = [oran(a, b) for a, b in zip(T.satis_q, T.satis_onceki2_ort)]
    T["D1"] = (T.d1_oran >= E["d1"]).astype(int)
    T["D2"] = (T.d2_oran >= E["d2"]).astype(int)
    T["D3"] = [int(pd.notna(a) and pd.notna(b) and a > 0 and a > b) for a, b in zip(T.faaliyet_kari_q, T.faaliyet_kari_q_once)]
    T["D4"] = [int(pd.notna(a) and a > 0) for a in T.isletme_nakit_kum]
    T["D5"] = [int(pd.notna(a) and a <= E["d5"]) for a in T.seyrelme12]
    T["nb_oz"] = [a / b if pd.notna(a) and pd.notna(b) and b != 0 else np.nan for a, b in zip(T.net_borc, T.ozkaynak)]
    T["D6"] = [int(pd.notna(n) and pd.notna(z) and z > 0 and n < E["d6"]) for n, z in zip(T.nb_oz, T.ozkaynak)]
    T["D7"] = [int(pd.notna(t) and t >= E["d7"]) for t in T.tepki]
    T["D8"] = [int(pd.notna(z) and E["d8"][0] <= z <= E["d8"][1]) for z in T.zirve250_dusus]
    vy = {"D1": T.d1_oran.isna(), "D2": T.d2_oran.isna(), "D3": T.faaliyet_kari_q.isna() | T.faaliyet_kari_q_once.isna(),
          "D4": T.isletme_nakit_kum.isna(), "D5": T.seyrelme12.isna(), "D6": T.nb_oz.isna() | T.ozkaynak.isna(), "D7": T.tepki.isna(),
          "D8": T.zirve250_dusus.isna()}
    T["veri_yok"] = [",".join(d for d in vy if vy[d].loc[h]) for h in T.index]
    T["PUAN"] = T[[f"D{i}" for i in range(1, 9)]].sum(axis=1)
    # ---- E1 bayraklar / koruma
    T["b_zarar"] = T.net_kar_kum < 0
    T["b_nakit_yakan"] = T.isletme_nakit_kum.notna() & (T.D4 == 0)
    T["b_ihrac"] = T.seyrelme12.notna() & (T.D5 == 0)
    T["b_zirve_uzak"] = T.zirve250_dusus >= E["e1_zirve"]
    T["b_kucuk"] = T.piyasa_degeri <= pd_esik
    T["b_dusuk_fiyat"] = T.kapanis <= fy_esik
    T["b_sermaye_azaltimi"] = T.sermaye_azaltimi12.fillna(False).astype(bool)
    bcols = ["b_zarar", "b_nakit_yakan", "b_ihrac", "b_zirve_uzak", "b_kucuk", "b_dusuk_fiyat", "b_sermaye_azaltimi"]
    T["bayrak_n"] = T[bcols].fillna(False).astype(bool).sum(axis=1)
    T["k_profil"] = (T.D3 == 1) & (T.D5 == 1) & (T.D7 == 1)
    T["k_likit"] = T.likidite_tl >= liq_med
    T["koruma_n"] = T.k_profil.astype(int) + T.k_likit.fillna(False).astype(int)
    T["e5_yogunlasma"] = np.where(T.alt_bist == alt_map.get("YEOTK"), np.where(T.index == "YEOTK", "kendisi", "YEOTK ile aynı alt sektör"), "")
    # ---- sıralama
    T["_t"] = T.tepki.fillna(-9); T["_l"] = T.likidite_tl.fillna(0)
    S = T[T.SART].sort_values(["PUAN", "bayrak_n", "_t", "_l"], ascending=[False, True, False, False])
    T["sira"] = np.nan; T.loc[S.index, "sira"] = np.arange(1, len(S) + 1)
    # ---- E6 net alım (pay alım satım gövdeleri; ilk 15 + izleme)
    tablo = list(S.index[:15]) + [w for w in TV2B_IZLEME if w in T.index]
    idx = sorted({i for h in tablo for i in (T.loc[h, "_pas_indeks"] or [])})
    I = tv2b_pas_govde(idx) if idx else pd.DataFrame(columns=["indeks"])
    for h in T.index:
        if h not in tablo:
            T.loc[h, "e6_net_alim"] = "bakılmadı (tablo dışı)" if T.loc[h, "e6_pas_n"] else "bildirim yok"
            continue
        ii = T.loc[h, "_pas_indeks"] or []
        if not ii:
            T.loc[h, "e6_net_alim"] = "bildirim yok"; continue
        X = I[I.indeks.isin(ii)]
        if X.empty:
            T.loc[h, "e6_net_alim"] = f"{len(ii)} bildirim, ayrıştırılamadı"; continue
        Xt = X[X.kaynak.astype(str) == "tablo"]; Xp = X[X.kaynak.astype(str) != "tablo"]
        net = float(Xt.alim.fillna(0).sum() - Xt.satim.fillna(0).sum())
        parca = [f"{len(ii)} bildirim, {X.indeks.nunique()} ayrıştı"]
        if len(Xt):
            parca.append((f"tablo net alım {net:,.0f} lot" if net > 0 else (f"tablo net satış {-net:,.0f} lot" if net < 0 else "tablo net 0"))
                         + f" ({Xt.indeks.nunique()} bildirim)")
        if len(Xp):   # MKK PDF formu: tutar ya da yalnız yön (1 / 0); tutarlar karışık olduğu için yalnız yön sayılır
            parca.append(f"PDF formu: {int((Xp.alim.fillna(0) > Xp.satim.fillna(0)).sum())} alım / "
                         f"{int((Xp.satim.fillna(0) > Xp.alim.fillna(0)).sum())} satış bildirimi")
        T.loc[h, "e6_net_alim"] = "; ".join(parca)
    # ---- piyasa bağlamı (E8)
    def rp(sr: pd.Series, n: int) -> float:
        return float(sr.iloc[-1] / sr.iloc[-1 - n] - 1) if len(sr) > n else np.nan
    r60 = []
    for k_, x_ in V.items():
        g = x_[(x_.index <= karar) & x_.gecerli]
        if len(g) > 61 and not T.loc[k_, "evren_disi"] if k_ in T.index else False:
            r60.append(g.aC.iloc[-1] / g.aC.iloc[-61] - 1)
    ruz_satir = ""
    try:
        for s_ in open(os.path.join(TV2B_KOK, "rapor", "son_rapor.txt"), encoding="utf-8"):
            if "SEKTOR RUZGARI" in s_:
                ruz_satir = s_.strip(); break
    except Exception as ex:
        ruz_satir = f"okunamadı: {ex}"
    B = {"karar": str(karar.date()), "karar_pay": pay, "takvim_n": len(takvim),
         "xu100": {"kapanis": float(xs.iloc[-1]) if len(xs) else None, "tarih": str(xs.index[-1].date()) if len(xs) else None,
                   "r20": rp(xs, 20), "r60": rp(xs, 60), "r120": rp(xs, 120),
                   "zirve250": float(xs.iloc[-1] / xs.iloc[-250:].max() - 1) if len(xs) > 250 else np.nan},
         "medyan_r60": float(np.median(r60)) if r60 else np.nan, "ruzgar_satir": ruz_satir,
         "esik": {"likidite_alt20_tl": float(liq_esik), "oynak_ust20": float(oyn_esik), "pd_alt20": float(pd_esik),
                  "fiyat_alt10": float(fy_esik), "likidite_medyan": float(liq_med)},
         "tasfiye": tbilgi, "fiyat_indirme": {"n": len(P["veri"]), "hata": P["hata"], "zaman": P["zaman"]},
         "kod_sha": tv2b_sha(), "kontrol_kapisi": {"gecti": kap["gecti"], "n": kap["n"]}}
    T = T.drop(columns=["_t", "_l"])
    cs = T.drop(columns=["_pas_indeks"]).reset_index()
    cs["kap_indeks"] = cs.kap_indeks.astype("Int64")      # HATA H3: '%.6g' bildirim indeksini ve TL tutarlarını 6 haneye yuvarlıyordu
    cs.to_csv(TV2B_CSV, index=False, float_format="%.10g")
    _json_yaz(_w("kos_meta.json"), B)
    pd.to_pickle({"T": T, "B": B, "SD": SD}, _w("kos.pkl"))
    tv2b_rapor_yaz(T, B, SD)
    return {"karar": B["karar"], "taranan": int(len(T)), "sart_gecen": int(T.SART.sum()), "ilk5": list(S.index[:5]),
            "puan": T[T.SART].PUAN.value_counts().sort_index(ascending=False).to_dict()}


# ---------------------------------------------------------------- 4) RAPOR
TV2B_ISARET = "<!-- KOSU SONUCU BU SATIRDAN SONRA (tarama_v2_bist.py yazar) -->"


def _f(x: Any, b: int = 2, yuzde: bool = False, isaret: bool = False) -> str:
    try:
        if x is None or (isinstance(x, float) and not np.isfinite(x)):
            return "-"
        v = float(x) * (100 if yuzde else 1)
        s = f"{v:+.{b}f}" if isaret else f"{v:.{b}f}"
        return s.replace(".", ",") + ("%" if yuzde else "")
    except Exception:
        return str(x)


def _mn(x: Any) -> str:
    return _f(x / 1e6, 0) if x is not None and pd.notna(x) else "-"


def tv2b_satir(h: str, r: pd.Series) -> str:
    bay = [n for n, c in (("zarar", "b_zarar"), ("nakit yakan", "b_nakit_yakan"), ("ihraç", "b_ihrac"), ("zirveden ≥%70", "b_zirve_uzak"),
                          ("küçük PD", "b_kucuk"), ("düşük fiyat", "b_dusuk_fiyat"), ("sermaye azaltımı", "b_sermaye_azaltimi")) if bool(r.get(c))]
    kor = [n for n, c in (("profil (D3+D5+D7)", "k_profil"), ("likit", "k_likit")) if bool(r.get(c))]
    vy = r.get("veri_yok") or ""
    d = lambda i, v: f"{int(r[f'D{i}'])} ({v})" + (" vy" if f"D{i}" in vy.split(",") else "")
    t_ek = "" if r.get("tepki_bar") in (None, "geçerli") or pd.isna(r.get("tepki_bar")) else f" [{r.get('tepki_bar')}: {_f(r.get('tepki_deger'), 1, True, True)}]"
    vek = " VEKİL" if "VEKİL" in str(r.get("tepki_tur")) else ""
    sira = "-" if pd.isna(r.get("sira")) else str(int(r["sira"]))
    return "| " + " | ".join([
        sira, h, str(int(r.PUAN)), "E" if r.SART else f"H: {r.haric_neden}",
        d(1, _f(r.d1_oran)), d(2, _f(r.d2_oran)), d(3, f"{_mn(r.faaliyet_kari_q)} / {_mn(r.faaliyet_kari_q_once)}"),
        d(4, _mn(r.isletme_nakit_kum)), d(5, _f(r.seyrelme12, 1, True, True)), d(6, _f(r.nb_oz)),
        d(7, f"{_f(r.tepki, 1, True, True)} {r.get('tepki_gun') or ''}{vek}{t_ek}"), d(8, _f(-r.zirve250_dusus if pd.notna(r.zirve250_dusus) else np.nan, 0, True)),
        f"{len(bay)}: {', '.join(bay) or '-'}", f"{len(kor)}: {', '.join(kor) or '-'}",
        f"{_f(r.get('e2_beta'))} / {_f(r.get('e2_r2'))}",
        f"{_f(r.get('e3_sepet20'), 1, True, True)} / {'-' if pd.isna(r.get('e3_sepet_ust_ort50')) else ('üst' if bool(r.get('e3_sepet_ust_ort50')) else 'alt')}",
        f"{_f(r.get('e4_hisse_sepet'), 1, True, True)} / {_f(r.get('e4_hisse_pazar'), 1, True, True)}",
        r.get("e5_yogunlasma") or "-",
        f"geri alım {int(r.e6_geri_alim)} · {r.get('e6_net_alim')}",
        f"{_f(r.get('stop_aday'))} ({_f(r.get('stop_uzaklik'), 1, True, True)}) · ATR {_f(r.get('atr14_oran'), 1, True)} · 2x {_f(r.get('iki_kat'))}",
        _f(r.get("kapanis")), _f((r.get("likidite_tl") or np.nan) / 1e6, 1), "oynak" if r.get("oynak_havuz") else "-",
        (_f(r.tasfiye_pay, 2, True) if r.tasfiye_pay > 0 else "0"), str(r.get("alt_bist") or "-"), str(r.get("donem") or "-")]) + " |"


TV2B_BASLIK = ("| # | Hisse | Puan | Şart | D1 satış y/y | D2 ivme | D3 faal. kârı Ç / önceki yıl Ç (mn TL) | D4 işletme nakdi YB (mn TL) | "
               "D5 seyrelme 12 ay | D6 NB/Öz | D7 tepki (gün) | D8 zirve250'den | E1 bayrak | E1 koruma | E2 β / R² | E3 sepet 20g / ort50 | "
               "E4 bilançodan beri hisse-sepet / hisse-XU100 | E5 | E6 | E7 stop (uzaklık) · ATR · 2x | Kapanış | Likidite (mn TL) | Oynak | Tasfiye fonu | Alt sektör | Dönem |")


def tv2b_rapor_yaz(T: pd.DataFrame, B: Dict[str, Any], SD: pd.DataFrame) -> None:
    E = TV2B_ESIK
    eski = open(TV2B_RAPOR, encoding="utf-8").read()
    if TV2B_ISARET not in eski:
        raise TV2BHata("rapor işareti yok: ön kayıt bölümü bozulmuş")
    bas = eski.split(TV2B_ISARET)[0] + TV2B_ISARET + "\n"
    S = T[T.SART].sort_values("sira"); x = B["xu100"]
    n_s = len(S); dag = S.PUAN.value_counts().sort_index(ascending=False)
    L = []
    L += ["", f"## B. ÖZET (karar günü {B['karar']}; bulgu dili)", ""]
    L.append(f"- Taranan: {len(T)} hisse (sektor_BIST.csv 583 + izleme eki {int(T.evren_disi.sum())}); fiyat {B['fiyat_indirme']['n'] - 1} sembol, "
             f"indirme hatası {len(B['fiyat_indirme']['hata'])}. ŞARTI GEÇEN: {n_s}.")
    L.append("- Puan dağılımı (şartı geçenler): " + ", ".join(f"{int(p)} puan: {int(n)}" for p, n in dag.items()) + ".")
    L.append("- İlk 5: " + "; ".join(f"{h} ({int(S.loc[h, 'PUAN'])} puan)" for h in S.index[:5]) + ".")
    L.append(f"- Piyasa (XU100, {x['tarih']}): 20 gün {_f(x['r20'], 1, True, True)}, 60 gün {_f(x['r60'], 1, True, True)}, 120 gün "
             f"{_f(x['r120'], 1, True, True)}; 250 gün zirvesinden {_f(x['zirve250'], 1, True, True)}. Evren hisse medyanı 60 gün: "
             f"{_f(B['medyan_r60'], 1, True, True)}. Üretim raporu: {B['ruzgar_satir']}")
    L.append(f"- Karar günü {B['karar']}: sembollerin %{100 * B['karar_pay']:.1f}'inde 4 Ara barı var (eşik %90).")
    L.append(f"- Eşikler: likidite alt %20 = {_f(B['esik']['likidite_alt20_tl'] / 1e6, 1)} mn TL/gün; oynak havuz (60 g oynaklık üst %20) "
             f">= {_f(B['esik']['oynak_ust20'] * 100, 2)}% günlük; PD alt %20 = {_f(B['esik']['pd_alt20'] / 1e9, 2)} mlr TL; fiyat alt %10 = "
             f"{_f(B['esik']['fiyat_alt10'])} TL.")
    L.append(f"- Kod sha256 `{B['kod_sha']}`; fiyat indirme {B['fiyat_indirme']['zaman']}.")
    L += ["", "## C. İLK 15 (şartı geçenler; puan, eşitlikte bayrak az, D7 büyük, likidite yüksek)", "",
          "Hücre biçimi: `puan (değer)`; `vy` = veri yok (0 puan). D7 köşeli parantez: tepki günü barı geçersiz (kilitli / hacimsiz), değer bilgi.",
          "", TV2B_BASLIK, "|" + "---|" * 26]
    for h in S.index[:15]:
        L.append(tv2b_satir(h, S.loc[h]))
    L += ["", "### DOSYA aşaması için ilk 5", ""]
    for h in S.index[:5]:
        r = S.loc[h]
        L.append(f"- {h} ({r.get('unvan') or '-'}; {r.alt_bist}): {int(r.PUAN)} puan; 3Ç satış {_mn(r.satis_q)} mn TL (önceki yıl {_mn(r.satis_q_once)}), "
                 f"faaliyet kârı {_mn(r.faaliyet_kari_q)} mn (önceki yıl {_mn(r.faaliyet_kari_q_once)}), ana ortaklık 3Ç net kârı "
                 f"{_mn(r.ana_net_kar_q)} mn (önceki yıl {_mn(r.get('ana_net_kar_q_once'))}); KAP bildirim {int(r.kap_indeks) if pd.notna(r.get('kap_indeks')) else '-'}, yayın {r.get('yayin_zamani')}. "
                 f"Sermaye: {r.seyrelme_not}{'; PLANLANAN: ' + r.planlanan_bedelli if r.planlanan_bedelli else ''}.")
    L += ["", "## D. MEVCUT POZİSYON VE İZLEME (aynı sütunlar; şarttan kalsa da)", "", TV2B_BASLIK, "|" + "---|" * 26]
    for h in TV2B_IZLEME:
        if h in T.index and pd.notna(T.loc[h, "PUAN"]):
            L.append(tv2b_satir(h, T.loc[h]))
        else:
            L.append(f"| - | {h} | - | fiyat / veri yok |" + " |" * 22)
    L += ["", "## E. HARİÇ TUTULANLAR (neden başına; bir hisse birden çok nedende sayılabilir)", ""]
    H = T[~T.SART]
    sayim = {"S4 geçerli fiyat (karar günü barı yok ya da son 20 günde < 15 geçerli bar)": int((~H.S4).sum()),
             "S1 likidite alt %20": int((~H.S1.fillna(False).astype(bool)).sum()),
             "S2 Uzak listesi": int(H.S2_uzak.sum()), "S2 tasfiye fonu payı > %1": int((H.tasfiye_pay > E["tasfiye_haric"]).sum()),
             "S3 finans (banka / sigorta / aracı kurum / yatırım ortaklığı; ayrı sayılır)": int(H.finans.sum()),
             "S3 satış verisi yok (son çeyrek ya da önceki yıl aynı çeyrek)": int((~H.S3_veri & ~H.finans).sum())}
    L.append(f"- Toplam hariç: {len(H)} / {len(T)}.")
    L += [f"- {k}: {v}" for k, v in sayim.items()]
    tb = T[T.tasfiye_bayrak]
    L.append(f"- Tasfiye fonu bayrağı (%0-1, şartı etkilemez): {len(tb)} hisse" + (": " + ", ".join(f"{h} %{100 * tb.loc[h, 'tasfiye_pay']:.3f}" for h in tb.index) if len(tb) else "") + ".")
    th = T[T.tasfiye_pay > E["tasfiye_haric"]]
    L.append(f"- Tasfiye fonu > %1 (HARİÇ): " + (", ".join(f"{h} %{100 * th.loc[h, 'tasfiye_pay']:.1f} ({th.loc[h, 'tasfiye_fon']}, {th.loc[h, 'tasfiye_ay']})" for h in th.index) or "yok") + ".")
    L.append("- Uzak listesi: " + ", ".join(f"{h}" for h in TV2B_UZAK) + ".")
    L += ["", "## F. VERİ NOTU (koşunun yazdığı)", ""]
    vy = {f"D{i}": int(T.loc[T.SART, "veri_yok"].fillna("").str.split(",").map(lambda z: f"D{i}" in z).sum()) for i in range(1, 9)}
    L.append("- Şartı geçenlerde 'veri yok' (0 puan) sayısı: " + ", ".join(f"{k} {v}" for k, v in vy.items()) + ".")
    tt = T.loc[T.SART, "tepki_tur"].value_counts().to_dict()
    L.append(f"- D7 tepki türü (şartı geçenler): {tt}; geçersiz tepki barı: {int(T.loc[T.SART, 'tepki_bar'].astype(str).str.startswith('geçersiz').sum())}.")
    L.append(f"- D2 yolu (şartı geçenler): {T.loc[T.SART, 'd2_yol'].value_counts(dropna=False).to_dict()}.")
    L.append(f"- Son rapor dönemi (şartı geçenler): {T.loc[T.SART, 'donem'].value_counts().to_dict()}; birim: {T.loc[T.SART, 'birim'].value_counts().to_dict()}.")
    L.append(f"- Tasfiye fonu tablosu: {B['tasfiye']}.")
    L.append(f"- Sektör sepeti durumu (E3; alt_bist, eş ağırlık, geçerli bar getirileri): {int((SD.e3_sepet_ust_ort50).sum())} / {len(SD)} sepet 50 günlük ortalamasının üstünde; "
             f"20 gün getirisi en iyi 3: " + ", ".join(f"{a} {_f(v, 1, True, True)}" for a, v in SD.e3_sepet20.sort_values(ascending=False).head(3).items()) + ".")
    m = "\n".join(L) + "\n"
    tv2b_sizinti(m, TV2B_RAPOR)
    with open(TV2B_RAPOR, "w", encoding="utf-8") as f:
        f.write(bas + m)


def _cakisma_kontrol_tv2b(_once=_CK_ONCE_TV2B, _dosya="tarama_v2_bist.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_TV2B", "_CK_KAYIT", "_cakisma_kontrol_tv2b", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "time", "re", "hashlib", "annotations", "Any", "Dict", "List", "Optional", "Tuple",
           "difflib", "unicodedata", "_dt", "_html", "_EPOSTA", "_w", "_istek", "_json_yaz")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_tv2b()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description="BIST TARAMA v2 (5 Ara 2026)")
    ap.add_argument("komut", choices=["indir", "kos", "sha"])
    ap.add_argument("adim", nargs="?", default="")
    a = ap.parse_args()
    fh = logging.FileHandler(_w("tarama_v2_bist.log"), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); tv2blog.addHandler(fh)
    try:
        if a.komut == "indir":
            f = {"fiyat": tv2b_indir_fiyat, "bilanco": tv2b_indir_bilanco, "sermaye": tv2b_indir_sermaye, "kap": tv2b_indir_kap,
                 "fon": tv2b_indir_fon}[a.adim]
            print(json.dumps(f(), ensure_ascii=False, default=str)[:3000])
        elif a.komut == "kos":
            print(json.dumps(tv2b_kos(), ensure_ascii=False, indent=1, default=str)[:6000])
        elif a.komut == "sha":
            print(tv2b_sha())
    except Exception as ex:
        tv2blog.exception("komut %s başarısız: %s", a.komut, ex)
        sys.exit(2)
