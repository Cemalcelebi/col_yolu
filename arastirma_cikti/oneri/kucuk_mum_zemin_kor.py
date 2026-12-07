# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin_kor.py - KÜÇÜK MUM · ZEMİN KÖR SETİ (kod adayı + ana modelin gözü) - 7 Aralık 2026

İş tanımı (ön kayıt, commit'li 9287d9f, DEĞİŞMEZ): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_IS_TANIMI_2026-12-07.md
Ön kayıt (kontrol listesi): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_KONTROL.md (`aday`dan önce ik_kontrol_kapisi)
Tanım: ZEMİN v3 AYNEN (kucuk_mum_zemin3.py; yeni kapı / eşik YOK). Getiri / isabet / sonrası ölçülmez.

KÖRLÜK: levha / PDF'te ad, tarih, gerçek fiyat, kol, küçük mum sayısı, ▲ yok. A no -> hisse / kol eşlemesi yalnız
KM_SCR/zemin_kor/aday_anahtar.json'da; rapor ve günlükte yalnız toplam sayılar.

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çıktılar KM_SCR/zemin_kor/):
  python arastirma_cikti/oneri/kucuk_mum_zemin_kor.py test
  python arastirma_cikti/oneri/kucuk_mum_zemin_kor.py indir
  python arastirma_cikti/oneri/kucuk_mum_zemin_kor.py aday
  python arastirma_cikti/oneri/kucuk_mum_zemin_kor.py sec --yargi <json> [--cikti <klasör>]
EXIT: 0 tamam; 1 hata; 2 indirme başarısı < %80; 3 yargı eksik / yetersiz EVET; 4 sızıntılı kopyada fark yok.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import logging
import os
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_ZK = {k: id(v) for k, v in globals().items()}

try:
    _ZK_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _ZK_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin_kor.py"))
ZK_KLASOR = os.path.dirname(_ZK_DOSYA)
ZK_KOK = os.path.dirname(os.path.dirname(ZK_KLASOR))
for _p in (ZK_KOK, ZK_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin3 as Z3          # noqa: E402  (DEĞİŞTİRİLMEZ; tanım aynen)
Z3.log_z3.disabled = True
ZM = Z3.ZM
ZM.log_zm.disabled = True

ZK_SURUM = "kucuk_mum_zemin_kor 1.0 (2026-12-07)"
ZK_ETIKET = "2026-12-07"
ZK_DIR = os.path.join(ZM.ZM_SCR, "zemin_kor")
ZK_LEVHA_DIR = os.path.join(ZK_DIR, "levha")
for _d in (ZK_DIR, ZK_LEVHA_DIR):
    os.makedirs(_d, exist_ok=True)
ZK_ONKAYIT = os.path.join(ZK_KLASOR, "KUCUK_MUM_ZEMIN_KOR_KONTROL.md")
ZK_FIYAT = os.path.join(ZK_DIR, "fiyat_zemin_kor.pkl")          # ham fiyat (repoya konmaz)
ZK_INDIR = os.path.join(ZK_DIR, "zemin_kor_indir.json")
ZK_ANAHTAR = os.path.join(ZK_DIR, "aday_anahtar.json")           # KÖR: A no -> kol / hisse (rapora yazılmaz)
ZK_ADAY_OZET = os.path.join(ZK_DIR, "aday_ozet.json")            # yalnız toplam sayılar
ZK_TEST = os.path.join(ZK_DIR, "zemin_kor_test.json")
ZK_GUNLUK = os.path.join(ZK_DIR, "komut_gunlugu_zemin_kor.json")
ZK_BITTI = os.path.join(ZK_DIR, "BITTI_ADAY")
ZK_GOZ = os.path.join(ZK_KLASOR, f"kucuk_mum_zemin_kor_goz_{ZK_ETIKET}.json")
ZK_CIKTI_VARSAYILAN = {"pdf": os.path.join(ZK_KLASOR, f"KUCUK_MUM_ZEMIN_KOR_{ZK_ETIKET}.pdf"),
                       "anahtar": os.path.join(ZK_KLASOR, f"kucuk_mum_zemin_kor_anahtar_{ZK_ETIKET}.json"),
                       "aday_kopya": os.path.join(ZK_KLASOR, f"kucuk_mum_zemin_kor_aday_anahtar_{ZK_ETIKET}.json"),
                       "csv": os.path.join(ZK_KLASOR, f"kucuk_mum_zemin_kor_{ZK_ETIKET}.csv"),
                       "md": os.path.join(ZK_KLASOR, f"KUCUK_MUM_ZEMIN_KOR_{ZK_ETIKET}.md")}
ZK_E: Dict[str, Any] = {"tohum": 20261207, "sec_tohum": 20261208, "hisse_n": 40, "hisse_ek": 20, "hisse_max": 80, "basari_min": 0.80,
                        "kesik": "2026-08-31", "veri_bas": "2013-01-01", "cerceve": {"haftalik": 60, "gunluk": 90},
                        "hp_max": 2, "kod_n": 72, "rast_n": 8, "sizinti_ek": 5, "E_n": 16, "E_min": 12, "H_n": 4, "R_n": 4,
                        "levha_n": 6, "levha_px": (1600, 1560), "hucre_in": (8.0, 5.2), "hucre_dpi": 100, "y_pay": 0.05}
ZK_ON13 = ["TEHOL", "KFEIN", "ASUZU", "TCELL", "ISFIN", "HEDEF", "YBTAS", "KUYAS", "BIENY", "DERHL", "LYDYE", "DOAS", "COSMO"]
ZK_ORNEK_HISSE = ["KOCMT", "GSDDE", "OZYSR", "ESAB", "RKLB", "A", "SPGI", "KORDS", "TKFEN"]
ZK_ADLI = ["BINBN", "KETLV", "YEOTK", "DGXX", "QMLS", "PAPIL", "TERA", "FENER"]
ZK_CSV_UYE: Dict[str, List[str]] = {   # 5 - 6 Aralık tarama PDF / liste satırları (üyelik sütunları)
    "kucuk_mum_yatay_2026-12-06.csv": ["pdf"],
    "kucuk_mum_bolge_gunluk_son_2026-12-05.csv": ["bolge", "v3_liste", "yakin_g"],
    "kucuk_mum_sirala_v2_2026-12-05.csv": ["v3_liste", "bolge", "aday", "kucuk_v2", "listeden_kucuk"],
    "kucuk_mum_sirala_v2_adaylar_2026-12-05.csv": ["v3_liste", "bolge", "aday", "kucuk_v2", "listeden_kucuk"]}
ZK_YASAK = Z3.Z3_YASAK + ["arastirma_cikti/oneri/kucuk_mum_zemin3.py", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_IS_TANIMI_2026-12-07.md",
                          "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V3_2026-12-07.md", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_V3_2026-12-07.pdf"]
ZK_TARIH_RE = re.compile(r"\b(19|20)\d{2}-\d{2}-\d{2}\b")
ZK_ADLAR = {"gunluk": "günlük", "haftalik": "haftalık"}

log_zk = logging.getLogger("kucuk_mum_zemin_kor")
if not log_zk.handlers:
    log_zk.setLevel(logging.INFO)
    log_zk.propagate = False
    _fmt_zk = logging.Formatter("%(asctime)s %(levelname)s zemin_kor: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(ZK_DIR, "zemin_kor.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_zk)
        log_zk.addHandler(_h)


class ZKHata(RuntimeError):
    def __init__(self, mesaj: str, kod: int = 1):
        super().__init__(mesaj)
        self.kod = kod


def _zk_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(ZK_GUNLUK, encoding="utf-8")) if os.path.exists(ZK_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:600]})
    ZM._zm_json(ZK_GUNLUK, G)


