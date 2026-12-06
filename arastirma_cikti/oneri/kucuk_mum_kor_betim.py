# -*- coding: utf-8 -*-
"""
kucuk_mum_kor_betim.py - KÜÇÜK MUM KÖR SET BETİMİ + YK5a ADAY KAPILARI (6 Aralık 2026 gece). Tek dosya; YALNIZ ÖLÇÜM.

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KOR_BETIM_IS_TANIMI_2026-12-06.md
Ön kayıt + kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_KOR_BETIM_KONTROL.md (`olc` başında IZ_KARNE.ik_kontrol_kapisi).

Kör setin 32 sayfası için karar anında (t haftası; ham veri t Cuma'sında FİZİKSEL kesilir) M1 - M17 ölçüleri ve ön kayıtlı iki aday
kapı (KY: DUSUS_S >= 3,00; KS: YON_S >= -0,50). Kutudan sonraki getiri / hareket ÖLÇÜLMEZ. Eşik aranmaz (yalnız tablo + AUC).
Dedektör YENİDEN YAZILMAZ: S, YON, gövde yüksekliği, haftalama kucuk_mum_yuruyen'den; fiziksel kesme kucuk_mum_kesme_denetim.kes;
yollar kucuk_mum_kor_set'ten. Üç dosya DEĞİŞMEZ, yalnız içe aktarılır.

Komutlar (KM_SCR=<scratchpad>/oneri_kor zorunlu; ara dosyalar KM_SCR/kor/ altında):
  python arastirma_cikti/oneri/kucuk_mum_kor_betim.py test     (a) kesme (3 hisse, her hafta) + sızıntılı kopya; 32 sayfa ölçüsü kesik = tam;
                                                                (b) YK4 yolu = kos_sonuc (149 dönem); vektör = döngü (40 hisse); (c) sentetik
  python arastirma_cikti/oneri/kucuk_mum_kor_betim.py olc      kontrol kapısı -> T1, T2, T3 (32 sayfa) -> csv + md
  python arastirma_cikti/oneri/kucuk_mum_kor_betim.py ornek    T4: Cemal'in önceki örnekleri (eski kök, yalnız okunur) -> md
  python arastirma_cikti/oneri/kucuk_mum_kor_betim.py siklik   T5: YK4 / YK5a sıklığı, karıştırılmış seri, kör set S sayfaları -> md
  python arastirma_cikti/oneri/kucuk_mum_kor_betim.py bitti    md yeniden + KM_SCR/kor/BITTI_BETIM.md (her şey bittikten sonra)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import re
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_KB = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _KB_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _KB_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_kor_betim.py"))
KB_KLASOR = os.path.dirname(_KB_DOSYA)
KB_KOK = os.path.dirname(os.path.dirname(KB_KLASOR))
for _p in (KB_KOK, KB_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
KB_SCR = os.environ.get("KM_SCR", "").strip()
if not KB_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_kor)")
KB_SCR = os.path.abspath(KB_SCR)
os.environ["KM_SCR"] = KB_SCR

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur; eski köke yazmayı kendisi engeller)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur; dedektör YK4)
import kucuk_mum_kesme_denetim as BD      # noqa: E402  (yalnız kes; yalnız okunur)

KB_SURUM = "kucuk_mum_kor_betim 1.0 (2026-12-06)"
KB_ETIKET = "2026-12-06"
KB_KOR = KS.KS_KOR
KB_KONTROL = os.path.join(KB_KLASOR, "KUCUK_MUM_KOR_BETIM_KONTROL.md")
KB_RAPOR = os.path.join(KB_KLASOR, f"KUCUK_MUM_KOR_BETIM_{KB_ETIKET}.md")
KB_CSV = os.path.join(KB_KLASOR, f"kucuk_mum_kor_betim_{KB_ETIKET}.csv")
KB_ORNEK = os.path.join(KB_KLASOR, "kucuk_mum_ornekler.json")
KB_GOZ = os.path.join(KB_KLASOR, "KUCUK_MUM_KOR_SET_GOZ_2026-12-06.md")
KB_ESKI_FIYAT = KS.KS_ESKI_FIYAT                   # <scratchpad>/oneri/yuruyen/fiyat_uzun.pkl (yalnız okunur)
KB_ESKI_ANAHTAR = os.path.join(os.path.dirname(KB_ESKI_FIYAT), "anahtar.json")   # AÇILMAZ
KB_TEST = os.path.join(KB_KOR, "betim_test.json")
KB_OLC = os.path.join(KB_KOR, "betim_olc.json")
KB_ORN = os.path.join(KB_KOR, "betim_ornek.json")
KB_SIK = os.path.join(KB_KOR, "betim_siklik.json")
KB_GUNLUK = os.path.join(KB_KOR, "betim_komut_gunlugu.json")
KB_BITTI = os.path.join(KB_KOR, "BITTI_BETIM.md")

# ---------------------------------------------------------------- SABİTLER (iş tanımı §2.2; sonuca göre DEĞİŞMEZ)
KB_E: Dict[str, Any] = {
    "ky": 3.00, "ks": -0.50, "p": 0.75, "g3_yk4": YR.YR_ESIK["g3"], "g5": YR.YR_ESIK["g5"], "yuk": YR.YR_YUK_ESIK,
    "ara_bas": KS.KS_E["ara_bas"], "ara_son": KS.KS_E["ara_son"], "siki_beklenen": 149,
    "n_once": 156, "n_104": 104, "n_26": 26, "n_8": 8, "bb_n": 20, "bb_min": 20, "min_52": 52, "min_13": 13,
    "kesme_hisse_n": 3, "sizinti": 4, "eps": YR.YR_ESIK["eps"],
}
KB_OLCULER: List[Tuple[str, str]] = [
    ("M1_KUCUKLUK", "pencere b ortancası / S"), ("M2_GOVDE_K", "gövde % ortancası / önceki 156 haftanınki"),
    ("M3_YUZDELIK", "pencere b'lerinin önceki 104 haftadaki yüzdelik sırası (ortanca)"), ("M4_ONCE26", "önceki 26 hafta b ortancası / S"),
    ("M5_KARSITLIK", "pencere b ortancası / önceki 26 hafta b ortancası"), ("M6_DUSUS_S", "ln(TEPE104 / P) / S"),
    ("M6b_DUSUS_YUZDE", "1 - P / TEPE104"), ("M7_KONUM104", "P'nin 104 haftalık aralıkta log konumu"),
    ("M8_DIPTEN_S", "ln(P / önceki 104 hafta dibi) / S"), ("M9_INCELIK", "YUK_S / DUSUS_S"), ("M10_YON_S", "ln(C_t / O_s) / S"),
    ("M11_YUK_S", "gövde yüksekliği / S"), ("M11b_FITIL_YUK_S", "fitil yüksekliği / S"), ("M12_ONCE8_S", "pencere öncesi 8 hafta getirisi / S"),
    ("M13_DIP_SAV_S", "ln(2. yarı dibi / 1. yarı dibi) / S"), ("M14_FITIL_ORAN", "alt fitil toplamı / üst fitil toplamı"),
    ("M15_BB_YUZDE", "20 haftalık Bollinger genişliği yüzdeliği (önceki 104)"), ("M16_HACIM_K", "pencere hacim ortancası / önceki 26 hafta"),
    ("M17_KS_ORAN", "0,75 x S altı mum / L"),
]
KB_HATA: List[str] = [          # koşuda bulunan hatalar (rapora 'HATA'; ana model IK_HATA'ya işler)
    "KB-H1 (kendi, test tasarımı): ilk `test`te sızıntılı kopya yalnız KY'nin P'sine 4 hafta gelecek katıyordu; DUSUS_S eşikten uzak "
    "olduğu için 2.023 kararda fark 0 çıktı (denetimin gücü gösterilemedi; test (a) EXIT 1). Sızıntı YON'a da eklendi (C[t + 4]); "
    "dedektör ve ölçüler değişmedi; hiçbir ölçü sonucu okunmadan önce.",
    "KB-H2 (kendi, T4 yöntem sınırı; ilk `ornek` çıktısında görüldü): haftalık karar anı = kutunun son gününü içeren haftanın Cuma'sı "
    "(yr_orn_olcu ile aynı, U14). Son günü Cuma olmayan kutularda (ör. ESAB_B1 son gün Salı 27 Ekim; 28 Ekim kırılım) son haftaya kutudan "
    "sonraki 1 - 3 işlem günü girer: o satırların ölçüleri kutu sonrasını kısmen içerir. Ölçü / pencere değişmedi; satırlara not "
    "eklendi (gösterim); `test` -> `olc` -> `ornek` -> `siklik` aynı kodla yeniden koşuldu.",
]
KB_ONERI: List[str] = [         # UYGULANMADI; ana modelin kararına (eşik bu veriden seçilmez: in-sample)
    "ÖNERİ-1: M9 INCELIK (gövde yüksekliği / düşüş boyu; ana modelin 4 Aralık 'şerit kalınlığı / düşüş boyu' tarifi) kör sette en ayırıcı "
    "ölçü (T3). Kural yapılacaksa eşik bu 32 sayfadan seçilmez; yeni kör sette (bakılmamış hisseler) önceden sabit eşikle sınanır.",
    "ÖNERİ-2: KY (DUSUS_S >= 3,00) Cemal'in geriye bakışlı haftalık kutularından bir kısmını eliyor (T4 özeti; 'örnek kapıdan kalıyorsa "
    "kusur kapıdadır' denetimi ana modelde). KY'den kalan haftalık Cemal kutularının DUSUS_S değerleri T4'te; KY yerine / yanında "
    "M7 KONUM104 ya da M9 INCELIK gibi düşüşe göre oran ölçüleri ayrı ön kayıtla denenebilir.",
    "ÖNERİ-3: T4'te son günü Cuma olmayan kutular (KB-H2) için karar anı kutunun son gününe kadar günlük veriyle kesilen kısmi son hafta "
    "olabilir (ayrı yazım; uygulanmadı).",
]
_f, _d = YR._f, YR._d

log_kb = logging.getLogger("kucuk_mum_kor_betim")
if not log_kb.handlers:
    log_kb.setLevel(logging.INFO)
    log_kb.propagate = False
    _fmt_kb = logging.Formatter("%(asctime)s %(levelname)s kb: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(KB_KOR, "kor_betim.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_kb)
        log_kb.addHandler(_h)


class KBHata(RuntimeError):
    pass


# ============================================================ 0) YARDIMCI
def _kb_ser(x: Any) -> Any:
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (pd.Timestamp,)):
        return x.date().isoformat()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


def _kb_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=_kb_ser)
    os.replace(gec, yol)


def _kb_yaz(yol: str, metin: str) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(gec, yol)


def _kb_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _kb_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(KB_GUNLUK, encoding="utf-8")) if os.path.exists(KB_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:300]})
    _kb_json(KB_GUNLUK, G)


def _kb_nan(v: Any) -> float:
    try:
        x = float(v)
    except Exception:
        return float("nan")
    return x if np.isfinite(x) else float("nan")


def _kb_aralik(T: Any) -> bool:
    return pd.Timestamp(KB_E["ara_bas"]) <= pd.Timestamp(T) <= pd.Timestamp(KB_E["ara_son"])


def _kb_yuzdelik(ref: np.ndarray, x: float) -> float:
    return float(((ref < x).sum() + 0.5 * (ref == x).sum()) / len(ref))


def _kb_yasak_denetim() -> List[str]:
    """Yasak dosyalarda git farkı (çalışma ağacı + sahnelenmiş)."""
    yasak = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py"]
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--"] + yasak, cwd=KB_KOK, capture_output=True, text=True, timeout=60).stdout
    except Exception as ex:
        raise KBHata(f"git status koşmadı: {ex}")
    is_tanim = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=KB_KOK, capture_output=True,
                              text=True, timeout=60).stdout
    deg = [x for x in out.splitlines() if x.strip()]
    deg += [x for x in is_tanim.splitlines() if "_IS_TANIMI_" in x and not x.startswith("??")]
    return deg


# ============================================================ 1) VERİ
def kb_veri() -> Tuple[Dict[str, Any], Dict[str, Any], List[Dict[str, Any]]]:
    """Kör set fiyatı, kos sonucu, anahtar sayfaları (anahtar sha kos sonucuyla denetlenir)."""
    for y in (KS.KS_FIYAT, KS.KS_KOS, KS.KS_ANAHTAR):
        if not os.path.exists(y):
            raise KBHata(f"yok: {y}")
    K = pd.read_pickle(KS.KS_KOS)
    if _kb_sha(KS.KS_ANAHTAR) != K["sonuc"]["anahtar_sha256"]:
        raise KBHata("anahtar sha256 kos sonucuyla uyuşmuyor")
    X = pd.read_pickle(KS.KS_FIYAT)
    son = pd.Timestamp(KS.KS_E["veri_son"])
    for s, d in X["veri"].items():
        if len(d) and d.index.max() > son:
            raise KBHata(f"K2: {s} verisinde {son.date()} sonrası bar")
    A = json.load(open(KS.KS_ANAHTAR, encoding="utf-8"))["sayfalar"]
    if sorted(p["sayfa"] for p in A) != list(range(1, 33)):
        raise KBHata("anahtar 32 sayfa değil")
    return X, K, A


def kb_etiket() -> Tuple[Dict[int, str], Dict[int, str]]:
    """Cemal'in ✓ / ✗'si (json) ve ana modelin ön etiketi (GOZ md tablosu); ikisi de 32 satır olmalı."""
    J = json.load(open(KB_ORNEK, encoding="utf-8"))
    cs = J["cemal_kor_set_2026_12_06"]
    cem = {int(o["sayfa"]): o["karar"] for o in cs["isaretler"]}
    if sorted(cem) != list(range(1, 33)) or any(v not in ("✓", "✗") for v in cem.values()):
        raise KBHata("Cemal işaretleri 32 sayfa / ✓ ✗ değil")
    if sorted(k for k, v in cem.items() if v == "✓") != sorted(cs["ozet"]["onay_sayfalar"]):
        raise KBHata("Cemal ✓ sayfaları özetle uyuşmuyor")
    goz: Dict[int, str] = {}
    for m in re.finditer(r"^\|\s*(\d{1,2})\s*\|\s*(KUTU|KISMEN|DEĞİL)\s*\|", open(KB_GOZ, encoding="utf-8").read(), flags=re.M):
        goz[int(m.group(1))] = m.group(2)
    if sorted(goz) != list(range(1, 33)):
        raise KBHata(f"ana model etiketi 32 satır değil ({len(goz)})")
    return cem, goz


def kb_kesik_w(d: pd.DataFrame, T: pd.Timestamp, t_bek: Optional[int] = None) -> pd.DataFrame:
    """Ham günlük veri T Cuma'sında FİZİKSEL kesilir; haftalık seri yalnız kesik veriden."""
    gk = BD.kes(d, pd.Timestamp(T))
    if len(gk) and gk.index.max() > pd.Timestamp(T):
        raise KBHata("kesme başarısız")
    wk = YR.yr_haftalik(gk)
    if wk.index[-1] != pd.Timestamp(T) or (t_bek is not None and len(wk) != t_bek + 1):
        raise KBHata(f"kesik haftalık seri uyuşmuyor ({wk.index[-1].date()} / {len(wk)} / {t_bek})")
    return wk


