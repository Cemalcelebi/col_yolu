# -*- coding: utf-8 -*-
"""
kucuk_mum_kor_set.py - KÜÇÜK MUM KUTUSU: KÖR ONAY SETİ (yeni hisseler, üç kol) - 6 Aralık 2026 gece

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_IS_TANIMI_2026-12-06.md
Ön kayıt + kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_KONTROL.md (kos başında IZ_KARNE.ik_kontrol_kapisi).

Dedektör YENİDEN YAZILMAZ: kucuk_mum_yuruyen (yr_haftalik, yr_yuru, yr_donemler, yr_karar) içe aktarılır; bağımsız ikinci yazım
kucuk_mum_kesme_denetim (karar, kesik_karar, kes, haftalik, gunluk_gecerli) içe aktarılır. İki dosya da DEĞİŞMEZ; modülün
yr_kos / yr_pdf / yr_indir işlevleri ÇAĞRILMAZ.

Komutlar (KM_SCR ortam değişkeni zorunlu; ham veri ve ara dosyalar KM_SCR/kor/ altında):
  KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_kor_set.py indir [--hedef 20]   sıralı Yahoo indirme, pazar başına hedef uygun hisse
  KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_kor_set.py kos                  kontrol kapısı -> kutular -> 32 sayfa seçimi -> anahtar
  KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_kor_set.py kesme                fiziksel kesme + bağımsız dedektör denetimi (EXIT 0 şart)
  KM_SCR=... python arastirma_cikti/oneri/kucuk_mum_kor_set.py pdf                  adsız 33 sayfalık PDF + 8 levha + metin taraması + rapor + BITTI

TESPİT ONAYI: getiri / isabet / 'sonrası' hesaplanmaz, yazılmaz; gösterilen haftadan sonraki bar hiçbir sayfaya girmez.
Sayfa -> kol -> sembol eşlemesi YALNIZ KM_SCR/kor/anahtar_kor.json içindedir.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import random
import re
import subprocess
import sys
import time
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_KS = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _KS_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _KS_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_kor_set.py"))
KS_KLASOR = os.path.dirname(_KS_DOSYA)
KS_KOK = os.path.dirname(os.path.dirname(KS_KLASOR))
for _p in (KS_KOK, KS_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

KS_SCR = os.environ.get("KM_SCR", "").strip()
if not KS_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için YENİ kök: <scratchpad>/oneri_kor)")
KS_SCR = os.path.abspath(KS_SCR)
KS_ESKI_KOK = os.path.join(os.path.dirname(KS_SCR), "oneri")
if os.path.normpath(KS_SCR) == os.path.normpath(KS_ESKI_KOK):
    raise RuntimeError("KM_SCR eski köke (…/oneri) işaret ediyor; bu iş eski köke yazmaz")
os.environ["KM_SCR"] = KS_SCR

KS_KOR = os.path.join(KS_SCR, "kor")
os.makedirs(KS_KOR, exist_ok=True)

import kucuk_mum_yuruyen as YR          # noqa: E402  (yalnız okunur; dosya DEĞİŞMEZ)
import kucuk_mum_kesme_denetim as BD    # noqa: E402  (bağımsız dedektör B; yalnız okunur; dosya DEĞİŞMEZ)

KMH = YR.KMH                             # kucuk_mum_haftalik (Yahoo yolu _km_yf_parti)

KS_SURUM = "kucuk_mum_kor_set 1.0 (2026-12-06)"
KS_ETIKET = "2026-12-06"
KS_KONTROL = os.path.join(KS_KLASOR, "KUCUK_MUM_KOR_SET_KONTROL.md")
KS_RAPOR = os.path.join(KS_KLASOR, f"KUCUK_MUM_KOR_SET_{KS_ETIKET}.md")
KS_PDF = os.path.join(KS_KLASOR, f"KUCUK_MUM_KOR_SET_{KS_ETIKET}.pdf")
KS_FIYAT = os.path.join(KS_KOR, "fiyat_kor.pkl")
KS_INDIR = os.path.join(KS_KOR, "indir_durum.json")
KS_ILERLEME = os.path.join(KS_KOR, "ilerleme.txt")
KS_KOS = os.path.join(KS_KOR, "kos_sonuc.pkl")
KS_ANAHTAR = os.path.join(KS_KOR, "anahtar_kor.json")
KS_KESME = os.path.join(KS_KOR, "kesme_sonuc.json")
KS_PDF_META = os.path.join(KS_KOR, "pdf_meta.json")
KS_BITTI = os.path.join(KS_KOR, "BITTI_KOR.md")
KS_ESKI_FIYAT = os.path.join(KS_ESKI_KOK, "yuruyen", "fiyat_uzun.pkl")   # yalnız sembol ADLARI okunur

# ---------------------------------------------------------------- SABİTLER (iş tanımı; sonuca göre DEĞİŞMEZ)
KS_E: Dict[str, Any] = {
    "tohum": 20261206, "veri_bas": "2013-01-01", "veri_son": "2026-12-04", "uygun_son": "2026-05-29", "uygun_hafta": 261,
    "hedef": 20, "ek": 10, "hedef_max_toplam": 60, "basari_min": 0.80, "siki_min": 24,
    "ara_bas": "2016-01-01", "ara_son": "2026-05-29", "S_n": 8, "G_n": 4, "R_n": 4, "R_once": 13,
    "kesme_rastgele_n": 4, "esik_S": 0.75, "esik_G": 1.00, "goster_n": 104, "sag_bosluk": 0.06,
    "levha_n": 4, "levha_uzun": 2400, "sayfa_inc": (7.2, 10.2),
}
KS_ESIKLER = (KS_E["esik_S"], KS_E["esik_G"])
KS_DISLA_ELLE = ["DGXX", "QMLS", "YEOTK", "BINBN", "KETLV", "PAPIL", "TERA", "LMB", "DCTH", "FDS", "IMMX", "CF", "TGSAS"]
# (c2) tam evren taşıyan csv'lerde üyelik sütunları (EK; koşudan önce sabit). '_sira' ile biten sütun: dolu = üye; ötekiler: doğru / 1 = üye.
# Ölçü / bayrak sütunları (raf, sart, havuz, *_olcu, gunluk_son_kucuk, liste_a_sira = bütün havuzun sırası) üyelik SAYILMAZ.
KS_C2_SUTUN: Dict[str, List[str]] = {
    "kucuk_mum_bolge_2026-12-05.csv": ["bolge", "yakin", "bolge_suzulen"],
    "kucuk_mum_bolge_gunluk_son_2026-12-05.csv": ["bolge", "v3_liste", "yakin_g"],
    "kucuk_mum_haftalik_2026-12-05.csv": ["liste_b_sira"],
    "kucuk_mum_sirala_2026-12-05.csv": ["v3_liste", "bolge", "aday"],
    "kucuk_mum_sirala_v2_2026-12-05.csv": ["v3_liste", "bolge", "aday", "kucuk_v2", "listeden_kucuk"],
}
KS_HAVUZ_BEKLENEN = {"BIST": 494, "ABD": 1195}   # EK: %10'dan fazla sapma = dur
KS_YASAK = ["IZ_DEFTERI.md", "IZ_KARNE.py", "CLAUDE.md", "COL_OZET.md", "ONERI_DEFTERI.md", ".claude",
            "arastirma_cikti/oneri/kucuk_mum_ornekler.json", "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json",
            "arastirma_cikti/oneri/kucuk_mum_yuruyen.py", "arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py"]
KS_HATA: List[str] = [          # koşuda bulunan hatalar (rapora 'HATA'; ana model IK_HATA'ya işler)
    "KS-H1 (iş tanımı yazımı, ana model): §1 (c) ilk yazımı tam evren taşıyan beş tarama csv'sini de kapsıyordu ve havuzu sıfırladı "
    "(BIST 0 / 583, ABD 0 / 1.416); koşudan önce durdu, EK ile (c1) / (c2) yazımına çevrildi.",
    "KS-H2 (kendi, kod; koşudan önce): json dışlama düzenli ifadesi ilk yazımda sözcük sınırı aramıyordu ('Cemal' içindeki 'C' gibi tek "
    "harfleri sembol sayıyordu); sınır eklendi.",
    "KS-H3 (kendi, gösterim; ilk PDF'e bakınca): dar fiyat aralıklı sayfalarda y ekseninin üst kısmı etiketsiz kalıyordu (tik üretici "
    "1-2-5 dizisi); ara tikler eklendi, PDF yeniden üretildi. Seçim, anahtar ve kesme değişmedi.",
    "KS-H4 (gözlem, veri): bir sayfanın geçmişinde uzun süre neredeyse sabit fiyatlı ince mumlar var (olası işlem durması / "
    "bayat fiyat; hacim > 0 ve H > L olduğu için K3 süzgecinden geçiyor). Çerçeve o bölgede değil; sayfa değiştirilmedi (seçim kuralı sabit).",
]

log_ks = logging.getLogger("kucuk_mum_kor_set")
if not log_ks.handlers:
    log_ks.setLevel(logging.INFO)
    log_ks.propagate = False
    _fmt_ks = logging.Formatter("%(asctime)s %(levelname)s ks: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(KS_KOR, "kor_set.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_ks)
        log_ks.addHandler(_h)


class KSHata(RuntimeError):
    pass


# ---------------------------------------------------------------- yardımcılar
def _ks_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=_ks_ser)
    os.replace(gec, yol)


def _ks_ser(x: Any) -> Any:
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (pd.Timestamp,)):
        return x.strftime("%Y-%m-%d")
    if isinstance(x, (np.bool_,)):
        return bool(x)
    raise TypeError(f"json: {type(x)}")


def _ks_pkl(obj: Any, yol: str) -> None:
    gec = yol + ".yaziliyor"
    pd.to_pickle(obj, gec)
    os.replace(gec, yol)


def _ks_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _ks_ilerleme(metin: str) -> None:
    with open(KS_ILERLEME, "a", encoding="utf-8") as f:
        f.write(f"{pd.Timestamp.now(tz='UTC').strftime('%H:%M:%S')} {metin}\n")


def _ks_yaz(yol: str, metin: str) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(gec, yol)


def _ks_git_yasak_denetim() -> List[str]:
    """Yasak dosyalar değişmiş mi (git status)."""
    r = subprocess.run(["git", "status", "--porcelain", "--"] + KS_YASAK, cwd=KS_KOK, capture_output=True, text=True, timeout=60)
    return [x for x in r.stdout.splitlines() if x.strip()]


# ============================================================ 1) HAVUZ + DIŞLAMA
def ks_havuz() -> Dict[str, List[str]]:
    b = pd.read_csv(os.path.join(KS_KOK, "sektor_BIST.csv"))
    a = pd.read_csv(os.path.join(KS_KOK, "sektor_ABD.csv"))
    a = a[a["sektor"].notna() & (a["sektor"].astype(str).str.strip() != "")]
    hb = sorted(set(b["sembol"].dropna().astype(str).str.strip().str.upper()))
    ha = sorted(set(a["sembol"].dropna().astype(str).str.replace(r"\.AM$", "", regex=True).str.strip().str.upper()))
    return {"BIST": [s for s in hb if s], "ABD": [s for s in ha if s]}


def _ks_json_semboller(o: Any, havuz: set, out: set) -> None:
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("sembol", "hisse", "symbol") and isinstance(v, str):
                out.add(v.strip().upper().replace(".AM", ""))
            _ks_json_semboller(v, havuz, out)
    elif isinstance(o, list):
        for v in o:
            _ks_json_semboller(v, havuz, out)
    elif isinstance(o, str):
        for tok in re.findall(r"(?<![^\W_])[A-Z][A-Z0-9]{0,6}(?![^\W_])", o):
            if tok in havuz:
                out.add(tok)


def ks_dislama(havuz: Dict[str, List[str]]) -> Dict[str, Any]:
    tum = set(havuz["BIST"]) | set(havuz["ABD"])
    kay: Dict[str, set] = {"a_eski_fiyat": set(), "b_json": set(), "d_elle": set(KS_DISLA_ELLE)}
    if not os.path.exists(KS_ESKI_FIYAT):
        raise KSHata(f"eski fiyat dosyası yok (dışlama (a) kurulamaz): {KS_ESKI_FIYAT}")
    X = pd.read_pickle(KS_ESKI_FIYAT)          # yalnız sembol ADLARI
    kay["a_eski_fiyat"] = {str(s).upper() for s in X["veri"].keys()}
    del X
    for yol in (os.path.join(KS_KLASOR, "kucuk_mum_ornekler.json"), os.path.join(KS_KOK, "arastirma_cikti", "col_qwen", "CEMAL_BOLGELER.json")):
        _ks_json_semboller(json.load(open(yol, encoding="utf-8")), tum, kay["b_json"])
    # (c) EK (KUCUK_MUM_KOR_SET_IS_TANIMI_EK_2026-12-06.md): tam evren taşımayan csv -> bütün semboller (c1);
    # tam evren taşıyan csv (bir pazarın havuzunun yarısından fazlası) -> yalnız LİSTE / ADAY / BÖLGE / PDF üyeliği işaretli satırlar (c2)
    kay["c1_csv"] = set()
    kay["c2_csv"] = set()
    ayr: Dict[str, Any] = {}
    for f in sorted(os.listdir(KS_KLASOR)):
        if not (f.startswith("kucuk_mum_") and f.endswith(".csv")):
            continue
        d = pd.read_csv(os.path.join(KS_KLASOR, f), low_memory=False)
        if "sembol" not in d.columns:
            raise KSHata(f"dışlama (c): {f} içinde 'sembol' sütunu yok")
        sem = d["sembol"].astype(str).str.replace(r"\.AM$", "", regex=True).str.strip().str.upper()
        S = set(sem.dropna())
        tam = any(len(S & set(havuz[pz])) > len(havuz[pz]) / 2 for pz in havuz)
        if not tam:
            kay["c1_csv"] |= S
            ayr[f] = {"tur": "c1", "ad": len(S & tum), "sutun": "hepsi"}
            continue
        if f not in KS_C2_SUTUN:
            raise KSHata(f"dışlama (c2): tam evren taşıyan {f} için üyelik sütunu tanımlı değil (KS_C2_SUTUN)")
        m = pd.Series(False, index=d.index)
        for c in KS_C2_SUTUN[f]:
            if c not in d.columns:
                raise KSHata(f"dışlama (c2): {f} içinde {c} sütunu yok")
            x = d[c]
            if c.endswith("_sira"):
                m |= x.notna()
            else:
                m |= x.astype(str).str.strip().str.lower().isin(["true", "1", "1.0", "evet"])
        T = set(sem[m])
        kay["c2_csv"] |= T
        ayr[f] = {"tur": "c2", "ad": len(T & tum), "sutun": ", ".join(KS_C2_SUTUN[f])}
    hepsi = set().union(*kay.values())
    return {"hepsi": hepsi, "kaynak_sayi": {k: len(v) for k, v in kay.items()}, "toplam": len(hepsi), "csv": ayr,
            "havuzda": {pz: len(set(havuz[pz]) & hepsi) for pz in havuz}}


def ks_sira(havuz: Dict[str, List[str]], disla: set) -> Dict[str, List[str]]:
    out = {}
    for pz in ("BIST", "ABD"):
        L = sorted(havuz[pz])
        random.Random(KS_E["tohum"]).shuffle(L)
        out[pz] = [s for s in L if s not in disla]
        b = KS_HAVUZ_BEKLENEN[pz]
        if abs(len(out[pz]) - b) > 0.10 * b:
            raise KSHata(f"{pz}: dışlama sonrası havuz {len(out[pz])}, beklenen ~{b} (%10'dan fazla sapma; EK gereği DUR)")
    return out


def _ks_yahoo(s: str, pz: str) -> str:
    return YR._yr_yahoo_ad(s, pz)


# ============================================================ 2) İNDİR (sıralı)
def ks_uygun_say(d: pd.DataFrame) -> int:
    w = YR.yr_haftalik(d)
    return int((w.index <= pd.Timestamp(KS_E["uygun_son"])).sum())


def ks_indir(hedef: int) -> Dict[str, Any]:
    """Pazar başına sıralı indirme: shuffle sırasıyla, hedef sayıda UYGUN hisse bulunana kadar. Mevcut durum korunur (yeniden indirmez)."""
    E = KS_E
    if hedef > E["hedef_max_toplam"] // 2:
        raise KSHata(f"hedef {hedef} > {E['hedef_max_toplam'] // 2} (iş tanımı: en çok 60 hisse)")
    havuz = ks_havuz()
    dis = ks_dislama(havuz)
    sira = ks_sira(havuz, dis["hepsi"])
    X = pd.read_pickle(KS_FIYAT) if os.path.exists(KS_FIYAT) else {"veri": {}, "pazar": {}, "durum": {}}
    son = pd.Timestamp(E["veri_son"])
    bit = (son + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    t0 = time.time()
    for pz in ("BIST", "ABD"):
        uygun = [s for s in sira[pz] if X["durum"].get(s, {}).get("uygun")]
        i = 0
        while len(uygun) < hedef:
            if i >= len(sira[pz]):
                raise KSHata(f"{pz}: havuz bitti, {len(uygun)} uygun hisse (hedef {hedef})")
            s = sira[pz][i]
            i += 1
            if s in X["durum"]:
                continue
            tk = _ks_yahoo(s, pz)
            d = KMH._km_yf_parti([tk], E["veri_bas"], bit, False).get(tk)
            if d is None or not len(d):
                time.sleep(2.0)
                d = KMH._km_yf_parti([tk], E["veri_bas"], bit, False).get(tk)
            st: Dict[str, Any] = {"pazar": pz, "sira": i, "basari": False, "uygun": False, "hafta": 0}
            if d is not None and len(d) and {"Open", "High", "Low", "Close", "Adj Close", "Volume"} <= set(d.columns):
                d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].astype(float)
                d = d[d.index <= son]
                if len(d) and d.index.max() > son:
                    raise KSHata(f"K2: {s} karar sonrası bar kaldı")
                if len(d):
                    st["basari"] = True
                    try:
                        st["hafta"] = ks_uygun_say(d)
                    except Exception as ex:
                        st["hafta"] = 0
                        st["not"] = f"haftalama hatası: {type(ex).__name__}"
                    st["uygun"] = st["hafta"] >= E["uygun_hafta"]
                    X["veri"][s] = d
                    X["pazar"][s] = pz
            X["durum"][s] = st
            if st["uygun"]:
                uygun.append(s)
            _ks_ilerleme(f"indir {pz} #{i} basari={st['basari']} hafta={st['hafta']} uygun={len(uygun)}/{hedef}")
            if i % 5 == 0:
                _ks_pkl(X, KS_FIYAT)
        _ks_pkl(X, KS_FIYAT)
    # durum özeti (deneme = hedef. uygun hisseye kadar sırada denenen ad sayısı)
    oz: Dict[str, Any] = {"hedef": hedef, "dislama": {k: v for k, v in dis.items() if k != "hepsi"}, "havuz": {pz: len(havuz[pz]) for pz in havuz},
                          "dislama_sonrasi": {pz: len(sira[pz]) for pz in sira}, "pazar": {}, "sure_sn": round(time.time() - t0, 1)}
    for pz in ("BIST", "ABD"):
        U = ks_uygun_liste(X, sira, pz, hedef)
        son_sira = X["durum"][U[-1]]["sira"] if U else 0
        den = [s for s in sira[pz][:son_sira]]
        bas = sum(1 for s in den if X["durum"].get(s, {}).get("basari"))
        oz["pazar"][pz] = {"deneme": len(den), "basari": bas, "uygun": len(U), "basari_pay": bas / len(den) if den else 0.0}
        if den and bas / len(den) < KS_E["basari_min"]:
            _ks_json(KS_INDIR, oz)
            raise KSHata(f"{pz}: indirme başarısı {bas}/{len(den)} < %80; iş tanımı gereği DUR")
    _ks_json(KS_INDIR, oz)
    log_ks.info("indir: %s", oz["pazar"])
    return oz


def ks_uygun_liste(X: Dict[str, Any], sira: Dict[str, List[str]], pz: str, hedef: int) -> List[str]:
    U = [s for s in sira[pz] if X["durum"].get(s, {}).get("uygun")]
    return U[:hedef]


# ============================================================ 3) KUTULAR + SEÇİM
def ks_hisse_kos(d: pd.DataFrame) -> Dict[str, Any]:
    w = YR.yr_haftalik(d)
    Y = YR.yr_yuru(w)
    D = {p: YR.yr_donemler(w, Y, p) for p in KS_ESIKLER}
    return {"w_index": list(w.index), "Y": Y, "D": D}


def _ks_aralik(T: pd.Timestamp) -> bool:
    return pd.Timestamp(KS_E["ara_bas"]) <= T <= pd.Timestamp(KS_E["ara_son"])


def _ks_pencere_olcu(w: pd.DataFrame, s: int, t: int) -> Dict[str, Any]:
    """Bilgi ölçüleri (yalnız anahtara): S, küçük hafta sayıları, yön ve gövde yüksekliği / S. Yalnız [0 .. t] kullanılır."""
    b = w["b"].to_numpy(float)[:t + 1]
    O = w["Open"].to_numpy(float)[:t + 1]
    C = w["Close"].to_numpy(float)[:t + 1]
    ref = b[max(0, s - 156):s]
    S = float(np.median(ref)) if len(ref) else float("nan")
    win = b[s:t + 1]
    yuk = float((np.maximum(O[s:t + 1], C[s:t + 1]).max() - np.minimum(O[s:t + 1], C[s:t + 1]).min()) / np.median(C[s:t + 1]))
    return {"S": S, "ks_075": int((win <= 0.75 * S).sum()), "ks_100": int((win <= 1.00 * S).sum()), "ilk_kucuk_075": bool(win[0] <= 0.75 * S),
            "yon_S": float(np.log(C[t] / O[s]) / S), "govde_yuk_S": yuk / S, "ref_n": int(len(ref))}


def ks_kos() -> Dict[str, Any]:
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(KS_KONTROL)
    log_ks.info("kontrol kapısı açık (%s)", os.path.basename(KS_KONTROL))
    E = KS_E
    if not os.path.exists(KS_INDIR):
        raise KSHata("önce `indir`")
    oz = json.load(open(KS_INDIR, encoding="utf-8"))
    hedef = int(oz["hedef"])
    havuz = ks_havuz()
    dis = ks_dislama(havuz)
    sira = ks_sira(havuz, dis["hepsi"])
    while True:
        X = pd.read_pickle(KS_FIYAT)
        U = {pz: ks_uygun_liste(X, sira, pz, hedef) for pz in ("BIST", "ABD")}
        if any(len(U[pz]) < hedef for pz in U):
            raise KSHata(f"uygun hisse eksik: {[(pz, len(U[pz])) for pz in U]} (hedef {hedef})")
        R: Dict[str, Dict[str, Any]] = {}
        for pz in ("BIST", "ABD"):
            for s in U[pz]:
                R[s] = ks_hisse_kos(X["veri"][s])
                _ks_ilerleme(f"kos {pz} {len(R)}/{2 * hedef}")
        n_siki = sum(1 for s in R for x in R[s]["D"][E["esik_S"]] if _ks_aralik(x["T_ilk"]))
        log_ks.info("kos: hedef %d, SIKI dönem (aralıkta) %d", hedef, n_siki)
        if n_siki >= E["siki_min"]:
            break
        if 2 * (hedef + E["ek"]) > E["hedef_max_toplam"]:
            raise KSHata(f"SIKI dönem {n_siki} < {E['siki_min']} ve ek sınırı doldu (hedef {hedef}); iş tanımı gereği DUR")
        hedef += E["ek"]
        log_ks.info("SIKI dönem %d < %d: pazar başına %d hisse ekleniyor (hedef %d)", n_siki, E["siki_min"], E["ek"], hedef)
        oz = ks_indir(hedef)
    secim = ks_secim(R, U, X)
    # anahtar
    A: Dict[str, Any] = {"surum": KS_SURUM, "tohum": E["tohum"], "aciklama": "sayfa -> sembol, pazar, kol, T, pencere başı, L, ölçüler. "
                         "YALNIZ ana model karşılaştırmada açar.", "sayfalar": secim["sayfalar"]}
    _ks_json(KS_ANAHTAR, A)
    sha = _ks_sha(KS_ANAHTAR)
    don = {pz: {str(p): sum(1 for s in U[pz] for x in R[s]["D"][p] if _ks_aralik(x["T_ilk"])) for p in KS_ESIKLER} for pz in U}
    don_tum = {pz: {str(p): sum(len(R[s]["D"][p]) for s in U[pz]) for p in KS_ESIKLER} for pz in U}
    hisse_siki = {pz: sum(1 for s in U[pz] if any(_ks_aralik(x["T_ilk"]) for x in R[s]["D"][E["esik_S"]])) for pz in U}
    hisse_gevsek = {pz: sum(1 for s in U[pz] if any(_ks_aralik(x["T_ilk"]) for x in R[s]["D"][E["esik_G"]])) for pz in U}
    sonuc = {"hedef": hedef, "uygun": U, "donem_aralik": don, "donem_tum": don_tum, "hisse_siki": hisse_siki, "hisse_gevsek": hisse_gevsek,
             "kol_sayi": secim["kol_sayi"], "kol_pazar": secim["kol_pazar"], "aday_sayi": secim["aday_sayi"], "anahtar_sha256": sha,
             "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    _ks_pkl({"sonuc": sonuc, "R": {s: {"Y": R[s]["Y"], "D": R[s]["D"]} for s in R}}, KS_KOS)
    log_ks.info("kos bitti: kol %s; anahtar sha256 %s", secim["kol_sayi"], sha)
    return sonuc


def ks_secim(R: Dict[str, Dict[str, Any]], U: Dict[str, List[str]], X: Dict[str, Any]) -> Dict[str, Any]:
    """Üç kol (iş tanımı §3; uygulama U5). Tek rng: S -> G -> R -> karıştırma."""
    E = KS_E
    rng = random.Random(E["tohum"])
    pzs = ("BIST", "ABD")

    def tamamla(aday: Dict[str, List[str]], n: int) -> List[Tuple[str, str]]:
        """Pazar başına n; bir pazar yetmezse öteki tamamlar (sırayla)."""
        sec = {pz: aday[pz][:n] for pz in pzs}
        eksik = 2 * n - sum(len(v) for v in sec.values())
        for pz in pzs:
            if eksik <= 0:
                break
            fazla = aday[pz][len(sec[pz]):]
            al = fazla[:eksik]
            sec[pz] = sec[pz] + al
            eksik -= len(al)
        if eksik > 0:
            raise KSHata(f"kol için yeterli hisse yok: {sum(len(v) for v in sec.values())} < {2 * n}; iş tanımı gereği DUR")
        return [(pz, s) for pz in pzs for s in sec[pz]]

    sayfalar: List[Dict[str, Any]] = []
    aday_sayi: Dict[str, Any] = {}
    # ---- KOL S
    pS = E["esik_S"]
    aS = {}
    for pz in pzs:
        h = sorted(s for s in U[pz] if any(_ks_aralik(x["T_ilk"]) for x in R[s]["D"][pS]))
        rng.shuffle(h)
        aS[pz] = h
    aday_sayi["S_hisse"] = {pz: len(aS[pz]) for pz in pzs}
    selS = tamamla(aS, E["S_n"])
    kullan = set()
    for pz, s in selS:
        D = sorted([x for x in R[s]["D"][pS] if _ks_aralik(x["T_ilk"])], key=lambda x: x["t_ilk"])
        x = rng.choice(D)
        sayfalar.append(_ks_kutu_sayfa(s, pz, "S", pS, x, R[s], X["veri"][s]))
        kullan.add(s)
    # ---- KOL G
    pG = E["esik_G"]
    aG: Dict[str, List[str]] = {}
    Gdon: Dict[str, List[Dict[str, Any]]] = {}
    for pz in pzs:
        h = []
        for s in U[pz]:
            sik = [(x["s"], x["t_son"]) for x in R[s]["D"][pS]]
            c = []
            for x in R[s]["D"][pG]:
                if not _ks_aralik(x["T_ilk"]):
                    continue
                a0, a1 = x["s_birlesim"], x["t_son"]
                if any(not (a1 < b0 or b1 < a0) for b0, b1 in sik):
                    continue
                c.append(x)
            if c:
                Gdon[s] = sorted(c, key=lambda x: x["t_ilk"])
                h.append(s)
        k1 = sorted(s for s in h if s not in kullan)
        k2 = sorted(s for s in h if s in kullan)
        rng.shuffle(k1)
        rng.shuffle(k2)
        aG[pz] = k1 + k2
    aday_sayi["G_hisse"] = {pz: len(aG[pz]) for pz in pzs}
    selG = tamamla(aG, E["G_n"])
    for pz, s in selG:
        x = rng.choice(Gdon[s])
        sayfalar.append(_ks_kutu_sayfa(s, pz, "G", pG, x, R[s], X["veri"][s]))
        kullan.add(s)
    # ---- KOL R
    Ls = [p["L"] for p in sayfalar if p["kol"] == "S"]
    aR: Dict[str, List[str]] = {}
    Rhaf: Dict[str, List[int]] = {}
    for pz in pzs:
        h = []
        for s in U[pz]:
            Y = R[s]["Y"]
            t = Y["t"].to_numpy(int)
            kv = Y["karar_var"].to_numpy(bool)
            ak = np.zeros(len(Y), bool)
            for p in KS_ESIKLER:
                ak |= Y[f"aktif_{p}"].to_numpy(bool)
            hf = pd.DatetimeIndex(Y["hafta"])
            c = []
            for i in range(E["R_once"], len(Y)):
                if not (kv[i] and _ks_aralik(hf[i])):
                    continue
                if t[i] - t[i - E["R_once"]] != E["R_once"]:
                    raise KSHata(f"R: yürüyüş satırları ardışık değil ({s})")
                if ak[i - E["R_once"]:i + 1].any():
                    continue
                c.append(int(t[i]))
            if c:
                Rhaf[s] = c
                h.append(s)
        k1 = sorted(s for s in h if s not in kullan)
        k2 = sorted(s for s in h if s in kullan)
        rng.shuffle(k1)
        rng.shuffle(k2)
        aR[pz] = k1 + k2
    aday_sayi["R_hisse"] = {pz: len(aR[pz]) for pz in pzs}
    selR = tamamla(aR, E["R_n"])
    for pz, s in selR:
        t = rng.choice(Rhaf[s])
        L = rng.choice(Ls)
        w = YR.yr_haftalik(X["veri"][s])
        sp = t - L + 1
        sayfalar.append({"sembol": s, "pazar": pz, "kol": "R", "esik": None, "t": t, "T": w.index[t], "s": sp,
                         "pencere_bas": w.index[sp], "L": L, "olcu": _ks_pencere_olcu(w, sp, t)})
        kullan.add(s)
    # ---- karıştır + numara
    rng.shuffle(sayfalar)
    for i, p in enumerate(sayfalar):
        p["sayfa"] = i + 1
    kol_sayi = {k: sum(1 for p in sayfalar if p["kol"] == k) for k in ("S", "G", "R")}
    kol_pazar = {k: {pz: sum(1 for p in sayfalar if p["kol"] == k and p["pazar"] == pz) for pz in pzs} for k in ("S", "G", "R")}
    if kol_sayi != {"S": 16, "G": 8, "R": 8}:
        raise KSHata(f"kol sayıları iş tanımıyla uyuşmuyor: {kol_sayi}")
    for k in ("S", "G", "R"):
        hs = [p["sembol"] for p in sayfalar if p["kol"] == k]
        if len(hs) != len(set(hs)):
            raise KSHata(f"kol {k}: hisse başına en çok 1 kuralı bozuldu")
    return {"sayfalar": sayfalar, "kol_sayi": kol_sayi, "kol_pazar": kol_pazar, "aday_sayi": aday_sayi}


def _ks_kutu_sayfa(s: str, pz: str, kol: str, p: float, x: Dict[str, Any], Rs: Dict[str, Any], d: pd.DataFrame) -> Dict[str, Any]:
    Y = Rs["Y"]
    t = int(x["t_ilk"])
    r = Y[Y["t"] == t]
    if len(r) != 1 or not bool(r.iloc[0][f"aktif_{p}"]):
        raise KSHata(f"{kol}: ▲ satırı bulunamadı / aktif değil ({s})")
    r = r.iloc[0]
    sp, L = int(r[f"s_{p}"]), int(r[f"L_{p}"])
    w = YR.yr_haftalik(d)
    return {"sembol": s, "pazar": pz, "kol": kol, "esik": p, "t": t, "T": w.index[t], "s": sp, "pencere_bas": w.index[sp], "L": L,
            "donem_T_son": x["T_son"], "donem_aktif_hafta": int(x["aktif_hafta"]),
            "olcu": dict(_ks_pencere_olcu(w, sp, t), KS_Y=int(r[f"KS_{p}"]), YON_S_Y=float(r[f"YON_S_{p}"]), YUK_S_Y=float(r[f"YUK_S_{p}"]))}


# ============================================================ 4) KESME
def _ks_karar_tup(k: Optional[Dict[str, Any]]) -> Optional[Tuple[int, int]]:
    return None if k is None else (int(k["s"]), int(k["L"]))


def _ks_kesik_iki(g: pd.DataFrame, T: pd.Timestamp, t_bek: int) -> Dict[str, Any]:
    """T Cuma'sında fiziksel kesme; modül (A) ve bağımsız (B) son hafta kararları + haftalık bar eşitliği."""
    gk = BD.kes(g, T)
    if len(gk) and gk.index.max() > T:
        raise KSHata("kesme başarısız")
    wk = YR.yr_haftalik(gk)
    if wk.index[-1] != T or len(wk) != t_bek + 1:
        raise KSHata(f"kesik haftalık seri uyuşmuyor ({wk.index[-1].date()} / {len(wk)} != {t_bek + 1})")
    kA = YR.yr_karar(*[wk[c].to_numpy(float) for c in ("b", "Open", "Close", "High", "Low")], p_list=KS_ESIKLER)
    kB = BD.kesik_karar(BD.kes(g, T), T, list(KS_ESIKLER))
    wb = BD.haftalik(BD.gunluk_gecerli(BD.kes(g, T)))
    esit_bar = (len(wb) == len(wk) and bool((wb.index == wk.index).all())
                and all(np.allclose(wk[a].to_numpy(float), wb[b].to_numpy(float), rtol=1e-10, atol=0)
                        for a, b in (("Open", "O"), ("High", "H"), ("Low", "L"), ("Close", "C"))))
    return {"A": {p: _ks_karar_tup(kA[p]) for p in KS_ESIKLER}, "B": {p: _ks_karar_tup(kB[p]) for p in KS_ESIKLER}, "bar_esit": esit_bar}


