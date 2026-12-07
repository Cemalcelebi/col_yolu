# -*- coding: utf-8 -*-
"""
kucuk_mum_zemin_tara.py - KÜÇÜK MUM · ZEMİN CANLI TARAMA (kod + göz; BIST, karar günü 2026-12-04) - 7 Aralık 2026

İş tanımı (ön kayıt, commit'li 09a2be6, DEĞİŞMEZ): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_IS_TANIMI_2026-12-07.md (BÖLÜM A)
Ön kayıt (kontrol listesi): arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_KONTROL.md (`aday`dan önce ik_kontrol_kapisi)
Tanım: ZEMİN v3 AYNEN (kucuk_mum_zemin3.py; Z3_E değişmez). Veri hazırlığı ve çizim kör setle AYNI (kucuk_mum_zemin_kor.py; yalnız
içe aktarılır). ADAY = karar gününde kesilmiş seride Z3'ün son bölgesi acik == True VE gecerli == True. V1 - V3 veri kapılarıdır
(desen kapısı değil). Aday listesidir: ölçülmüş sinyal değildir; getiri / isabet / sonrası ölçülmez, yazılmaz.

KÖRLÜK (levha): ad, tarih, gerçek fiyat yok; A no -> hisse / kol eşlemesi yalnız KM_SCR/zemin_tara/aday_anahtar.json'da; rapor ve
günlükte yalnız toplam sayılar. Adlı PDF ancak ana modelin yargısıyla (`pdf --yargi`) üretilir.

Komutlar (KM_SCR=<scratchpad>/oneri_zemin zorunlu; çalışma klasörü KM_SCR/zemin_tara/):
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara.py test
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara.py indir --karar 2026-12-04
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara.py aday --karar 2026-12-04
  python arastirma_cikti/oneri/kucuk_mum_zemin_tara.py pdf --karar 2026-12-04 --yargi <json> [--teyit <json>] [--cikti <klasör>]
EXIT: 0 tamam; 1 hata; 2 indirme başarısı < %80; 3 yargı eksik / geçersiz.
"""
from __future__ import annotations

import argparse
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

_CK_ONCE_ZT = {k: id(v) for k, v in globals().items()}

try:
    _ZT_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _ZT_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_zemin_tara.py"))
ZT_KLASOR = os.path.dirname(_ZT_DOSYA)
ZT_KOK = os.path.dirname(os.path.dirname(ZT_KLASOR))
for _p in (ZT_KOK, ZT_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import kucuk_mum_zemin_kor as ZK      # noqa: E402  (DEĞİŞTİRİLMEZ; evren, hesap kalıbı, çizim, düzen denetimi)
ZK.log_zk.disabled = True               # kör setin günlüğüne yazılmasın (çalışma anı ayarı; dosya değişmez)
Z3 = ZK.Z3
Z3.log_z3.disabled = True
ZM = ZK.ZM
ZM.log_zm.disabled = True

ZT_SURUM = "kucuk_mum_zemin_tara 1.0 (2026-12-07)"
ZT_KARAR = "2026-12-04"
ZT_DIR = os.path.join(ZM.ZM_SCR, "zemin_tara")
ZT_LEVHA_DIR = os.path.join(ZT_DIR, "levha")
for _d in (ZT_DIR, ZT_LEVHA_DIR):
    os.makedirs(_d, exist_ok=True)
ZT_ONKAYIT = os.path.join(ZT_KLASOR, "KUCUK_MUM_ZEMIN_TARA_KONTROL.md")
ZT_FIYAT = os.path.join(ZT_DIR, "fiyat.pkl")                       # ham fiyat (repoya konmaz)
ZT_INDIR = os.path.join(ZT_DIR, "zemin_tara_indir.json")
ZT_ANAHTAR = os.path.join(ZT_DIR, "aday_anahtar.json")             # A no -> kol / hisse (rapora yazılmaz)
ZT_ADAY_OZET = os.path.join(ZT_DIR, "aday_ozet.json")              # yalnız sayılar
ZT_TEST = os.path.join(ZT_DIR, "zemin_tara_test.json")
ZT_GUNLUK = os.path.join(ZT_DIR, "komut_gunlugu_zemin_tara.json")
ZT_BITTI = os.path.join(ZT_DIR, "BITTI_ADAY")
ZT_E: Dict[str, Any] = {"tohum": 20261209, "veri_bas": "2013-01-01", "basari_min": 0.80, "karar_bar_min": 0.90,
                        "cerceve": dict(ZK.ZK_E["cerceve"]), "islem_n": 20, "islem_min": 15, "bosluk_ln": 0.25, "takvim_pay": 0.50,
                        "rast_bolu": 8, "rast_min": 6, "rast_max": 12, "levha_n": 6, "levha_px": (1600, 1560),
                        "hucre_in": (8.0, 5.2), "hucre_dpi": 100, "sayfa_in": (11.69, 8.27), "tablo_satir": 28}
ZT_ETIKET = ("EVET", "KISMEN", "HAYIR")
ZT_TEYIT = ("temiz", "devralma", "tedbir", "teyit_edilemedi")
ZT_ADLAR = {"gunluk": "günlük", "haftalik": "haftalık"}
ZT_BILGI = ("YUK", "NET", "kayma", "YER", "YER_deger", "kucuk_pay", "BG_son_ilk", "once60_bolge")
ZT_YASAK = ZK.ZK_YASAK + ["arastirma_cikti/oneri/kucuk_mum_zemin_kor.py", "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_IS_TANIMI_2026-12-07.md",
                          "arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_KOR_KONTROL.md"]


def zt_cikti_yollari(karar: str, cikti: Optional[str] = None) -> Dict[str, str]:
    kl = cikti or ZT_KLASOR
    return {"pdf": os.path.join(kl, f"KUCUK_MUM_ZEMIN_TARA_{karar}.pdf"), "csv": os.path.join(kl, f"kucuk_mum_zemin_tara_{karar}.csv"),
            "md": os.path.join(kl, f"KUCUK_MUM_ZEMIN_TARA_{karar}.md")}


log_zt = logging.getLogger("kucuk_mum_zemin_tara")
if not log_zt.handlers:
    log_zt.setLevel(logging.INFO)
    log_zt.propagate = False
    _fmt_zt = logging.Formatter("%(asctime)s %(levelname)s zemin_tara: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(ZT_DIR, "zemin_tara.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_zt)
        log_zt.addHandler(_h)


class ZTHata(RuntimeError):
    def __init__(self, mesaj: str, kod: int = 1):
        super().__init__(mesaj)
        self.kod = kod


def _zt_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(ZT_GUNLUK, encoding="utf-8")) if os.path.exists(ZT_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:600]})
    ZM._zm_json(ZT_GUNLUK, G)


def _zt_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + ZT_YASAK, cwd=ZT_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=ZT_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if not x.startswith("??")]
    return sorted(set(deg))


def _zt_d(t: Any) -> str:
    return str(pd.Timestamp(t).date())