# ============================================================ 2) ÖLÇÜLER (yalnız [0 .. t])
def kb_olcu(w: pd.DataFrame, s: int, t: int) -> Dict[str, Any]:
    """M1 - M17 + KY / KS. Diziler girişte [: t + 1] ile kesilir (t sonrası okunamaz)."""
    E = KB_E
    b = w["b"].to_numpy(float)[:t + 1]; O = w["Open"].to_numpy(float)[:t + 1]; C = w["Close"].to_numpy(float)[:t + 1]
    H = w["High"].to_numpy(float)[:t + 1]; Lo = w["Low"].to_numpy(float)[:t + 1]
    V = w["Volume"].to_numpy(float)[:t + 1] if "Volume" in w.columns else None
    L = t - s + 1
    notlar: List[str] = []
    o: Dict[str, Any] = {"L": L}
    ref = b[max(0, s - E["n_once"]):s]
    if len(ref) < E["min_52"]:
        o["S"] = float("nan")
        o["not"] = f"skala yok (önceki {len(ref)} < 52 hafta)"
        return o
    S = float(np.median(ref)); o["S"] = S
    if L < YR.YR_ESIK["L_min"]:
        notlar.append(f"kısa ({L} < 9 hafta)")
    win = b[s:t + 1]
    P = float(np.median(C[s:t + 1]))
    o["M1_KUCUKLUK"] = float(np.median(win) / S)
    g = np.abs(C - O) / C
    gref = g[max(0, s - E["n_once"]):s]
    o["M2_GOVDE_K"] = float(np.median(g[s:t + 1]) / np.median(gref)) if np.median(gref) > 0 else float("nan")
    r104 = b[max(0, s - E["n_104"]):s]
    if len(r104) >= E["min_52"]:
        o["M3_YUZDELIK"] = float(np.median([_kb_yuzdelik(r104, x) for x in win]))
    else:
        o["M3_YUZDELIK"] = float("nan")
    if len(r104) < E["n_104"]:
        notlar.append(f"önceki 104 yerine {len(r104)} hafta")
    r26 = b[max(0, s - E["n_26"]):s]
    if len(r26) >= E["min_13"]:
        o["M4_ONCE26"] = float(np.median(r26) / S)
        o["M5_KARSITLIK"] = float(np.median(win) / np.median(r26))
    else:
        o["M4_ONCE26"] = o["M5_KARSITLIK"] = float("nan")
    h104 = H[max(0, s - E["n_104"]):s]; l104 = Lo[max(0, s - E["n_104"]):s]
    if len(h104) >= 1:
        tepe = float(h104.max())
        o["TEPE104_n"] = int(len(h104))
        o["M6_DUSUS_S"] = float(math.log(tepe / P) / S)
        o["M6b_DUSUS_YUZDE"] = float(1 - P / tepe)
        o["M8_DIPTEN_S"] = float(math.log(P / l104.min()) / S)
        if len(h104) < E["min_52"]:
            notlar.append(f"TEPE104 {len(h104)} < 52 hafta")
    else:
        o["M6_DUSUS_S"] = o["M6b_DUSUS_YUZDE"] = o["M8_DIPTEN_S"] = float("nan")
    a0 = max(0, t - E["n_104"] + 1)
    lo_, hi_ = float(Lo[a0:t + 1].min()), float(H[a0:t + 1].max())
    o["M7_KONUM104"] = float(math.log(P / lo_) / math.log(hi_ / lo_)) if hi_ > lo_ else float("nan")
    yuk = YR.yr_yukseklik(O, C, H, Lo, s, t, "govde") / S
    o["M10_YON_S"] = float(math.log(C[t] / O[s]) / S)
    o["M11_YUK_S"] = float(yuk)
    o["M11b_FITIL_YUK_S"] = float(YR.yr_yukseklik(O, C, H, Lo, s, t, "fitil") / S)
    o["M9_INCELIK"] = float(yuk / o["M6_DUSUS_S"]) if (np.isfinite(o["M6_DUSUS_S"]) and o["M6_DUSUS_S"] > 0) else float("nan")
    o["M12_ONCE8_S"] = float(math.log(C[s - 1] / C[s - 1 - E["n_8"]]) / S) if s - 1 - E["n_8"] >= 0 else float("nan")
    hy = L // 2
    o["M13_DIP_SAV_S"] = float(math.log(Lo[s + hy:t + 1].min() / Lo[s:s + hy].min()) / S) if hy >= 1 else float("nan")
    alt = (np.minimum(O, C) - Lo)[s:t + 1].sum(); ust = (H - np.maximum(O, C))[s:t + 1].sum()
    o["M14_FITIL_ORAN"] = float(alt / ust) if ust > 0 else float("nan")
    n_bb = E["bb_n"]
    if t >= n_bb - 1:
        cs = pd.Series(C)
        gen = (4 * cs.rolling(n_bb).std(ddof=0) / cs.rolling(n_bb).mean()).to_numpy()
        onc = gen[max(n_bb - 1, t - E["n_104"]):t]
        onc = onc[np.isfinite(onc)]
        if len(onc) >= E["bb_min"]:
            o["M15_BB_YUZDE"] = _kb_yuzdelik(onc, float(gen[t]))
            if len(onc) < E["n_104"]:
                notlar.append(f"BB önceki {len(onc)} genişlik")
        else:
            o["M15_BB_YUZDE"] = float("nan")
    else:
        o["M15_BB_YUZDE"] = float("nan")
    if V is not None:
        v26 = V[max(0, s - E["n_26"]):s]
        o["M16_HACIM_K"] = float(np.median(V[s:t + 1]) / np.median(v26)) if (len(v26) >= E["min_13"] and np.median(v26) > 0) else float("nan")
    else:
        o["M16_HACIM_K"] = float("nan")
    o["M17_KS_ORAN"] = float((win <= E["p"] * S + E["eps"]).sum() / L)
    o["KY"] = bool(np.isfinite(o["M6_DUSUS_S"]) and o["M6_DUSUS_S"] >= E["ky"] - E["eps"])
    o["KS"] = bool(o["M10_YON_S"] >= E["ks"] - E["eps"])
    o["not"] = "; ".join(notlar)
    return o