def _ks_tam(Y: pd.DataFrame, t: int) -> Dict[float, Optional[Tuple[int, int]]]:
    r = Y[Y["t"] == t]
    if len(r) != 1:
        raise KSHata(f"tam koşuda t={t} satırı yok")
    r = r.iloc[0]
    return {p: ((int(r[f"s_{p}"]), int(r[f"L_{p}"])) if bool(r[f"aktif_{p}"]) else None) for p in KS_ESIKLER}


def ks_kesme() -> Dict[str, Any]:
    E = KS_E
    if not (os.path.exists(KS_KOS) and os.path.exists(KS_ANAHTAR)):
        raise KSHata("önce `kos`")
    K = pd.read_pickle(KS_KOS)
    if _ks_sha(KS_ANAHTAR) != K["sonuc"]["anahtar_sha256"]:
        raise KSHata("anahtar sha256 kos sonucuyla uyuşmuyor")
    A = json.load(open(KS_ANAHTAR, encoding="utf-8"))["sayfalar"]
    X = pd.read_pickle(KS_FIYAT)
    t0 = time.time()
    out: Dict[str, Any] = {"i": {"karar": 0, "fark_A": 0, "fark_B": 0, "bar_fark": 0, "kosul_fark": 0},
                           "ii": {"hisse": {}, "karar": 0, "fark_A": 0, "fark_B": 0},
                           "iii": {"karar": 0, "fark": 0}, "fark_ayrinti": []}

    def fark(bolum: str, s: str, T: pd.Timestamp, neden: str) -> None:
        out["fark_ayrinti"].append({"bolum": bolum, "sembol": s, "hafta": T.strftime("%Y-%m-%d"), "neden": neden})

    # (i) + (iii): 32 sayfa
    for p in A:
        s = p["sembol"]
        g = X["veri"][s]
        Y = K["R"][s]["Y"]
        w_idx = YR.yr_haftalik(g).index
        t = int(p["t"])
        T = w_idx[t]
        if T.strftime("%Y-%m-%d") != p["T"]:
            raise KSHata("anahtardaki T haftası veriyle uyuşmuyor")
        kontrol = [(t, "sayfa")]
        if p["kol"] in ("S", "G"):
            kontrol.append((t - 1, "onceki"))
        else:
            kontrol += [(t - j, f"R-{j}") for j in range(1, E["R_once"] + 1)]
        for tt, tur in kontrol:
            Tt = w_idx[tt]
            kk = _ks_kesik_iki(g, Tt, tt)
            tam = _ks_tam(Y, tt)
            out["i"]["karar"] += 2
            out["iii"]["karar"] += 2
            if not kk["bar_esit"]:
                out["i"]["bar_fark"] += 1
                fark("i-bar", s, Tt, "kesik haftalık bar A / B haftalama farklı")
            for q in KS_ESIKLER:
                if kk["A"][q] != tam[q]:
                    out["i"]["fark_A"] += 1
                    fark("i", s, Tt, f"eşik {q}: kesik {kk['A'][q]} != tam {tam[q]}")
                if kk["B"][q] != kk["A"][q]:
                    out["iii"]["fark"] += 1
                    out["i"]["fark_B"] += 1
                    fark("iii", s, Tt, f"eşik {q}: B {kk['B'][q]} != A {kk['A'][q]}")
            # koşul denetimi
            if tur == "sayfa" and p["kol"] in ("S", "G"):
                q = p["esik"]
                if kk["A"][q] != (int(p["s"]), int(p["L"])):
                    out["i"]["kosul_fark"] += 1
                    fark("i-kosul", s, Tt, f"sayfa penceresi {(p['s'], p['L'])} != kesik karar {kk['A'][q]}")
            elif tur == "onceki":
                q = p["esik"]
                if kk["A"][q] is not None or kk["B"][q] is not None:
                    out["i"]["kosul_fark"] += 1
                    fark("i-kosul", s, Tt, "▲'den önceki hafta kutu var")
            elif p["kol"] == "R":
                if any(kk[x][q] is not None for x in ("A", "B") for q in KS_ESIKLER):
                    out["i"]["kosul_fark"] += 1
                    fark("i-kosul", s, Tt, f"kontrol penceresinde ({tur}) kutu var")
        _ks_ilerleme(f"kesme i/iii sayfa {p['sayfa']} tamam")
    # (ii): tohumlu 8 hisse, bütün haftalar
    rng2 = random.Random(E["tohum"] + 1)
    U = K["sonuc"]["uygun"]
    sec = []
    for pz in ("BIST", "ABD"):
        sec += [(pz, s) for s in rng2.sample(sorted(U[pz]), E["kesme_rastgele_n"])]
    for pz, s in sec:
        g = X["veri"][s]
        Y = K["R"][s]["Y"]
        w_idx = YR.yr_haftalik(g).index
        n = 0
        for _, r in Y.iterrows():
            tt = int(r["t"])
            kk = _ks_kesik_iki(g, w_idx[tt], tt)
            tam = _ks_tam(Y, tt)
            for q in KS_ESIKLER:
                out["ii"]["karar"] += 1
                if kk["A"][q] != tam[q]:
                    out["ii"]["fark_A"] += 1
                    fark("ii", s, w_idx[tt], f"eşik {q}: kesik {kk['A'][q]} != tam {tam[q]}")
                if kk["B"][q] != kk["A"][q]:
                    out["ii"]["fark_B"] += 1
                    fark("ii-B", s, w_idx[tt], f"eşik {q}: B {kk['B'][q]} != A {kk['A'][q]}")
            n += 1
        out["ii"]["hisse"][pz] = out["ii"]["hisse"].get(pz, 0) + 1
        out["ii"].setdefault("hafta", 0)
        out["ii"]["hafta"] += n
        _ks_ilerleme(f"kesme ii {pz} {n} hafta ({time.time() - t0:.0f} sn)")
    gecti = (out["i"]["fark_A"] == 0 and out["i"]["bar_fark"] == 0 and out["i"]["kosul_fark"] == 0 and out["ii"]["fark_A"] == 0
             and out["iii"]["fark"] == 0)
    out["gecti"] = gecti
    out["anahtar_sha256"] = K["sonuc"]["anahtar_sha256"]
    out["sure_sn"] = round(time.time() - t0, 1)
    out["zaman"] = pd.Timestamp.now(tz="UTC").isoformat()
    _ks_json(KS_KESME, out)
    log_ks.info("kesme: i %s; ii %s; iii %s; GEÇTİ=%s (%.0f sn)", out["i"], {k: v for k, v in out["ii"].items() if k != "hisse"},
                out["iii"], gecti, out["sure_sn"])
    if not gecti:
        raise KSHata(f"kesme denetimi GEÇMEDİ: {len(out['fark_ayrinti'])} fark (ayrıntı {KS_KESME}); set üretilmez")
    return out