# ============================================================ 1) İNDİR (3.1)
def zt_indir(karar: str) -> Dict[str, Any]:
    """Bütün evren (sektor_BIST.csv; dışlama YOK); Yahoo günlük <S>.IS 2013-01-01'den; zk_indir biçimi (auto_adjust=False, Adj Close,
    tek deneme); karar gününden SONRAKİ bar atılır."""
    E = ZT_E
    import yfinance as yf
    ev = ZK._evren()
    kt = pd.Timestamp(karar)
    veri: Dict[str, pd.DataFrame] = {}
    durum: List[Dict[str, Any]] = []
    for i, s in enumerate(ev, 1):
        try:
            d = yf.download(f"{s}.IS", start=E["veri_bas"], auto_adjust=False, actions=False, progress=False, threads=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].dropna(how="all")
            d.index = pd.to_datetime(d.index).tz_localize(None)
            d = d[d.index <= kt]
            ok = len(d) > 0
            durum.append({"sembol": s, "satir": int(len(d)), "basari": ok, "karar_bar": bool(ok and d.index[-1] == kt)})
            if ok:
                veri[s] = d
        except Exception as e:  # noqa: BLE001
            durum.append({"sembol": s, "basari": False, "karar_bar": False, "hata": str(e)[:200]})
        if i % 50 == 0:
            log_zt.info("indir: %d / %d (başarılı %d)", i, len(ev), len(veri))
    pd.to_pickle({"veri": veri, "durum": durum, "karar": karar}, ZT_FIYAT)
    bas_n = sum(d["basari"] for d in durum)
    kb_n = sum(d["karar_bar"] for d in durum)
    bas = bas_n / max(1, len(durum))
    kb = kb_n / max(1, bas_n)
    R = {"surum": ZT_SURUM, "karar": karar, "evren": len(ev), "deneme": len(durum), "basarili": int(bas_n), "basari_payi": bas,
         "karar_bar": int(kb_n), "karar_bar_payi": kb, "eksik_veri_uyarisi": bool(kb < E["karar_bar_min"]), "fiyat_sha": ZM._zm_sha(ZT_FIYAT)}
    ZM._zm_json(ZT_INDIR, R)
    log_zt.info("indir: deneme %d, başarılı %d (%.3f), karar günü barı %d (%.3f)", R["deneme"], bas_n, bas, kb_n, kb)
    if bas < E["basari_min"]:
        raise ZTHata(f"indirme başarısı {bas:.2f} < {E['basari_min']}", 2)
    return R


# ============================================================ 2) HİSSE HESABI (3.2)
def zt_takvim(veri: Dict[str, pd.DataFrame], karar: str) -> pd.DatetimeIndex:
    """İşlem günü takvimi: karar gününe kadar, indirilen sembollerin en az yarısında satırı olan günler."""
    kt = pd.Timestamp(karar)
    say = pd.Series(np.concatenate([d.index[d.index <= kt].to_numpy() for d in veri.values()])).value_counts()
    g = say[say >= ZT_E["takvim_pay"] * len(veri)].index
    return pd.DatetimeIndex(sorted(g))


def zt_islem(d_ham: pd.DataFrame, takvim20: pd.DatetimeIndex) -> int:
    """V2: takvimin son 20 işlem gününde geçerli bar (hacim > 0 ve H > L) sayısı (ham, karar gününde kesik veri)."""
    g = d_ham[(d_ham["Volume"] > 0) & (d_ham["High"] > d_ham["Low"])]
    return int(g.index.isin(takvim20).sum())


def zt_bosluk(xg: pd.DataFrame, bas: pd.Timestamp) -> List[Tuple[str, float]]:
    """V3: düzeltilmiş geçerli günlük seride, tarihi >= bas olan barlarda |ln(açılış / önceki kapanış)| > 0,25."""
    O = xg["Open"].to_numpy(float)
    C = xg["Close"].to_numpy(float)
    if len(C) < 2:
        return []
    ln = np.log(O[1:] / C[:-1])
    idx = xg.index[1:]
    m = (np.abs(ln) > ZT_E["bosluk_ln"]) & (idx >= bas)
    return [(_zt_d(t), float(v)) for t, v in zip(idx[m], ln[m])]


def _zt_cerceve_bas(x: pd.DataFrame, per: str, a: int) -> pd.Timestamp:
    """Çerçevenin ilk mumunun ilk günü (haftalıkta hafta Cuma'sından 6 gün önce)."""
    t = pd.Timestamp(x.index[a])
    return t - pd.Timedelta(days=6) if per == "haftalik" else t


def zt_hisse(d_ham: pd.DataFrame, karar: str, takvim20: pd.DatetimeIndex) -> Dict[str, Any]:
    """Karar gününde kesik ham -> z3_hazirla(d, False) -> z3_seriler -> z3_sw -> z3_tara -> z3_bilgi (ZK._zk_hesap kalıbı).
    Dönüş: periyot başına seri, bölgeler, aday (son bölge açık ve geçerli; V1 - V3 notlarıyla) ya da None."""
    E = ZT_E
    kt = pd.Timestamp(karar)
    d = d_ham[d_ham.index <= kt]
    dd, duz = Z3.z3_hazirla(d, False)
    islem = zt_islem(d, takvim20)
    V = Z3.z3_seriler(dd)
    xg = V["gunluk"]
    out: Dict[str, Any] = {"islem": islem, "duzeltme": duz, "xg": xg, "karar_bar": bool(len(xg) and xg.index[-1] == kt), "per": {}}
    for per in ("haftalik", "gunluk"):
        x, T = ZK._zk_hesap(dd, per)
        P: Dict[str, Any] = {"x": x, "bolge": T["bolge"], "aday": None}
        out["per"][per] = P
        if not T["bolge"] or len(x) == 0:
            continue
        r = T["bolge"][-1]
        if not (r["acik"] and r["gecerli"]):
            continue
        son = len(x) - 1
        cer = E["cerceve"][per]
        Cl = float(x["Close"].iloc[-1])
        yer = "içinde" if r["lo"] <= Cl <= r["hi"] else ("üstünde" if Cl > r["hi"] else "altında")
        b = {"periyot": per, "s": int(r["s"]), "e": int(r["e"]), "son_idx": son, "n": int(r["n"]), "k": int(r["k"]),
             "lo": float(r["lo"]), "hi": float(r["hi"]), "ilk": _zt_d(x.index[r["s"]]), "son": _zt_d(x.index[r["e"]]),
             "son_mum": _zt_d(x.index[son]), "son_kucukten_beri": int(son - r["e"]), "karar_kapanis_yer": yer,
             "bilgi": {k: r[k] for k in ZT_BILGI}, "V1": bool(r["s"] >= cer), "V2": bool(islem >= E["islem_min"]), "bosluk": [], "notlar": []}
        if b["V1"]:
            b["bosluk"] = zt_bosluk(xg, _zt_cerceve_bas(x, per, r["s"] - cer))
        if not out["karar_bar"]:
            b["notlar"].append("karar günü barı yok")
        if b["bosluk"]:
            b["notlar"].append("BOŞLUK")
        if not b["V2"]:
            b["notlar"].append("İŞLEM AZ")
        b["durum"] = "V1" if not b["V1"] else ("İŞLEM AZ" if not b["V2"] else ("BOŞLUK" if b["bosluk"] else "ADAY"))
        P["aday"] = b
    return out


