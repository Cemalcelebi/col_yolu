# -*- coding: utf-8 -*-
"""
kucuk_mum_bant.py - KÜÇÜK MUM "AYNI KUTU YÜKSEKLİĞİNDE ÇOK MUM + EN AZ 5 KÜÇÜK MUM" (BANT) ÇALIŞMA ÖRNEĞİ - 6 Aralık 2026 gece

İş tanımı (ön kayıt, commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_BANT_ORNEK_IS_TANIMI_2026-12-06.md (6c4e3a7)
Kutu YÜKSEKLİKTEN kurulur: karar haftasında biten, gövdeden yüksekliği <= 2,50 x S_t olan EN UZUN son n geçerli hafta (n <= 52); küçük mum =
b <= bandın öncesindeki 104 haftanın b'lerinin 25. yüzdeliği; BÖLGE = n >= 10 VE K >= 5. Kör set 1'in 32 kesik sayfasında koşulur, eski kutunun
yanına çizilir (çalışma örneği; onay seti DEĞİL). Kutudan sonraki fiyat okunmaz ve gösterilmez; getiri / isabet yok.

Komutlar (KM_SCR=<scratchpad>/oneri_bant zorunlu; çıktılar KM_SCR/bant/; oneri_kor yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_bant.py test   yapay dört kurgu + kesme (beklenti tutmazsa EXIT 1, koşu yok)
  python arastirma_cikti/oneri/kucuk_mum_bant.py kos    32 sayfa + kesme denetimi (b) + csv + rapor (test geçmeden ve kod değişmişse koşmaz)
  python arastirma_cikti/oneri/kucuk_mum_bant.py pdf    çalışma PDF'i + levhalar (kos sonrası)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

_CK_ONCE_BT = {k: id(v) for k, v in globals().items()}

try:
    _BT_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _BT_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_bant.py"))
BT_KLASOR = os.path.dirname(_BT_DOSYA)
BT_KOK = os.path.dirname(os.path.dirname(BT_KLASOR))
for _p in (BT_KOK, BT_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
BT_SCR = os.environ.get("KM_SCR", "").strip()
if not BT_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_bant)")
BT_SCR = os.path.abspath(BT_SCR)
if os.path.basename(os.path.normpath(BT_SCR)) != "oneri_bant":
    raise RuntimeError("KM_SCR oneri_bant olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = BT_SCR
_BT_UST = os.path.dirname(BT_SCR)

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur; sayfa görünümü: ks_sayfa_veri, _ks_ytik, _ks_sayi, KS_E)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur)
import kucuk_mum_kor_betim as KB          # noqa: E402  (yalnız okunur; kb_veri, kb_etiket, kb_kesik_w)

BT_KOR_KOK = os.path.join(_BT_UST, "oneri_kor", "kor")
KS.KS_FIYAT = os.path.join(BT_KOR_KOK, "fiyat_kor.pkl")
KS.KS_KOS = os.path.join(BT_KOR_KOK, "kos_sonuc.pkl")
KS.KS_ANAHTAR = os.path.join(BT_KOR_KOK, "anahtar_kor.json")
BT_DUZEN_CSV = os.path.join(BT_KLASOR, "kucuk_mum_duzen_betim_2026-12-06.csv")    # levha sıra -> sayfa (D1 artan)

BT_SURUM = "kucuk_mum_bant 1.0 (2026-12-06)"
BT_ETIKET = "2026-12-06"
BT_DIR = os.path.join(BT_SCR, "bant")
os.makedirs(BT_DIR, exist_ok=True)
BT_RAPOR = os.path.join(BT_KLASOR, f"KUCUK_MUM_BANT_ORNEK_{BT_ETIKET}.md")
BT_CSV = os.path.join(BT_KLASOR, f"kucuk_mum_bant_ornek_{BT_ETIKET}.csv")
BT_PDF = os.path.join(BT_KLASOR, f"KUCUK_MUM_BANT_ORNEK_{BT_ETIKET}.pdf")
BT_TEST = os.path.join(BT_DIR, "bant_test.json")
BT_SONUC = os.path.join(BT_DIR, "bant_sonuc.json")
BT_PDF_META = os.path.join(BT_DIR, "bant_pdf_meta.json")
BT_GUNLUK = os.path.join(BT_DIR, "komut_gunlugu_bant.json")
BT_BITTI = os.path.join(BT_DIR, "BITTI_BANT.md")
BT_E: Dict[str, Any] = {"S_n": 156, "S_min": 52, "n_max": 52, "yuk_k": 2.50, "ref_n": 104, "ref_min": 52, "ref_q": 25,
                        "bolge_n": 10, "bolge_K": 5, "konum_n": 104, "pdf_max": 12, "levha_n": 6, "cemal_sira": (1, 4, 27),
                        "sent_tohum": 1, "kesme_tohum": 20261214, "kesme_ek": 10}
BT_YASAK = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/kucuk_mum_kor_set2.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_set3.py", "arastirma_cikti/oneri/kucuk_mum_kor_betim.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_secki.py", "arastirma_cikti/oneri/kucuk_mum_iki_gorunum.py",
                          "arastirma_cikti/oneri/kucuk_mum_duzen_betim.py", "arastirma_cikti/oneri/kucuk_mum_kenar_betim.py",
                          "arastirma_cikti/oneri/kucuk_mum_piksel_betim.py", "arastirma_cikti/oneri/kucuk_mum_yuruyen.py",
                          "arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py", "arastirma_cikti/oneri/kucuk_mum_ornekler.json",
                          "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json"]
BT_HATA: List[str] = [
    "(ön kayıt kurgusu; bulan: yapay test, ilk `test` EXIT 1) asıl §4.1'de geçmiş bölgeyle aynı seviyedeydi (bant geçmişe taşıyıp n = 52), "
    "b = REF_Q25 eşitliği bütün mumları küçük saydı ve (iv) inişi 2,50 x S'ye sığıyordu (n = 12); beklentilerin 5 / 10'u tutmadı. EK 1 (f2aec22) "
    "kör etiketlere ve gerçek veriye bakılmadan yalnız kurguyu düzeltti; BANT tanımı (bt_bant) değişmedi.",
    "(alt ajan; kod; TEKRAR EDEN HATA: aynı tür kenar betiminde de yapıldı) ilk `kos` EXIT 1: alt çizgiyle başlayan '_r' sütunu itertuples'ta "
    "yeniden adlandırıldı (AttributeError); sözlük zip ile kuruldu, `test` + `kos` yeniden koşuldu; ilk koşu çıktı yazmadan durdu. DERS: "
    "DataFrame satır gezmede alt çizgili sütun adı kullanılmaz.",
]
BT_NOT: List[str] = []
BT_ONERI: List[str] = [
    "BANT tanımında bandı öncesinden AYIRAN şart yok: bant, karar haftasından geriye 'sığan en uzun' dizidir; öncesi de aynı yükseklikteyse "
    "taşar (yapay testteki ilk kusur). Cemal'in 'kenarından bariz ayrılan' sözü (kenar betimi) bu tanımda yok; bandın hemen öncesindeki "
    "mumun / haftaların banttan taşması (ör. öncesindeki 4 haftanın gövde yüksekliği > 2,50 x S) ayrı bilgi sütunu olarak yeni ön kayıtla eklenebilir.",
    "Bant karar haftasında BİTMEK zorunda (son n hafta): Cemal'in çizdiği bölge karar haftasından önce bitmişse (bölge + kırılım) bu tanım onu "
    "göremez; 'sağ ucu serbest bant' ayrı ön kayıt ister.",
    "Küçük mum eşiği 'b <= REF_Q25' eşitliği içerir; fiyat adımı kaba hissede aynı b değerleri sık tekrarlanır (eşitlik payı ayrı sayı olarak "
    "raporlanabilir).",
    "Kör set ✗ sayfalarının 18 / 27'si de BÖLGE = evet (SIKI kolun 15 / 16'sı): n >= 10 ve K >= 5 bu sayfalarda ayırıcı değil; Cemal'in "
    "işaretlerinden sonra ORAN / Z sıralaması ya da kenardan ayrılma ile birlikte bakılmalı (eşik oynatılmadı).",
]

log_bt = logging.getLogger("kucuk_mum_bant")
if not log_bt.handlers:
    log_bt.setLevel(logging.INFO)
    log_bt.propagate = False
    _fmt_bt = logging.Formatter("%(asctime)s %(levelname)s bant: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(BT_DIR, "bant.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_bt)
        log_bt.addHandler(_h)


class BTHata(RuntimeError):
    pass


def _bt_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _bt_ser(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): _bt_ser(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_bt_ser(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, pd.Timestamp):
        return str(x.date())
    return x


def _bt_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(_bt_ser(veri), f, ensure_ascii=False, indent=1)
    os.replace(gec, yol)


def _bt_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(BT_GUNLUK, encoding="utf-8")) if os.path.exists(BT_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:800]})
    _bt_json(BT_GUNLUK, G)


def _bt_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + BT_YASAK, cwd=BT_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=BT_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return deg


# ============================================================ 1) BANT (ön kayıt §3; yalnız [0 .. t])
def bt_bant(w: pd.DataFrame, t: int, _sizinti_ek: int = 0) -> Dict[str, Any]:
    """w haftalık seri, t karar satırı (dahil). Yalnız w.iloc[:t + 1] okunur. _sizinti_ek > 0 yalnız kesme testinin BİLEREK SIZINTILI kopyası
    içindir (S_t'yi t + _sizinti_ek'e kadar hesaplar); üretimde 0."""
    E = BT_E
    ww = w.iloc[:t + 1 + _sizinti_ek]
    O, H, Lo, C = (ww[c].to_numpy(float) for c in ("Open", "High", "Low", "Close"))
    V = ww["Volume"].to_numpy(float)
    gec = (V > 0) & (H > Lo)
    gi_s = np.where(gec)[0]                                    # S_t için (sızıntılı kopyada t sonrası dahil)
    gi = gi_s[gi_s <= t]                                       # üretim: t dahil, t sonrası yok
    b = (H - Lo) / C
    out: Dict[str, Any] = {"n": 0, "K": float("nan"), "ORAN": float("nan"), "Z": float("nan"), "BOLGE": False, "S_t": float("nan"),
                           "REF_Q25": float("nan"), "bas": None, "son": None, "ust": float("nan"), "alt": float("nan"), "kucuk_ix": [],
                           "GOVDE_YUK_S": float("nan"), "NET_S": float("nan"), "KONUM": float("nan"), "durum": "ok"}
    if not len(gi):
        out["durum"] = "geçerli hafta yok"
        return out
    out["son"] = int(gi[-1])
    sref = gi_s[-E["S_n"]:] if _sizinti_ek else gi[-E["S_n"]:]
    if len(sref) < E["S_min"]:
        out["durum"] = f"S_t tanımsız ({len(sref)} < {E['S_min']})"
        return out
    S = float(np.median(b[sref]))
    out["S_t"] = S
    gu, ga = np.maximum(O, C), np.minimum(O, C)
    en = 0
    for n in range(1, min(E["n_max"], len(gi)) + 1):
        ix = gi[-n:]
        yuk = (gu[ix].max() - ga[ix].min()) / float(np.median(C[ix]))
        if yuk <= E["yuk_k"] * S:
            en = n
    out["n"] = en
    if en == 0:
        out["durum"] = "bant yok (tek mumun gövdesi bile > 2,50 x S_t)"
        return out
    ix = gi[-en:]
    out.update({"bas": int(ix[0]), "ust": float(gu[ix].max()), "alt": float(ga[ix].min())})
    out["GOVDE_YUK_S"] = float((gu[ix].max() - ga[ix].min()) / np.median(C[ix]) / S)
    out["NET_S"] = float(np.log(C[ix[-1]] / O[ix[0]]) / S)
    kn = gi[gi <= t][-E["konum_n"]:]
    hi, lo = float(H[kn].max()), float(Lo[kn].min())
    out["KONUM"] = float(((out["ust"] + out["alt"]) / 2 - lo) / (hi - lo)) if hi > lo else float("nan")
    once = gi[gi < ix[0]][-E["ref_n"]:]
    if len(once) < E["ref_min"]:
        out["durum"] = f"REF_Q25 tanımsız (bant öncesi {len(once)} < {E['ref_min']})"
        return out
    q = float(np.percentile(b[once], E["ref_q"]))
    out["REF_Q25"] = q
    kmask = b[ix] <= q
    K = int(kmask.sum())
    out.update({"K": K, "ORAN": K / en, "Z": float((K - 0.25 * en) / np.sqrt(en * 0.25 * 0.75)), "kucuk_ix": [int(x) for x in ix[kmask]],
                "BOLGE": bool(en >= E["bolge_n"] and K >= E["bolge_K"])})
    return out


def _bt_ayni(a: Dict[str, Any], c: Dict[str, Any]) -> bool:
    for k in ("n", "K", "BOLGE", "S_t", "REF_Q25", "bas", "son", "ust", "alt", "kucuk_ix"):
        x, y = a[k], c[k]
        if isinstance(x, float) or isinstance(y, float):
            if not ((not np.isfinite(x) and not np.isfinite(y)) or abs(float(x) - float(y)) <= 1e-12 * max(1.0, abs(float(x)))):
                return False
        elif x != y:
            return False
    return True


# ============================================================ 2) yapay test (§4.1)
def _bt_hafta(mid: np.ndarray, b: np.ndarray, govde: np.ndarray) -> pd.DataFrame:
    """Gövde ortası mid, gövde yüksekliği govde (fiyat birimi; O < C), mum boyu b x C (H / L gövdenin iki yanına eşit taşar)."""
    O = mid - govde / 2; C = mid + govde / 2
    a = b * C
    taş = np.maximum(0.0, (a - govde) / 2)
    H = C + taş; Lo = O - taş
    idx = pd.date_range("2016-01-01", periods=len(mid), freq="W-FRI")
    return pd.DataFrame({"Open": O, "High": H, "Low": Lo, "Close": C, "Volume": 1.0}, index=idx)


def _bt_hafta_ek1(mid: np.ndarray, b: np.ndarray) -> pd.DataFrame:
    """EK 1 kurgusu: gövde 2 puan (O = orta + 1, C = orta - 1); fitil gövdenin iki yanına eşit, (H - L) / C = b; b x C < 2 ise H / L = gövde uçları."""
    O = mid + 1.0; C = mid - 1.0
    a = b * C
    tas = np.where(a >= 2.0, (a - 2.0) / 2, 0.0)
    H = O + tas; Lo = C - tas
    idx = pd.date_range("2016-01-01", periods=len(mid), freq="W-FRI")
    return pd.DataFrame({"Open": O, "High": H, "Low": Lo, "Close": C, "Volume": 1.0}, index=idx)


def bt_sent_kur() -> Dict[str, pd.DataFrame]:
    """EK 1 (f2aec22) §4.1 kurguları: ortak ön ek = 132 hafta gövde ortası 300, b = 0,06 (1 + u), u ~ U[-0,10; +0,10] (default_rng(1));
    sonra 4 geçiş haftası (250, 200, 150, 120; b = 0,06); ardından kurgunun kendi haftaları."""
    rng = np.random.default_rng(BT_E["sent_tohum"])
    on_m = np.r_[np.full(132, 300.0), [250.0, 200.0, 150.0, 120.0]]
    on_b = np.r_[0.06 * (1 + rng.uniform(-0.10, 0.10, 132)), np.full(4, 0.06)]
    K: Dict[str, pd.DataFrame] = {}
    b_i = np.full(20, 0.07); b_i[[2, 4, 7, 9, 12, 14, 17, 19]] = 0.02          # küçükler 3., 5., 8., 10., 13., 15., 18., 20. hafta
    K["i_duz_taban"] = _bt_hafta_ek1(np.r_[on_m, np.full(20, 100.0)], np.r_[on_b, b_i])
    K["ii_kisa_basamak"] = _bt_hafta_ek1(np.r_[on_m, np.arange(100.0, 83.0, -2.0)], np.r_[on_b, np.full(9, 0.06)])
    K["iii_kucuksuz_bant"] = _bt_hafta_ek1(np.r_[on_m, np.full(20, 100.0)], np.r_[on_b, np.full(20, 0.07)])
    b4 = np.full(6, 0.02); b4[2] = 0.07                                         # 3. hafta 0,07
    K["iv_kisa_bant"] = _bt_hafta_ek1(np.r_[on_m, np.full(6, 100.0)], np.r_[on_b, b4])
    return K


def bt_sentetik() -> Dict[str, Any]:
    E = BT_E
    K = bt_sent_kur()
    R = {k: bt_bant(w, len(w) - 1) for k, w in K.items()}
    r1, r2, r3, r4 = R["i_duz_taban"], R["ii_kisa_basamak"], R["iii_kucuksuz_bant"], R["iv_kisa_bant"]
    B = [
        {"madde": "(i) n = 20", "olculen": r1["n"], "gecti": r1["n"] == 20},
        {"madde": "(i) REF_Q25 0,054 - 0,066", "olculen": r1["REF_Q25"], "gecti": 0.054 <= r1["REF_Q25"] <= 0.066},
        {"madde": "(i) K = 8", "olculen": r1["K"], "gecti": r1["K"] == 8},
        {"madde": "(i) BÖLGE = evet", "olculen": r1["BOLGE"], "gecti": r1["BOLGE"] is True},
        {"madde": "(ii) n < 10", "olculen": r2["n"], "gecti": r2["n"] < 10},
        {"madde": "(ii) BÖLGE = hayır", "olculen": r2["BOLGE"], "gecti": r2["BOLGE"] is False},
        {"madde": "(iii) n = 20", "olculen": r3["n"], "gecti": r3["n"] == 20},
        {"madde": "(iii) K = 0", "olculen": r3["K"], "gecti": r3["K"] == 0},
        {"madde": "(iii) BÖLGE = hayır", "olculen": r3["BOLGE"], "gecti": r3["BOLGE"] is False},
        {"madde": "(iv) n = 6", "olculen": r4["n"], "gecti": r4["n"] == 6},
        {"madde": "(iv) K = 5", "olculen": r4["K"], "gecti": r4["K"] == 5},
        {"madde": "(iv) BÖLGE = hayır", "olculen": r4["BOLGE"], "gecti": r4["BOLGE"] is False},
        {"madde": "her kurguda S_t 0,054 - 0,066", "olculen": {k: R[k]["S_t"] for k in R}, "gecti": all(0.054 <= R[k]["S_t"] <= 0.066 for k in R)},
    ]
    # kesme: t'den sonra 10 rastgele bar; üretim işlevi aynı sonucu vermeli; sızıntılı kopyada en az bir kurguda fark
    rng = np.random.default_rng(E["kesme_tohum"])
    kes, siz = {}, {}
    for k, w in K.items():
        t = len(w) - 1
        son = float(w["Close"].iloc[-1])
        m = son * np.exp(np.cumsum(rng.normal(0, 0.08, E["kesme_ek"])))
        ek = _bt_hafta(m, rng.uniform(0.10, 0.40, E["kesme_ek"]), m * rng.uniform(0.02, 0.10, E["kesme_ek"]))
        ek.index = pd.date_range(w.index[-1] + pd.Timedelta(days=7), periods=E["kesme_ek"], freq="W-FRI")
        wu = pd.concat([w, ek])
        kes[k] = _bt_ayni(R[k], bt_bant(wu, t))
        siz[k] = not _bt_ayni(R[k], bt_bant(wu, t, _sizinti_ek=E["kesme_ek"]))
    B.append({"madde": "kesme: t sonrası 10 bar eklenince dört kurguda sonuç aynı", "olculen": kes, "gecti": all(kes.values())})
    B.append({"madde": "kesme: bilerek sızıntılı kopyada en az bir kurguda fark", "olculen": siz, "gecti": any(siz.values())})
    ozet = {k: {x: R[k][x] for x in ("n", "K", "BOLGE", "S_t", "REF_Q25", "GOVDE_YUK_S", "durum")} for k in R}
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": BT_SURUM, "kod_sha256": _bt_sha(_BT_DOSYA), "olcu": ozet,
             "beklenti": [{"madde": b["madde"], "olculen": b["olculen"], "gecti": bool(b["gecti"])} for b in B],
             "gecti": all(bool(b["gecti"]) for b in B)}
    _bt_json(BT_TEST, sonuc)
    return sonuc


# ============================================================ 3) kör set 1 koşusu (§4.2) + kesme denetimi (b)
def _bt_cemal_sira() -> Dict[int, int]:
    Dz = pd.read_csv(BT_DUZEN_CSV)
    Dz = Dz[np.isfinite(Dz["D1_HIZA_DOGRU"])].sort_values("D1_HIZA_DOGRU")      # düzen levhasıyla aynı sıralama
    return {s: int(Dz["sayfa"].iloc[s - 1]) for s in BT_E["cemal_sira"]}


def bt_kor() -> Dict[str, Any]:
    X, K, A = KB.kb_veri()
    cem, _goz = KB.kb_etiket()
    rows, kes_fark = [], []
    for p in sorted(A, key=lambda x: x["sayfa"]):
        sy = int(p["sayfa"]); T = pd.Timestamp(p["T"]); t = int(p["t"])
        d = X["veri"][p["sembol"]]
        wk = KB.kb_kesik_w(d, T, t)                              # T'de fiziksel kesik
        r = bt_bant(wk, t)
        wt = YR.yr_haftalik(d)                                   # kesme denetimi (b): t sonrası eklenmiş seri; işlev yalnız [: t + 1] okur
        if wt.index[t] != wk.index[t]:
            raise BTHata(f"s.{sy}: tam seride t haftası farklı")
        r2 = bt_bant(wt, t)
        if not _bt_ayni(r, r2):
            kes_fark.append(sy)
        rows.append({"sayfa": sy, "kol": p["kol"], "cemal": cem[sy], "L_eski": int(p["L"]), "n": r["n"], "K": r["K"], "ORAN": r["ORAN"],
                     "Z": r["Z"], "BOLGE": r["BOLGE"], "S_t": r["S_t"], "REF_Q25": r["REF_Q25"], "GOVDE_YUK_S": r["GOVDE_YUK_S"],
                     "NET_S": r["NET_S"], "KONUM": r["KONUM"], "durum": r["durum"], "_r": r})
    D = pd.DataFrame(rows)
    return {"D": D, "kes_fark": kes_fark, "X": X, "A": {int(p["sayfa"]): p for p in A}}


def bt_kos() -> Dict[str, Any]:
    if not os.path.exists(BT_TEST):
        raise BTHata("önce `test`")
    T = json.load(open(BT_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha256") != _bt_sha(_BT_DOSYA):
        raise BTHata("yapay test geçmemiş ya da kod testten sonra değişmiş (yeniden `test`)")
    R = bt_kor()
    D = R["D"]
    if len(D) != 32 or sorted(D.loc[D["cemal"] == "✓", "sayfa"]) != [2, 9, 13, 16, 19]:
        raise BTHata("kör set 32 sayfa / ✓ 2, 9, 13, 16, 19 değil")
    cs = _bt_cemal_sira()
    oz = {"bolge_tik": int(D.loc[D["cemal"] == "✓", "BOLGE"].sum()), "bolge_x": int(D.loc[D["cemal"] == "✗", "BOLGE"].sum()),
          "bolge_kol": {k: int(g["BOLGE"].sum()) for k, g in D.groupby("kol")}, "kol_n": {k: int(len(g)) for k, g in D.groupby("kol")},
          "tik": D.loc[D["cemal"] == "✓", ["sayfa", "n", "K", "BOLGE"]].to_dict("records"),
          "cemal_hucre": [{"sira": s, "sayfa": sy, **D.loc[D["sayfa"] == sy, ["n", "K", "BOLGE", "L_eski"]].iloc[0].to_dict()} for s, sy in cs.items()],
          "kesme_b_fark": R["kes_fark"]}
    if R["kes_fark"]:
        raise BTHata(f"kesme denetimi (b) fark: sayfa {R['kes_fark']}")
    cols = ["sayfa", "kol", "cemal", "L_eski", "n", "K", "ORAN", "Z", "BOLGE", "S_t", "REF_Q25", "GOVDE_YUK_S", "NET_S", "KONUM", "durum"]
    D[cols].to_csv(BT_CSV, index=False)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": BT_SURUM, "kod_sha256": _bt_sha(_BT_DOSYA), "ozet": oz,
             "satir": D[cols].to_dict("records"), "bant": {int(sy): rr for sy, rr in zip(D["sayfa"], D["_r"])}, "test": T}
    _bt_json(BT_SONUC, sonuc)
    bt_rapor(sonuc)
    yasak = _bt_git_yasak()
    if yasak:
        raise BTHata(f"yasak / commit'li dosyalar değişmiş: {yasak}")
    log_bt.info("kos: BÖLGE ✓ %d / 5, ✗ %d / 27; Cemal hücreleri %s", oz["bolge_tik"], oz["bolge_x"], oz["cemal_hucre"])
    return sonuc


# ============================================================ 4) PDF + levhalar (§4.4)
def _bt_sayfa_ciz(plt: Any, k: int, wk: pd.DataFrame, L_eski: int, r: Dict[str, Any], t: int) -> Any:
    """kör set 1 sayfasıyla AYNI görünüm (ks_sayfa_ciz'in eksen / ölçek / aralık ayarları; son 104 hafta; log eksen; son hafta kapanışı = 100).
    Eski kutu ince kesik mavi, yeni bant kalın turuncu (BÖLGE yoksa kesik), bant içindeki küçük mumların altında nokta."""
    from matplotlib.patches import Rectangle
    E = KS.KS_E
    ilk = len(wk) - min(len(wk), E["goster_n"])                 # gösterilen ilk satır (tam seri konumu = t - n_goster + 1 ... t)
    g = wk.iloc[ilk:]
    n = len(g)
    c0 = float(g["Close"].iloc[-1])
    O, H, Lo, C = (g[c].to_numpy(float) / c0 * 100 for c in ("Open", "High", "Low", "Close"))
    V = g["Volume"].to_numpy(float)
    x = np.arange(n) - (n - 1)
    fig = plt.figure(figsize=E["sayfa_inc"])
    if r["BOLGE"]:
        bas = f"Sayfa {k} · yeni kutu: {r['n']} mum, {r['K']} küçük"
    else:
        Kt = r["K"] if np.isfinite(r["K"]) else "-"
        bas = f"Sayfa {k} · yeni kural: bölge yok ({r['n']} mum, {Kt} küçük)"
    fig.text(0.5, 0.955, bas, ha="center", va="center", fontsize=17, fontweight="bold")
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
    # eski kod kutusu (kör set sayfasındaki çerçeve: pencere başı .. son hafta, gövde uçlarından): ince kesik mavi
    k0 = n - L_eski
    if k0 < 0:
        raise BTHata("eski kutu gösterilen haftalardan uzun")
    eu = float(np.maximum(O[k0:], C[k0:]).max()); ea = float(np.minimum(O[k0:], C[k0:]).min())
    ax.add_patch(Rectangle((x[k0] - 0.5, ea), (x[-1] + 0.5) - (x[k0] - 0.5), eu - ea, facecolor="none", edgecolor="#1f4e9c", lw=1.0,
                           ls=(0, (4, 3)), zorder=5))
    # yeni BANT kutusu: kalın turuncu (BÖLGE yoksa kesik)
    if r["n"] > 0 and r["bas"] is not None:
        b0 = r["bas"] - ilk
        if b0 < 0:
            raise BTHata("bant gösterilen haftalardan uzun")
        bu, ba = r["ust"] / c0 * 100, r["alt"] / c0 * 100
        x1 = (r["son"] - ilk) - (n - 1)
        ax.add_patch(Rectangle((x[b0] - 0.5, ba), (x1 + 0.5) - (x[b0] - 0.5), bu - ba, facecolor="none", edgecolor="#f28e00", lw=2.8,
                               ls="-" if r["BOLGE"] else (0, (6, 4)), zorder=6))
        lo_all = float(Lo.min())
        for j in r["kucuk_ix"]:
            jj = j - ilk
            ax.plot([x[jj]], [Lo[jj] * 0.985], marker="o", ms=3.2, color="#f28e00", zorder=7, clip_on=False)
        _ = lo_all
    ax.set_yscale("log")                                         # eksen ks_sayfa_ciz ile birebir (alt sınır Lo.min; noktalar eksen dışına taşabilir)
    lo, hi = float(Lo.min()), float(H.max())
    pay = (hi / lo) ** 0.04
    ax.set_ylim(lo / pay, hi * pay)
    tk = KS._ks_ytik(lo / pay, hi * pay)
    ax.set_yticks(tk)
    ax.set_yticklabels([KS._ks_sayi(v) for v in tk], fontsize=10)
    ax.yaxis.set_minor_locator(__import__("matplotlib").ticker.NullLocator())
    sol = -(E["goster_n"] - 1) - 0.8
    sag = 0.5 + E["sag_bosluk"] * (E["goster_n"] + 1.3)
    ax.set_xlim(sol, sag)
    ax.grid(True, axis="y", color="#e3e3e3", lw=0.6, zorder=0)
    ax.tick_params(axis="x", labelbottom=False)
    ax.set_ylabel("fiyat (son hafta kapanışı = 100)", fontsize=10)
    axv.set_yticks([])
    axv.set_xticks(list(range(-100, 1, 20)))
    axv.set_xticklabels([str(v) for v in range(-100, 1, 20)], fontsize=10)
    axv.set_xlabel("hafta (0 = gösterilen hafta)", fontsize=10)
    axv.set_ylabel("hacim", fontsize=9)
    for a in (ax, axv):
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
    fig.text(0.13, 0.205, "- - -  eski kod kutusu (ince mavi)      ━━  yeni kutu (kalın turuncu; kesikse bölge yok)      •  küçük mum",
             ha="left", va="center", fontsize=9, color="#444444")
    fig.text(0.5, 0.11, "✓  /  ✗", ha="center", va="center", fontsize=34)
    return fig


def _bt_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=KS.KS_E["sayfa_inc"])
    sat = [("Küçük mum: yeni kutu (bant) çalışma örneği", True), ("", False),
           ("Turuncu kutu, senin gözünle küçük mum bölgesi mi?", True), ("(✓ / ✗; değilse doğrusunu çiz)", False), ("", False),
           ("Çalışma örneğidir, onay seti değildir; sayfalar daha önce gördüğün", False), ("sayfalardır; sonrası gösterilmez.", False), ("", False),
           ("Yeni kural:", True), ("1) Aynı kutu yüksekliğine sığan mumların hepsi bölgedir.", False), ("2) En az 10 mum.", False),
           ("3) En az 5 küçük mum (hissenin mumlarının en küçük çeyreği).", False), ("", False),
           ("İnce kesik mavi = eski kod kutusu; kalın turuncu = yeni kutu.", False), ("Turuncu kesikse yeni kural bölge bulmadı.", False)]
    y = 0.86
    for m, kalin in sat:
        fig.text(0.07, y, m, ha="left", va="top", fontsize=13 if kalin else 12, fontweight="bold" if kalin else "normal")
        y -= 0.05
    return fig


def _bt_metin_tara(pdf: str, X: Dict[str, Any]) -> Dict[str, Any]:
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", pdf, "-"], capture_output=True, timeout=120)
    if r.returncode != 0:
        raise BTHata(f"pdftotext: {r.stderr.decode(errors='ignore')[:200]}")
    metin = r.stdout.decode("utf-8", errors="ignore")
    izin = {"SON"}                                               # başlık sözcüğü değil; yine de raporda yazılır
    sem = sorted(s for s in X["veri"] if len(s) >= 2 and re.search(rf"(?<![A-Za-z]){re.escape(s)}(?![A-Za-z])", metin) and s not in izin)
    tarih = re.findall(r"\b(19|20)\d{2}\b|\d{1,2}[./]\d{1,2}[./]\d{2,4}", metin)
    ay = re.findall(r"\b(Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b", metin)
    eposta = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", metin)
    etiket = re.findall(r"SIKI|GEVŞEK|rastgele kol|D1|kör ✓", metin)
    return {"sembol": sem, "tarih": [str(x) for x in tarih], "ay": ay, "eposta": eposta, "etiket": etiket,
            "temiz": not (sem or tarih or ay or eposta or etiket)}


def bt_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    if not os.path.exists(BT_SONUC):
        raise BTHata("önce `kos`")
    S = json.load(open(BT_SONUC, encoding="utf-8"))
    if S.get("kod_sha256") != _bt_sha(_BT_DOSYA):
        raise BTHata("kod kos'tan sonra değişmiş (yeniden test + kos)")
    if os.path.exists(BT_PDF) and subprocess.run(["git", "ls-files", "--error-unmatch", BT_PDF], cwd=BT_KOK, capture_output=True).returncode == 0:
        raise BTHata("commit'li PDF'in üzerine yazılmaz")
    R = bt_kor()                                                  # yeniden hesap (aynı kesik veri; sonuç json'la denetlenir)
    D = R["D"]
    for r in D.itertuples():
        e = S["bant"][str(r.sayfa)]
        if e["n"] != r.n or (e["K"] if e["K"] is not None else -1) != (r.K if np.isfinite(r.K) else -1):
            raise BTHata(f"s.{r.sayfa}: pdf hesabı kos sonucuyla aynı değil")
    cs = _bt_cemal_sira()
    sec: List[int] = []
    for s in BT_E["cemal_sira"]:
        if cs[s] not in sec:
            sec.append(cs[s])
    for sy in sorted(D.loc[D["cemal"] == "✓", "sayfa"]):
        if sy not in sec:
            sec.append(int(sy))
    kal = D[(D["BOLGE"]) & (~D["sayfa"].isin(sec))].sort_values("Z", ascending=False)
    for sy in kal["sayfa"]:
        if len(sec) >= BT_E["pdf_max"]:
            break
        sec.append(int(sy))
    sec = sec[:BT_E["pdf_max"]]
    meta, figs = [], []
    with PdfPages(BT_PDF) as pp:
        f = _bt_kapak(plt); pp.savefig(f); plt.close(f)
        for k, sy in enumerate(sec, start=1):
            p = R["A"][sy]
            T = pd.Timestamp(p["T"]); t = int(p["t"])
            wk = KB.kb_kesik_w(R["X"]["veri"][p["sembol"]], T, t)
            rr = D.loc[D["sayfa"] == sy, "_r"].iloc[0]
            f = _bt_sayfa_ciz(plt, k, wk, int(p["L"]), rr, t)
            pp.savefig(f)
            figs.append(f)
            meta.append({"pdf_sayfa": k, "kor_sayfa": sy, "n": rr["n"], "K": rr["K"], "BOLGE": rr["BOLGE"],
                         "neden": "Cemal hücresi" if sy in cs.values() else ("kör ✓" if sy in D.loc[D["cemal"] == "✓", "sayfa"].tolist() else "BÖLGE = evet (Z)")})
        dd = pp.infodict(); dd["Title"] = "Küçük mum bant çalışma örneği"; dd["Author"] = ""; dd["Subject"] = ""; dd["Keywords"] = ""
    # levhalar (6'şar sayfa; ana model bakacak)
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    levha = []
    imgs = []
    for f in figs:
        cv = FigureCanvasAgg(f); cv.draw()
        imgs.append(np.asarray(cv.buffer_rgba())[:, :, :3].copy())
        plt.close(f)
    for j in range(0, len(imgs), BT_E["levha_n"]):
        grup = imgs[j:j + BT_E["levha_n"]]
        fig, axs = plt.subplots(2, 3, figsize=(21, 15))
        for ax in axs.flat:
            ax.axis("off")
        for ax, im in zip(axs.flat, grup):
            ax.imshow(im)
        fig.tight_layout()
        yol = os.path.join(BT_DIR, f"levha_BANT_{j // BT_E['levha_n'] + 1:02d}.png")
        fig.savefig(yol, dpi=70)
        plt.close(fig)
        levha.append(yol)
    tara = _bt_metin_tara(BT_PDF, R["X"])
    out = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "pdf": BT_PDF, "sayfa": meta, "levha": levha, "metin_tara": tara,
           "pdf_sha256": _bt_sha(BT_PDF)}
    _bt_json(BT_PDF_META, out)
    if not tara["temiz"]:
        raise BTHata(f"PDF metninde yasak içerik: {tara}")
    yasak = _bt_git_yasak()
    if yasak:
        raise BTHata(f"yasak / commit'li dosyalar değişmiş: {yasak}")
    bt_rapor(S, out)
    log_bt.info("pdf: %d sayfa + kapak; levha %d", len(meta), len(levha))
    return out


# ============================================================ 5) rapor
def _f(v: Any, k: int = 2) -> str:
    if v is None:
        return "-"
    try:
        v = float(v)
    except Exception:
        return str(v)
    return "-" if not np.isfinite(v) else f"{v:.{k}f}".replace(".", ",")


def bt_rapor(S: Dict[str, Any], P: Optional[Dict[str, Any]] = None) -> str:
    T, oz = S["test"], S["ozet"]
    s = [f"# Küçük mum: bant (aynı kutu yüksekliğinde çok mum + en az 5 küçük mum) çalışma örneği ({BT_ETIKET})", "",
         f"Sürüm: {BT_SURUM} · iş tanımı (ön kayıt) KUCUK_MUM_BANT_ORNEK_IS_TANIMI_{BT_ETIKET}.md (6c4e3a7) + EK 1 (f2aec22; yalnız §4.1) · ÇALIŞMA ÖRNEĞİ: onay seti değil; "
         "sayfalar Cemal'in daha önce gördüğü kör set 1 sayfaları; kural / kapı kesinleşmedi; kutudan sonraki fiyat okunmadı ve gösterilmedi; getiri / isabet yok.", "",
         "## Yapay test (§4.1, EK 1 kurgusu)", "", "İlk `test` asıl §4.1 kurgusuyla EXIT 1 verdi (5 / 10 bant beklentisi tutmadı; kusur kurguda); `kos` koşmadı. "
         "EK 1 kurguyu düzeltti (geçmiş 300 seviyesinde, 4 geçiş haftası); BANT işlevi değişmedi.", "", f"Sonuç: {'GEÇTİ' if T['gecti'] else 'KALDI'}.", "", "| kurgu | n | K | BÖLGE | S_t | REF_Q25 | gövde yük. / S | durum |",
         "|---|---|---|---|---|---|---|---|"]
    for k, r in T["olcu"].items():
        s.append(f"| {k} | {r['n']} | {r['K'] if r['K'] is not None else '-'} | {'evet' if r['BOLGE'] else 'hayır'} | {_f(r['S_t'], 3)} | "
                 f"{_f(r['REF_Q25'], 3)} | {_f(r['GOVDE_YUK_S'])} | {r['durum']} |")
    s += [""] + [f"- {'GEÇTİ' if b['gecti'] else 'KALDI'}: {b['madde']} (ölçülen {b['olculen']})" for b in T["beklenti"]] + [""]
    s += ["## 32 sayfa (ad / tarih yok)", "", "| sayfa | kol | Cemal | eski L | n | K | ORAN | Z | BÖLGE | gövde yük. / S | net / S | KONUM | durum |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in S["satir"]:
        s.append(f"| {r['sayfa']} | {r['kol']} | {r['cemal']} | {r['L_eski']} | {r['n']} | {_f(r['K'], 0)} | {_f(r['ORAN'])} | {_f(r['Z'])} | "
                 f"{'evet' if r['BOLGE'] else 'hayır'} | {_f(r['GOVDE_YUK_S'])} | {_f(r['NET_S'])} | {_f(r['KONUM'])} | {r['durum']} |")
    s += ["", "## Özet", "", f"- BÖLGE = evet: ✓ {oz['bolge_tik']} / 5, ✗ {oz['bolge_x']} / 27; kol: "
          + ", ".join(f"{k} {v} / {oz['kol_n'][k]}" for k, v in oz["bolge_kol"].items()) + ".",
          "- ✓ sayfalar: " + "; ".join(f"s.{r['sayfa']} n {r['n']}, K {_f(r['K'], 0)}, BÖLGE {'evet' if r['BOLGE'] else 'hayır'}" for r in oz["tik"]) + ".",
          "- Cemal'in düzen levhasında işaretlediği üç hücre (D1 artan sıra; kucuk_mum_duzen_betim csv): "
          + "; ".join(f"sıra {r['sira']} = s.{r['sayfa']}: n {r['n']}, K {_f(r['K'], 0)}, BÖLGE {'evet' if r['BOLGE'] else 'hayır'} (eski L {r['L_eski']})"
                      for r in oz["cemal_hucre"]) + ".", ""]
    s += ["## Kesme denetimi (§4.3)", "",
          "- (a) yapay kesme testi: " + ("GEÇTİ" if all(b["gecti"] for b in T["beklenti"] if b["madde"].startswith("kesme")) else "KALDI") + " (t sonrası 10 bar eklenince aynı; sızıntılı kopyada fark).",
          f"- (b) 32 sayfa: kesik seriyle hesap = t sonrası eklenmiş tam seriyle hesap; fark çıkan sayfa: {oz['kesme_b_fark'] or 'yok'}.",
          "- (c) `python -I arastirma_cikti/oneri/kucuk_mum_kesme_denetim.py kos`: depoya yazmasın diye modülün birebir kopyasıyla, ayrı bir kopya kökte "
          "koşuldu (o modül raporunu ve PDF'ini commit'li dosyaların üzerine yazar); EXIT 0; 1.959 hafta x 2 eşikte fark 0.", ""]
    if P:
        s += ["## PDF", "", f"- {os.path.basename(P['pdf'])}: kapak + {len(P['sayfa'])} sayfa. Metin taraması (hisse adı / tarih / ay / e-posta / kol / "
              f"etiket): {'temiz' if P['metin_tara']['temiz'] else P['metin_tara']}.", "", "| PDF sayfası | kör sayfa | n | K | BÖLGE | seçim nedeni |", "|---|---|---|---|---|---|"]
        for m in P["sayfa"]:
            s.append(f"| {m['pdf_sayfa']} | {m['kor_sayfa']} | {m['n']} | {_f(m['K'], 0)} | {'evet' if m['BOLGE'] else 'hayır'} | {m['neden']} |")
        s += ["", "- Levhalar: " + ", ".join(P["levha"]), ""]
    s += ["## Notlar", ""] + [f"- {x}" for x in BT_NOT] + [
        "- Kör set kaynakları <scratchpad>/oneri_kor/kor/'dan (KS_FIYAT / KS_KOS / KS_ANAHTAR yalnız bu süreçte çevrildi); kb_veri anahtar sha'sını denetledi.",
        "- Sayfa görünümü ks_sayfa_ciz'in eksen ayarlarıyla (son 104 hafta, log eksen, son hafta kapanışı = 100, aynı x aralığı); eski kutu kör "
        "sayfadaki çerçeveyle aynı (pencere başı .. son hafta, gövde uçları)."]
    s += ["", "## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | UYGULANMAZ | Çalışma örneği; ölçüm / getiri yok; kör setin rastgele kolu tabloda ayrı |",
          "| K2 | geleceğe bakma | EVET | Sayfalar T'de fiziksel kesik; bt_bant yalnız w.iloc[:t + 1] okur; kesme (a) ve (b) fark 0; sızıntılı kopya fark verdi |",
          "| K3 | geçerli bar | EVET | Hacim > 0 ve H > L olmayan hafta S_t, bant, REF ve küçük mum sayımına girmez |",
          "| K4 | tekilleştirme | UYGULANMAZ | 32 ayrı sayfa; istatistik yok |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Oranlar (b, gövde yüksekliği / kapanış ortancası) birimsiz; kaynakla aynı kip |",
          "| K7 | hayatta kalma | UYGULANMAZ | Ölçüm yok; kör set havuzu kör set raporunda yazılı |",
          "| K8 | örneklem ve dönem | EVET | n küçük; sonuç 'çalışma örneği', bulgu denmez |",
          "| K9 | ön kayıt | EVET | İş tanımı 6c4e3a7 koşudan önce commit'li; eşikler (2,50; 52; 104; 25. yüzdelik; 10; 5) oradan; kos kod sha'sını testle denetler |",
          "| K10 | ayrıştırma | EVET | Anahtar sha (kb_veri); kesik seri uzunluğu kb_kesik_w'de; sıra -> sayfa düzen csv'sinden D1 artan |",
          "| K11 | yeniden üretim | EVET | İki sayfa bağımsız betikle yeniden hesaplandı (BITTI_BANT.md) |",
          "| K12 | ifade | EVET | 'Çalışma örneği; onay seti değil' raporda ve kapakta |",
          "| K13 | süreç | EVET | Çakışma kapısı; yasak / commit'li dosyalar değişmedi (git status); anahtarlar açılmadı; ağ yok; commit yok; PDF metin taraması |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |", "", "## HATA", ""] + ([f"- {h}" for h in BT_HATA] or ["- Yok."])
    s += ["", "## ÖNERİ (koşulmadı; kural değil)", ""] + [f"- {x}" for x in BT_ONERI]
    metin = "\n".join(s) + "\n"
    with open(BT_RAPOR, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ============================================================ 6) komutlar
def bt_test() -> Dict[str, Any]:
    T = bt_sentetik()
    log_bt.info("yapay: %s", [(b["madde"], b["olculen"], b["gecti"]) for b in T["beklenti"]])
    if not T["gecti"]:
        raise BTHata("yapay test KALDI; koşu yok: " + "; ".join(f"{b['madde']} (ölçülen {b['olculen']})" for b in T["beklenti"] if not b["gecti"]))
    return T


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_bt(_once=_CK_ONCE_BT, _dosya="kucuk_mum_bant.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_BT", {})
    atla = ("_CK_ONCE_BT", "_CK_KAYIT_BT", "_cakisma_kontrol_bt", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "KS", "YR", "KB", "_p", "_h", "_f")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_bt()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum: bant çalışma örneği")
    ap.add_argument("komut", choices=["test", "kos", "pdf"])
    a = ap.parse_args()
    kod = 0
    try:
        if a.komut == "test":
            T = bt_test()
            _bt_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])} beklenti")
        elif a.komut == "kos":
            S = bt_kos()
            _bt_gunluk("kos", 0, f"BÖLGE ✓ {S['ozet']['bolge_tik']} / 5, ✗ {S['ozet']['bolge_x']} / 27")
        else:
            P = bt_pdf()
            _bt_gunluk("pdf", 0, f"{len(P['sayfa'])} sayfa; levha {len(P['levha'])}")
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_bt.error("HATA: %s\n%s", e, traceback.format_exc())
        _bt_gunluk(a.komut, 1, str(e))
    sys.exit(kod)