# ============================================================ 5) PDF
def _ks_sayi(v: float) -> str:
    if v >= 1000:
        return f"{v:,.0f}".replace(",", ".")
    if v >= 10:
        return f"{v:.0f}"
    if v >= 1:
        return f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def _ks_ytik(lo: float, hi: float) -> List[float]:
    out = []
    for e in range(int(np.floor(np.log10(lo))) - 1, int(np.ceil(np.log10(hi))) + 1):
        for m in (1, 2, 5):
            v = m * 10 ** e
            if lo <= v <= hi:
                out.append(v)
    if len(out) < 4:
        out = []
        for e in range(int(np.floor(np.log10(lo))) - 1, int(np.ceil(np.log10(hi))) + 1):
            for m in (1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2, 2.5, 3, 4, 5, 6, 7, 8, 9):
                v = m * 10 ** e
                if lo <= v <= hi:
                    out.append(v)
    while len(out) > 9:
        out = out[::2]
    return out


def ks_sayfa_veri(g: pd.DataFrame, T: pd.Timestamp, t: int) -> pd.DataFrame:
    """Sayfa verisi: ham günlük veri T Cuma'sında FİZİKSEL kesilir; haftalık seri yalnız kesik veriden. Son 104 geçerli hafta."""
    gk = BD.kes(g, T)
    wk = YR.yr_haftalik(gk)
    if wk.index[-1] != T or len(wk) != t + 1 or gk.index.max() > T:
        raise KSHata("sayfa verisi kesmesi uyuşmuyor")
    return wk.iloc[max(0, len(wk) - KS_E["goster_n"]):].copy()