def _zk_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + ZK_YASAK, cwd=ZK_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=ZK_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return sorted(set(deg))


def _evren() -> List[str]:
    return sorted(set(pd.read_csv(ZM.ZM_SEKTOR)["sembol"].astype(str).str.strip().str.upper()) - {""})


# ============================================================ 1) DIŞLAMA + İNDİR (4.1)
def _dogru(v: Any) -> bool:
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return False
    return str(v).strip().lower() in ("true", "1", "1.0", "evet")


def zk_dislama() -> Dict[str, Any]:
    ev = _evren()
    evs = set(ev)
    kay: Dict[str, set] = {}
    tok = re.compile(r"(?<![A-Za-z0-9])[A-Z][A-Z0-9]{0,6}(?![A-Za-z0-9])")
    for ad, yol in (("ornekler_json", ZM.ZM_ORNEK), ("cemal_bolgeler", ZM.ZM_CEMAL_BOLGE)):
        kay[ad] = {t for t in tok.findall(open(yol, encoding="utf-8").read()) if t in evs}
    kay["kor1_betim"] = set(pd.read_csv(os.path.join(ZK_KLASOR, "kucuk_mum_kor_betim_2026-12-06.csv"))["sembol"].astype(str).str.upper())
    kay["zemin_13"] = set(ZK_ON13)
    kay["ornek_yuruyen"] = set(ZK_ORNEK_HISSE)
    kay["adli"] = set(ZK_ADLI)
    for f, sut in ZK_CSV_UYE.items():
        d = pd.read_csv(os.path.join(ZK_KLASOR, f))
        eks = [c for c in sut if c not in d.columns]
        if eks:
            raise ZKHata(f"dışlama: {f} içinde sütun yok: {eks}")
        m = np.zeros(len(d), bool)
        for c in sut:
            m |= d[c].map(_dogru).to_numpy(bool)
        kay[f"csv:{f}"] = set(d.loc[m, "sembol"].astype(str).str.upper())
    # Ek (güvenli yön; kural yazılırken ana modelin baktığı fiyat dosyaları ve elle dışlama listesi, 14. işteki gibi)
    kay["fiyat_uzun"] = {str(s).upper() for s in pd.read_pickle(ZM.ZM_FIYAT_TEHOL)["veri"]}
    for i, y in enumerate(ZM.ZM_KOR_FIYAT, 1):
        kay[f"kor{i}_fiyat"] = {str(s).upper() for s in pd.read_pickle(y)["veri"]}
    m = re.search(r"KS_DISLA_ELLE\s*=\s*\[([^\]]*)\]", open(ZM.ZM_KS_MODUL, encoding="utf-8").read())
    if not m:
        raise ZKHata("KS_DISLA_ELLE bulunamadı")
    kay["ks_elle"] = set(re.findall(r'"([A-Z0-9]+)"', m.group(1)))
    tum = set().union(*kay.values())
    return {"evren": ev, "dislanan": sorted(tum & evs), "kaynak_evrende": {k: len(v & evs) for k, v in kay.items()}}


def zk_sira() -> Tuple[List[str], Dict[str, Any]]:
    D = zk_dislama()
    kalan = [s for s in D["evren"] if s not in set(D["dislanan"])]
    sira = [kalan[i] for i in np.random.default_rng(ZK_E["tohum"]).permutation(len(kalan))]
    return sira, D