# ============================================================ 3) RASTGELE PENCERE (3.2)
def zt_rastgele(adaylar: List[Dict[str, Any]], havuz: Dict[Tuple[str, str], Dict[str, Any]], tohum: int, n: int) -> List[Dict[str, Any]]:
    """Adayı OLMAYAN hisselerden; periyot ve uzunluk rastgele çekilen bir adayınkiyle aynı; pencere karar gününde (serinin son mumu)
    biter; Z3'ün hiçbir geçerli bölgesiyle kesişmez; V1 - V3 aynen. Kutu = penceredeki gövdelerin aralığı (zk_rastgele_pencere kalıbı).
    havuz[(hisse, per)] = {"x", "bolge", "islem", "xg"}."""
    E = ZT_E
    if not adaylar or n <= 0:
        return []
    rng = np.random.default_rng(tohum + 1)
    hisseler = sorted({k[0] for k in havuz})
    out: List[Dict[str, Any]] = []
    deneme = 0
    while len(out) < n:
        deneme += 1
        if deneme > 20000:
            raise ZTHata("rastgele pencere bulunamadı")
        ref = adaylar[int(rng.integers(len(adaylar)))]
        per, L = ref["periyot"], ref["n"]
        s = hisseler[int(rng.integers(len(hisseler)))]
        H = havuz.get((s, per))
        if H is None or any(o["hisse"] == s for o in out):
            continue
        x = H["x"]
        cer = E["cerceve"][per]
        e = len(x) - 1
        a = e - L + 1
        if a < cer:                                         # V1
            continue
        if H["islem"] < E["islem_min"]:                     # V2
            continue
        if any(q["gecerli"] and q["s"] <= e and q["e"] >= a for q in H["bolge"]):
            continue
        if zt_bosluk(H["xg"], _zt_cerceve_bas(x, per, a - cer)):   # V3
            continue
        O = x["Open"].to_numpy(float)[a:e + 1]
        C = x["Close"].to_numpy(float)[a:e + 1]
        out.append({"hisse": s, "periyot": per, "s": a, "e": e, "son_idx": e, "n": L, "k": None, "lo": float(np.minimum(O, C).min()),
                    "hi": float(np.maximum(O, C).max()), "ilk": _zt_d(x.index[a]), "son": _zt_d(x.index[e]), "son_mum": _zt_d(x.index[e]),
                    "son_kucukten_beri": None, "karar_kapanis_yer": None, "bilgi": {}, "bosluk": [], "notlar": [], "durum": "RASTGELE"})
    return out


def zt_karistir(sayfa: List[Dict[str, Any]], tohum: int) -> List[Dict[str, Any]]:
    sira = np.random.default_rng(tohum).permutation(len(sayfa))
    out = [dict(sayfa[i]) for i in sira]
    for i, b in enumerate(out, 1):
        b["ano"] = f"A{i:02d}"
    return out


# ============================================================ 4) ÇİZİM (ZK.zk_ciz aynen + karar gününe uzatma)
def _zt_olcekle(ax: Any, f: float) -> None:
    """Eksendeki bütün y koordinatlarını f ile çarpar (zk_ciz'in 'bölge = 100' ölçeğinden başka ölçeğe; çizim aynı kalır)."""
    from matplotlib.collections import LineCollection, PolyCollection
    from matplotlib.patches import Rectangle
    for ln in ax.lines:
        ln.set_ydata(np.asarray(ln.get_ydata(), float) * f)
    for c in ax.collections:
        if isinstance(c, LineCollection):
            c.set_segments([np.asarray(s, float) * np.array([1.0, f]) for s in c.get_segments()])
        elif isinstance(c, PolyCollection):
            for p in c.get_paths():
                p.vertices = np.asarray(p.vertices, float) * np.array([1.0, f])
            c.stale = True
        else:
            raise ZTHata(f"ölçekleme: beklenmeyen koleksiyon {type(c).__name__}")
    for p in ax.patches:
        if not isinstance(p, Rectangle):
            raise ZTHata(f"ölçekleme: beklenmeyen şekil {type(p).__name__}")
        p.set_y(p.get_y() * f)
        p.set_height(p.get_height() * f)
    y0, y1 = ax.get_ylim()
    ax.set_ylim(y0 * f, y1 * f)