def ks_sayfa_ciz(plt: Any, no: int, wk: pd.DataFrame, L: int) -> Any:
    from matplotlib.patches import Rectangle
    E = KS_E
    n = len(wk)
    c0 = float(wk["Close"].iloc[-1])
    O = wk["Open"].to_numpy(float) / c0 * 100
    H = wk["High"].to_numpy(float) / c0 * 100
    Lo = wk["Low"].to_numpy(float) / c0 * 100
    C = wk["Close"].to_numpy(float) / c0 * 100
    V = wk["Volume"].to_numpy(float)
    x = np.arange(n) - (n - 1)
    fig = plt.figure(figsize=E["sayfa_inc"])
    fig.text(0.5, 0.955, f"Sayfa {no}", ha="center", va="center", fontsize=22, fontweight="bold")
    ax = fig.add_axes([0.11, 0.36, 0.85, 0.54])
    axv = fig.add_axes([0.11, 0.27, 0.85, 0.07], sharex=ax)
    yesil, kirmizi = "#1b9e77", "#d95f02"
    for i in range(n):
        renk = yesil if C[i] >= O[i] else kirmizi
        ax.plot([x[i], x[i]], [Lo[i], H[i]], color=renk, lw=0.9, zorder=2)
        alt, ust = min(O[i], C[i]), max(O[i], C[i])
        if ust / alt < 1.0005:
            ax.plot([x[i] - 0.33, x[i] + 0.33], [alt, alt], color=renk, lw=1.1, zorder=3)
        else:
            ax.add_patch(Rectangle((x[i] - 0.33, alt), 0.66, ust - alt, facecolor=renk, edgecolor=renk, lw=0.6, zorder=3))
        axv.bar(x[i], V[i], width=0.7, color="#9a9a9a", lw=0)
    # çerçeve (üç kolda aynı biçim): pencere başı .. gösterilen hafta, gövde uçlarından
    k0 = n - L
    if k0 < 0:
        raise KSHata("pencere gösterilen 104 haftadan uzun")
    ust = float(np.maximum(O[k0:], C[k0:]).max())
    alt = float(np.minimum(O[k0:], C[k0:]).min())
    ax.add_patch(Rectangle((x[k0] - 0.5, alt), (x[-1] + 0.5) - (x[k0] - 0.5), ust - alt, facecolor="#1f4e9c", alpha=0.10,
                           edgecolor="none", zorder=1))
    ax.add_patch(Rectangle((x[k0] - 0.5, alt), (x[-1] + 0.5) - (x[k0] - 0.5), ust - alt, facecolor="none", edgecolor="#1f4e9c",
                           lw=1.8, zorder=4))
    ax.set_yscale("log")
    lo, hi = float(Lo.min()), float(H.max())
    pay = (hi / lo) ** 0.04
    ax.set_ylim(lo / pay, hi * pay)
    tk = _ks_ytik(lo / pay, hi * pay)
    ax.set_yticks(tk)
    ax.set_yticklabels([_ks_sayi(v) for v in tk], fontsize=10)
    ax.yaxis.set_minor_locator(__import__("matplotlib").ticker.NullLocator())
    sol = -(E["goster_n"] - 1) - 0.8
    sag = 0.5 + E["sag_bosluk"] * (E["goster_n"] + 1.3)
    ax.set_xlim(sol, sag)
    ax.grid(True, axis="y", color="#e3e3e3", lw=0.6, zorder=0)
    ax.tick_params(axis="x", labelbottom=False)
    ax.set_ylabel("fiyat (son hafta kapanışı = 100)", fontsize=10)
    axv.set_yticks([])
    axv.set_xticks(list(range(-100, 1, 20)))
    axv.set_xticklabels([str(v) if v != 0 else "0" for v in range(-100, 1, 20)], fontsize=10)
    axv.set_xlabel("hafta (0 = gösterilen hafta)", fontsize=10)
    axv.set_ylabel("hacim", fontsize=9)
    for a in (ax, axv):
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
    fig.text(0.5, 0.15, "✓  /  ✗", ha="center", va="center", fontsize=34)
    return fig