def zk_indir(hedef: Optional[int] = None) -> Dict[str, Any]:
    """Sıradaki hisseleri (tohumlu) indirir; mevcut dosya varsa üstüne ekler. Her sembolde tek deneme. Veri 2026-08-31'de kesilir."""
    E = ZK_E
    import yfinance as yf
    sira, D = zk_sira()
    eski = pd.read_pickle(ZK_FIYAT) if os.path.exists(ZK_FIYAT) else {"veri": {}, "durum": []}
    veri: Dict[str, pd.DataFrame] = dict(eski["veri"])
    durum: List[Dict[str, Any]] = list(eski["durum"])
    denenen = [d["sembol"] for d in durum]
    hedef = hedef or E["hisse_n"]
    if hedef > E["hisse_max"]:
        raise ZKHata(f"hisse sayısı en çok {E['hisse_max']}")
    if denenen != sira[:len(denenen)]:
        raise ZKHata("mevcut fiyat dosyası tohumlu sırayla uyuşmuyor")
    kesik = pd.Timestamp(E["kesik"])
    for s in sira[len(denenen):hedef]:
        try:
            d = yf.download(f"{s}.IS", start=E["veri_bas"], auto_adjust=False, actions=False, progress=False, threads=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].dropna(how="all")
            d.index = pd.to_datetime(d.index).tz_localize(None)
            d = d[d.index <= kesik]
            ok = len(d) > 0
            durum.append({"sembol": s, "satir": int(len(d)), "basari": ok})
            if ok:
                veri[s] = d
        except Exception as e:  # noqa: BLE001
            durum.append({"sembol": s, "basari": False, "hata": str(e)[:200]})
    pd.to_pickle({"veri": veri, "durum": durum, "kesik": E["kesik"]}, ZK_FIYAT)
    bas = sum(d["basari"] for d in durum) / max(1, len(durum))
    R = {"evren": len(D["evren"]), "dislanan": len(D["dislanan"]), "kaynak_evrende": D["kaynak_evrende"], "kalan": len(sira),
         "deneme": len(durum), "basarili": int(sum(d["basari"] for d in durum)), "basari_payi": bas}
    ZM._zm_json(ZK_INDIR, R)
    log_zk.info("indir: deneme %d, başarılı %d (%.2f)", R["deneme"], R["basarili"], bas)
    if bas < E["basari_min"]:
        raise ZKHata(f"indirme başarısı {bas:.2f} < {E['basari_min']}", 2)
    return R