# ============================================================ 3) DEDEKTÖR YK4 / YK5a (SIKI 0,75)
def kb_karar(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, t: Optional[int] = None,
             g3: Optional[float] = None, ky: Optional[float] = None, sizinti: int = 0) -> Optional[Tuple[int, int]]:
    """DÖNGÜ karar (yr_karar'ın 0,75 yazımı + KY): t haftası için YK4 kapılarını (G3 eşiği g3) ve ky verilirse KY'yi geçen EN UZUN
    pencere (s, L); yoksa None. t verilmezse son eleman. sizinti > 0 YALNIZ testte: YON = ln(C[t + sizinti] / O_s) ve P = C[s : t + 1 + sizinti]
    (bilerek geleceğe bakar; kesme denetiminin gücünü sınar)."""
    E = YR.YR_ESIK
    g3 = KB_E["g3_yk4"] if g3 is None else g3
    t = len(b) - 1 if t is None else t
    if sizinti == 0:
        b, O, C, H, Lo = b[:t + 1], O[:t + 1], C[:t + 1], H[:t + 1], Lo[:t + 1]
    p = KB_E["p"]
    for L in range(E["L_max"], E["L_min"] - 1, -1):
        s = t - L + 1
        if s < E["ref_min"]:
            continue
        ref = b[max(0, s - E["ref_n"]):s]
        if len(ref) < E["ref_min"]:
            continue
        S = float(np.median(ref))
        yon = float(np.log(C[min(t + sizinti, len(C) - 1)] / O[s]))        # sizinti > 0 YALNIZ testte (gelecek kapanış)
        if not (S > 0 and yon >= g3 * S - E["eps"] and yon <= KB_E["g5"] * S + E["eps"]):
            continue
        if YR.yr_yukseklik(O, C, H, Lo, s, t, "govde") > KB_E["yuk"] * S + E["eps"]:
            continue
        if ky is not None:
            P = float(np.median(C[s:t + 1 + sizinti]))
            if not (math.log(float(H[max(0, s - KB_E["n_104"]):s].max()) / P) >= ky * S - E["eps"]):
                continue
        win = b[s:t + 1]
        esik = p * S + E["eps"]
        if win[0] > esik:
            continue
        izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
        if L - int((win <= esik).sum()) <= izin:
            return (s, L)
    return None