def ks_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=KS_E["sayfa_inc"])
    sat = [
        ("Küçük mum kutusu: kör onay seti", True),
        ("", False),
        ("32 sayfa; hepsi kural yazılırken bakılmamış yeni hisseler.", False),
        ("Hisse adı, pazar, tarih ve gerçek fiyat yok (son hafta kapanışı = 100).", False),
        ("Sonrası yok: her grafik kodun o hafta gördüğü kadar; sağ uç o hafta.", False),
        ("", False),
        ("Soru: Çerçevedeki bölge senin aradığın kutu mu?", True),
        ("İşaret: sayfa numarasına ✓ ya da ✗ (istersen tek kelime neden).", False),
        ("Çerçeve yanlış yerdeyse doğru yeri çiz.", False),
        ("Yalnız ✗ sayfalarını yazarsan, yazmadıkların ✓ sayılır.", False),
        ("Bazı sayfalarda çerçeve bilerek rastgele yere kondu.", False),
        ("", False),
        ("Tespit denemesi; getiri / isabet yok; karar senin.", True),
    ]
    y = 0.86
    for m, kalin in sat:
        fig.text(0.07, y, m, ha="left", va="top", fontsize=13 if kalin else 12, fontweight="bold" if kalin else "normal", wrap=True)
        y -= 0.055
    return fig