# ============================================================ 2) TARAMA + KESME DENETİMİ (4.2)
def _zk_hesap(dd: pd.DataFrame, per: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    V = Z3.z3_seriler(dd)
    x = V[per]
    T = Z3.z3_tara(x, Z3.z3_sw(x.index, V["haftalik"]))
    for r in T["bolge"]:
        r.update(Z3.z3_bilgi(x, r))
    return x, T


@contextlib.contextmanager
def _zk_sizinti_m250():
    """Bilerek sızıntılı kopya: M250_t, t + 5 mumu da görür (rolling ortanca 5 mum geriye kaydırılır). Yalnız kesme denetiminin gücünü
    göstermek için; Z3 / ZM dosyaları DEĞİŞMEZ (çalışma anında geçici yer değiştirme, sonra geri alınır)."""
    eski = ZM.zm_m250
    k = ZK_E["sizinti_ek"]
    ZM.zm_m250 = lambda b: pd.Series(eski(b)).shift(-k).to_numpy()
    try:
        yield
    finally:
        ZM.zm_m250 = eski


def zk_kesme_bolge(dd: pd.DataFrame, per: str, x: pd.DataFrame, r: Dict[str, Any]) -> bool:
    """Seri bölgenin son mumunda fiziksel kesilir, Z3 yeniden koşulur: aynı başlangıçlı, aynı n / k'lı GEÇERLİ bölge var mı."""
    son = x.index[r["e"]]
    xk, Tk = _zk_hesap(dd[dd.index <= son], per)
    if len(xk) != r["e"] + 1:
        return False
    return any(q["gecerli"] and q["s"] == r["s"] and q["n"] == r["n"] and q["k"] == r["k"] for q in Tk["bolge"])


def zk_tara_hisse(dd: pd.DataFrame, sizinti: bool = False) -> Dict[str, Any]:
    out = {}
    for per in ("haftalik", "gunluk"):
        if sizinti:
            with _zk_sizinti_m250():
                out[per] = _zk_hesap(dd, per)
        else:
            out[per] = _zk_hesap(dd, per)
    return out


def zk_havuz(F: Dict[str, Any]) -> Dict[str, Any]:
    E = ZK_E
    kesik = pd.Timestamp(E["kesik"])
    havuz, red, siz_fark, siz_n = [], 0, 0, 0
    seri: Dict[Tuple[str, str], pd.DataFrame] = {}
    bolgeler: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    hazir: Dict[str, pd.DataFrame] = {}
    for s in sorted(F["veri"]):
        try:
            dd, _ = Z3.z3_hazirla(F["veri"][s], False)
        except Exception as e:  # noqa: BLE001
            log_zk.warning("%s hazırlık: %s", s, e)
            continue
        hazir[s] = dd
        R = zk_tara_hisse(dd)
        for per in ("haftalik", "gunluk"):
            x, T = R[per]
            seri[(s, per)] = x
            bolgeler[(s, per)] = T["bolge"]
            for r in T["bolge"]:
                if not r["gecerli"] or x.index[r["e"]] > kesik or r["s"] < E["cerceve"][per]:
                    continue
                if not zk_kesme_bolge(dd, per, x, r):
                    red += 1
                    continue
                # sızıntılı kopya: aynı denetim, M250 +5 mum gören kodla (tam seri de sızıntılı): kesik seride aynı bölge çıkmamalı
                siz_n += 1
                with _zk_sizinti_m250():
                    xs, Ts = _zk_hesap(dd, per)
                    rs = [q for q in Ts["bolge"] if q["gecerli"] and q["s"] <= r["e"] and q["e"] >= r["s"]]
                    if not rs or not zk_kesme_bolge(dd, per, xs, rs[0]):
                        siz_fark += 1
                havuz.append({"hisse": s, "periyot": per, "s": r["s"], "e": r["e"], "n": r["n"], "k": r["k"], "lo": r["lo"], "hi": r["hi"],
                              "ilk": str(x.index[r["s"]].date()), "son": str(x.index[r["e"]].date()),
                              "bilgi": {k: r[k] for k in ("YUK", "NET", "kayma", "YER", "YER_deger", "kucuk_pay", "BG_son_ilk", "once60_bolge")}})
    return {"havuz": havuz, "kesme_red": red, "sizinti_n": siz_n, "sizinti_fark": siz_fark, "seri": seri, "bolgeler": bolgeler, "hazir": hazir}


def zk_secim(havuz: List[Dict[str, Any]], tohum: int, n: int) -> List[Dict[str, Any]]:
    """Hisse x periyot başına en çok 2 (tohumlu), sonra bütün havuzdan tohumlu n bölge."""
    rng = np.random.default_rng(tohum)
    grup: Dict[Tuple[str, str], List[int]] = {}
    for i, h in enumerate(havuz):
        grup.setdefault((h["hisse"], h["periyot"]), []).append(i)
    secilen = []
    for key in sorted(grup):
        ii = grup[key]
        secilen += list(rng.choice(ii, size=min(ZK_E["hp_max"], len(ii)), replace=False)) if len(ii) > ZK_E["hp_max"] else ii
    secilen = sorted(int(i) for i in secilen)
    if len(secilen) < n:
        return [havuz[i] for i in secilen]
    return [havuz[i] for i in sorted(rng.choice(secilen, size=n, replace=False))]


def zk_rastgele_pencere(kod: List[Dict[str, Any]], seri: Dict[Tuple[str, str], pd.DataFrame], bolgeler: Dict[Tuple[str, str], List[Dict[str, Any]]],
                        tohum: int, n: int) -> List[Dict[str, Any]]:
    """RASTGELE kolu: periyot ve uzunluk rastgele çekilen bir kod adayınınkiyle aynı; aynı hisselerden; pencere + çerçeve mevcut; hiçbir
    GEÇERLİ bölgeyle kesişmez. Kutu = penceredeki gövdelerin aralığı."""
    rng = np.random.default_rng(tohum + 1)
    hisseler = sorted({k[0] for k in seri})
    out: List[Dict[str, Any]] = []
    deneme = 0
    while len(out) < n:
        deneme += 1
        if deneme > 20000:
            raise ZKHata("rastgele pencere bulunamadı")
        ref = kod[int(rng.integers(len(kod)))]
        per, L = ref["periyot"], ref["n"]
        s = hisseler[int(rng.integers(len(hisseler)))]
        x = seri.get((s, per))
        if x is None:
            continue
        cer = ZK_E["cerceve"][per]
        if len(x) < cer + L:
            continue
        a = int(rng.integers(cer, len(x) - L + 1))
        e = a + L - 1
        if any(q["gecerli"] and q["s"] <= e and q["e"] >= a for q in bolgeler[(s, per)]):
            continue
        if any(o["hisse"] == s and o["periyot"] == per and o["s"] <= e and o["e"] >= a for o in out):
            continue
        O = x["Open"].to_numpy(float)[a:e + 1]
        C = x["Close"].to_numpy(float)[a:e + 1]
        out.append({"hisse": s, "periyot": per, "s": a, "e": e, "n": L, "k": None, "lo": float(np.minimum(O, C).min()),
                    "hi": float(np.maximum(O, C).max()), "ilk": str(x.index[a].date()), "son": str(x.index[e].date()), "bilgi": {}})
    return out


# ============================================================ 3) ÇİZİM (levha hücresi ve PDF sayfası AYNI işlev)
def zk_ciz(plt: Any, x: pd.DataFrame, b: Dict[str, Any], baslik: str, figsize: Tuple[float, float], onay_kutusu: bool = False) -> Any:
    """Cemal'in ekranı gibi: doğrusal eksen, gri Bollinger(20, 2), y sınırı mumlardan; çerçeve = bölgeden önce 60 hafta / 90 gün + bölge;
    bölgenin SON mumunda biter. x = mum numarası (tarih yok); fiyat = fiyat / bölgenin kapanış ortancası x 100. Turuncu kutu: x ilk..son,
    y = kutu (lo..hi; kod adayında küçük mumların gövdeleri, rastgele pencerede bütün gövdeler)."""
    from matplotlib.patches import Rectangle
    E = ZK_E
    per = b["periyot"]
    s, e = b["s"], b["e"]
    a = s - E["cerceve"][per]
    k = 100.0 / float(np.median(x["Close"].to_numpy(float)[s:e + 1]))
    B = ZM._zm_bb(x.iloc[:e + 1]).iloc[a:e + 1] * k
    P = x.iloc[a:e + 1]
    O, H, L, C = (P[c].to_numpy(float) * k for c in ("Open", "High", "Low", "Close"))
    xs = np.arange(1, e - a + 2)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.08)
    ax.fill_between(xs, B["alt"].to_numpy(), B["ust"].to_numpy(), color="0.85", zorder=1, linewidth=0)
    for c in ("ust", "orta", "alt"):
        ax.plot(xs, B[c].to_numpy(), color="black", linewidth=0.6, zorder=2)
    renk = np.where(C >= O, "#1a9850", "#d73027")
    ax.vlines(xs, L, H, colors=renk, linewidth=1.2, zorder=3)
    for xi, o, c, rk in zip(xs, O, C, renk):
        ax.add_patch(Rectangle((xi - 0.36, min(o, c)), 0.72, max(abs(c - o), 1e-9), facecolor=rk, edgecolor=rk, linewidth=0.6, zorder=4))
    ylo, yhi = float(np.nanmin(L)), float(np.nanmax(H))
    pay = (yhi - ylo) * E["y_pay"]
    ax.set_ylim(ylo - pay, yhi + pay)
    ax.set_xlim(0, len(xs) + 1)
    blo, bhi = b["lo"] * k, b["hi"] * k
    if bhi - blo < (yhi - ylo) * 0.004:
        orta = (blo + bhi) / 2
        blo, bhi = orta - (yhi - ylo) * 0.002, orta + (yhi - ylo) * 0.002
    ax.add_patch(Rectangle((s - a + 0.5, blo), e - s + 1, bhi - blo, facecolor="orange", alpha=0.40, edgecolor="darkorange",
                           linewidth=1.2, zorder=5))
    ax.tick_params(labelsize=9)
    ax.grid(axis="y", color="0.9", linewidth=0.5)
    fig.text(0.08, 0.95, baslik, fontsize=15, fontweight="bold", va="top")
    if onay_kutusu:
        fig.text(0.80, 0.95, "✓  ☐      ✗  ☐", fontsize=16, va="top")
    return fig