def kb_matris(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, g3: float, ky: Optional[float]) -> np.ndarray:
    """VEKTÖR sürüm (yr_matris'in 0,75 yazımı + G3 eşiği g3 + KY): her t için en uzun geçen L (0 = yok). Döngüyle birebir denetlenir."""
    from numpy.lib.stride_tricks import sliding_window_view
    E = YR.YR_ESIK
    p = KB_E["p"]
    n = len(b)
    U, A = np.maximum(O, C), np.minimum(O, C)
    RM = pd.Series(b).rolling(E["ref_n"], min_periods=E["ref_min"]).median().to_numpy()
    TP = pd.Series(H).rolling(KB_E["n_104"], min_periods=1).max().to_numpy()
    best = np.zeros(n, dtype=int)
    for L in range(E["L_min"], E["L_max"] + 1):
        if n < L:
            break
        W = sliding_window_view(b, L)
        t = np.arange(L - 1, n); s = t - L + 1
        ok_s = s >= E["ref_min"]
        S = np.where(ok_s, RM[np.maximum(s - 1, 0)], np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            yon = np.log(C[t] / O[s])
            g35 = (S > 0) & (yon >= g3 * S - E["eps"]) & (yon <= KB_E["g5"] * S + E["eps"])
            yuk = (sliding_window_view(U, L).max(1) - sliding_window_view(A, L).min(1)) / np.median(sliding_window_view(C, L), axis=1)
            g4 = yuk <= KB_E["yuk"] * S + E["eps"]
            if ky is not None:
                P = np.median(sliding_window_view(C, L), axis=1)
                gky = np.log(TP[np.maximum(s - 1, 0)] / P) >= ky * S - E["eps"]
            else:
                gky = np.ones(len(t), bool)
            esik = p * S + E["eps"]
            ks = (W <= esik[:, None]).sum(1)
            izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
            ok = ok_s & g35 & g4 & gky & (W[:, 0] <= esik) & ((L - ks) <= izin)
        best[t[ok]] = L
    best[:E["yuru_bas"]] = 0
    return best


def kb_yk(w: pd.DataFrame) -> Dict[str, np.ndarray]:
    a = YR.yr_dizi(w)
    return {"YK4": kb_matris(*a, g3=KB_E["g3_yk4"], ky=None), "YK5a": kb_matris(*a, g3=KB_E["ks"], ky=KB_E["ky"])}


def kb_donem(M: np.ndarray) -> List[Tuple[int, int]]:
    D, t = [], 0
    while t < len(M):
        if M[t] > 0:
            u = t
            while u + 1 < len(M) and M[u + 1] > 0:
                u += 1
            D.append((t, u))
            t = u + 1
        else:
            t += 1
    return D


def kb_auc(pos: List[float], neg: List[float]) -> Tuple[float, int, int]:
    """P(✓ değeri < ✗ değeri) + 0,5 x P(eşit); NaN atılır."""
    a = np.array([x for x in pos if np.isfinite(x)]); c = np.array([x for x in neg if np.isfinite(x)])
    if not len(a) or not len(c):
        return float("nan"), len(a), len(c)
    k = (a[:, None] < c[None, :]).sum() + 0.5 * (a[:, None] == c[None, :]).sum()
    return float(k / (len(a) * len(c))), len(a), len(c)


# ============================================================ 4) TEST
def _kb_sent() -> List[Dict[str, Any]]:
    zz = [0.1 if k % 2 == 0 else -0.1 for k in range(14)]
    return [
        {"ad": "DUZ", "aciklama": "160 normal hafta, 20 hafta düşüş (-1 S0 / hafta), 14 hafta düz küçük mum (0,5 x)",
         "beklenti": "segment sonunda YK4 ve YK5a aktif (KY ve KS geçer)", "parca": [(160, "n", "n"), (20, "n", -1.0), (14, 0.5, zz)]},
        {"ad": "TEPE", "aciklama": "160 normal hafta, 20 hafta yükseliş (+1 S0 / hafta), 14 hafta düz küçük mum (tepe rafı)",
         "beklenti": "YK4 segmentte aktif; YK5a segmentin hiçbir haftasında aktif değil; YK4 penceresi KS'yi geçer, KY'den kalır",
         "parca": [(160, "n", "n"), (20, "n", 1.0), (14, 0.5, zz)]},
        {"ad": "KAYAN", "aciklama": "160 normal hafta, 20 hafta düşüş, 14 hafta küçük mum her hafta -0,09 S0 aşağı kayan şerit",
         "beklenti": "YK4 segmentte aktif; YK5a hiçbir haftada aktif değil; YK4 penceresi KY'yi geçer, KS'den kalır",
         "parca": [(160, "n", "n"), (20, "n", -1.0), (14, 0.5, -0.09)]},
    ]


def kb_test() -> Dict[str, Any]:
    E = KB_E
    X, K, A = kb_veri()
    U = K["sonuc"]["uygun"]
    sem = list(U["BIST"]) + list(U["ABD"])
    out: Dict[str, Any] = {"surum": KB_SURUM, "kod_sha": _kb_sha(_KB_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    hatalar: List[str] = []
    # ---- (b) YK4 yolu = kos_sonuc; vektör = döngü (YK4 ve YK5a), 40 hisse her hafta
    W = {s: YR.yr_haftalik(X["veri"][s]) for s in sem}
    yk4_fark = yk4_dongu_fark = yk5_dongu_fark = 0
    n_karar = 0
    don4 = 0
    for s in sem:
        w = W[s]
        Y = K["R"][s]["Y"]
        M = kb_yk(w)
        tt = Y["t"].to_numpy(int)
        Lk = np.where(Y["aktif_0.75"].to_numpy(bool), Y["L_0.75"].fillna(0).to_numpy(float), 0).astype(int)
        yk4_fark += int((M["YK4"][tt] != Lk).sum())
        don4 += sum(1 for a, _ in kb_donem(M["YK4"]) if _kb_aralik(w.index[a]))
        a = YR.yr_dizi(w)
        for t in range(YR.YR_ESIK["yuru_bas"], len(w)):
            n_karar += 1
            k4 = kb_karar(*a, t=t, g3=E["g3_yk4"], ky=None)
            k5 = kb_karar(*a, t=t, g3=E["ks"], ky=E["ky"])
            yk4_dongu_fark += int((k4[1] if k4 else 0) != M["YK4"][t])
            yk5_dongu_fark += int((k5[1] if k5 else 0) != M["YK5a"][t])
            if k5 is not None and k4 is None:
                hatalar.append(f"YK5a aktif ama YK4 değil: {s} t={t}")
    don_kos = sum(1 for s in sem for x in K["R"][s]["D"][0.75] if _kb_aralik(x["T_ilk"]))
    out["b"] = {"yk4_kos_fark_hafta": yk4_fark, "yk4_donem_aralik": don4, "kos_donem_aralik": don_kos, "beklenen": E["siki_beklenen"],
                "dongu_vektor_fark_yk4": yk4_dongu_fark, "dongu_vektor_fark_yk5a": yk5_dongu_fark, "karar_hafta": n_karar,
                "gecti": (yk4_fark == 0 and don4 == don_kos == E["siki_beklenen"] and yk4_dongu_fark == 0 and yk5_dongu_fark == 0)}
    log_kb.info("test (b): %s", out["b"])
    # ---- (a) kesme: YK5a aktif haftası en çok olan 3 hisse; her hafta fiziksel kesme; + sızıntılı kopya
    akt = sorted(sem, key=lambda s: (-int((kb_yk(W[s])["YK5a"] > 0).sum()), s))[:E["kesme_hisse_n"]]
    fark = siz_fark = n_kes = n_aktif = 0
    for s in akt:
        d = X["veri"][s]; w = W[s]
        a = YR.yr_dizi(w)
        for t in range(YR.YR_ESIK["yuru_bas"], len(w)):
            wk = kb_kesik_w(d, w.index[t], t)
            kk = kb_karar(*YR.yr_dizi(wk), g3=E["ks"], ky=E["ky"])
            kt = kb_karar(*a, t=t, g3=E["ks"], ky=E["ky"])
            ksz = kb_karar(*a, t=t, g3=E["ks"], ky=E["ky"], sizinti=E["sizinti"])
            n_kes += 1
            n_aktif += int(kk is not None)
            fark += int(kk != kt)
            siz_fark += int(ksz != kt)
    # 32 sayfa ölçüleri kesik = tam
    olcu_fark: List[str] = []
    for p in A:
        d = X["veri"][p["sembol"]]
        w = W[p["sembol"]]
        if w.index[p["t"]] != pd.Timestamp(p["T"]):
            raise KBHata(f"sayfa {p['sayfa']}: t / T uyuşmuyor")
        ok = kb_olcu(kb_kesik_w(d, pd.Timestamp(p["T"]), p["t"]), p["s"], p["t"])
        ot = kb_olcu(w, p["s"], p["t"])
        for k in ok:
            x, y = ok[k], ot.get(k)
            if isinstance(x, float) or isinstance(y, float):
                if not ((np.isnan(_kb_nan(x)) and np.isnan(_kb_nan(y))) or abs(_kb_nan(x) - _kb_nan(y)) <= 1e-12 * max(1.0, abs(_kb_nan(x)))):
                    olcu_fark.append(f"s{p['sayfa']} {k}")
            elif x != y:
                olcu_fark.append(f"s{p['sayfa']} {k}")
    out["a"] = {"hisse": akt, "kesik_karar": n_kes, "kesik_aktif": n_aktif, "fark": fark, "sizintili_fark": siz_fark,
                "olcu_sayfa": len(A), "olcu_fark": olcu_fark,
                "gecti": fark == 0 and siz_fark > 0 and n_aktif > 0 and not olcu_fark}
    log_kb.info("test (a): %s", {k: v for k, v in out["a"].items() if k != "olcu_fark"})
    # ---- K11: anahtar 'olcu' ile S / YON_S / gövde YUK_S
    k11 = []
    for p in A:
        o = kb_olcu(W[p["sembol"]], p["s"], p["t"])
        for a_, b_ in (("S", "S"), ("M10_YON_S", "yon_S"), ("M11_YUK_S", "govde_yuk_S")):
            if abs(o[a_] - p["olcu"][b_]) > 1e-9 * max(1.0, abs(p["olcu"][b_])):
                k11.append(f"s{p['sayfa']} {a_}")
        if abs(o["M17_KS_ORAN"] * o["L"] - p["olcu"]["ks_075"]) > 1e-9:
            k11.append(f"s{p['sayfa']} KS sayısı")
    out["k11"] = {"fark": k11, "gecti": not k11}
    # ---- (c) sentetik
    sent = []
    for v in _kb_sent():
        w = YR._yr_sentetik(v["parca"])
        a0 = sum(n for n, _, _ in v["parca"][:-1]); a1 = len(w) - 1
        M = kb_yk(w)
        a = YR.yr_dizi(w)
        seg = range(a0, a1 + 1)
        y4 = [t for t in seg if M["YK4"][t] > 0]
        y5 = [t for t in seg if M["YK5a"][t] > 0]
        r: Dict[str, Any] = {"ad": v["ad"], "aciklama": v["aciklama"], "beklenti": v["beklenti"], "yk4_aktif": len(y4), "yk5a_aktif": len(y5)}
        if y4:
            t4 = y4[-1]; k4 = kb_karar(*a, t=t4)
            o4 = kb_olcu(w, k4[0], t4)
            r.update({"yk4_t": t4 - a0 + 1, "yk4_L": k4[1], "DUSUS_S": o4["M6_DUSUS_S"], "YON_S": o4["M10_YON_S"], "KY": o4["KY"], "KS": o4["KS"]})
        if v["ad"] == "DUZ":
            k5 = kb_karar(*a, t=a1, g3=E["ks"], ky=E["ky"])
            r["gecti"] = bool(k5 is not None and k5[0] >= a0 and M["YK4"][a1] > 0)
        elif v["ad"] == "TEPE":
            r["gecti"] = bool(y4 and not y5 and r.get("KS") and not r.get("KY"))
        else:
            r["gecti"] = bool(y4 and not y5 and r.get("KY") and not r.get("KS"))
        # döngü = vektör (sentetik)
        r["dongu_vektor_fark"] = int(sum(int((lambda k: k[1] if k else 0)(kb_karar(*a, t=t, g3=E["ks"], ky=E["ky"])) != M["YK5a"][t])
                                         for t in range(YR.YR_ESIK["yuru_bas"], len(w))))
        r["gecti"] = r["gecti"] and r["dongu_vektor_fark"] == 0
        sent.append(r)
    out["c"] = {"vakalar": sent, "gecti": all(r["gecti"] for r in sent)}
    log_kb.info("test (c): %s", [(r["ad"], r["gecti"]) for r in sent])
    out["hatalar"] = hatalar
    out["gecti"] = bool(out["a"]["gecti"] and out["b"]["gecti"] and out["c"]["gecti"] and out["k11"]["gecti"] and not hatalar)
    _kb_json(KB_TEST, out)
    if not out["gecti"]:
        raise KBHata(f"test GEÇMEDİ: a {out['a']['gecti']}, b {out['b']['gecti']}, c {out['c']['gecti']}, k11 {out['k11']['gecti']}, "
                     f"hata {hatalar[:3]}")
    log_kb.info("test GEÇTİ")
    return out


def _kb_test_gecti() -> None:
    if not os.path.exists(KB_TEST):
        raise KBHata("önce `test`")
    T = json.load(open(KB_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != _kb_sha(_KB_DOSYA):
        raise KBHata("test bu kod sürümüyle geçmemiş: `test` yeniden koşulmalı")


# ============================================================ 5) OLC: T1 - T3
def kb_olc() -> Dict[str, Any]:
    import IZ_KARNE
    kap = IZ_KARNE.ik_kontrol_kapisi(KB_KONTROL)
    log_kb.info("kontrol kapısı açık (%d madde)", kap["n"])
    _kb_test_gecti()
    X, K, A = kb_veri()
    cem, goz = kb_etiket()
    T1 = []
    for p in sorted(A, key=lambda x: x["sayfa"]):
        d = X["veri"][p["sembol"]]
        wk = kb_kesik_w(d, pd.Timestamp(p["T"]), p["t"])
        o = kb_olcu(wk, p["s"], p["t"])
        T1.append(dict({"sayfa": p["sayfa"], "kol": p["kol"], "cemal": cem[p["sayfa"]], "goz": goz[p["sayfa"]], "sembol": p["sembol"],
                        "pazar": p["pazar"], "T": p["T"], "pencere_bas": p["pencere_bas"]}, **o))
    # T2
    T2 = []
    for kol in ("S", "G", "R", "Toplam"):
        R = [r for r in T1 if kol == "Toplam" or r["kol"] == kol]
        row = {"kol": kol, "n": len(R), "onay": sum(r["cemal"] == "✓" for r in R)}
        for ad, f in (("KY", lambda r: r["KY"]), ("KS", lambda r: r["KS"]), ("KY+KS", lambda r: r["KY"] and r["KS"])):
            g = [r for r in R if f(r)]
            row[ad] = len(g); row[ad + "_onay"] = sum(r["cemal"] == "✓" for r in g)
        T2.append(row)
    # T3
    T3 = []
    for kapsam, R in (("S kolu", [r for r in T1 if r["kol"] == "S"]), ("bütün set", T1)):
        for m, _ac in KB_OLCULER:
            pv = [_kb_nan(r.get(m)) for r in R if r["cemal"] == "✓"]
            nv = [_kb_nan(r.get(m)) for r in R if r["cemal"] == "✗"]
            auc, na, nn = kb_auc(pv, nv)
            pf = [x for x in pv if np.isfinite(x)]; nf = [x for x in nv if np.isfinite(x)]
            T3.append({"kapsam": kapsam, "olcu": m, "n_onay": na, "n_ret": nn,
                       "onay_ort": float(np.median(pf)) if pf else float("nan"), "onay_min": min(pf) if pf else float("nan"),
                       "onay_max": max(pf) if pf else float("nan"), "ret_ort": float(np.median(nf)) if nf else float("nan"),
                       "ret_min": min(nf) if nf else float("nan"), "ret_max": max(nf) if nf else float("nan"), "AUC": auc})
    sonuc = {"surum": KB_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "T1": T1, "T2": T2, "T3": T3}
    _kb_json(KB_OLC, sonuc)
    kol = ["sayfa", "kol", "cemal", "goz", "sembol", "pazar", "T", "pencere_bas", "L", "S"] + [m for m, _ in KB_OLCULER] + ["KY", "KS", "TEPE104_n", "not"]
    pd.DataFrame(T1)[kol].to_csv(KB_CSV, index=False)
    kb_md()
    log_kb.info("olc bitti: T2 %s", T2[-1])
    return sonuc


# ============================================================ 6) ORNEK: T4
def kb_ornek_liste() -> List[Dict[str, Any]]:
    J = json.load(open(KB_ORNEK, encoding="utf-8"))
    out: List[Dict[str, Any]] = []
    gor = set()

    def ekle(kod: str, s: str, ilk: str, son: str, etiket: str, kaynak: str, ek: bool = False) -> None:
        k = (s, ilk, son)
        if k in gor:
            for x in out:
                if (x["sembol"], x["ilk"], x["son"]) == k:
                    x["kaynak"] += f" + {kaynak}"
            return
        gor.add(k)
        out.append({"kod": kod, "sembol": s, "ilk": ilk, "son": son, "etiket": etiket, "kaynak": kaynak, "ek": ek})
    ekbol = {o["kod"]: o for o in YR.YR_ORN_EK}
    for o in J.get("ornekler", []):
        ilk, son = o.get("bolge_ilk"), o.get("bolge_son")
        if not (ilk and son) and o["kod"] in ekbol:
            ilk, son = ekbol[o["kod"]]["ilk"], ekbol[o["kod"]]["son"]
        if not (ilk and son):
            continue
        ekle(o["kod"], o["sembol"].upper(), ilk, son, "olumlu" if o["tur"] == "olumlu" else "olumsuz", "ornekler")
    ci = J.get("cemal_isaret_2026_12_06", {})
    for tur, et in (("olumlu", "olumlu (Cemal'in kutusu)"), ("olumsuz", "olumsuz (✗ kod kutusu)"), ("onay", "olumlu (✓ kod kutusu)")):
        for o in ci.get(tur, []):
            ekle(o["kod"], o["sembol"].upper(), o["bolge_ilk"], o["bolge_son"], et, "cemal_isaret" + (f" ({o.get('panel')})" if o.get("panel") else ""))
    for o in J.get("cemal_ornek_2026_12_06", {}).get("isaretler", []):
        et = "olumsuz (✗ kod kutusu)" if o["karar"] == "✗" else "olumlu (Cemal'in kutusu)"
        ekle(o["kod"], o["sembol"].upper(), o["bolge_ilk"], o["bolge_son"], et, "cemal_ornek")
    for o in J.get("cemal_yuruyen_2026_12", {}).get("isaretler", []):
        et = "olumsuz (✗ kod kutusu)" if o["karar"] == "✗" else "olumlu (Cemal'in kutusu)"
        ekle(o["kod"], o["sembol"].upper(), o["bolge_ilk"], o["bolge_son"], et, "cemal_yuruyen (EK)", ek=True)
    return out


def kb_ornek() -> Dict[str, Any]:
    _kb_test_gecti()
    if not os.path.exists(KB_ESKI_FIYAT):
        raise KBHata(f"eski kök fiyatı yok: {KB_ESKI_FIYAT}")
    X = pd.read_pickle(KB_ESKI_FIYAT)
    son = pd.Timestamp(YR.YR_ESIK["veri_son"])
    T4 = []
    for c in kb_ornek_liste():
        r = dict(c)
        d = X["veri"].get(c["sembol"])
        if d is None or not len(d):
            r["durum"] = "VERİ YOK"
            T4.append(r)
            continue
        if d.index.max() > son:
            raise KBHata(f"K2: {c['sembol']} eski kökte {son.date()} sonrası bar")
        w = YR.yr_haftalik(d)
        fi, fs = YR._yr_cuma(c["ilk"]), YR._yr_cuma(c["son"])
        ix = [i for i, t in enumerate(w.index) if fi <= t <= fs]
        if not ix:
            r["durum"] = "VERİ YOK (kutu haftası yok)"
            T4.append(r)
            continue
        s, t = ix[0], ix[-1]
        wk = kb_kesik_w(d, w.index[t], t)
        o = kb_olcu(wk, s, t)
        r.update({"durum": "ok" if np.isfinite(o.get("S", np.nan)) else o.get("not", "skala yok"), "s_T": _d(w.index[s]), "T": _d(w.index[t])}, **o)
        if pd.Timestamp(c["son"]).weekday() != 4 and w.index[t] > pd.Timestamp(c["son"]):          # KB-H2: kutu sonrası günler son haftada
            ekg = int(((d.index > pd.Timestamp(c["son"])) & (d.index <= w.index[t])).sum())
            r["not"] = "; ".join(x for x in (r.get("not", ""), f"son gün Cuma değil: son haftada kutudan sonraki {ekg} işlem günü var") if x)
        T4.append(r)
    ana = [r for r in T4 if not r["ek"] and r["etiket"].startswith("olumlu") and r["durum"] == "ok"]
    ozet = {"olumlu_n": len(ana), "KY_kalan": [r["kod"] for r in ana if not r["KY"]], "KS_kalan": [r["kod"] for r in ana if not r["KS"]],
            "ikisi_gecen": [r["kod"] for r in ana if r["KY"] and r["KS"]],
            "olumsuz_n": sum(1 for r in T4 if not r["ek"] and r["etiket"].startswith("olumsuz") and r["durum"] == "ok"),
            "olumsuz_ikisi_gecen": [r["kod"] for r in T4 if not r["ek"] and r["etiket"].startswith("olumsuz") and r["durum"] == "ok" and r["KY"] and r["KS"]],
            "olcolemeyen": [f"{r['kod']} ({r['durum']})" for r in T4 if r["durum"] != "ok"],
            "son_gun_notu": [r["kod"] for r in T4 if "Cuma değil" in str(r.get("not", ""))]}
    sonuc = {"surum": KB_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "T4": T4, "ozet": ozet}
    _kb_json(KB_ORN, sonuc)
    kb_md()
    log_kb.info("ornek bitti: %s", ozet)
    return sonuc


# ============================================================ 7) SIKLIK: T5
def kb_siklik() -> Dict[str, Any]:
    _kb_test_gecti()
    E = KB_E
    X, K, A = kb_veri()
    cem, _goz = kb_etiket()
    U = K["sonuc"]["uygun"]
    W = {s: YR.yr_haftalik(X["veri"][s]) for pz in ("BIST", "ABD") for s in U[pz]}
    M = {s: kb_yk(W[s]) for s in W}
    T5: Dict[str, Any] = {"pazar": {}}
    for pz in ("BIST", "ABD", "Toplam"):
        ss = [s for s in W if pz == "Toplam" or s in U[pz]]
        r: Dict[str, Any] = {"hisse": len(ss)}
        for ad in ("YK4", "YK5a"):
            don = [(s, a) for s in ss for a, _ in kb_donem(M[s][ad]) if _kb_aralik(W[s].index[a])]
            ar = np.concatenate([np.array([_kb_aralik(x) for x in W[s].index]) & (np.arange(len(W[s])) >= 60) for s in ss])
            ak = np.concatenate([M[s][ad] > 0 for s in ss])
            kv = np.concatenate([np.arange(len(W[s])) >= 60 for s in ss])
            r[ad] = {"donem": len(don), "hisse": len({s for s, _ in don}), "aktif_pay_aralik": float(ak[ar].mean()), "aktif_hafta_aralik": int(ak[ar].sum()),
                     "hafta_aralik": int(ar.sum()), "aktif_pay_tum": float(ak[kv].mean())}
        T5["pazar"][pz] = r
    # karıştırılmış seri (yr_rastgele yöntemi; aynı tohum, 200 tekrar)
    rng = np.random.default_rng(YR.YR_ESIK["rastgele_tohum"])
    hazir = {}
    for s, w in W.items():
        b, O, C, H, Lo = YR.yr_dizi(w)
        hazir[s] = (np.log(O[1:] / C[:-1]), np.log(C[1:] / C[:-1]), b[1:], H[1:] / C[1:], Lo[1:] / C[1:], C[0], O[0], b[0], H[0], Lo[0])
    pay = {"YK4": [], "YK5a": []}
    for k in range(YR.YR_ESIK["rastgele_n"]):
        top = {"YK4": [0, 0], "YK5a": [0, 0]}
        for s, (gp, rt, bb, hh, ll, c0, o0, b0, h0, l0) in hazir.items():
            ix = rng.permutation(len(rt))
            Cn = c0 * np.exp(np.concatenate([[0.0], np.cumsum(rt[ix])]))
            On = np.concatenate([[o0], Cn[:-1] * np.exp(gp[ix])])
            bn = np.concatenate([[b0], bb[ix]])
            Hn = np.concatenate([[h0], Cn[1:] * hh[ix]])
            Ln = np.concatenate([[l0], Cn[1:] * ll[ix]])
            kv = np.arange(len(bn)) >= 60
            for ad, (g3, ky) in (("YK4", (E["g3_yk4"], None)), ("YK5a", (E["ks"], E["ky"]))):
                Mx = kb_matris(bn, On, Cn, Hn, Ln, g3=g3, ky=ky)
                top[ad][0] += int((Mx[kv] > 0).sum()); top[ad][1] += int(kv.sum())
        for ad in pay:
            pay[ad].append(top[ad][0] / max(top[ad][1], 1))
        if (k + 1) % 50 == 0:
            log_kb.info("karıştırma %d / %d", k + 1, YR.YR_ESIK["rastgele_n"])
    T5["karistirma"] = {ad: {"ort": float(np.mean(v)), "q05": float(np.quantile(v, 0.05)), "q95": float(np.quantile(v, 0.95)),
                             "gercek_pay_tum": T5["pazar"]["Toplam"][ad]["aktif_pay_tum"],
                             "ust_oran": float((np.array(v) >= T5["pazar"]["Toplam"][ad]["aktif_pay_tum"]).mean())} for ad, v in pay.items()}
    # kör setin S sayfaları
    Ssay = []
    for p in sorted([p for p in A if p["kol"] == "S"], key=lambda x: x["sayfa"]):
        s = p["sembol"]; t = int(p["t"])
        D = [x for x in K["R"][s]["D"][0.75] if int(x["t_ilk"]) == t]
        if len(D) != 1:
            raise KBHata(f"sayfa {p['sayfa']}: YK4 dönemi bulunamadı")
        t_son = int(D[0]["t_son"])
        m5 = M[s]["YK5a"]
        ilk5 = next((u for u in range(t, t_son + 1) if m5[u] > 0), None)
        Ssay.append({"sayfa": p["sayfa"], "cemal": cem[p["sayfa"]], "yk4_donem_hafta": t_son - t + 1, "yk5a_t_aktif": bool(m5[t] > 0),
                     "yk5a_donem_ici_hafta": int((m5[t:t_son + 1] > 0).sum()), "kayma": (ilk5 - t) if ilk5 is not None else None})
    T5["S_sayfa"] = Ssay
    sonuc = {"surum": KB_SURUM, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "T5": T5}
    _kb_json(KB_SIK, sonuc)
    kb_md()
    log_kb.info("siklik bitti: %s", T5["pazar"]["Toplam"])
    return sonuc


# ============================================================ 8) RAPOR
def _kb_oku(yol: str) -> Optional[Dict[str, Any]]:
    return json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else None


def _kb_t2(T2: List[Dict[str, Any]]) -> List[str]:
    L = ["| kol | sayfa | ✓ | KY geçen (✓) | KS geçen (✓) | KY + KS geçen (✓) |", "|---|---|---|---|---|---|"]
    for r in T2:
        L.append(f"| {r['kol']} | {r['n']} | {r['onay']} | {r['KY']} ({r['KY_onay']}) | {r['KS']} ({r['KS_onay']}) | {r['KY+KS']} ({r['KY+KS_onay']}) |")
    return L


def _kb_t3_sira(T3: List[Dict[str, Any]], kapsam: str) -> List[Dict[str, Any]]:
    R = [r for r in T3 if r["kapsam"] == kapsam and r["AUC"] is not None and np.isfinite(_kb_nan(r["AUC"]))]
    return sorted(R, key=lambda r: -abs(r["AUC"] - 0.5))


def _kb_t3_satir(r: Dict[str, Any]) -> str:
    return (f"| {r['olcu']} | {_f(r['onay_ort'])} [{_f(r['onay_min'])} .. {_f(r['onay_max'])}] | {_f(r['ret_ort'])} [{_f(r['ret_min'])} .. "
            f"{_f(r['ret_max'])}] | {_f(r['AUC'])} | {r['n_onay']} / {r['n_ret']} |")


def _kb_t5(T5: Dict[str, Any]) -> List[str]:
    L = ["| pazar | hisse | YK4 dönem (hisse) | YK4 aktif hafta payı (aralık) | YK5a dönem (hisse) | YK5a aktif hafta payı (aralık) | YK5a pay (bütün karar haftaları) |",
         "|---|---|---|---|---|---|---|"]
    for pz, r in T5["pazar"].items():
        L.append(f"| {pz} | {r['hisse']} | {r['YK4']['donem']} ({r['YK4']['hisse']}) | {YR._yuz(r['YK4']['aktif_pay_aralik'])} | "
                 f"{r['YK5a']['donem']} ({r['YK5a']['hisse']}) | {YR._yuz(r['YK5a']['aktif_pay_aralik'], 2)} | {YR._yuz(r['YK5a']['aktif_pay_tum'], 2)} |")
    k = T5["karistirma"]
    L += ["", "Karıştırılmış seri (yr_rastgele yöntemi, 200 tekrar; pay = aktif hafta / bütün karar haftaları):", "",
          "| dedektör | gerçek | karıştırılmış ortalama [%5 .. %95] | karıştırılmış >= gerçek payı |", "|---|---|---|---|"]
    for ad in ("YK4", "YK5a"):
        L.append(f"| {ad} | {YR._yuz(k[ad]['gercek_pay_tum'], 2)} | {YR._yuz(k[ad]['ort'], 2)} [{YR._yuz(k[ad]['q05'], 2)} .. {YR._yuz(k[ad]['q95'], 2)}] | "
                 f"{_f(k[ad]['ust_oran'])} |")
    L += ["", "Kör setin S sayfaları (▲ = sayfa t; kayma = YK4 dönemi içindeki ilk YK5a aktif hafta - t):", "",
          "| sayfa | Cemal | YK4 dönemi (hafta) | YK5a t'de aktif | YK5a dönem içi aktif hafta | ▲ kayması (hafta) |", "|---|---|---|---|---|---|"]
    for r in T5["S_sayfa"]:
        L.append(f"| {r['sayfa']} | {r['cemal']} | {r['yk4_donem_hafta']} | {'evet' if r['yk5a_t_aktif'] else 'hayır'} | {r['yk5a_donem_ici_hafta']} | "
                 f"{'yok' if r['kayma'] is None else r['kayma']} |")
    return L


def _kb_t4_ozet(oz: Dict[str, Any]) -> List[str]:
    return [f"- Cemal'in olumlu kutuları (ölçülebilen, EK hariç): {oz['olumlu_n']}; KY'den kalan {len(oz['KY_kalan'])}: {', '.join(oz['KY_kalan']) or '-'}; "
            f"KS'den kalan {len(oz['KS_kalan'])}: {', '.join(oz['KS_kalan']) or '-'}; ikisinden geçen {len(oz['ikisi_gecen'])}: {', '.join(oz['ikisi_gecen']) or '-'}.",
            f"- Olumsuzlar (ölçülebilen): {oz['olumsuz_n']}; KY + KS'den geçen {len(oz['olumsuz_ikisi_gecen'])}: {', '.join(oz['olumsuz_ikisi_gecen']) or '-'}.",
            f"- Ölçülemeyen: {', '.join(oz['olcolemeyen']) or '-'}.",
            f"- Son günü Cuma olmayan (son haftada kutu sonrası 1 - 3 gün var; KB-H2): {', '.join(oz.get('son_gun_notu', [])) or '-'}.",
            "- Kısa kutular (< 9 hafta; çoğu Cemal'in v4 6 haftalık kod pencereleri ve günlük panel kutuları) YK4 / YK5a'nın en az 9 haftasına "
            "uymaz; ölçüleri bilgi."]


def kb_md() -> str:
    T = _kb_oku(KB_TEST); O = _kb_oku(KB_OLC); R = _kb_oku(KB_ORN); Q = _kb_oku(KB_SIK)
    L = [f"# KÜÇÜK MUM KÖR SET BETİMİ + YK5a ADAY KAPILARI ({KB_ETIKET})", "",
         f"Kod: arastirma_cikti/oneri/kucuk_mum_kor_betim.py ({KB_SURUM}). İş tanımı: KUCUK_MUM_KOR_BETIM_IS_TANIMI_2026-12-06.md; ön kayıt: "
         "KUCUK_MUM_KOR_BETIM_KONTROL.md.", "",
         "YALNIZ ÖLÇÜM / BETİMLEME. Kutudan sonraki getiri / hareket ölçülmedi. Her ölçü karar anında (t haftası) ham verinin t Cuma'sında "
         "fiziksel kesilmesiyle hesaplandı. n küçük (✓ 5 / ✗ 27; S kolunda 4 / 12): tablolar betimlemedir, kural değildir. KY (DUSUS_S >= 3,00) "
         "ve KS (YON_S >= -0,50) eşikleri kör set işaretleri görüldükten SONRA yazıldı: kör sette geçiş sayıları IN-SAMPLE'dır. TESPİT ONAYI YOK.", ""]
    if T:
        L += ["## Test", "",
              f"- (a) kesme: {', '.join(T['a']['hisse'])}; {T['a']['kesik_karar']} kesik YK5a kararı (aktif {T['a']['kesik_aktif']}), kesik / tam fark "
              f"{T['a']['fark']}; sızıntılı kopya fark {T['a']['sizintili_fark']}; 32 sayfa ölçüsü kesik / tam fark {len(T['a']['olcu_fark'])}.",
              f"- (b) YK4 yolu: kos_sonuc ile fark {T['b']['yk4_kos_fark_hafta']} hafta; dönem (▲ aralıkta) {T['b']['yk4_donem_aralik']} (kos "
              f"{T['b']['kos_donem_aralik']}, beklenen {T['b']['beklenen']}); döngü / vektör fark YK4 {T['b']['dongu_vektor_fark_yk4']}, YK5a "
              f"{T['b']['dongu_vektor_fark_yk5a']} ({T['b']['karar_hafta']} karar haftası).",
              "- (c) sentetik: " + "; ".join(f"{r['ad']} {'geçti' if r['gecti'] else 'KALDI'} (YK4 aktif {r['yk4_aktif']}, YK5a aktif {r['yk5a_aktif']}"
                                              + (f", DUSUS_S {_f(r.get('DUSUS_S'))}, YON_S {_f(r.get('YON_S'), 2, True)}" if 'DUSUS_S' in r else "") + ")"
                                              for r in T["c"]["vakalar"]) + ".",
              f"- K11: S / YON_S / gövde YUK_S / küçük mum sayısı anahtar_kor.json ile fark {len(T['k11']['fark'])}.",
              f"- Sonuç: {'GEÇTİ' if T['gecti'] else 'GEÇMEDİ'}.", ""]
    if O:
        L += ["## T2: aday kapılardan geçen sayfalar (in-sample)", ""] + _kb_t2(O["T2"]) + [""]
        L += ["## T3: ✓ / ✗ ölçü dağılımı ve AUC (betimleme)", "",
              "AUC = rastgele bir ✓ sayfasının değerinin rastgele bir ✗ sayfasınınkinden KÜÇÜK olma payı (0,5 = ayırmıyor; 0'a yakın = ✓ daha büyük). "
              "Hücre: ortanca [en küçük .. en büyük]. Sıra |AUC - 0,5| büyükten küçüğe.", ""]
        for kapsam in ("bütün set", "S kolu"):
            L += [f"### {kapsam}", "", "| ölçü | ✓ | ✗ | AUC | n ✓ / ✗ |", "|---|---|---|---|---|"]
            L += [_kb_t3_satir(r) for r in _kb_t3_sira(O["T3"], kapsam)] + [""]
        L += ["Ölçü tanımları: " + "; ".join(f"{m} = {a}" for m, a in KB_OLCULER) + ".", ""]
        L += ["## T1: 32 sayfa (karar anı t)", "",
              "| s. | kol | C | göz | L | S | M1 | M2 | M3 | M4 | M5 | M6 | M6b | M7 | M8 | M9 | M10 | M11 | M11b | M12 | M13 | M14 | M15 | M16 | M17 | KY | KS |",
              "|" + "---|" * 27]
        for r in O["T1"]:
            vals = [_f(r.get(m)) if m not in ("M10_YON_S", "M12_ONCE8_S", "M13_DIP_SAV_S") else _f(r.get(m), 2, True) for m, _ in KB_OLCULER]
            L.append(f"| {r['sayfa']} | {r['kol']} | {r['cemal']} | {r['goz']} | {r['L']} | {_f(r['S'], 3)} | " + " | ".join(vals) +
                     f" | {'✓' if r['KY'] else '-'} | {'✓' if r['KS'] else '-'} |")
        L += ["", "Sembol, pazar, t tarihi ve notlar csv'de (kucuk_mum_kor_betim_2026-12-06.csv).", ""]
    if R:
        L += ["## T4: Cemal'in önceki örnekleri (karar anı = kutunun son haftası; etiketler GERİYE BAKIŞLI)", ""] + _kb_t4_ozet(R["ozet"]) + [""]
        L += ["| kod | etiket | kaynak | kutu haftaları | L | M1 | M3 | M5 | M6 DUSUS_S | M7 | M10 YON_S | M11 YUK_S | M13 | M14 | KY | KS | not |",
              "|" + "---|" * 17]
        for r in R["T4"]:
            if r["durum"] != "ok":
                L.append(f"| {r['kod']} | {r['etiket']} | {r['kaynak']} | {r['ilk']} .. {r['son']} | - | - | - | - | - | - | - | - | - | - | - | - | {r['durum']} |")
                continue
            L.append(f"| {r['kod']}{' (EK)' if r['ek'] else ''} | {r['etiket']} | {r['kaynak']} | {r['s_T']} .. {r['T']} | {r['L']} | {_f(r['M1_KUCUKLUK'])} | "
                     f"{_f(r['M3_YUZDELIK'])} | {_f(r['M5_KARSITLIK'])} | {_f(r['M6_DUSUS_S'])} | {_f(r['M7_KONUM104'])} | {_f(r['M10_YON_S'], 2, True)} | "
                     f"{_f(r['M11_YUK_S'])} | {_f(r['M13_DIP_SAV_S'], 2, True)} | {_f(r['M14_FITIL_ORAN'])} | {'✓' if r['KY'] else '-'} | {'✓' if r['KS'] else '-'} | {r.get('not') or ''} |")
        L += [""]
    if Q:
        L += ["## T5: sıklık (40 hisse; ▲ 2016-01-01 .. 2026-05-29)", ""] + _kb_t5(Q["T5"]) + [""]
    L += ["## ÖNERİ (uygulanmadı)", ""] + [f"- {h}" for h in KB_ONERI] + [""]
    L += ["## HATA", ""] + ([f"- {h}" for h in KB_HATA] or ["- Yok (bu koşuda)."]) + [""]
    metin = "\n".join(L)
    _kb_yaz(KB_RAPOR, metin)
    return metin


def kb_bitti() -> str:
    T = _kb_oku(KB_TEST); O = _kb_oku(KB_OLC); R = _kb_oku(KB_ORN); Q = _kb_oku(KB_SIK)
    if not (T and O and R and Q):
        raise KBHata("bitti: test / olc / ornek / siklik sonuçlarının hepsi gerekli")
    deg = _kb_yasak_denetim()
    if deg:
        raise KBHata(f"yasak dosyalarda değişiklik: {deg}")
    kb_md()
    G = _kb_oku(KB_GUNLUK) or []
    L = [f"# BITTI_BETIM ({KB_ETIKET}; {KB_SURUM})", "",
         "Yalnız ölçüm; sonrası yok; n küçük (betimleme); KY / KS in-sample. Rapor: arastirma_cikti/oneri/KUCUK_MUM_KOR_BETIM_2026-12-06.md", "",
         "## T2", ""] + _kb_t2(O["T2"]) + ["", "## T3: en ayırıcı 6 ölçü (bütün set, |AUC - 0,5|)", "",
                                          "| ölçü | ✓ ortanca [min .. max] | ✗ ortanca [min .. max] | AUC | n |", "|---|---|---|---|---|"]
    L += [_kb_t3_satir(r) for r in _kb_t3_sira(O["T3"], "bütün set")[:6]]
    L += ["", "S kolu (4 / 12) aynı sırayla ilk 6:", "", "| ölçü | ✓ | ✗ | AUC | n |", "|---|---|---|---|---|"]
    L += [_kb_t3_satir(r) for r in _kb_t3_sira(O["T3"], "S kolu")[:6]]
    L += ["", "## T4 özeti (geriye bakışlı etiketler)", ""] + _kb_t4_ozet(R["ozet"])
    L += ["", "## T5", ""] + _kb_t5(Q["T5"])
    L += ["", "## KONTROL LİSTESİ", "", "KUCUK_MUM_KOR_BETIM_KONTROL.md: K1-K13 EVET (K5, K14 UYGULANMAZ); `olc` kontrol kapısından geçti. "
          f"Test: (a) kesme fark {T['a']['fark']} / sızıntılı {T['a']['sizintili_fark']}; (b) YK4 = kos ({T['b']['yk4_donem_aralik']} dönem); (c) sentetik "
          f"{'geçti' if T['c']['gecti'] else 'KALDI'}; K11 anahtar fark {len(T['k11']['fark'])}. Yasak dosyalar değişmedi (git status).",
          "", "## ÖNERİ (uygulanmadı)", ""] + [f"- {h}" for h in KB_ONERI] + ["", "## HATA", ""] + ([f"- {h}" for h in KB_HATA] or ["- Yok."])
    L += ["", "## Koşulan komutlar ve EXIT", ""] + [f"- {g['zaman'][:19]} `{g['komut']}` EXIT {g['exit']}" + (f" ({g['not']})" if g.get("not") else "") for g in G]
    L += [f"- `bitti` EXIT 0 (bu dosya)"]
    metin = "\n".join(L) + "\n"
    _kb_yaz(KB_BITTI, metin)
    return metin


# ============================================================ 9) çakışma kapısı + ana
def _cakisma_kontrol_kb(_once=_CK_ONCE_KB, _dosya="kucuk_mum_kor_betim.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_KB", "_CK_KAYIT", "_cakisma_kontrol_kb", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "math", "re", "hashlib", "subprocess", "logging", "argparse", "traceback", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "KS", "YR", "BD", "_p", "_h", "_f", "_d")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_kb()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=KB_SURUM)
    ap.add_argument("komut", choices=["test", "olc", "ornek", "siklik", "bitti"])
    a = ap.parse_args()
    try:
        if a.komut == "test":
            kb_test()
        elif a.komut == "olc":
            kb_olc()
        elif a.komut == "ornek":
            kb_ornek()
        elif a.komut == "siklik":
            kb_siklik()
        else:
            kb_bitti()
        _kb_gunluk(a.komut, 0)
    except Exception as ex:
        log_kb.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        try:
            _kb_gunluk(a.komut, 1, str(ex))
        except Exception:
            pass
        sys.exit(1)