def ks_metin_tara(pdf: str) -> Dict[str, Any]:
    """PDF metni: havuzdaki semboller, tarih / yıl, ay adları, pazar adları, e-posta, dosya yolu."""
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", pdf, "-"], capture_output=True, timeout=120)
    if r.returncode != 0:
        raise KSHata(f"pdftotext: {r.stderr.decode(errors='ignore')[:200]}")
    metin = r.stdout.decode("utf-8", errors="ignore")
    havuz = ks_havuz()
    tum = set(havuz["BIST"]) | set(havuz["ABD"])
    tok = set(re.findall(r"[^\W_]+", metin))
    sembol = sorted(t for t in tok if t in tum)
    desen = {"yil": r"\b(19|20)\d{2}\b", "tarih": r"\d{1,4}[./-]\d{1,2}[./-]\d{1,4}", "eposta": r"[\w.+-]+@[\w-]+\.[\w.]+",
             "yol": r"(/home|/tmp|/content|\\Users|\.py\b|\.pkl\b|\.csv\b|\.json\b|scratchpad|claude)",
             "pazar": r"(?i)\b(BIST|ABD|NYSE|NASDAQ|Nasdaq|Borsa|İstanbul|Amerika|Türkiye|Turkey|USD|TL|TRY|\$|₺)\b",
             "ay": r"\b(Oca|Şub|Mar|Nis|May|Haz|Tem|Ağu|Eyl|Eki|Kas|Ara|Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık|Jan|Feb|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b"}
    bul = {k: sorted(set(m.group(0) for m in re.finditer(v, metin))) for k, v in desen.items()}
    temiz = not sembol and not any(bul.values())
    return {"temiz": temiz, "sembol_sayi": len(sembol), "bulgu_sayi": {k: len(v) for k, v in bul.items()},
            "karakter": len(metin), "_sembol": sembol, "_bulgu": bul}