def zk_duzen_denetimi(fig: Any, semboller: set) -> List[str]:
    """Şekildeki bütün metinlerde evren sembolü ya da YYYY-AA-GG tarih var mı."""
    from matplotlib.text import Text
    sorun = []
    for t in fig.findobj(Text):
        m = t.get_text() or ""
        for w in re.findall(r"[A-Za-z0-9ÇĞİÖŞÜçğıöşü]+", m):
            if w.upper() in semboller and len(w) >= 2:
                sorun.append(f"ad:{w}")
        if ZK_TARIH_RE.search(m):
            sorun.append("tarih")
    return sorun


def _zk_kaydet_png(fig: Any, plt: Any, yol: str) -> None:
    fig.savefig(yol, dpi=ZK_E["hucre_dpi"])
    plt.close(fig)


def zk_levhalar(sayfalar: List[Dict[str, Any]], seri: Dict[Tuple[str, str], pd.DataFrame], semboller: set) -> List[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    E = ZK_E
    for f in os.listdir(ZK_LEVHA_DIR):
        os.remove(os.path.join(ZK_LEVHA_DIR, f))
    hucre = os.path.join(ZK_LEVHA_DIR, "_hucre.png")
    W, Hh = E["levha_px"]
    cw, ch = W // 2, Hh // 3
    out = []
    for i in range(0, len(sayfalar), E["levha_n"]):
        lv = Image.new("RGB", (W, Hh), "white")
        for j, b in enumerate(sayfalar[i:i + E["levha_n"]]):
            fig = zk_ciz(plt, seri[(b["hisse"], b["periyot"])], b, f"{b['ano']} · {ZK_ADLAR[b['periyot']]} · {b['n']} mum", E["hucre_in"])
            sorun = zk_duzen_denetimi(fig, semboller)
            if sorun:
                plt.close(fig)
                raise ZKHata(f"düzen denetimi: {b['ano']} {sorun}")
            _zk_kaydet_png(fig, plt, hucre)
            im = Image.open(hucre).convert("RGB").resize((cw, ch))
            lv.paste(im, ((j % 2) * cw, (j // 2) * ch))
        yol = os.path.join(ZK_LEVHA_DIR, f"levha_ADAY_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    os.remove(hucre)
    return out


# ============================================================ 4) ADAY (4.2)
def zk_aday() -> Dict[str, Any]:
    E = ZK_E
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ZK_ONKAYIT)
    if not os.path.exists(ZK_TEST) or not json.load(open(ZK_TEST, encoding="utf-8")).get("gecti") \
            or json.load(open(ZK_TEST, encoding="utf-8")).get("kod_sha") != ZM._zm_sha(_ZK_DOSYA):
        raise ZKHata("önce `test` (EXIT 0; kod testten sonra değişmemeli)")
    if not os.path.exists(ZK_FIYAT):
        raise ZKHata("önce `indir`")
    while True:
        F = pd.read_pickle(ZK_FIYAT)
        H = zk_havuz(F)
        kod = zk_secim(H["havuz"], E["tohum"], E["kod_n"])
        if len(kod) >= E["kod_n"]:
            break
        n_now = len(F["durum"])
        if n_now + E["hisse_ek"] > E["hisse_max"]:
            raise ZKHata(f"havuz yetmedi: seçilebilir {len(kod)} < {E['kod_n']} ({n_now} hisse)")
        log_zk.info("seçilebilir kod adayı %d < %d: +%d hisse", len(kod), E["kod_n"], E["hisse_ek"])
        zk_indir(n_now + E["hisse_ek"])
    if H["sizinti_n"] and H["sizinti_fark"] == 0:
        raise ZKHata("sızıntılı kopyada fark çıkmadı: kesme denetimi güçsüz", 4)
    rast = zk_rastgele_pencere(kod, H["seri"], H["bolgeler"], E["tohum"], E["rast_n"])
    sayfa = [dict(b, kol="KOD") for b in kod] + [dict(b, kol="RASTGELE") for b in rast]
    sira = np.random.default_rng(E["tohum"] + 2).permutation(len(sayfa))
    sayfa = [sayfa[i] for i in sira]
    for i, b in enumerate(sayfa, 1):
        b["ano"] = f"A{i:02d}"
    semboller = set(_evren())
    lev = zk_levhalar(sayfa, H["seri"], semboller)
    anahtar = {b["ano"]: {"kol": b["kol"], "hisse": b["hisse"], "periyot": b["periyot"], "ilk": b["ilk"], "son": b["son"], "n": b["n"],
                          "k": b["k"], "s": b["s"], "e": b["e"], "lo": b["lo"], "hi": b["hi"], "bilgi": b["bilgi"]} for b in sayfa}
    ZM._zm_json(ZK_ANAHTAR, {"surum": ZK_SURUM, "kod_sha": ZM._zm_sha(_ZK_DOSYA), "fiyat_sha": ZM._zm_sha(ZK_FIYAT), "aday": anahtar})
    I = json.load(open(ZK_INDIR, encoding="utf-8"))
    oz = {"hisse": len(F["veri"]), "deneme": len(F["durum"]), "dislanan": I["dislanan"], "havuz": len(H["havuz"]) + H["kesme_red"],
          "kesme_red": H["kesme_red"], "kesmeden_kalan": len(H["havuz"]), "sizinti_n": H["sizinti_n"], "sizinti_fark": H["sizinti_fark"],
          "kod": len(kod), "rastgele": len(rast), "sayfa": len(sayfa), "levha": len(lev),
          "periyot": {p: sum(b["periyot"] == p for b in sayfa) for p in ("haftalik", "gunluk")}, "yasak_degisen": _zk_git_yasak()}
    ZM._zm_json(ZK_ADAY_OZET, oz)
    ZM._zm_yaz(ZK_BITTI, f"EXIT 0 | hisse {oz['hisse']} | havuz {oz['havuz']} | kesmeden_kalan {oz['kesmeden_kalan']} | sayfa {oz['sayfa']} | "
                         f"levha {oz['levha']}\n")
    return oz


# ============================================================ 5) SEC (4.3)
def zk_kollar(anahtar: Dict[str, Dict[str, Any]], yargi: Dict[str, str], tohum: int) -> Dict[str, List[str]]:
    E = ZK_E
    eksik = [a for a in anahtar if a not in yargi]
    gecersiz = [a for a, v in yargi.items() if v not in ("EVET", "KISMEN", "HAYIR")]
    if eksik or gecersiz or len(yargi) != len(anahtar):
        raise ZKHata(f"yargı eksik / geçersiz: eksik {len(eksik)}, geçersiz {len(gecersiz)}", 3)
    rng = np.random.default_rng(tohum)
    ke = sorted(a for a, v in anahtar.items() if v["kol"] == "KOD" and yargi[a] == "EVET")
    kh = sorted(a for a, v in anahtar.items() if v["kol"] == "KOD" and yargi[a] == "HAYIR")
    kr = sorted(a for a, v in anahtar.items() if v["kol"] == "RASTGELE")
    if len(ke) < E["E_min"]:
        raise ZKHata(f"yetersiz EVET: {len(ke)} < {E['E_min']}", 3)
    Ek = sorted(rng.choice(ke, size=min(E["E_n"], len(ke)), replace=False).tolist())
    Hk = sorted(rng.choice(kh, size=min(E["H_n"], len(kh)), replace=False).tolist()) if kh else []
    Rk = sorted(rng.choice(kr, size=min(E["R_n"], len(kr)), replace=False).tolist())
    return {"E": Ek, "H": Hk, "R": Rk}


def _zk_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=(11.69, 8.27))
    sat = [("Turuncu bölge senin gözünle çöl zemini mi?", 26, "bold"), ("Her sayfaya ✓ ya da ✗ koy.", 22, "bold"), ("", 10, "normal"),
           ("Hisse adı ve tarih yok; her sayfa bölgenin son mumunda biter (sonrası yok).", 15, "normal"),
           ("Çerçeve hep aynı: bölgeden önce 60 hafta / 90 gün.", 15, "normal"),
           ("Fiyat: bölgenin ortası = 100.", 15, "normal"),
           ("Sayfaların bir kısmı kontrol sayfasıdır.", 15, "normal")]
    y = 0.85
    for t, fs, fw in sat:
        fig.text(0.06, y, t, fontsize=fs, fontweight=fw, va="top")
        y -= 0.08 if t else 0.03
    return fig


def zk_sec(yargi_yol: str, cikti: Optional[str] = None) -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = ZK_E
    if not os.path.exists(ZK_ANAHTAR):
        raise ZKHata("önce `aday`")
    A = json.load(open(ZK_ANAHTAR, encoding="utf-8"))
    anahtar = A["aday"]
    if not os.path.exists(yargi_yol):
        raise ZKHata(f"yargı dosyası yok: {yargi_yol}", 3)
    yargi = {k: str(v).strip().upper() for k, v in json.load(open(yargi_yol, encoding="utf-8")).items()}
    K = zk_kollar(anahtar, yargi, E["sec_tohum"])
    if cikti:
        os.makedirs(cikti, exist_ok=True)
        Y = {k: os.path.join(cikti, os.path.basename(v)) for k, v in ZK_CIKTI_VARSAYILAN.items()}
    else:
        Y = dict(ZK_CIKTI_VARSAYILAN)
    secili = [(a, kol) for kol in ("E", "H", "R") for a in K[kol]]
    sira = np.random.default_rng(E["sec_tohum"] + 1).permutation(len(secili))
    secili = [secili[i] for i in sira]
    F = pd.read_pickle(ZK_FIYAT)
    seri: Dict[Tuple[str, str], pd.DataFrame] = {}
    semboller = set(_evren())
    sayfa_anahtar = {}
    with PdfPages(Y["pdf"], metadata={"Title": "", "Author": "", "Subject": "", "Keywords": "", "Creator": "", "Producer": ""}) as pdf:
        f = _zk_kapak(plt)
        pdf.savefig(f)
        plt.close(f)
        for i, (a, kol) in enumerate(secili, 1):
            b = dict(anahtar[a])
            key = (b["hisse"], b["periyot"])
            if key not in seri:
                dd, _ = Z3.z3_hazirla(F["veri"][b["hisse"]], False)
                seri[key] = Z3.z3_seriler(dd)[b["periyot"]]
            x = seri[key]
            if str(x.index[b["e"]].date()) != b["son"] or str(x.index[b["s"]].date()) != b["ilk"]:
                raise ZKHata(f"{a}: seri anahtarla uyuşmuyor")
            fig = zk_ciz(plt, x, b, f"Sayfa {i} · {ZK_ADLAR[b['periyot']]} · {b['n']} mum", (11.69, 8.27), onay_kutusu=True)
            sorun = zk_duzen_denetimi(fig, semboller)
            if sorun:
                plt.close(fig)
                raise ZKHata(f"düzen denetimi sayfa {i}: {sorun}")
            pdf.savefig(fig)
            plt.close(fig)
            sayfa_anahtar[str(i)] = {"ano": a, "kol": kol, "hisse": b["hisse"], "periyot": b["periyot"], "ilk": b["ilk"], "son": b["son"],
                                     "goz": yargi[a]}
    metin = subprocess.run(["pdftotext", Y["pdf"], "-"], capture_output=True, text=True, timeout=120).stdout
    bilgi = subprocess.run(["pdfinfo", Y["pdf"]], capture_output=True, text=True, timeout=60).stdout
    kelime = {w.upper() for w in re.findall(r"[A-Za-z0-9ÇĞİÖŞÜçğıöşü]+", metin + bilgi)}
    sizinti = sorted(w for w in kelime & semboller if len(w) >= 2)
    if sizinti or ZK_TARIH_RE.search(metin) or re.search(r"[\w.+-]+@[\w-]+\.[\w.]+|getiri|isabet", metin, re.I):
        raise ZKHata(f"PDF metin taraması: ad {sizinti[:5]} / tarih / e-posta / getiri")
    ZM._zm_json(Y["anahtar"], {"surum": ZK_SURUM, "pdf_sha": ZM._zm_sha(Y["pdf"]), "sayfa": sayfa_anahtar})
    ZM._zm_json(Y["aday_kopya"], A)
    pd.DataFrame([{"sayfa": int(k), "periyot": v["periyot"], "n": anahtar[v["ano"]]["n"]} for k, v in sayfa_anahtar.items()]).to_csv(Y["csv"], index=False)
    oz = json.load(open(ZK_ADAY_OZET, encoding="utf-8"))
    say = lambda kol, et: sum(1 for a, v in anahtar.items() if v["kol"] == kol and yargi[a] == et)
    md = [f"# KÜÇÜK MUM · ZEMİN KÖR SETİ ({ZK_ETIKET})", "",
          "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_IS_TANIMI_2026-12-07.md (9287d9f). Tanım ZEMİN v3 aynen. Yalnız sayılar "
          "(ad, tarih, sayfa-kol eşlemesi yok). Getiri / sonrası ölçülmedi.", "",
          f"- Hisse: {oz['hisse']} (deneme {oz['deneme']}); dışlanan {oz['dislanan']}.",
          f"- Havuz (geçerli bölge, çerçeve tam, son mum <= {E['kesik']}): {oz['havuz']}; kesme denetiminden kalan {oz['kesmeden_kalan']} "
          f"(elenen {oz['kesme_red']}); sızıntılı kopya {oz['sizinti_fark']} / {oz['sizinti_n']} fark.",
          f"- Aday sayfa: {oz['sayfa']} (kod {oz['kod']}, rastgele pencere {oz['rastgele']}); levha {oz['levha']}.",
          f"- Ana modelin gözü, kod adaylarında: EVET {say('KOD', 'EVET')}, KISMEN {say('KOD', 'KISMEN')}, HAYIR {say('KOD', 'HAYIR')}.",
          f"- Ana modelin gözü, rastgele pencerelerde: EVET {say('RASTGELE', 'EVET')}, KISMEN {say('RASTGELE', 'KISMEN')}, "
          f"HAYIR {say('RASTGELE', 'HAYIR')}.",
          f"- Kör PDF: kapak + {len(secili)} sayfa.", ""]
    ZM._zm_yaz(Y["md"], "\n".join(md))
    return {"sayfa": len(secili), "kol_say": {k: len(v) for k, v in K.items()}, "cikti": Y}


# ============================================================ 6) TEST (4.4)
def zk_test() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, ok: bool, bilgi: Any = None) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bilgi": bilgi})
        log_zk.info("test %s: %s", "GEÇTİ" if ok else "KALDI", ad)
    # (1) Z3 testi (çıktı bu işin klasörüne; zemin3 çıktıları değişmez)
    eski = Z3.Z3_TEST
    Z3.Z3_TEST = os.path.join(ZK_DIR, "z3_test_kopya.json")
    try:
        T3 = Z3.z3_test()
        ekle("Z3 test (9 beklenti) EXIT 0", T3["gecti"])
    except Exception as e:  # noqa: BLE001
        ekle("Z3 test (9 beklenti) EXIT 0", False, str(e))
    finally:
        Z3.Z3_TEST = eski
    # (2) sentetik zemin: kesik seride aynı bölge; sızıntılı kopyada fark
    S = Z3.z3_sent_kur()["i"]
    x, T = _zk_hesap(S, "gunluk")
    g = [r for r in T["bolge"] if r["gecerli"]]
    ok_k = len(g) == 1 and zk_kesme_bolge(S, "gunluk", x, g[0])
    with _zk_sizinti_m250():
        xs, Ts = _zk_hesap(S, "gunluk")
        gs = [r for r in Ts["bolge"] if r["gecerli"]]
        fark = not gs or not zk_kesme_bolge(S, "gunluk", xs, gs[0])
    ekle("kesme: gömülü zeminde kesik seride aynı bölge (ilk / n / k)", ok_k, {"bolge": [(r["s"] + 1, r["e"] + 1, r["n"], r["k"]) for r in g]})
    ekle("kesme: sızıntılı kopyada (M250 +5 mum) fark", fark)
    # (3) rastgele pencere hiçbir geçerli bölgeyle kesişmiyor
    seri = {("SENT", "gunluk"): x}
    bol = {("SENT", "gunluk"): T["bolge"]}
    kod = [{"hisse": "SENT", "periyot": "gunluk", "n": 12}]
    R = zk_rastgele_pencere(kod, seri, bol, 7, 8)
    kes = [w for w in R for r in g if w["s"] <= r["e"] and w["e"] >= r["s"]]
    ekle("rastgele pencere hiçbir geçerli bölgeyle kesişmiyor (8 pencere)", len(R) == 8 and not kes)
    # (4) seçim aynı tohumla iki koşuda aynı
    hv = [{"hisse": f"H{i % 13}", "periyot": ("gunluk", "haftalik")[i % 2], "s": i, "e": i + 10, "n": 11} for i in range(300)]
    s1 = [(b["hisse"], b["s"]) for b in zk_secim(hv, ZK_E["tohum"], 30)]
    s2 = [(b["hisse"], b["s"]) for b in zk_secim(hv, ZK_E["tohum"], 30)]
    ok_hp = all(sum(1 for b in s1 if (b[0], hv[b[1]]["periyot"]) == key) <= 2 for key in {(b[0], hv[b[1]]["periyot"]) for b in s1})
    ekle("seçim aynı tohumla aynı; hisse x periyot başına <= 2", s1 == s2 and len(s1) == 30 and ok_hp, {"n": len(s1)})
    # (5) düzen denetimi bilerek ad / tarih yazılmış sayfayı yakalar, temiz sayfayı geçirir
    semb = set(_evren())
    b = {"periyot": "gunluk", "s": g[0]["s"], "e": g[0]["e"], "n": g[0]["n"], "lo": g[0]["lo"], "hi": g[0]["hi"]}
    f1 = zk_ciz(plt, x, b, "A01 · günlük · 30 mum", (8, 5.2))
    temiz = zk_duzen_denetimi(f1, semb)
    plt.close(f1)
    ad = sorted(semb)[0]
    f2 = zk_ciz(plt, x, b, f"A01 · {ad} · 2024-10-08", (8, 5.2))
    kirli = zk_duzen_denetimi(f2, semb)
    plt.close(f2)
    ekle("düzen denetimi: temiz sayfa geçer, ad + tarih yazılmış sayfa yakalanır", not temiz and any(k.startswith("ad:") for k in kirli)
         and "tarih" in kirli, {"temiz": temiz, "kirli": kirli})
    # (6) sec kol sayıları: 16 / 4 / 4; az EVET'te EXIT 3
    an = {f"A{i:02d}": {"kol": "KOD" if i <= 72 else "RASTGELE"} for i in range(1, 81)}
    yg = {a: ("EVET" if i % 2 else "HAYIR") if v["kol"] == "KOD" else "EVET" for i, (a, v) in enumerate(an.items())}
    K = zk_kollar(an, yg, ZK_E["sec_tohum"])
    ok6 = [len(K["E"]), len(K["H"]), len(K["R"])] == [16, 4, 4] and all(an[a]["kol"] == "KOD" and yg[a] == "EVET" for a in K["E"]) \
        and all(yg[a] == "HAYIR" for a in K["H"]) and all(an[a]["kol"] == "RASTGELE" for a in K["R"])
    yg2 = {a: ("EVET" if i < 10 else "HAYIR") for i, a in enumerate(an)}
    try:
        zk_kollar(an, yg2, ZK_E["sec_tohum"])
        az = None
    except ZKHata as e:
        az = e.kod
    yg3 = dict(yg)
    yg3.pop("A05")
    try:
        zk_kollar(an, yg3, ZK_E["sec_tohum"])
        eks = None
    except ZKHata as e:
        eks = e.kod
    ekle("sec kol sayıları 16 / 4 / 4; az EVET -> EXIT 3; eksik yargı -> EXIT 3", ok6 and az == 3 and eks == 3,
         {"kol": {k: len(v) for k, v in K.items()}, "az": az, "eksik": eks})
    R = {"surum": ZK_SURUM, "kod_sha": ZM._zm_sha(_ZK_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(b["gecti"] for b in bek), "beklenti": bek}
    ZM._zm_json(ZK_TEST, R)
    if not R["gecti"]:
        raise ZKHata("test tutmadı (bkz. zemin_kor_test.json)")
    return R


def _cakisma_kontrol_zk(_once=_CK_ONCE_ZK, _dosya="kucuk_mum_zemin_kor.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZK", {})
    atla = ("_CK_ONCE_ZK", "_CK_KAYIT_ZK", "_cakisma_kontrol_zk", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "subprocess", "logging", "argparse", "traceback", "contextlib",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "Z3", "ZM", "_p", "_h", "_d")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zk()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN kör seti")
    ap.add_argument("komut", choices=["test", "indir", "aday", "sec"])
    ap.add_argument("--yargi", default=ZK_GOZ)
    ap.add_argument("--cikti", default=None)
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = zk_test()
            _zk_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])}")
        elif a.komut == "indir":
            R = zk_indir()
            _zk_gunluk("indir", 0, f"deneme {R['deneme']}, başarılı {R['basarili']}")
        elif a.komut == "aday":
            O = zk_aday()
            _zk_gunluk("aday", 0, f"hisse {O['hisse']} havuz {O['havuz']} kalan {O['kesmeden_kalan']} sayfa {O['sayfa']} levha {O['levha']}")
        else:
            S = zk_sec(a.yargi, a.cikti)
            _zk_gunluk("sec", 0, f"sayfa {S['sayfa']} {S['kol_say']}")
    except ZKHata as e:
        kod = e.kod
        log_zk.error("DUR (EXIT %d): %s", kod, e)
        _zk_gunluk(a.komut, kod, str(e))
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_zk.error("HATA: %s\n%s", e, traceback.format_exc())
        _zk_gunluk(a.komut, 1, str(e))
    if a.komut == "aday" and kod != 0:
        try:
            ZM._zm_yaz(ZK_BITTI, f"EXIT {kod} | hisse - | havuz - | kesmeden_kalan - | sayfa 80 | levha -\n")
        except Exception:  # noqa: BLE001
            pass
    sys.exit(kod)