def zt_ciz(plt: Any, x: pd.DataFrame, b: Dict[str, Any], baslik: str, figsize: Tuple[float, float], gercek: bool = False,
           onay_kutusu: bool = False) -> Any:
    """ZK.zk_ciz AYNEN çağrılır (doğrusal eksen, gri Bollinger(20, 2), y sınırı mumlardan, çerçeve = bölgeden önce 60 hafta / 90 gün);
    tek fark: sayfa KARAR GÜNÜNDE (serinin son mumu, b['son_idx']) biter; turuncu kutunun x aralığı bölgedir (ilk .. son küçük mum).
    gercek=False: fiyat = fiyat / bölgenin kapanış ortancası x 100 (x ekseni mum numarası). gercek=True: gerçek fiyat, x ekseninde tarih."""
    from matplotlib.patches import Rectangle
    s, e, z = b["s"], b["e"], b["son_idx"]
    fig = ZK.zk_ciz(plt, x, dict(b, e=z), baslik, figsize, onay_kutusu=onay_kutusu)
    ax = fig.axes[0]
    kutu = [p for p in ax.patches if isinstance(p, Rectangle) and p.get_facecolor()[:3] == _zt_turuncu()]
    if len(kutu) != 1:
        raise ZTHata(f"çizim: turuncu kutu {len(kutu)} (1 olmalı)")
    kutu[0].set_width(e - s + 1)
    C = x["Close"].to_numpy(float)
    med_cer = float(np.median(C[s:z + 1]))           # zk_ciz'in kullandığı ölçek (s .. karar günü)
    med_bol = float(np.median(C[s:e + 1]))           # bölgenin kapanış ortancası
    _zt_olcekle(ax, (med_cer / med_bol) if not gercek else (med_cer / 100.0))
    if gercek:
        a = s - ZT_E["cerceve"][b["periyot"]]
        n = z - a + 1
        adim = max(1, n // 7)
        tk = list(range(1, n + 1, adim))
        ax.set_xticks(tk)
        ax.set_xticklabels([x.index[a + i - 1].strftime("%Y-%m-%d") for i in tk], fontsize=9)
    return fig


def _zt_turuncu() -> Tuple[float, float, float]:
    from matplotlib.colors import to_rgb
    return tuple(float(v) for v in to_rgb("orange"))


def zt_levhalar(sayfalar: List[Dict[str, Any]], seri: Dict[Tuple[str, str], pd.DataFrame], semboller: set,
                klasor: str = ZT_LEVHA_DIR) -> List[str]:
    """6 hücre / levha (2 x 3), 1600 x 1560 piksel; başlık yalnız 'A07 · günlük · 44 mum'; her hücrede düzen denetimi (ad / tarih yok)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    E = ZT_E
    os.makedirs(klasor, exist_ok=True)
    for f in os.listdir(klasor):
        os.remove(os.path.join(klasor, f))
    hucre = os.path.join(klasor, "_hucre.png")
    W, Hh = E["levha_px"]
    cw, ch = W // 2, Hh // 3
    out = []
    for i in range(0, len(sayfalar), E["levha_n"]):
        lv = Image.new("RGB", (W, Hh), "white")
        for j, b in enumerate(sayfalar[i:i + E["levha_n"]]):
            fig = zt_ciz(plt, seri[(b["hisse"], b["periyot"])], b, f"{b['ano']} · {ZT_ADLAR[b['periyot']]} · {b['n']} mum", E["hucre_in"])
            sorun = ZK.zk_duzen_denetimi(fig, semboller)
            if sorun:
                plt.close(fig)
                raise ZTHata(f"düzen denetimi: {b['ano']} {sorun}")
            fig.savefig(hucre, dpi=E["hucre_dpi"])
            plt.close(fig)
            im = Image.open(hucre).convert("RGB").resize((cw, ch))
            lv.paste(im, ((j % 2) * cw, (j // 2) * ch))
        yol = os.path.join(klasor, f"levha_ADAY_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    if os.path.exists(hucre):
        os.remove(hucre)
    return out


# ============================================================ 5) ADAY (3.2)
def zt_tara_hepsi(F: Dict[str, Any], karar: str) -> Dict[str, Any]:
    takvim = zt_takvim(F["veri"], karar)
    takvim20 = takvim[-ZT_E["islem_n"]:]
    if len(takvim20) < ZT_E["islem_n"] or takvim20[-1] != pd.Timestamp(karar):
        log_zt.warning("takvim: son gün %s, gün sayısı %d", _zt_d(takvim20[-1]) if len(takvim20) else "-", len(takvim20))
    H: Dict[str, Dict[str, Any]] = {}
    hata: Dict[str, str] = {}
    for i, s in enumerate(sorted(F["veri"]), 1):
        try:
            H[s] = zt_hisse(F["veri"][s], karar, takvim20)
        except Exception as e:  # noqa: BLE001
            hata[s] = str(e)[:200]
            log_zt.warning("hazırlık / tarama hatası (%d. sembol): %s", i, str(e)[:120])
        if i % 100 == 0:
            log_zt.info("tarama: %d / %d", i, len(F["veri"]))
    return {"H": H, "hata": hata, "takvim20": [_zt_d(t) for t in takvim20]}


def zt_aday(karar: str) -> Dict[str, Any]:
    E = ZT_E
    import IZ_KARNE
    IZ_KARNE.ik_kontrol_kapisi(ZT_ONKAYIT)
    if not os.path.exists(ZT_TEST):
        raise ZTHata("önce `test` (EXIT 0)")
    T = json.load(open(ZT_TEST, encoding="utf-8"))
    if not T.get("gecti") or T.get("kod_sha") != ZM._zm_sha(_ZT_DOSYA):
        raise ZTHata("önce `test` (EXIT 0; kod testten sonra değişmemeli)")
    if not os.path.exists(ZT_FIYAT):
        raise ZTHata("önce `indir`")
    F = pd.read_pickle(ZT_FIYAT)
    if F.get("karar") != karar:
        raise ZTHata(f"fiyat dosyası karar günü {F.get('karar')} != {karar}")
    I = json.load(open(ZT_INDIR, encoding="utf-8"))
    R = zt_tara_hepsi(F, karar)
    H = R["H"]
    ham: List[Dict[str, Any]] = []
    for s in sorted(H):
        for per in ("haftalik", "gunluk"):
            b = H[s]["per"][per]["aday"]
            if b is not None:
                ham.append(dict(b, hisse=s))
    v1 = [b for b in ham if b["V1"]]
    v2 = [b for b in v1 if b["V2"]]
    temiz = [b for b in v2 if not b["bosluk"]]
    bosluk = [b for b in v2 if b["bosluk"]]
    adayli = {b["hisse"] for b in ham}
    havuz = {(s, per): {"x": H[s]["per"][per]["x"], "bolge": H[s]["per"][per]["bolge"], "islem": H[s]["islem"], "xg": H[s]["xg"]}
             for s in H if s not in adayli for per in ("haftalik", "gunluk")}
    rn = int(min(E["rast_max"], max(E["rast_min"], round(len(temiz) / E["rast_bolu"])))) if temiz else 0
    rast = zt_rastgele(temiz, havuz, E["tohum"], rn)
    sayfa = zt_karistir([dict(b, kol="KOD") for b in temiz] + [dict(b, kol="RASTGELE") for b in rast], E["tohum"])
    semboller = set(ZK._evren())
    seri = {(b["hisse"], b["periyot"]): (H[b["hisse"]]["per"][b["periyot"]]["x"] if b["hisse"] in H else havuz[(b["hisse"], b["periyot"])]["x"])
            for b in sayfa}
    lev = zt_levhalar(sayfa, seri, semboller)
    alan = ("kol", "hisse", "periyot", "ilk", "son", "son_mum", "n", "k", "s", "e", "son_idx", "lo", "hi", "son_kucukten_beri",
            "karar_kapanis_yer", "bilgi", "bosluk", "notlar", "durum")
    anahtar = {b["ano"]: {k: b.get(k) for k in alan} for b in sayfa}
    ek = [{k: b.get(k) for k in alan if k != "kol"} for b in bosluk]
    elenen = [{k: b.get(k) for k in ("hisse", "periyot", "ilk", "son", "n", "k", "durum")} for b in ham if b not in v2]
    ZM._zm_json(ZT_ANAHTAR, {"surum": ZT_SURUM, "karar": karar, "kod_sha": ZM._zm_sha(_ZT_DOSYA), "fiyat_sha": ZM._zm_sha(ZT_FIYAT),
                             "eksik_veri_uyarisi": I["eksik_veri_uyarisi"], "aday": anahtar, "bosluk": ek, "elenen_v1_v2": elenen,
                             "hazirlik_hatasi": R["hata"], "takvim20": R["takvim20"]})
    per_say = lambda L, p: sum(1 for b in L if b["periyot"] == p)
    oz = {"surum": ZT_SURUM, "karar": karar, "evren": I["evren"], "indirilen": I["basarili"], "karar_bar": I["karar_bar"],
          "karar_bar_payi": I["karar_bar_payi"], "eksik_veri_uyarisi": I["eksik_veri_uyarisi"], "taranan": len(H),
          "hazirlik_hatasi": len(R["hata"]),
          "ham_aday": {"haftalik": per_say(ham, "haftalik"), "gunluk": per_say(ham, "gunluk")},
          "V1_kalan": {"haftalik": per_say(v1, "haftalik"), "gunluk": per_say(v1, "gunluk")},
          "V2_kalan": {"haftalik": per_say(v2, "haftalik"), "gunluk": per_say(v2, "gunluk")},
          "islem_az": len(v1) - len(v2),
          "V3_bosluk": {"haftalik": per_say(bosluk, "haftalik"), "gunluk": per_say(bosluk, "gunluk")},
          "V3_kalan": {"haftalik": per_say(temiz, "haftalik"), "gunluk": per_say(temiz, "gunluk")},
          "rastgele": len(rast), "sayfa": len(sayfa), "levha": len(lev), "yasak_degisen": _zt_git_yasak()}
    ZM._zm_json(ZT_ADAY_OZET, oz)
    ZM._zm_yaz(ZT_BITTI, f"EXIT 0 | evren {oz['evren']} | indirilen {oz['indirilen']} | aday_h {oz['V2_kalan']['haftalik']} | "
                         f"aday_g {oz['V2_kalan']['gunluk']} | bosluk {len(bosluk)} | islem_az {oz['islem_az']} | rastgele {len(rast)} | "
                         f"sayfa {len(sayfa)} | levha {len(lev)}\n")
    return oz


# ============================================================ 6) PDF (3.3)
def zt_yargi_oku(anahtar: Dict[str, Any], yargi_yol: str) -> Dict[str, str]:
    if not yargi_yol or not os.path.exists(yargi_yol):
        raise ZTHata(f"yargı dosyası yok: {yargi_yol}", 3)
    Y = {str(k).strip().upper(): str(v).strip().upper() for k, v in json.load(open(yargi_yol, encoding="utf-8")).items()}
    eksik = [a for a in anahtar if a not in Y]
    gecersiz = [a for a, v in Y.items() if v not in ZT_ETIKET or a not in anahtar]
    if eksik or gecersiz:
        raise ZTHata(f"yargı eksik / geçersiz: eksik {len(eksik)}, geçersiz {len(gecersiz)}", 3)
    return Y


def zt_teyit_oku(yol: Optional[str]) -> Dict[str, Dict[str, str]]:
    if not yol:
        return {}
    if not os.path.exists(yol):
        raise ZTHata(f"teyit dosyası yok: {yol}")
    T = {str(k).strip().upper(): v for k, v in json.load(open(yol, encoding="utf-8")).items()}
    for s, v in T.items():
        if not isinstance(v, dict) or v.get("durum") not in ZT_TEYIT:
            raise ZTHata(f"teyit geçersiz: {s}")
    return T


def _zt_kapak(plt: Any, say: Dict[str, int], karar: str, uyari: bool) -> Any:
    fig = plt.figure(figsize=ZT_E["sayfa_in"])
    tr = pd.Timestamp(karar)
    ay = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"][tr.month - 1]
    sat = [("Turuncu bölge senin gözünle çöl zemini mi?", 24, "bold"), ("Her sayfaya ✓ ya da ✗ koy.", 20, "bold"), ("", 8, "normal"),
           (f"Karar günü: {tr.day} {ay} {tr.year}. Bölgeler SÜRÜYOR (kör sette bitmiş halleriyle görmüştün;", 13, "normal"),
           ("burada daha kısa olabilirler).", 13, "normal"),
           ("Çerçeve hep aynı: bölgeden önce 60 hafta / 90 gün.", 13, "normal"),
           ("Tam sayfalar: kodun bulup benim gözümle 'evet' dediklerim. Sonda küçük resimler: kodun bulup", 13, "normal"),
           ("'kısmen' ya da 'hayır' dediklerim (gizlenmedi).", 13, "normal"),
           ("Aday listesidir; ölçülmüş sinyal değildir; sonrası ölçülmedi; karar senin.", 13, "bold"),
           ("Yalnız BIST.", 13, "normal"), ("", 8, "normal"),
           (f"Aday: {say['aday']} (haftalık {say['haftalik']}, günlük {say['gunluk']}). Benim gözüm: evet {say['EVET']}, "
            f"kısmen {say['KISMEN']}, hayır {say['HAYIR']}.", 13, "normal"),
           (f"Veri sorunlu (fiyat boşluğu) {say['bosluk']} aday ve ayıklanan {say['ayik']} aday yalnız son tabloda.", 13, "normal")]
    if uyari:
        sat.append(("EKSİK VERİ UYARISI: karar günü barı hisselerin %90'ından azında var.", 13, "bold"))
    y = 0.92
    for t, fs, fw in sat:
        fig.text(0.05, y, t, fontsize=fs, fontweight=fw, va="top")
        y -= 0.06 if t else 0.02
    return fig


def _zt_tablo_sayfa(plt: Any, baslik: str, satirlar: List[str]) -> Any:
    fig = plt.figure(figsize=ZT_E["sayfa_in"])
    fig.text(0.04, 0.95, baslik, fontsize=15, fontweight="bold", va="top")
    y = 0.89
    for s in satirlar:
        fig.text(0.04, y, s, fontsize=9, family="monospace", va="top")
        y -= 0.03
    return fig


def zt_pdf(karar: str, yargi_yol: str, teyit_yol: Optional[str] = None, cikti: Optional[str] = None) -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image
    E = ZT_E
    if not os.path.exists(ZT_ANAHTAR):
        raise ZTHata("önce `aday`")
    A = json.load(open(ZT_ANAHTAR, encoding="utf-8"))
    if A["karar"] != karar:
        raise ZTHata(f"anahtar karar günü {A['karar']} != {karar}")
    an = A["aday"]
    Y = zt_yargi_oku(an, yargi_yol)
    TY = zt_teyit_oku(teyit_yol)
    if cikti:
        os.makedirs(cikti, exist_ok=True)
    Yol = zt_cikti_yollari(karar, cikti)
    F = pd.read_pickle(ZT_FIYAT)
    if ZM._zm_sha(ZT_FIYAT) != A["fiyat_sha"]:
        raise ZTHata("fiyat dosyası anahtardan sonra değişmiş")
    I = json.load(open(ZT_INDIR, encoding="utf-8"))
    kod = {a: dict(v, ano=a, etiket=Y[a]) for a, v in an.items() if v["kol"] == "KOD"}
    bos = [dict(v, ano="-", etiket="-") for v in A["bosluk"]]
    tum = list(kod.values()) + bos
    for b in tum:
        t = TY.get(b["hisse"])
        b["teyit"] = t
        b["ayik"] = bool(t and t["durum"] == "devralma")
    seri: Dict[Tuple[str, str], pd.DataFrame] = {}

    def seri_al(b: Dict[str, Any]) -> pd.DataFrame:
        key = (b["hisse"], b["periyot"])
        if key not in seri:
            kt = pd.Timestamp(karar)
            d = F["veri"][b["hisse"]]
            dd, _ = Z3.z3_hazirla(d[d.index <= kt], False)
            seri[key] = Z3.z3_seriler(dd)[b["periyot"]]
        x = seri[key]
        if _zt_d(x.index[b["s"]]) != b["ilk"] or _zt_d(x.index[b["e"]]) != b["son"] or b["son_idx"] != len(x) - 1:
            raise ZTHata(f"{b['ano']}: seri anahtarla uyuşmuyor")
        return x
    sirala = lambda L: sorted(L, key=lambda b: (b["hisse"], 0 if b["periyot"] == "haftalik" else 1))
    evet = sirala([b for b in kod.values() if b["etiket"] == "EVET" and not b["ayik"]])
    oteki = sirala([b for b in kod.values() if b["etiket"] in ("KISMEN", "HAYIR") and not b["ayik"]])
    say = {"aday": len(kod), "haftalik": sum(b["periyot"] == "haftalik" for b in kod.values()),
           "gunluk": sum(b["periyot"] == "gunluk" for b in kod.values()), "bosluk": len(bos), "ayik": sum(b["ayik"] for b in tum),
           **{e: sum(b["etiket"] == e for b in kod.values()) for e in ZT_ETIKET}}

    def baslik(b: Dict[str, Any], ek: str = "") -> str:
        return (f"{b['hisse']} · {ZT_ADLAR[b['periyot']]} · {b['n']} mum ({b['k']} küçük) · {b['ilk']} .. {b['son']}" + ek)
    hucre = os.path.join(ZT_DIR, "_pdf_hucre.png")
    with PdfPages(Yol["pdf"], metadata={"Title": f"Küçük mum zemin taraması {karar}", "Author": "", "Creator": "", "Producer": ""}) as pdf:
        f = _zt_kapak(plt, say, karar, bool(I.get("eksik_veri_uyarisi")))
        pdf.savefig(f)
        plt.close(f)
        for b in evet:
            x = seri_al(b)
            fig = zt_ciz(plt, x, b, baslik(b), E["sayfa_in"], gercek=True, onay_kutusu=True)
            fig.text(0.08, 0.905, f"Karar günü {b['son_mum']}; son küçük mumdan sonra {b['son_kucukten_beri']} mum (kutunun sağında).",
                     fontsize=11, va="top", color="0.25")
            t = b["teyit"]
            if t and t["durum"] != "temiz":
                fig.text(0.08, 0.015, f"Not ({t['durum']}): {t.get('not', '')}"[:160], fontsize=10, va="bottom", color="#b35806")
            pdf.savefig(fig)
            plt.close(fig)
        W, Hh = E["levha_px"]
        cw, ch = W // 2, Hh // 3
        for i in range(0, len(oteki), E["levha_n"]):
            lv = Image.new("RGB", (W, Hh), "white")
            for j, b in enumerate(oteki[i:i + E["levha_n"]]):
                fig = zt_ciz(plt, seri_al(b), b, f"{b['hisse']} · {ZT_ADLAR[b['periyot']]} · {b['n']} mum · {b['etiket']}", E["hucre_in"], gercek=True)
                fig.savefig(hucre, dpi=E["hucre_dpi"])
                plt.close(fig)
                lv.paste(Image.open(hucre).convert("RGB").resize((cw, ch)), ((j % 2) * cw, (j // 2) * ch))
            fig = plt.figure(figsize=E["sayfa_in"])
            fig.text(0.03, 0.985, "Öteki adaylar: kodun bulup benim 'kısmen' ya da 'hayır' dediklerim", fontsize=12, fontweight="bold", va="top")
            ax = fig.add_axes([0.02, 0.0, 0.96, 0.95])
            ax.imshow(np.asarray(lv))
            ax.axis("off")
            pdf.savefig(fig)
            plt.close(fig)
        bas = f"{'hisse':<8}{'periyot':<10}{'ilk':<12}{'son':<12}{'mum':>5}{'küçük':>7}  {'etiket':<8}veri notu"
        sat = []
        for b in sirala(tum):
            t = b["teyit"]
            notlar = [n for n in b["notlar"] if n != "BOŞLUK"] + (["BOŞLUK"] if b["bosluk"] else [])
            if b["ayik"]:
                notlar.append("ayıklandı: devralma")
            elif t and t["durum"] != "temiz":
                notlar.append(f"{t['durum']}: {t.get('not', '')}"[:60])
            sat.append(f"{b['hisse']:<8}{ZT_ADLAR[b['periyot']]:<10}{b['ilk']:<12}{b['son']:<12}{b['n']:>5}{b['k']:>7}  {b['etiket']:<8}"
                       f"{'; '.join(notlar)}")
        for i in range(0, max(1, len(sat)), E["tablo_satir"]):
            fig = _zt_tablo_sayfa(plt, "Bütün adaylar", [bas] + sat[i:i + E["tablo_satir"]])
            pdf.savefig(fig)
            plt.close(fig)
    if os.path.exists(hucre):
        os.remove(hucre)
    metin = subprocess.run(["pdftotext", Yol["pdf"], "-"], capture_output=True, text=True, timeout=120).stdout
    if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+|getiri|isabet", metin, re.I):
        raise ZTHata("PDF metin taraması: e-posta / getiri / isabet sözü")
    # csv + md
    rows = []
    for b in sirala(tum):
        t = b["teyit"] or {}
        rows.append({"hisse": b["hisse"], "pazar": "BIST", "periyot": b["periyot"], "ilk": b["ilk"], "son": b["son"], "karar": karar,
                     "n": b["n"], "k": b["k"], "kutu_lo": b["lo"], "kutu_hi": b["hi"], "etiket": b["etiket"], "son_kucukten_beri": b["son_kucukten_beri"],
                     "karar_kapanis_yer": b["karar_kapanis_yer"], **{k: b["bilgi"].get(k) for k in ZT_BILGI},
                     "bosluk": "; ".join(f"{d} {v:+.3f}" for d, v in b["bosluk"]), "notlar": "; ".join(b["notlar"]),
                     "teyit": t.get("durum", ""), "teyit_not": t.get("not", ""), "ayiklandi": b["ayik"]})
    pd.DataFrame(rows).to_csv(Yol["csv"], index=False)
    oz = json.load(open(ZT_ADAY_OZET, encoding="utf-8"))
    ad = lambda per: ", ".join(b["hisse"] for b in evet if b["periyot"] == per) or "-"
    md = [f"# KÜÇÜK MUM · ZEMİN CANLI TARAMA ({karar})", "",
          "İş tanımı: arastirma_cikti/oneri/KUCUK_MUM_ZEMIN_TARA_IS_TANIMI_2026-12-07.md (BÖLÜM A). Tanım ZEMİN v3 aynen; tespit = "
          "'ZEMİN v3 adayı VE ana modelin EVET'i'. Aday listesidir; ölçülmüş sinyal değildir.", "",
          f"- Evren {oz['evren']}, indirilen {oz['indirilen']}, karar günü barı olan {oz['karar_bar']} ({oz['karar_bar_payi']:.1%})"
          + (" - EKSİK VERİ UYARISI" if oz["eksik_veri_uyarisi"] else "") + ".",
          f"- Ham aday (son bölge açık ve geçerli): haftalık {oz['ham_aday']['haftalik']}, günlük {oz['ham_aday']['gunluk']}; V1 (çerçeve) "
          f"sonrası {oz['V1_kalan']['haftalik']} / {oz['V1_kalan']['gunluk']}; V2 (işlem) sonrası {oz['V2_kalan']['haftalik']} / "
          f"{oz['V2_kalan']['gunluk']} (İŞLEM AZ {oz['islem_az']}); V3 BOŞLUK {oz['V3_bosluk']['haftalik']} / {oz['V3_bosluk']['gunluk']}.",
          f"- Göze giden aday {say['aday']}: EVET {say['EVET']}, KISMEN {say['KISMEN']}, HAYIR {say['HAYIR']}; ayıklanan (devralma) {say['ayik']}.",
          f"- EVET (BIST, haftalık): {ad('haftalik')}", f"- EVET (BIST, günlük): {ad('gunluk')}", "",
          "## Sınırlar", "- Yalnız BIST.", "- Bölge SÜRERKEN görüldü (kör sette bitmiş haliyle onaylanmıştı); canlı onay ayrı ölçülür.",
          "- Tespitin yarısı ana modelin gözüdür, yeniden üretilebilir kod değildir.", "- Sonrası / getiri ölçülmedi.",
          "- Evren bugünün listesi (sektor_BIST.csv).", "- 31 Ağustos 2026 sonrası fon krizi dönemi çerçevenin içinde.",
          "- Adj Close indirme günündeki düzeltmeyi taşır (karar gününden sonraki temettü / bölünme fiyat düzeyini değiştirebilir; ölçüler oransal).", ""]
    ZM._zm_yaz(Yol["md"], "\n".join(md))
    return {"say": say, "evet_sayfa": len(evet), "oteki": len(oteki), "cikti": Yol}


# ============================================================ 7) TEST (3.4)
def _zt_sent(P: List[float], A: List[float], V: Optional[List[float]] = None, O: Optional[List[float]] = None) -> pd.DataFrame:
    P = np.asarray(P, float)
    A = np.asarray(A, float)
    Op = np.asarray(O, float) if O is not None else P.copy()
    idx = pd.bdate_range("2000-01-03", periods=len(P))
    Hh = np.maximum(Op, P) + A / 2
    L = np.minimum(Op, P) - A / 2
    return pd.DataFrame({"Open": Op, "High": Hh, "Low": L, "Close": P, "Adj Close": P,
                         "Volume": np.asarray(V, float) if V is not None else np.ones(len(P))}, index=idx)


def zt_sent_kur() -> Dict[str, Any]:
    """Elle hesaplanmış beklentiler: taban 300 mum (P 100, boy 4), sonra 30 küçük mum (P 100, boy 1) = süren zemin, 0 tabanlı
    s = 300, e = 329, n 30, k 30 (1 tabanlı ilk 301). LIM = 2,50 x 0,04 x 100 = 10; gövde 0 -> kutu [100; 100]."""
    P0, A0 = [100.0] * 300, [4.0] * 300
    S: Dict[str, Any] = {}
    S["i"] = (P0 + [100.0] * 30, A0 + [1.0] * 30)
    S["ii"] = (P0 + [100.0] * 30 + [115.0], A0 + [1.0] * 30 + [4.0])           # 115 > lo + LIM = 110 -> kapanır
    S["iii19"] = (P0 + [100.0] * 30 + [100.0] * 19, A0 + [1.0] * 30 + [4.0] * 19)   # 19 bekleme: hâlâ açık
    S["iii20"] = (P0 + [100.0] * 30 + [100.0] * 20, A0 + [1.0] * 30 + [4.0] * 20)   # 20 bekleme: kapanır
    return S


def zt_test() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    bek: List[Dict[str, Any]] = []

    def ekle(ad: str, ok: bool, bilgi: Any = None) -> None:
        bek.append({"ad": ad, "gecti": bool(ok), "bilgi": bilgi})
        log_zt.info("test %s: %s", "GEÇTİ" if ok else "KALDI", ad)
    # (0) Z3 testi (çıktı bu işin klasörüne; zemin3 çıktıları değişmez)
    eski = Z3.Z3_TEST
    Z3.Z3_TEST = os.path.join(ZT_DIR, "z3_test_kopya.json")
    try:
        T3 = Z3.z3_test()
        ekle("Z3 test (9 beklenti) EXIT 0", T3["gecti"])
    except Exception as e:  # noqa: BLE001
        ekle("Z3 test (9 beklenti) EXIT 0", False, str(e))
    finally:
        Z3.Z3_TEST = eski
    S = zt_sent_kur()

    def kos(P: List[float], A: List[float], V: Optional[List[float]] = None, O: Optional[List[float]] = None,
            karar_i: Optional[int] = None) -> Tuple[Optional[Dict[str, Any]], Dict[str, Any]]:
        d = _zt_sent(P, A, V, O)
        karar = _zt_d(d.index[karar_i if karar_i is not None else len(d) - 1])
        tk = d.index[d.index <= pd.Timestamp(karar)][-ZT_E["islem_n"]:]
        Hs = zt_hisse(d, karar, tk)
        return Hs["per"]["gunluk"]["aday"], Hs
    oz = lambda b: None if b is None else {"ilk_1": b["s"] + 1, "son_1": b["e"] + 1, "n": b["n"], "k": b["k"], "durum": b["durum"],
                                           "son_kucukten_beri": b["son_kucukten_beri"], "notlar": b["notlar"]}
    # (i) süren zemin
    b, Hi = kos(*S["i"])
    ekle("(i) süren zemin -> aday: ilk 301, son 330, n 30, k 30, ADAY, son küçükten beri 0",
         b is not None and (b["s"] + 1, b["e"] + 1, b["n"], b["k"], b["durum"], b["son_kucukten_beri"]) == (301, 330, 30, 30, "ADAY", 0)
         and b["lo"] == 100.0 and b["hi"] == 100.0, oz(b))
    # (ii) kutudan çıkış kapanışı
    b, _ = kos(*S["ii"])
    ekle("(ii) zeminden sonra kutudan çıkış kapanışı (115 > 110) -> aday YOK", b is None, oz(b))
    # (iii) 19 / 20 bekleme (sınır mumu)
    b19, _ = kos(*S["iii19"])
    b20, _ = kos(*S["iii20"])
    ekle("(iii) son küçük mumdan sonra 19 mum -> aday (son küçükten beri 19); 20 mum -> aday YOK",
         b19 is not None and b19["son_kucukten_beri"] == 19 and (b19["s"] + 1, b19["n"], b19["k"]) == (301, 30, 30) and b20 is None,
         {"19": oz(b19), "20": oz(b20)})
    # (iv) çerçeveye 0,30'luk açılış boşluğu: çerçeve ilk mumu = 300 - 90 = 210 (0 tabanlı); 210'da boşluk -> BOŞLUK; 209'da -> yok
    P, A = S["i"]

    def bosluklu(j: int) -> List[float]:
        O = list(P)
        O[j] = 100.0 * float(np.exp(0.30))
        return O
    b210, _ = kos(P, A, O=bosluklu(210))
    b209, _ = kos(P, A, O=bosluklu(209))
    ekle("(iv) çerçevenin ilk mumunda (0 tabanlı 210) 0,30 açılış boşluğu -> BOŞLUK; bir önceki mumda (209) -> ADAY",
         b210 is not None and b210["durum"] == "BOŞLUK" and len(b210["bosluk"]) == 1 and abs(b210["bosluk"][0][1] - 0.30) < 1e-9
         and b209 is not None and b209["durum"] == "ADAY", {"210": oz(b210), "209": oz(b209)})
    # (v) son 20 günün 10'u hacimsiz -> İŞLEM AZ; 5'i hacimsiz (15 geçerli) -> ADAY (sınır)
    n = len(P)
    V10 = [1.0] * n
    V5 = [1.0] * n
    V6 = [1.0] * n
    for j in range(n - 20, n, 2):
        V10[j] = 0.0
    for j in range(n - 5, n):
        V5[j] = 0.0
    for j in range(n - 6, n):
        V6[j] = 0.0
    bv10, _ = kos(P, A, V=V10)
    bv5, _ = kos(P, A, V=V5)
    bv6, _ = kos(P, A, V=V6)
    ekle("(v) son 20 günün 10'u hacimsiz -> İŞLEM AZ; 6'sı -> İŞLEM AZ; 5'i (15 geçerli) -> ADAY",
         bv10 is not None and bv10["durum"] == "İŞLEM AZ" and bv6 is not None and bv6["durum"] == "İŞLEM AZ"
         and bv5 is not None and bv5["durum"] == "ADAY", {"10": oz(bv10), "6": oz(bv6), "5": oz(bv5)})
    # (vi) karar gününden sonraki barlar değişince sonuç değişmez
    karar_i = len(P) - 1
    gelecek = [(P + [130.0] * 25, A + [9.0] * 25), (P + [60.0, 140.0] * 12, A + [1.0, 20.0] * 12)]
    sonuc = [oz(kos(Pg, Ag, karar_i=karar_i)[0]) for Pg, Ag in gelecek]
    ek_b = [kos(Pg, Ag, karar_i=karar_i)[0] for Pg, Ag in gelecek]
    ayni = all(s == oz(kos(*S["i"])[0]) for s in sonuc) and all(e["lo"] == 100.0 and e["hi"] == 100.0 for e in ek_b)
    ekle("(vi) karar gününden sonraki barlar (iki farklı gelecek) değişince aday aynı", ayni, sonuc)
    # (vii) rastgele pencere geçerli bölgeyle kesişmez: kapalı geçerli bölgeli seri (ii) + düz seriler
    havuz: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for nm, (Pq, Aq) in {"SENTA": S["ii"], "SENTB": ([100.0] * 400, [4.0] * 400), "SENTC": S["iii20"]}.items():
        d = _zt_sent(Pq, Aq)
        Hq = zt_hisse(d, _zt_d(d.index[-1]), d.index[-ZT_E["islem_n"]:])
        havuz[(nm, "gunluk")] = {"x": Hq["per"]["gunluk"]["x"], "bolge": Hq["per"]["gunluk"]["bolge"], "islem": Hq["islem"], "xg": Hq["xg"]}
    ref = [{"periyot": "gunluk", "n": 12}]
    # SENTC: geçerli bölge 300..329 kapalı, karar 349 -> 12 mumluk pencere 338..349 kesişmez; SENTA: 300..329, pencere 319..330 kesişir
    try:
        R1 = zt_rastgele(ref, havuz, 7, 2)
        kes = [w for w in R1 for q in havuz[(w["hisse"], "gunluk")]["bolge"] if q["gecerli"] and w["s"] <= q["e"] and w["e"] >= q["s"]]
        ok7 = len(R1) == 2 and not kes and all(w["hisse"] != "SENTA" for w in R1) \
            and all(w["e"] == len(havuz[(w["hisse"], "gunluk")]["x"]) - 1 for w in R1)
        bilgi7 = [(w["hisse"], w["s"], w["e"]) for w in R1]
    except ZTHata as e:
        ok7, bilgi7 = False, str(e)
    try:
        zt_rastgele(ref, {k: v for k, v in havuz.items() if k[0] == "SENTA"}, 7, 1)
        ok7b = False
    except ZTHata:
        ok7b = True
    ekle("(vii) rastgele pencere hiçbir geçerli bölgeyle kesişmez; karar gününde biter; yalnız kesişen hisse varsa bulunamaz", ok7 and ok7b, bilgi7)
    # (viii) düzen denetimi: temiz levha hücresi geçer; ad yazılmış hücre yakalanır (zt_levhalar ZTHata verir)
    semb = set(ZK._evren())
    b0, Hi = kos(*S["i"])
    x = Hi["per"]["gunluk"]["x"]
    temiz_d = os.path.join(ZT_DIR, "_test_levha")
    s_ok = [dict(b0, hisse="SENT", ano="A01")]
    lv = zt_levhalar(s_ok, {("SENT", "gunluk"): x}, semb, temiz_d)
    ad = sorted(semb)[0]
    try:
        zt_levhalar([dict(b0, hisse="SENT", ano=f"A01 {ad}")], {("SENT", "gunluk"): x}, semb, temiz_d)
        yakaladi = False
    except ZTHata as e:
        yakaladi = "ad:" in str(e)
    f2 = zt_ciz(plt, x, b0, "A01 · günlük · 2024-10-08", ZT_E["hucre_in"])
    tarih = "tarih" in ZK.zk_duzen_denetimi(f2, semb)
    plt.close(f2)
    for f in os.listdir(temiz_d):
        os.remove(os.path.join(temiz_d, f))
    os.rmdir(temiz_d)
    ekle("(viii) düzen denetimi: temiz levha üretilir; ad yazılmış levha yakalanır; tarih yakalanır", len(lv) == 1 and yakaladi and tarih)
    # (ix) karıştırma aynı tohumla iki koşuda aynı
    sy = [{"hisse": f"H{i}", "periyot": "gunluk"} for i in range(40)]
    k1 = [b["hisse"] for b in zt_karistir(sy, ZT_E["tohum"])]
    k2 = [b["hisse"] for b in zt_karistir(sy, ZT_E["tohum"])]
    k3 = [b["hisse"] for b in zt_karistir(sy, ZT_E["tohum"] + 1)]
    ekle("(ix) karıştırma aynı tohumla iki koşuda aynı (başka tohumda farklı); A01..A40", k1 == k2 and k1 != k3
         and [b["ano"] for b in zt_karistir(sy, ZT_E["tohum"])][-1] == "A40")
    # (x) çizim: kutu x aralığı = bölge; sayfa karar gününde biter; ölçek (bölge = 100 / gerçek fiyat) doğru
    bz, Hz = kos(*S["iii19"])
    xz = Hz["per"]["gunluk"]["x"]
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Rectangle
    fa = zt_ciz(plt, xz, bz, "A01 · günlük · 30 mum", ZT_E["hucre_in"])
    fb = zt_ciz(plt, xz * 3.0, dict(bz, lo=bz["lo"] * 3, hi=bz["hi"] * 3), "T", ZT_E["sayfa_in"], gercek=True)

    def olc(fig: Any) -> Dict[str, float]:
        ax = fig.axes[0]
        k = [p for p in ax.patches if isinstance(p, Rectangle) and p.get_facecolor()[:3] == _zt_turuncu()][0]
        vl = [c for c in ax.collections if isinstance(c, LineCollection)][0]
        segs = vl.get_segments()
        return {"kutu_x0": k.get_x(), "kutu_w": k.get_width(), "kutu_y": k.get_y() + k.get_height() / 2, "mum": len(segs),
                "ust": max(float(np.max(s[:, 1])) for s in segs)}
    A1, B1 = olc(fa), olc(fb)
    plt.close(fa)
    plt.close(fb)
    n_mum = 90 + 30 + 19
    ok10 = (A1["mum"] == n_mum and abs(A1["kutu_x0"] - 90.5) < 1e-9 and A1["kutu_w"] == 30 and abs(A1["kutu_y"] - 100.0) < 1e-6
            and B1["mum"] == n_mum and abs(B1["ust"] - 3.0 * 102.0) < 1e-6 and abs(B1["kutu_y"] - 300.0) < 1e-6)
    ekle("(x) çizim: 139 mum (90 çerçeve + 30 bölge + 19 sonrası), kutu x 90,5 + 30, bölge = 100; gerçek ölçekte en yüksek fitil 306",
         ok10, {"levha": A1, "gercek": B1})
    R = {"surum": ZT_SURUM, "kod_sha": ZM._zm_sha(_ZT_DOSYA), "zaman": pd.Timestamp.now(tz="UTC").isoformat(),
         "gecti": all(b["gecti"] for b in bek), "beklenti": bek}
    ZM._zm_json(ZT_TEST, R)
    if not R["gecti"]:
        raise ZTHata("test tutmadı (bkz. zemin_tara_test.json)")
    return R


def _cakisma_kontrol_zt(_once=_CK_ONCE_ZT, _dosya="kucuk_mum_zemin_tara.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_ZT", {})
    atla = ("_CK_ONCE_ZT", "_CK_KAYIT_ZT", "_cakisma_kontrol_zt", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "Optional", "Tuple", "Z3", "ZM", "ZK", "_p", "_h", "_d")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_zt()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Küçük mum ZEMİN canlı tarama (kod + göz)")
    ap.add_argument("komut", choices=["test", "indir", "aday", "pdf"])
    ap.add_argument("--karar", default=ZT_KARAR)
    ap.add_argument("--yargi", default=None)
    ap.add_argument("--teyit", default=None)
    ap.add_argument("--cikti", default=None)
    a = ap.parse_args()
    kod = 0
    try:
        pd.Timestamp(a.karar)
        if a.komut == "test":
            T = zt_test()
            _zt_gunluk("test", 0, f"{sum(b['gecti'] for b in T['beklenti'])} / {len(T['beklenti'])}")
        elif a.komut == "indir":
            R = zt_indir(a.karar)
            _zt_gunluk("indir", 0, f"evren {R['evren']}, başarılı {R['basarili']}, karar barı {R['karar_bar']}")
        elif a.komut == "aday":
            O = zt_aday(a.karar)
            _zt_gunluk("aday", 0, f"sayfa {O['sayfa']} levha {O['levha']} rastgele {O['rastgele']} islem_az {O['islem_az']}")
        else:
            P = zt_pdf(a.karar, a.yargi, a.teyit, a.cikti)
            _zt_gunluk("pdf", 0, f"evet {P['evet_sayfa']} öteki {P['oteki']} çıktı {P['cikti']['pdf']}")
    except ZTHata as e:
        kod = e.kod
        log_zt.error("DUR (EXIT %d): %s", kod, e)
        _zt_gunluk(a.komut, kod, str(e))
    except Exception as e:  # noqa: BLE001
        kod = 1
        log_zt.error("HATA: %s\n%s", e, traceback.format_exc())
        _zt_gunluk(a.komut, 1, str(e))
    if a.komut == "aday" and kod != 0:
        try:
            ZM._zm_yaz(ZT_BITTI, f"EXIT {kod} | evren - | indirilen - | aday_h - | aday_g - | bosluk - | islem_az - | rastgele - | sayfa - | levha -\n")
        except Exception:  # noqa: BLE001
            pass
    sys.exit(kod)