def ks_levha(pdf: str) -> List[str]:
    from PIL import Image
    E = KS_E
    kl = os.path.join(KS_KOR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(KS_KOR):
        if f.startswith("kor_levha_") and f.endswith(".png"):
            os.remove(os.path.join(KS_KOR, f))
    # sayfa yüksekliği ~ 1200 px -> 2 x 2 levhanın uzun kenarı ~ 2400 px
    dpi = int(round(E["levha_uzun"] / 2 / E["sayfa_inc"][1]))
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", "2", "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise KSHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    if len(S) != 32:
        raise KSHata(f"levha: {len(S)} sayfa PNG (32 bekleniyor)")
    out = []
    for i in range(0, len(S), E["levha_n"]):
        im = [Image.open(x) for x in S[i:i + E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(KS_KOR, f"kor_levha_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def ks_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    if not os.path.exists(KS_KESME):
        raise KSHata("önce `kesme` (EXIT 0)")
    KZ = json.load(open(KS_KESME, encoding="utf-8"))
    if not KZ.get("gecti"):
        raise KSHata("kesme denetimi geçmemiş; PDF üretilmez")
    sha = _ks_sha(KS_ANAHTAR)
    if sha != KZ["anahtar_sha256"]:
        raise KSHata("anahtar kesme denetiminden sonra değişmiş")
    A = sorted(json.load(open(KS_ANAHTAR, encoding="utf-8"))["sayfalar"], key=lambda p: p["sayfa"])
    X = pd.read_pickle(KS_FIYAT)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    meta = {"sayfa": [], "gosterilen_hafta": []}
    gec = KS_PDF + ".yaziliyor.pdf"
    with PdfPages(gec, metadata={"Title": "Kör onay seti", "Author": "", "Subject": "", "Keywords": "", "Creator": "", "Producer": ""}) as pp:
        f = ks_kapak(plt)
        pp.savefig(f)
        plt.close(f)
        for p in A:
            g = X["veri"][p["sembol"]]
            T = pd.Timestamp(p["T"])
            wk = ks_sayfa_veri(g, T, int(p["t"]))
            if wk.index[-1] != T:
                raise KSHata("sayfa son haftası gösterilen hafta değil")
            f = ks_sayfa_ciz(plt, p["sayfa"], wk, int(p["L"]))
            pp.savefig(f)
            plt.close(f)
            meta["sayfa"].append(p["sayfa"])
            meta["gosterilen_hafta"].append(len(wk))
    os.replace(gec, KS_PDF)
    npg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", KS_PDF], capture_output=True, text=True).stdout).group(1))
    if npg != 33:
        raise KSHata(f"PDF {npg} sayfa (33 bekleniyor)")
    tar = ks_metin_tara(KS_PDF)
    lev = ks_levha(KS_PDF)
    meta.update({"pdf_sayfa": npg, "pdf_mb": round(os.path.getsize(KS_PDF) / 1e6, 2), "pdf_sha256": _ks_sha(KS_PDF), "tarama": tar,
                 "levha": [os.path.basename(x) for x in lev], "anahtar_sha256": sha, "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
                 "kisa_sayfa": int(sum(1 for n in meta["gosterilen_hafta"] if n < KS_E["goster_n"]))})
    _ks_json(KS_PDF_META, meta)
    if not tar["temiz"]:
        raise KSHata(f"PDF metin taraması TEMİZ DEĞİL: {tar['bulgu_sayi']} / sembol {tar['sembol_sayi']}")
    yasak = _ks_git_yasak_denetim()
    if yasak:
        raise KSHata(f"yasak dosyalar değişmiş: {yasak}")
    _ks_yaz(KS_RAPOR, ks_rapor(meta))
    log_ks.info("pdf: %d sayfa, %.2f MB, levha %d, tarama temiz", npg, meta["pdf_mb"], len(lev))
    return meta


# ============================================================ 6) RAPOR + BITTI
def ks_rapor(meta: Dict[str, Any]) -> str:
    K = pd.read_pickle(KS_KOS)["sonuc"]
    KZ = json.load(open(KS_KESME, encoding="utf-8"))
    oz = json.load(open(KS_INDIR, encoding="utf-8"))
    E = KS_E
    pz = ("BIST", "ABD")
    s = []
    s.append(f"# KÜÇÜK MUM KUTUSU - KÖR ONAY SETİ - seçim günlüğü ({KS_ETIKET})\n")
    s.append(f"Kod: arastirma_cikti/oneri/kucuk_mum_kor_set.py ({KS_SURUM}). İş tanımı: KUCUK_MUM_KOR_SET_IS_TANIMI_2026-12-06.md. "
             "Ön kayıt + kontrol: KUCUK_MUM_KOR_SET_KONTROL.md. Dedektör YK4 (kucuk_mum_yuruyen içe aktarıldı; değişmedi), eşikler 0,75 / 1,00.\n")
    s.append("TESPİT ONAYI işi: getiri / isabet / sonrası hesaplanmadı. Sayfa -> kol -> hisse eşlemesi yalnız anahtar dosyasında "
             "(KM_SCR/kor/anahtar_kor.json); bu raporda yalnız kol BAŞINA sayılar var.\n")
    s.append("## 1. Hisse seçimi\n")
    s.append(f"- Havuz: BIST {oz['havuz']['BIST']}, ABD {oz['havuz']['ABD']}. Dışlama kaynakları (ad sayısı): "
             + ", ".join(f"{k} {v}" for k, v in oz["dislama"]["kaynak_sayi"].items())
             + f"; birleşik {oz['dislama']['toplam']}; havuzda düşen BIST {oz['dislama']['havuzda']['BIST']}, ABD {oz['dislama']['havuzda']['ABD']}.")
    s.append(f"- Dışlama sonrası sıra (tohum {E['tohum']}): BIST {oz['dislama_sonrasi']['BIST']}, ABD {oz['dislama_sonrasi']['ABD']} "
             f"(EK beklentisi ~{KS_HAVUZ_BEKLENEN['BIST']} / ~{KS_HAVUZ_BEKLENEN['ABD']}; %10 içinde).")
    s.append("\nDışlama (c), EK'e göre (c1 = tam evren taşımayan csv, bütün semboller; c2 = tam evren taşıyan csv, yalnız üyelik işaretli "
             "satırlar). 'Ad' = havuzdaki ad sayısı (dosya başına; dosyalar arası örtüşme var):\n")
    s.append("| csv | Tür | Kullanılan sütun | Dışlanan ad |\n|---|---|---|---|")
    for f, v in sorted(oz["dislama"].get("csv", {}).items()):
        s.append(f"| {f} | {v['tur']} | {v['sutun']} | {v['ad']} |")
    s.append("")
    s.append(f"- Pazar başına hedef uygun hisse: {K['hedef']} (ek {'yapıldı' if K['hedef'] > E['hedef'] else 'gerekmedi'}).")
    s.append("\n| Pazar | Deneme | İndirme başarılı | Başarı payı | Uygun (>= 261 geçerli hafta, 2026-05-29'a kadar) |\n|---|---|---|---|---|")
    for p in pz:
        x = oz["pazar"][p]
        s.append(f"| {p} | {x['deneme']} | {x['basari']} | %{100 * x['basari_pay']:.1f} | {x['uygun']} |")
    s.append("\n## 2. Kutu dönemleri (uygun hisseler; ▲ = T_ilk)\n")
    s.append("| Pazar | SIKI (0,75) ▲ 2016-01-01 .. 2026-05-29 | GEVŞEK (1,00) aynı aralık | SIKI tümü | GEVŞEK tümü | SIKI dönemli hisse | GEVŞEK dönemli hisse |\n|---|---|---|---|---|---|---|")
    for p in pz:
        s.append(f"| {p} | {K['donem_aralik'][p]['0.75']} | {K['donem_aralik'][p]['1.0']} | {K['donem_tum'][p]['0.75']} | "
                 f"{K['donem_tum'][p]['1.0']} | {K['hisse_siki'][p]} | {K['hisse_gevsek'][p]} |")
    s.append(f"\nAday hisse sayıları (kol başına, pazar sırasıyla BIST / ABD): S {K['aday_sayi']['S_hisse']['BIST']} / {K['aday_sayi']['S_hisse']['ABD']}; "
             f"G {K['aday_sayi']['G_hisse']['BIST']} / {K['aday_sayi']['G_hisse']['ABD']}; R {K['aday_sayi']['R_hisse']['BIST']} / {K['aday_sayi']['R_hisse']['ABD']}.\n")
    s.append("## 3. Kollar (sayfa numarası verilmez)\n")
    s.append("| Kol | Sayfa | BIST | ABD |\n|---|---|---|---|")
    ad = {"S": "S (SIKI kutu, ▲ haftası)", "G": "G (yalnız GEVŞEK kutu, ▲ haftası)", "R": "R (kontrol: kutusuz rastgele pencere)"}
    for k in ("S", "G", "R"):
        s.append(f"| {ad[k]} | {K['kol_sayi'][k]} | {K['kol_pazar'][k]['BIST']} | {K['kol_pazar'][k]['ABD']} |")
    s.append(f"\nToplam 32 sayfa, tohumla karıştırıldı. Anahtar sha256: `{K['anahtar_sha256']}`\n")
    s.append("## 4. Kesme denetimi (`kesme`, EXIT 0)\n")
    i, ii, iii = KZ["i"], KZ["ii"], KZ["iii"]
    s.append(f"- (i) 32 sayfa: fiziksel kesik veriden karar = tam koşu kararı; {i['karar']} karar (sayfa haftası + kutu sayfalarında önceki "
             f"hafta + kontrol sayfalarında önceki 13 hafta; iki eşik): fark {i['fark_A']}; koşul ihlali {i['kosul_fark']}; kesik haftalık bar "
             f"modül / bağımsız haftalama farkı {i['bar_fark']}.")
    s.append(f"- (ii) tohumlu {sum(ii['hisse'].values())} uygun hisse (BIST {ii['hisse'].get('BIST', 0)}, ABD {ii['hisse'].get('ABD', 0)}), "
             f"bütün haftalar ({ii.get('hafta', 0)} hafta), iki eşik: {ii['karar']} karar, fark {ii['fark_A']} "
             f"(bilgi: bağımsız dedektör B ile fark {ii['fark_B']}).")
    s.append(f"- (iii) 32 sayfanın kararları bağımsız dedektör B ile (kucuk_mum_kesme_denetim.kesik_karar; dosya değişmedi): {iii['karar']} karar, fark {iii['fark']}.")
    s.append(f"- Sonuç: {'GEÇTİ' if KZ['gecti'] else 'GEÇMEDİ'} ({KZ['sure_sn']:.0f} sn).\n")
    s.append("## 5. PDF\n")
    tar = meta["tarama"]
    s.append(f"- arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_{KS_ETIKET}.pdf: {meta['pdf_sayfa']} sayfa (kapak + 32), {meta['pdf_mb']} MB; "
             f"sha256 `{meta['pdf_sha256']}`.")
    s.append(f"- Her sayfa tek panel: haftalık mum (log), gösterilen haftaya kadar son {E['goster_n']} geçerli hafta (veri o haftanın Cuma'sında "
             f"fiziksel kesik), hacim şeridi, çerçeve gövde uçlarından; üç kolda aynı biçim. 104 haftadan kısa geçmişli sayfa: {meta['kisa_sayfa']}.")
    s.append(f"- Metin taraması (pdftotext): havuz sembolü {tar['sembol_sayi']}; yıl {tar['bulgu_sayi']['yil']}, tarih {tar['bulgu_sayi']['tarih']}, "
             f"e-posta {tar['bulgu_sayi']['eposta']}, dosya yolu {tar['bulgu_sayi']['yol']}, pazar adı {tar['bulgu_sayi']['pazar']}, ay adı "
             f"{tar['bulgu_sayi']['ay']}: {'TEMİZ' if tar['temiz'] else 'TEMİZ DEĞİL'}.")
    s.append(f"- Levhalar: KM_SCR/kor/kor_levha_01..{len(meta['levha']):02d}.png (4 sayfa / levha).\n")
    s.append("## 6. Karar ölçütü (iş tanımı §5; Cemal işaretlemeden önce yazılı, değişmez)\n")
    s.append("- TESPİT GEÇERLİ (SIKI): S kolunda ✓ >= 13 / 16. AYIRT ETME: R kolunda ✓ > 4 / 8 ise set ÖLÇÜLEMEDİ. G kolu bilgi: ✓ >= 7 / 8 "
             "GEVŞEK düzey ayrıca sınanmaya aday. Yalnız ✗ yazılırsa yazılmayanlar ✓.\n")
    s.append("## 7. Sınırlar\n")
    s.append("- Düzeltilmiş fiyat (Adj Close) indirildiği günün çarpanlarını taşır (sonraki temettü / bölünme); fiziksel kesme bu çarpanı geri "
             "almaz. Oran ölçülerinde etkisi çok küçük, fiyat düzeyi sayfada gösterilmez (kucuk_mum_kesme_denetim C bölümüyle aynı sınır).")
    s.append("- Havuz bugünün listeleri (hayatta kalma yanlılığı); tespit onayında yön taşımaz.")
    s.append("- 32 sayfa küçük örneklemdir; sonuç 'bulgu' değil, kör onay ölçütüne (§6) göre okunur.\n")
    s.append("## KONTROL LİSTESİ\n")
    s.append("KUCUK_MUM_KOR_SET_KONTROL.md (K1-K14; `kos` başında IZ_KARNE.ik_kontrol_kapisi geçti). Satırlar:\n")
    for m in open(KS_KONTROL, encoding="utf-8").read().splitlines():
        if m.startswith("| K") or m.startswith("| Kod") or m.startswith("|---"):
            s.append(m)
    s.append("\n## HATA\n")
    if KS_HATA:
        for h in KS_HATA:
            s.append(f"- {h}")
    else:
        s.append("- (bu koşuda kodda kayıtlı hata yok; ajan raporundaki HATA listesine bakılır)")
    return "\n".join(s) + "\n"


def ks_bitti() -> str:
    K = pd.read_pickle(KS_KOS)["sonuc"]
    KZ = json.load(open(KS_KESME, encoding="utf-8"))
    M = json.load(open(KS_PDF_META, encoding="utf-8"))
    oz = json.load(open(KS_INDIR, encoding="utf-8"))
    s = [f"# BITTI_KOR ({KS_SURUM})", "",
         f"- Hisse: BIST deneme {oz['pazar']['BIST']['deneme']} / başarılı {oz['pazar']['BIST']['basari']} / uygun {oz['pazar']['BIST']['uygun']}; "
         f"ABD deneme {oz['pazar']['ABD']['deneme']} / başarılı {oz['pazar']['ABD']['basari']} / uygun {oz['pazar']['ABD']['uygun']}.",
         f"- SIKI dönem (▲ aralıkta): BIST {K['donem_aralik']['BIST']['0.75']}, ABD {K['donem_aralik']['ABD']['0.75']}; "
         f"GEVŞEK: BIST {K['donem_aralik']['BIST']['1.0']}, ABD {K['donem_aralik']['ABD']['1.0']}.",
         f"- Kol başına sayfa: S {K['kol_sayi']['S']}, G {K['kol_sayi']['G']}, R {K['kol_sayi']['R']} (32; karışık).",
         f"- Kesme: (i) {KZ['i']['karar']} karar fark {KZ['i']['fark_A']}, koşul {KZ['i']['kosul_fark']}, bar {KZ['i']['bar_fark']}; "
         f"(ii) {KZ['ii']['karar']} karar fark {KZ['ii']['fark_A']} (B {KZ['ii']['fark_B']}); (iii) {KZ['iii']['karar']} karar fark {KZ['iii']['fark']}; "
         f"{'GEÇTİ' if KZ['gecti'] else 'GEÇMEDİ'}.",
         f"- PDF: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_{KS_ETIKET}.pdf ({M['pdf_sayfa']} sayfa, {M['pdf_mb']} MB); metin taraması "
         f"{'TEMİZ' if M['tarama']['temiz'] else 'TEMİZ DEĞİL'}.",
         f"- Levha: {len(M['levha'])} (KM_SCR/kor/kor_levha_NN.png).",
         f"- Anahtar sha256: {K['anahtar_sha256']} (KM_SCR/kor/anahtar_kor.json; eşleme yalnız orada).",
         f"- Rapor: arastirma_cikti/oneri/KUCUK_MUM_KOR_SET_{KS_ETIKET}.md; kontrol: KUCUK_MUM_KOR_SET_KONTROL.md.",
         "- Getiri / isabet / sonrası hesaplanmadı."]
    return "\n".join(s) + "\n"


# ---------------------------------------------------------------- çakışma kapısı
def _cakisma_kontrol_ks(_once=_CK_ONCE_KS, _dosya="kucuk_mum_kor_set.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals()
    kayit = g.setdefault("_CK_KAYIT_KS", {})
    atla = ("_CK_ONCE_KS", "_CK_KAYIT_KS", "_cakisma_kontrol_ks", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "time", "random", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "YR", "BD", "KMH", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_ks()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=KS_SURUM)
    ap.add_argument("komut", choices=["indir", "kos", "kesme", "pdf"])
    ap.add_argument("--hedef", type=int, default=KS_E["hedef"], help="indir: pazar başına uygun hisse hedefi (20; ek 30)")
    a = ap.parse_args()
    try:
        if a.komut == "indir":
            ks_indir(a.hedef)
        elif a.komut == "kos":
            ks_kos()
        elif a.komut == "kesme":
            ks_kesme()
        else:
            ks_pdf()
            _ks_yaz(KS_BITTI, ks_bitti())
    except Exception as ex:
        log_ks.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        sys.exit(1)
