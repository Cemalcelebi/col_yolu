"""kucuk_mum_yuruyen.py — YÜRÜYEN KUTU: Cemal'in kutu kurallarını geleceği görmeden (haftalık karar) uygulayan tespit + betimleme.
Tek dosya, hata yakalama, log, çakışma kapısı, kontrol kapısı, e-posta sızıntı kapısı (6 Aralık 2026 gece).

İş tanımı (bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md
Ön kayıt + kontrol kapısı: arastirma_cikti/oneri/KUCUK_MUM_YURUYEN_KONTROL.md (`kos` ölçüden önce IZ_KARNE.ik_kontrol_kapisi ile okur).
TESPİT + BETİMLEME: kutudan sonraki getiri / isabet ölçülmez ve yazılmaz; 'al / öneri / kesin' yok.

Dedektör YK (iş tanımı §2; eşikler SABİT):
  haftalık geçerli barlar (günlük geçerli bar: hacim > 0 ve H > L; düzeltilmiş fiyat; haftalama kucuk_mum_yatay._kk_haftalik), b = (H - L) / C.
  T karar haftası, L = 9 .. 30, pencere = T'de biten son L geçerli hafta; REF = pencere başından önceki en yeni 156 hafta (en az 52), S = REF b ortancası;
  YK2 (DÜZELTME-1, KUCUK_MUM_YURUYEN_EK_IS_TANIMI_2026-12-06.md): küçük hafta = b <= e x S (ANA e = 0,75; merdiven 0,90, 1,00);
  G2': pencerenin İLK haftası küçük VE küçük OLMAYAN hafta sayısı <= max(2, floor(0,20 x L)); G3: ln(C_T / O_ilk) >= -1,00 x S.
  KM (en büyük 2'si atılmış ortalama) / S ve küçük hafta / L yalnız bilgi. (YK1: G2 = KM <= p x S; çıktıları '_yk1' ekiyle.)
  YK3 (DÜZELTME-2, KUCUK_MUM_YURUYEN_EK2_IS_TANIMI_2026-12-06.md): + G4 YÜKSEKLİK: (penceredeki en yüksek - en düşük) / kapanış ortancası
  <= 3,00 x S (ADAY; bilgi merdiveni 2,50 / 4,00). YK2 çıktıları '_yk2' ekiyle.
  YK4 (DÜZELTME-6, EK6): + G5 YUKARI KAYMA: ln(C_T / O_ilk) <= +1,00 x S (G3'ün aynası; mutlak YON <= 1 S). YK3 çıktıları '_yk3'.
  KUTU(T) = G2', G3, G4 ve G5'i sağlayan EN UZUN pencere. Art arda aktif haftalar tek KUTU DÖNEMİ (T_ilk, T_son; kutu = T_son penceresi).

Komutlar (KM_SCR ortam değişkeni zorunlu; ham veri ve ara dosyalar KM_SCR/yuruyen/ altında):
  python arastirma_cikti/oneri/kucuk_mum_yuruyen.py indir [--yeniden]   örnek dosyasındaki 23 sembol, Yahoo günlük 2013-01-01 .. 2026-12-04
  python arastirma_cikti/oneri/kucuk_mum_yuruyen.py test                sentetik (bağımsız hesapla), Y-T1 kesme testi, K3, ham satır, eşitlik
  python arastirma_cikti/oneri/kucuk_mum_yuruyen.py kos                 kontrol kapısı -> test geçmiş olmalı -> yürüyüş, kutular csv, §5 tabloları,
                                                                         rastgele taban -> KM_SCR/yuruyen/kos_sonuc.pkl + rapor + BITTI_YURUYEN4
  python arastirma_cikti/oneri/kucuk_mum_yuruyen.py rapor               kos sonucundan + bağımsız denetimden (bagimsiz.json, YK3) rapor + BITTI
  python arastirma_cikti/oneri/kucuk_mum_yuruyen.py pdf                 Cemal'in işaretleyeceği adsız PDF + levhalar + anahtar + rapor + BITTI
                                                                         (YK3: commit'li YK2 PDF'i varken koşmaz; DÜZELTME-2 PDF üretmez)
  python arastirma_cikti/oneri/kucuk_mum_yuruyen.py ornek [--semboller TEHOL,KOCMT,...]   ÇALIŞMA ÖRNEĞİ (onay seti değil): kos kutuları
                                                                         (csv ile birebir) + Cemal'in kutuları aynı grafikte; PDF + md + ornek_levha
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import statistics
import subprocess
import sys
import traceback
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_CK_ONCE_YR = {k: id(v) for k, v in globals().items()}

# ---------------------------------------------------------------- yollar
try:
    _YR_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _YR_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_yuruyen.py"))
YR_KLASOR = os.path.dirname(_YR_DOSYA)
YR_KOK = os.path.dirname(os.path.dirname(YR_KLASOR))
for _p in (YR_KOK, YR_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
YR_SCR = os.environ.get("KM_SCR", "").strip()
if not YR_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok: scratch klasörünü verin (KM_SCR=<scratchpad>/oneri)")
YR_SCR = os.path.abspath(YR_SCR)
os.environ["KM_SCR"] = YR_SCR

import kucuk_mum_yatay as KY   # noqa: E402  (yalnız okunur; dosya DEĞİŞMEZ)
KMH = KY.KMH                    # kucuk_mum_haftalik (yalnız okunur; dosya DEĞİŞMEZ)

YR_ARA = os.path.join(YR_SCR, "yuruyen")
os.makedirs(YR_ARA, exist_ok=True)
YR_SURUM = "kucuk_mum_yuruyen 4.0 (2026-12-06; YK4 = DÜZELTME-6)"
YR_ETIKET = "2026-12-06"
YR_KONTROL = os.path.join(YR_KLASOR, "KUCUK_MUM_YURUYEN_KONTROL.md")
YR_ORNEK = os.path.join(YR_KLASOR, "kucuk_mum_ornekler.json")
YR_FIYAT = os.path.join(YR_ARA, "fiyat_uzun.pkl")
YR_INDIR_DURUM = os.path.join(YR_ARA, "indir_durum.json")
YR_TEST_SON = os.path.join(YR_ARA, "test_son.json")
YR_KOS_SON = os.path.join(YR_ARA, "kos_sonuc.pkl")
YR_PDF_META = os.path.join(YR_ARA, "pdf_meta.json")
YR_ANAHTAR = os.path.join(YR_ARA, "anahtar.json")
YR_BAGIMSIZ = os.path.join(YR_ARA, "bagimsiz.json")
YR_GUNLUK = os.path.join(YR_ARA, "komut_gunlugu.json")
YR_BITTI = os.path.join(YR_ARA, "BITTI_YURUYEN4.md")              # YK4 (YK1: BITTI_YURUYEN.md; YK2: ..2.md; YK3: ..3.md)
YR_KOS_YK1 = os.path.join(YR_ARA, "kos_sonuc_yk1.pkl")             # YK1 koşusu (yan yana özet için; yalnız okunur)
YR_KOS_YK2 = os.path.join(YR_ARA, "kos_sonuc_yk2.pkl")             # YK2 koşusu (yan yana özet için; yalnız okunur)
YR_KOS_YK3 = os.path.join(YR_ARA, "kos_sonuc_yk3.pkl")             # YK3 koşusu (yan yana özet ve eski örnek karşılaştırması; yalnız okunur)
YR_PDF_META_YK2 = os.path.join(YR_ARA, "pdf_meta_yk2.json")        # Cemal'in işaretlediği YK2 PDF'inin meta kopyası (yalnız okunur)
YR_CSV = os.path.join(YR_KLASOR, f"kucuk_mum_yuruyen_kutular_{YR_ETIKET}.csv")
YR_RAPOR = os.path.join(YR_KLASOR, f"KUCUK_MUM_YURUYEN_{YR_ETIKET}.md")
YR_CSV_YK2 = os.path.join(YR_KLASOR, f"kucuk_mum_yuruyen_kutular_{YR_ETIKET}_yk2.csv")
YR_RAPOR_YK2 = os.path.join(YR_KLASOR, f"KUCUK_MUM_YURUYEN_{YR_ETIKET}_yk2.md")   # YK2 raporu saklandıysa YK3 raporu üzerine yazılabilir
YR_PDF = os.path.join(YR_KLASOR, f"KUCUK_MUM_YURUYEN_{YR_ETIKET}.pdf")

# ---------------------------------------------------------------- EŞİKLER / PARAMETRELER (iş tanımı; sonuca göre DEĞİŞMEZ)
YR_ESIK: Dict[str, Any] = {
    "L_min": 9, "L_max": 30, "ref_n": 156, "ref_min": 52, "atla": 2, "fazla_pay": 0.20, "fazla_min": 2, "p_ana": 0.75, "p_merdiven": (0.75, 0.90, 1.00), "g3": -1.00, "g5": 1.00,
    "g4_merdiven": (("govde", 2.00), ("govde", 2.50), ("govde", 3.00), ("fitil", 3.00)),   # bilgi (ANA küçük mum eşiğinde)
    "yuru_bas": 52, "once_n": 26, "supheli_ln": 0.70, "eps": 1e-12,
    "veri_bas": "2013-01-01", "veri_son": "2026-12-04", "fon_krizi": "2026-08-31",
    "rastgele_n": 200, "rastgele_tohum": 20261206,
    "pdf_bas": "2016-01-01", "pdf_son": "2019-12-31", "pdf_grafik_bas": "2014-01-01", "pdf_secim_bas": "2014-01-01",
    "pdf_secim_son": "2018-12-31", "pdf_gecerli_min": 0.95, "pdf_pazar_n": 2, "pdf_birles": 4, "pdf_yakin": 52, "pdf_bos": 52,
    "pdf_sayfa_hedef": (20, 36), "pdf_sayfa": (7.2, 10.2), "pdf_mb": 15.0, "levha_n": 6, "levha_dpi": 65,
    "yt1_sembol_n": 4, "sentetik_S": 0.06,
}
# G4 YÜKSEKLİK kapısı: ölçü ve eşik YALNIZ bu sabit çiftinden okunur (DÜZELTME-2 / DÜZELTME-3).
#   'fitil' = (en yüksek H - en düşük L) / kapanış ortancası / S ; 'govde' = (en yüksek max(O, C) - en düşük min(O, C)) / kapanış ortancası / S
#   EK2 (DÜZELTME-2) fitil 3,00 idi; EK3 (DÜZELTME-3, Cemal: 'gövdeler esas alınsın; şart olsun') gövde 2,50 (ADAY; sonuca göre oynatılmaz).
YR_YUK_OLCU = "govde"
YR_YUK_ESIK = 2.50
YR_UYARI = "Tespit denemesi; ölçülmüş sinyal değil. Getiri, yön ve isabet yazılmaz; karar senin."
YR_HATA: List[str] = [          # bulunan hatalar (rapora 'HATA' başlığıyla; ana model IK_HATA'ya işler)
    "Y-H1 (kendi, ön kayıt biçimi): KUCUK_MUM_YURUYEN_KONTROL.md K6 satırındaki '|ln|' yazımı tablo ayıracını bozdu; kontrol kapısı K6'yı "
    "eksik saydı ve ilk `kos` başlamadı (kapı doğru çalıştı). Metin 'mutlak ln' olarak düzeltildi; anlam değişmedi; sonuç okunmadan önce.",
    "Y-H2 (kendi, kod): kısa seride (MAIR, 34 geçerli hafta < 52 + 9) yr_yuru sütunsuz boş tablo döndürdü; ikinci `kos` KeyError ile durdu. "
    "Boş tabloya sütunlar eklendi; sonuç okunmadan önce; dedektör değişmedi.",
    "Y-H3 (kendi, rapor biçimi): rapor veri tablosu başlığındaki '|ln|' markdown tablosunu bozuyordu; 'mutlak ln' yapıldı.",
    "Y-H4 (iş tanımı yazımı, ana model; DÜZELTME-1): YK1'de G2 pencere ORTALAMASIYDI; sentetik POZ 3. haftada görüldü, NEG-i / ii / iv kutu "
    "sayıldı, 0,90 / 1,00'da rastgele taban gerçeği geçti. YK2 (küçük hafta SAYISI, ilk hafta küçük) ile yeniden koşuldu; YK1 çıktıları '_yk1'.",
    "Y-H5 (kendi, PDF biçimi; YK1): 3 kutu satırlı sayfada başlık üst grafiğin başlığıyla çakışıyordu ve dönem sonu 26 hafta noktasına denk "
    "gelince sayfa 'boş' etiketli kalıyordu; ikisi de gösterim düzeltmesi (sonuç değişmedi).",
    "Y-H6 (tanım, ana model; DÜZELTME-2; bulan Cemal): YK2'de kutu yüksekliği kapısı yoktu; G3 yalnız aşağı kaymayı engelliyordu; küçük "
    "mumlu, basamak basamak yükselen bölge (Hisse 1, Şub - Ağu 2017; yükseklik 4,14 - 5,02 x S) kutu sayıldı. YK3 = YK2 + G4 (yükseklik "
    "<= 3,00 x S); YK2 çıktıları '_yk2'.",
    "Y-H7 (iş tanımı yazımı, ana model; DÜZELTME-3 / 4 / 5): POZ-2 sözlü beklentisi iki kez kapının kendisiyle çelişti: 'kutu başı yatay "
    "bölgede' G4 payıyla (gövde 2,50 - bant 1,50 = 1 S; basamaktan 2 hafta katılıyor), 'son hafta yatay bölgede' G2' izniyle (yataydan sonra "
    "3 normal hafta). İki kez test EXIT 1, `kos` koşmadı; dedektör değişmedi; EK4 / EK5 ile beklenti yazımı düzeltildi, POZ-2b eklendi.",
    "Y-H9 (tanım, ana model; DÜZELTME-6): Cemal'in 'azar azar yukarı ya da aşağı giderse' sözünün YUKARI yönü kapıya çevrilmemişti (G3 "
    "yalnız aşağı kaymayı kesiyordu); YK3 Hisse 1'in reddedilen 2017 bölgesini 13 haftalık trend dilimi olarak tuttu (gövde 2,43; YON "
    "+2,14). YK4 = YK3 + G5 (YON <= +1,00 x S); YK3 çıktıları '_yk3'.",
    "Y-H8 (kendi, yazma kapısı): ilk YK3 `kos` csv'yi yazarken durdu (YK2 csv'si commit'li; kapı doğru çalıştı). Kapıya 'YK2 sürümü _yk2 "
    "ekiyle saklıysa (bayt bayt aynı doğrulandı) yazılır' istisnası eklendi; sonuç okunmadan önce.",
]
YR_AY = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]

log_yr = logging.getLogger("kucuk_mum_yuruyen")
if not log_yr.handlers:
    log_yr.setLevel(logging.INFO)
    log_yr.propagate = False
    _fmt_yr = logging.Formatter("%(asctime)s %(levelname)s yr: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(YR_ARA, "kucuk_mum_yuruyen.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_yr)
        log_yr.addHandler(_h)


class YRHata(RuntimeError):
    pass


# ============================================================ 0) YARDIMCI
def _yr_yaz(yol: str, metin: str) -> None:
    """E-posta sızıntı kapısından geçirip yazar; commit'li dosyanın üzerine yazmaz (yalnız repo içi)."""
    KMH.km_sizinti_kapisi(metin, os.path.basename(yol))
    if (yol.startswith(YR_KOK + os.sep) and os.path.exists(yol) and KMH._km_git_izli(yol)
            and not (yol == YR_RAPOR and os.path.exists(YR_RAPOR_YK2))      # YK3 raporu / csv: YK2 sürümü '_yk2' ekiyle saklıysa yazılır (EK2)
            and not (yol == YR_CSV and os.path.exists(YR_CSV_YK2))):
        raise YRHata(f"commit'li dosyanın üzerine yazılmaz: {yol}")
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        f.write(metin)
    os.replace(gec, yol)


def _yr_ser(x: Any) -> Any:
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return None if np.isnan(x) else float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return str(x)


def _yr_json(yol: str, veri: Any) -> None:
    _yr_yaz(yol, json.dumps(veri, indent=1, ensure_ascii=False, default=_yr_ser))


def _yr_pkl(obj: Any, yol: str) -> None:
    gec = yol + ".yaziliyor"
    pd.to_pickle(obj, gec)
    os.replace(gec, yol)


def _f(v: Any, nd: int = 2, isaret: bool = False) -> str:
    try:
        x = float(v)
    except Exception:
        return "-"
    if not np.isfinite(x):
        return "-"
    s = f"{x:+.{nd}f}" if isaret else f"{x:.{nd}f}"
    return s.replace(".", ",")


def _yuz(v: Any, nd: int = 1) -> str:
    try:
        x = float(v)
    except Exception:
        return "-"
    return "-" if not np.isfinite(x) else f"%{100 * x:.{nd}f}".replace(".", ",")


def _gun(t: Any) -> str:
    t = pd.Timestamp(t)
    return f"{t.day} {YR_AY[t.month - 1]} {t.year}"


def _d(t: Any) -> str:
    return pd.Timestamp(t).date().isoformat()


def _yr_gunluk_kayit(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(YR_GUNLUK, encoding="utf-8")) if os.path.exists(YR_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:300]})
    _yr_json(YR_GUNLUK, G)


# ============================================================ 1) VERİ
def yr_semboller() -> List[Dict[str, str]]:
    """kucuk_mum_ornekler.json içindeki bütün semboller (ornekler + cemal_isaret olumlu / olumsuz / onay). Dosya yalnız okunur."""
    J = json.load(open(YR_ORNEK, encoding="utf-8"))
    out: Dict[str, str] = {}
    kaynak = list(J.get("ornekler", []))
    ci = J.get("cemal_isaret_2026_12_06", {})
    for k in ("olumlu", "olumsuz", "onay"):
        kaynak += list(ci.get(k, []))
    for o in kaynak:
        s, pz = str(o["sembol"]).upper(), str(o["pazar"]).upper()
        if s in out and out[s] != pz:
            raise YRHata(f"örnek dosyasında {s} iki pazarda: {out[s]} / {pz}")
        out[s] = pz
    return [{"sembol": s, "pazar": out[s]} for s in sorted(out)]


def _yr_yahoo_ad(s: str, pz: str) -> str:
    return s + ".IS" if pz == "BIST" else s


def yr_indir(yeniden: bool = False) -> Dict[str, Any]:
    """Yahoo günlük OHLCV 2013-01-01 .. 2026-12-04 (ham, auto_adjust=False; Adj Close ayrı). kucuk_mum_haftalik._km_yf_parti ile
    (genel istemci; kimlik / e-posta yok; ağ engeli dolanılmaz). İnmeyen sembol rapora yazılır, uydurulmaz."""
    import time
    E = YR_ESIK
    if os.path.exists(YR_FIYAT) and not yeniden:
        raise YRHata(f"fiyat dosyası zaten var: {YR_FIYAT} (yenilemek için --yeniden)")
    S = yr_semboller()
    tk = {_yr_yahoo_ad(x["sembol"], x["pazar"]): x for x in S}
    son = pd.Timestamp(E["veri_son"])
    bit = (son + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    t0 = time.time()
    R = KMH._km_yf_parti(list(tk), E["veri_bas"], bit, False)
    kalan = [t for t in tk if t not in R]
    for t in kalan:                      # ikinci tur tek tek
        time.sleep(2.0)
        R.update(KMH._km_yf_parti([t], E["veri_bas"], bit, False))
    V: Dict[str, pd.DataFrame] = {}
    dur: Dict[str, Any] = {"istenen": len(tk), "bas": E["veri_bas"], "son": E["veri_son"], "semboller": {}, "inmeyen": {}}
    for t, x in tk.items():
        d = R.get(t)
        if d is None or not len(d):
            dur["inmeyen"][x["sembol"]] = "Yahoo boş / inmedi"
            continue
        d = d[["Open", "High", "Low", "Close", "Adj Close", "Volume"]].astype(float)
        d = d[d.index <= son]
        if len(d) and d.index.max() > son:
            raise YRHata(f"K2: {t} karar sonrası bar kaldı")
        V[x["sembol"]] = d
        g = (d["Volume"] > 0) & (d["High"] > d["Low"])
        dur["semboller"][x["sembol"]] = {"pazar": x["pazar"], "yahoo": t, "bar": int(len(d)), "gecerli_gun": int(g.sum()),
                                        "ilk": _d(d.index.min()), "son": _d(d.index.max())}
    if not V:
        raise YRHata("hiçbir sembol inmedi (ağ / Yahoo); fiyat dosyası yazılmadı")
    dur["inen"] = len(V)
    dur["sure_sn"] = round(time.time() - t0, 1)
    dur["tutarlilik"] = yr_tutarlilik(V, {x["sembol"]: x["pazar"] for x in S})
    _yr_pkl({"veri": V, "pazar": {x["sembol"]: x["pazar"] for x in S}, "hata": dur["inmeyen"],
             "zaman": pd.Timestamp.now(tz="UTC").isoformat()}, YR_FIYAT)
    _yr_json(YR_INDIR_DURUM, dur)
    log_yr.info("indir: %d / %d sembol indi (%.0f sn); inmeyen: %s", len(V), len(tk), dur["sure_sn"], sorted(dur["inmeyen"]) or "yok")
    return dur


def yr_tutarlilik(V: Dict[str, pd.DataFrame], pazar: Dict[str, str]) -> List[Dict[str, Any]]:
    """Son 2 yıl: mevcut KM_SCR/bist/fiyat.pkl ve KM_SCR/abd/fiyat/fiyat.pkl ile aynı tarih aralığında haftalık b ortancası ve hafta sayısı."""
    out: List[Dict[str, Any]] = []
    eski: Dict[str, Dict[str, pd.DataFrame]] = {}
    for pz, yol in (("BIST", os.path.join(YR_SCR, "bist", "fiyat.pkl")), ("ABD", os.path.join(YR_SCR, "abd", "fiyat", "fiyat.pkl"))):
        try:
            X = pd.read_pickle(yol)
            eski[pz] = X["veri"] if isinstance(X, dict) and "veri" in X else X
        except Exception as ex:
            log_yr.warning("tutarlılık: %s okunamadı: %s", yol, ex)
            eski[pz] = {}
    for s, d in sorted(V.items()):
        e = eski.get(pazar.get(s, ""), {}).get(s)
        if e is None or not len(e) or "Adj Close" not in e.columns:
            out.append({"sembol": s, "durum": "eski veride yok"})
            continue
        e = e[e.index <= pd.Timestamp(YR_ESIK["veri_son"])]
        bas = max(e.index.min(), d.index.min())
        son = min(e.index.max(), d.index.max())
        wy = yr_haftalik(d[(d.index >= bas) & (d.index <= son)])
        we = yr_haftalik(e[(e.index >= bas) & (e.index <= son)].astype(float))
        out.append({"sembol": s, "bas": _d(bas), "son": _d(son), "hafta_yeni": int(len(wy)), "hafta_eski": int(len(we)),
                    "b_ort_yeni": float(wy["b"].median()), "b_ort_eski": float(we["b"].median()),
                    "fark": float(wy["b"].median() / we["b"].median() - 1) if len(we) else np.nan})
    return out


def yr_veri() -> Tuple[Dict[str, pd.DataFrame], Dict[str, str], Dict[str, str]]:
    if not os.path.exists(YR_FIYAT):
        raise YRHata(f"önce `indir`: {YR_FIYAT} yok")
    X = pd.read_pickle(YR_FIYAT)
    son = pd.Timestamp(YR_ESIK["veri_son"])
    for s, d in X["veri"].items():
        if len(d) and d.index.max() > son:
            raise YRHata(f"K2: {s} verisinde {son.date()} sonrası bar var")
    return X["veri"], X["pazar"], X.get("hata", {})


def yr_gunluk(d: pd.DataFrame) -> pd.DataFrame:
    """Geçerli günlük bar (hacim > 0 ve H > L; kucuk_mum_yatay._kk_gunluk), düzeltilmiş O / H / L (x Adj Close / Close), C = Adj Close."""
    d = d.sort_index()
    f = (d["Adj Close"] / d["Close"]).replace([np.inf, -np.inf], np.nan).fillna(1.0)
    a = pd.DataFrame({"Open": d["Open"] * f, "High": d["High"] * f, "Low": d["Low"] * f, "Close": d["Adj Close"],
                      "Volume": d["Volume"]}, index=d.index).dropna()
    return KY._kk_gunluk(a)


def yr_haftalik(d: pd.DataFrame) -> pd.DataFrame:
    """Haftalık geçerli barlar: kucuk_mum_yatay._kk_haftalik (aynen; index = hafta Cuma'sı) + b = (H - L) / C."""
    w = KY._kk_haftalik(yr_gunluk(d))
    w = w[w["n"] > 0].copy()
    w["b"] = (w["High"] - w["Low"]) / w["Close"]
    return w


def yr_supheli(w: pd.DataFrame) -> List[Tuple[str, float]]:
    r = np.log(w["Close"] / w["Close"].shift(1))
    m = r.abs() > YR_ESIK["supheli_ln"]
    return [(_d(t), float(v)) for t, v in r[m].items()]


# ============================================================ 2) DEDEKTÖR YK
def _yr_ust_alt(O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, olcu: str) -> Tuple[np.ndarray, np.ndarray]:
    """G4 ölçüsünün üst / alt dizisi: 'fitil' -> (H, L); 'govde' -> (max(O, C), min(O, C))."""
    if olcu == "fitil":
        return H, Lo
    if olcu == "govde":
        return np.maximum(O, C), np.minimum(O, C)
    raise YRHata(f"bilinmeyen yükseklik ölçüsü: {olcu}")


def yr_yukseklik(O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, s: int, t: int, olcu: str) -> float:
    """Pencere [s, t] yüksekliği / kapanış ortancası (S'e bölünmemiş)."""
    U, A = _yr_ust_alt(O[s:t + 1], C[s:t + 1], H[s:t + 1], Lo[s:t + 1], olcu)
    return float((U.max() - A.min()) / np.median(C[s:t + 1]))


def yr_karar(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, p_list: Tuple[float, ...] = None,
             yuk_esik: Optional[float] = None, yuk_olcu: Optional[str] = None, g5: Optional[float] = None) -> Dict[float, Optional[Dict[str, Any]]]:
    """KARAR FONKSİYONU: yalnız verilen dizileri görür; T = son eleman. Her eşik için en uzun geçen pencere (yoksa None).
    G4: yükseklik (YR_YUK_OLCU) <= YR_YUK_ESIK x S (yuk_esik / yuk_olcu yalnız bilgi merdiveni için verilir)."""
    E = YR_ESIK
    p_list = p_list or E["p_merdiven"]
    yuk_esik = YR_YUK_ESIK if yuk_esik is None else yuk_esik
    yuk_olcu = yuk_olcu or YR_YUK_OLCU
    g5 = E["g5"] if g5 is None else g5                          # np.inf = G5 yok (YK3 yazımı; yalnız test / bilgi)
    t = len(b) - 1
    out: Dict[float, Optional[Dict[str, Any]]] = {p: None for p in p_list}
    for L in range(E["L_max"], E["L_min"] - 1, -1):          # en uzun önce
        s = t - L + 1
        if s < E["ref_min"]:
            continue
        ref = b[max(0, s - E["ref_n"]):s]
        if len(ref) < E["ref_min"]:
            continue
        S = float(np.median(ref))
        win = b[s:t + 1]
        top2 = float(np.partition(win, L - E["atla"])[L - E["atla"]:].sum())
        KM = (float(win.sum()) - top2) / (L - E["atla"])
        yon = float(np.log(C[t] / O[s]))
        if not (S > 0 and yon >= E["g3"] * S - E["eps"] and yon <= g5 * S + E["eps"]):     # G3 + G5
            continue
        yuk = yr_yukseklik(O, C, H, Lo, s, t, yuk_olcu)
        if yuk > yuk_esik * S + E["eps"]:                       # G4 yükseklik
            continue
        izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
        for p in p_list:
            if out[p] is not None:
                continue
            esik = p * S + E["eps"]
            if win[0] > esik:                                   # G2': ilk hafta küçük
                continue
            ks = int((win <= esik).sum())
            if L - ks <= izin:                                  # G2': küçük olmayan <= max(2, floor(0,20 L))
                out[p] = {"L": L, "s": s, "KM": KM, "S": S, "YON_S": yon / S, "KS": ks, "YUK_S": yuk / S}
        if all(v is not None for v in out.values()):
            break
    return out


def yr_yuru(w: pd.DataFrame) -> pd.DataFrame:
    """Yürüyüş: her hafta t >= 52 için yr_karar(b[:t+1], ...). Geleceğe bakma yapısal olarak yok (dilim)."""
    E = YR_ESIK
    b = w["b"].to_numpy(float); O = w["Open"].to_numpy(float); C = w["Close"].to_numpy(float)
    H = w["High"].to_numpy(float); Lo = w["Low"].to_numpy(float)
    rows = []
    for t in range(E["yuru_bas"], len(w)):
        k = yr_karar(b[:t + 1], O[:t + 1], C[:t + 1], H[:t + 1], Lo[:t + 1])
        r: Dict[str, Any] = {"t": t, "hafta": w.index[t], "karar_var": (t - E["L_min"] + 1) >= E["ref_min"]}
        for p, v in k.items():
            r[f"aktif_{p}"] = v is not None
            for key in ("L", "s", "KM", "S", "YON_S", "KS", "YUK_S"):
                r[f"{key}_{p}"] = (v or {}).get(key, np.nan)
        rows.append(r)
    kol = ["t", "hafta", "karar_var"] + [f"{k}_{p}" for p in E["p_merdiven"] for k in ("aktif", "L", "s", "KM", "S", "YON_S", "KS", "YUK_S")]
    return pd.DataFrame(rows, columns=kol)            # kısa seride (yürüyüş yok) de sütunlar var


def yr_donemler(w: pd.DataFrame, Y: pd.DataFrame, p: float) -> List[Dict[str, Any]]:
    """Kutu dönemleri (art arda aktif haftalar). Kutu = T_son penceresi; bilgi sütunları; çıkış yönü (yalnız csv)."""
    E = YR_ESIK
    b = w["b"].to_numpy(float); C = w["Close"].to_numpy(float); H = w["High"].to_numpy(float); Lo = w["Low"].to_numpy(float)
    O = w["Open"].to_numpy(float)
    ak = Y[f"aktif_{p}"].to_numpy(bool); tt = Y["t"].to_numpy(int)
    D: List[Dict[str, Any]] = []
    i = 0
    while i < len(Y):
        if not ak[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(Y) and ak[j + 1] and tt[j + 1] == tt[j] + 1:
            j += 1
        t_ilk, t_son = int(tt[i]), int(tt[j])
        rr = Y.iloc[j]
        L, s = int(rr[f"L_{p}"]), int(rr[f"s_{p}"])
        KM, S = float(rr[f"KM_{p}"]), float(rr[f"S_{p}"])
        tav, tab = float(H[s:t_son + 1].max()), float(Lo[s:t_son + 1].min())
        if t_son + 1 < len(w):
            c1 = C[t_son + 1]
            cik = "YUKARI" if c1 > tav else ("AŞAĞI" if c1 < tab else "İÇERİDE")
        else:
            cik = "VERİ SONU"
        bir = int(np.nanmin(Y[f"s_{p}"].to_numpy(float)[i:j + 1]))
        once = b[max(0, s - E["once_n"]):s]
        D.append({"esik": p, "T_ilk": w.index[t_ilk], "T_son": w.index[t_son], "t_ilk": t_ilk, "t_son": t_son, "s": s,
                  "bas": w.index[s], "birlesim_bas": w.index[bir], "s_birlesim": bir, "aktif_hafta": t_son - t_ilk + 1, "L": L,
                  "KM": KM, "S": S, "KM_S": KM / S, "KUCUK_L": float(rr[f"KS_{p}"]) / L, "YON_S": float(np.log(C[t_son] / O[s]) / S),
                  "YUKSEKLIK_S": float((tav - tab) / np.median(C[s:t_son + 1]) / S),
                  "YUK_FITIL_S": yr_yukseklik(O, C, H, Lo, s, t_son, "fitil") / S, "YUK_GOVDE_S": yr_yukseklik(O, C, H, Lo, s, t_son, "govde") / S,
                  "ONCE26_S": float(np.median(once) / S) if len(once) else np.nan,
                  "tavan": tav, "taban": tab, "cikis": cik})
        i = j + 1
    for k, x in enumerate(D):
        onc = [y["KM"] for y in D[:k] if y["t_son"] < x["t_ilk"]]
        x["ORAN_ONCEKI"] = float(x["KM"] / np.median(onc)) if onc else np.nan
        x["kutu_no"] = k + 1
    return D


def yr_matris(b: np.ndarray, O: np.ndarray, C: np.ndarray, H: np.ndarray, Lo: np.ndarray, p_list: Tuple[float, ...] = None,
              yuk_esik: Optional[float] = None, yuk_olcu: Optional[str] = None, g5: Optional[float] = None) -> Dict[float, np.ndarray]:
    """Hızlı (vektör) sürüm: her t için en uzun geçen L (0 = yok). Yalnız rastgele taban ve eşitlik denetimi için; yr_karar ile birebir
    denetlenir (test T-ESIT)."""
    from numpy.lib.stride_tricks import sliding_window_view
    E = YR_ESIK
    p_list = p_list or E["p_merdiven"]
    yuk_esik = YR_YUK_ESIK if yuk_esik is None else yuk_esik
    g5 = E["g5"] if g5 is None else g5
    U, A = _yr_ust_alt(O, C, H, Lo, yuk_olcu or YR_YUK_OLCU)
    n = len(b)
    RM = pd.Series(b).rolling(E["ref_n"], min_periods=E["ref_min"]).median().to_numpy()
    best = {p: np.zeros(n, dtype=int) for p in p_list}
    for L in range(E["L_min"], E["L_max"] + 1):
        if n < L:
            break
        W = sliding_window_view(b, L)
        top2 = np.partition(W, L - E["atla"], axis=1)[:, L - E["atla"]:].sum(1)
        KM = (W.sum(1) - top2) / (L - E["atla"])
        t = np.arange(L - 1, n); s = t - L + 1
        ok_s = s >= E["ref_min"]
        S = np.where(ok_s, RM[np.maximum(s - 1, 0)], np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            yon = np.log(C[t] / O[s])
            g3 = (S > 0) & (yon >= E["g3"] * S - E["eps"]) & (yon <= g5 * S + E["eps"])      # G3 + G5
            yuk = (sliding_window_view(U, L).max(1) - sliding_window_view(A, L).min(1)) / np.median(sliding_window_view(C, L), axis=1)
            g4 = yuk <= yuk_esik * S + E["eps"]
        izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
        for p in p_list:
            esik = p * S + E["eps"]
            with np.errstate(invalid="ignore"):
                ks = (W <= esik[:, None]).sum(1)
                ok = ok_s & g3 & g4 & (W[:, 0] <= esik) & ((L - ks) <= izin)
            best[p][t[ok]] = L
    for p in p_list:
        best[p][:E["yuru_bas"]] = 0
    return best


def yr_dizi(w: pd.DataFrame) -> Tuple[np.ndarray, ...]:
    """(b, O, C, H, L) dizileri (yr_karar / yr_matris girdisi)."""
    return tuple(w[k].to_numpy(float) for k in ("b", "Open", "Close", "High", "Low"))


def _yr_kosu_say(a: np.ndarray) -> int:
    a = np.asarray(a, bool)
    return int(a[0]) + int(np.sum(a[1:] & ~a[:-1])) if len(a) else 0


# ============================================================ 3) TEST
def _yr_oracle(b: List[float], O: List[float], C: List[float], H: List[float], Lo: List[float], p: float) -> List[int]:
    """BAĞIMSIZ hesap (testin beklentisi): düz Python, statistics.median, listeler. Her t için en uzun geçen L (0 = yok).
    G4: YR_YUK_OLCU ('fitil' H / L; 'govde' max / min(O, C)) ve YR_YUK_ESIK elle."""
    if YR_YUK_OLCU == "fitil":
        ust, alt = list(H), list(Lo)
    else:
        ust = [o if o > c else c for o, c in zip(O, C)]
        alt = [o if o < c else c for o, c in zip(O, C)]
    out = []
    for t in range(len(b)):
        best = 0
        if t >= 52:
            for L in range(9, 31):
                s = t - L + 1
                if s < 52:
                    continue
                ref = b[max(0, s - 156):s]
                S = statistics.median(ref)
                pen = b[s:t + 1]
                kucuk_olmayan = len([x for x in pen if x > p * S + 1e-12])
                izin = 2 if L < 15 else (3 if L < 20 else (4 if L < 25 else (5 if L < 30 else 6)))   # max(2, floor(0,20 L)) elle
                yon = math.log(C[t] / O[s])
                yuk = (max(ust[s:t + 1]) - min(alt[s:t + 1])) / statistics.median(C[s:t + 1])
                if (pen[0] <= p * S + 1e-12 and kucuk_olmayan <= izin and -S - 1e-12 <= yon <= S + 1e-12
                        and yuk <= YR_YUK_ESIK * S + 1e-12):
                    best = L
        out.append(best)
    return out


def _yr_oracle_donem(best: List[int]) -> List[Tuple[int, int, int]]:
    """(t_ilk, t_son, pencere başı s = t_son - L + 1) listesi."""
    D, t = [], 0
    while t < len(best):
        if best[t]:
            u = t
            while u + 1 < len(best) and best[u + 1]:
                u += 1
            D.append((t, u, u - best[u] + 1))
            t = u + 1
        else:
            t += 1
    return D


YR_SENT_ADIM = 4.5 / 13          # NEG-v haftalık adım (S0): 14 haftanın fitil yüksekliği = 13 adım + 0,5 mum ~ 5 x S
YR_NORMAL_DESEN = (0.90, 0.92, 0.95, 1.00, 1.00, 1.10, 1.20, 1.30, 1.50)   # normal hafta b / S0 (ortanca 1,00; 0,75 altına inmez)


def _yr_sentetik(parcalar: List[Tuple[int, Any, Any]], tohum: int = 0) -> pd.DataFrame:
    """BELİRLENİMCİ haftalık sentetik seri (ek iş tanımı). parca = (hafta sayısı, b çarpanı, getiri (S0 biriminde)).
    b çarpanı: 'n' = normal desen (YR_NORMAL_DESEN döngüsü; S'in 0,90 - 1,50 katı), sayı ya da liste. Getiri: 'n' = ±0,3 S0 zikzak
    (sürüklenmesiz), sayı ya da liste. Açılış = önceki kapanış; fitil payı gövdenin iki yanına eşit. Rastgelelik yok (tohum kullanılmaz)."""
    S0 = YR_ESIK["sentetik_S"]
    rows, c, sayac = [], 100.0, 0
    for n, bm, rt in parcalar:
        for k in range(n):
            if bm == "n":
                m = YR_NORMAL_DESEN[sayac % len(YR_NORMAL_DESEN)]
            else:
                m = bm[k] if isinstance(bm, (list, tuple)) else bm
            if rt == "n":
                r = 0.3 if sayac % 2 == 0 else -0.3
            else:
                r = rt[k] if isinstance(rt, (list, tuple)) else rt
            sayac += 1
            r *= S0
            bb = S0 * m
            o = c; cl = o * math.exp(r)
            ek = max(bb * cl - abs(cl - o), 0.02 * bb * cl)
            h, lo = max(o, cl) + ek / 2, min(o, cl) - ek / 2
            rows.append((o, h, lo, cl)); c = cl
    w = pd.DataFrame(rows, columns=["Open", "High", "Low", "Close"],
                     index=pd.date_range("2000-01-07", periods=len(rows), freq="W-FRI"))
    w["b"] = (w["High"] - w["Low"]) / w["Close"]
    return w


def _yr_sent_vakalar() -> List[Dict[str, Any]]:
    """Ek iş tanımı sentetik vakaları (segment = ölçülen bölüm; önce 120 normal hafta, sonra 30 normal hafta; belirlenimci)."""
    zz = [0.1 if k % 2 == 0 else -0.1 for k in range(14)]
    poz_b = [0.5] * 14; poz_b[3] = 2.5; poz_b[8] = 2.5        # kutunun 4. ve 9. haftası dev mum
    iv_b = [0.5] * 14
    for k in (1, 4, 7, 10, 13):
        iv_b[k] = 2.5                                          # 5 dev mum, eşit aralıklı (3 haftada bir)
    V = [
        {"ad": "POZ", "aciklama": "14 haftalık yatay kutu, mum 0,5 x normal, 4. ve 9. haftada 2 dev mum (2,5 x)", "beklenti": "bulunur; T_ilk kutunun 9. - 11. haftası",
         "parca": [(120, "n", "n"), (14, poz_b, zz), (30, "n", "n")], "seg": (120, 133)},
        {"ad": "NEG-i", "aciklama": "4 hafta çöküş (3 x mum, -4 S / hafta), sonra 6 hafta sakinlik (0,5 x)", "beklenti": "kutu yok",
         "parca": [(120, "n", "n"), (4, 3.0, -4.0), (6, 0.5, [0.1, -0.1] * 3), (30, "n", "n")], "seg": (120, 129)},
        {"ad": "NEG-ii", "aciklama": "14 hafta küçük mum (0,5 x), toplamda -3 S aşağı kayma", "beklenti": "kutu yok",
         "parca": [(120, "n", "n"), (14, 0.5, -3.0 / 14), (30, "n", "n")], "seg": (120, 133)},
        {"ad": "NEG-iii", "aciklama": "14 hafta normal mum (1,0 x), yatay", "beklenti": "kutu yok",
         "parca": [(120, "n", "n"), (14, 1.0, zz), (30, "n", "n")], "seg": (120, 133)},
        {"ad": "NEG-iv", "aciklama": "14 hafta küçük mum (0,5 x) içinde 5 dev mum (2,5 x; 2., 5., 8., 11., 14. hafta), yatay", "beklenti": "kutu yok",
         "parca": [(120, "n", "n"), (14, iv_b, zz), (30, "n", "n")], "seg": (120, 133)},
        {"ad": "NEG-v", "aciklama": f"14 hafta küçük mum (0,5 x), her hafta eşit adımla (+{_f(YR_SENT_ADIM)} S) yükselen; segment yüksekliği "
                                    "yaklaşık 5 x S (fitil)", "beklenti": "kutu yok; hiçbir alt pencere geçmez",
         "parca": [(120, "n", "n"), (14, 0.5, YR_SENT_ADIM), (30, "n", "n")], "seg": (120, 133), "alt_pencere": True},
        {"ad": "NEG-vi", "aciklama": f"14 hafta küçük mum (0,5 x), her hafta eşit adımla (+{_f(2.3 / 14, 3)} S) yükselen; toplam gövde "
                                     "yüksekliği 2,3 x S (G4'ü geçer; Hisse 1 2017 türü yavaş basamak)",
         "beklenti": "kutu yok; hiçbir alt pencere geçmez (YK3 yazımıyla, G5 olmadan, bulunur)",
         "parca": [(120, "n", "n"), (14, 0.5, 2.3 / 14), (30, "n", "n")], "seg": (120, 133), "alt_pencere": True, "yk3_goster": True},
        {"ad": "POZ-2", "aciklama": "NEG-v'nin hemen ardından 12 hafta yatay küçük mum (0,5 x; kapanış +0,5 S x 3 / -0,5 S x 3 döngüsü, "
                                    "yükseklik yaklaşık 1,5 x S)", "beklenti": "bulunur; gövde yüksekliği <= 2,50 S; basamaktan en çok floor((2,50 - 1,50) / adım) = 2 hafta; kalan >= 12 basamak "
                                    "haftası dışarıda; kutu yatay 12 haftanın hepsini kapsar ve sonrasından en çok G2' izni kadar hafta içerir (DÜZELTME-5)",
         "parca": [(120, "n", "n"), (14, 0.5, YR_SENT_ADIM), (12, 0.5, [0.5, 0.5, 0.5, -0.5, -0.5, -0.5] * 2), (30, "n", "n")],
         "seg": (134, 145), "bant_govde": 1.5},
        {"ad": "POZ-2b", "aciklama": "POZ-2 ile aynı kuruluş; yatay 12 hafta küçük mum (0,5 x; kapanış +0,4 S x 6 / -0,4 S x 6), gövde bandı "
                                     "2,40 x S (pay 0,10 S < bir basamak adımı)", "beklenti": "bulunur; başı yatay bölgenin içinde (basamaktan 0 hafta); yatay 12 haftanın hepsini kapsar ve sonrasından en çok G2' "
                                     "izni kadar hafta içerir (DÜZELTME-5)",
         "parca": [(120, "n", "n"), (14, 0.5, YR_SENT_ADIM), (12, 0.5, [0.4] * 6 + [-0.4] * 6), (30, "n", "n")], "seg": (134, 145)},
        {"ad": "POZ-3", "aciklama": "12 hafta yatay küçük mum (0,5 x; gövdeler 1,5 x S bantta); 4. ve 9. haftada uzun fitil (4,0 x mum, küçük "
                                    "DEĞİL; segment fitil yüksekliği yaklaşık 4 x S)", "beklenti": "bulunur (gövde ölçüsüyle; fitil 3,00 ile kalırdı)",
         "parca": [(120, "n", "n"), (12, [0.5, 0.5, 0.5, 4.0, 0.5, 0.5, 0.5, 0.5, 4.0, 0.5, 0.5, 0.5],
                                      [0.5, 0.5, 0.5, -0.5, -0.5, -0.5] * 2), (30, "n", "n")], "seg": (120, 131)},
    ]
    return V


def _yr_madde4(d: Tuple[int, int, int], a0: int, a1: int) -> bool:
    """DÜZELTME-5 madde 4: kutu (s .. T_son) yatay bölgenin [a0, a1] hepsini kapsar ve a1'den sonra en çok max(2, floor(0,20 L)) hafta içerir."""
    L = d[1] - d[2] + 1
    izin = max(YR_ESIK["fazla_min"], int(math.floor(YR_ESIK["fazla_pay"] * L + 1e-9)))
    return d[2] <= a0 and d[1] >= a1 and (d[1] - a1) <= izin


def _yr_alt_pencere(b, O, C, H, Lo, a0: int, a1: int, p: float) -> List[Tuple[int, int]]:
    """Segment [a0, a1] içindeki bütün L >= 9 alt pencerelerden G2', G3, G4'ü birlikte geçenler (segment haftası numarasıyla); düz Python."""
    E = YR_ESIK
    out = []
    for s_ in range(a0, a1 + 1):
        for t_ in range(s_ + E["L_min"] - 1, a1 + 1):
            L = t_ - s_ + 1
            S = statistics.median(list(b[max(0, s_ - E["ref_n"]):s_]))
            pen = list(b[s_:t_ + 1])
            izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
            ko = sum(1 for x in pen if x > p * S + 1e-12)
            yon = math.log(C[t_] / O[s_])
            yuk = yr_yukseklik(O, C, H, Lo, s_, t_, YR_YUK_OLCU)
            if pen[0] <= p * S + 1e-12 and ko <= izin and -S - 1e-12 <= yon <= S + 1e-12 and yuk <= YR_YUK_ESIK * S + 1e-12:
                out.append((s_ - a0 + 1, t_ - a0 + 1))
    return out


def yr_test() -> Dict[str, Any]:
    """Testler (gerçek sonuç okunmadan önce). Mekanik kapılar: T-ESIT (yr_karar = yr_matris = bağımsız hesap), Y-T1, T-K3, T-HAM, T-K2.
    Sentetik vakaların 'beklenen' değeri bağımsız hesaptan gelir; sözlü beklenti ayrıca yazılır (DÜZELTME gerekirse ön kayda)."""
    E = YR_ESIK
    T: List[Dict[str, Any]] = []
    sent: List[Dict[str, Any]] = []
    # ---- sentetik
    for i, v in enumerate(_yr_sent_vakalar()):
        w = _yr_sentetik(v["parca"], 100 + i)
        b, O, C, H, Lo = yr_dizi(w)
        Y = yr_yuru(w)
        M = yr_matris(b, O, C, H, Lo)
        a0, a1 = v["seg"]
        o: Dict[str, Any] = {"ad": v["ad"], "aciklama": v["aciklama"], "sozlu_beklenti": v["beklenti"]}
        esit = True
        for p in E["p_merdiven"]:
            orc = _yr_oracle(list(b), list(O), list(C), list(H), list(Lo), p)
            kar = [0] * len(b)
            Lk = Y[f"L_{p}"].fillna(0).astype(int).to_numpy()
            for t_, L_ in zip(Y["t"].to_numpy(int), Lk):
                kar[t_] = int(L_)
            esit = esit and kar == orc and list(M[p]) == orc
            Do = _yr_oracle_donem(orc)
            Dk = [(x["t_ilk"], x["t_son"], x["s"]) for x in yr_donemler(w, Y, p)]
            esit = esit and Do == Dk
            seg = set(range(a0, a1 + 1))
            ilgili = list(Do)                                            # YK2: belirlenimci seride HERHANGİ bir dönem (segment dışı dahil)
            if v["ad"] in ("POZ", "POZ-2", "POZ-2b", "POZ-3"):
                bul = [d for d in Do if len(seg & set(range(d[2], d[1] + 1))) >= len(seg) / 2]
                Dd = {(x["t_ilk"], x["t_son"], x["s"]): x for x in yr_donemler(w, Y, p)}
                o[f"p{p}"] = {"bulundu": bool(bul), "T_ilk_kutu_haftasi": (bul[0][0] - a0 + 1) if bul else None,
                              "donemler": [(d[0] - a0 + 1, d[1] - a0 + 1, d[2] - a0 + 1) for d in bul],
                              "birlesim_bas": [Dd[d]["s_birlesim"] - a0 + 1 for d in bul if d in Dd],
                              "YUK_FITIL_S": [round(Dd[d]["YUK_FITIL_S"], 3) for d in bul if d in Dd],
                              "YUK_GOVDE_S": [round(Dd[d]["YUK_GOVDE_S"], 3) for d in bul if d in Dd]}
                if p == E["p_ana"]:
                    if v["ad"] == "POZ":
                        o["sozlu_tuttu"] = bool(bul) and 9 <= (bul[0][0] - a0 + 1) <= 11
                        o["kutu_yuk_fitil_3_alti"] = bool(bul) and all(x < 3.0 for x in o[f"p{p}"]["YUK_FITIL_S"])
                    elif v["ad"] == "POZ-3":
                        o["sozlu_tuttu"] = bool(bul)
                        Mf = yr_matris(b, O, C, H, Lo, (p,), 3.00, "fitil")[p]           # karşılaştırma: EK2 yazımı (fitil 3,00)
                        bf = [d for d in _yr_oracle_donem(list(Mf)) if len(seg & set(range(d[2], d[1] + 1))) >= len(seg) / 2]
                        o["fitil_3_ile"] = {"bulundu": bool(bf), "donemler": [(d[0] - a0 + 1, d[1] - a0 + 1, d[2] - a0 + 1) for d in bf]}
                    elif v["ad"] == "POZ-2b":                              # kutu başı (T_son penceresi) yatay bölgede: basamaktan 0 hafta
                        o["sozlu_tuttu"] = bool(bul) and all(d[2] >= a0 and _yr_madde4(d, a0, a1) for d in bul)
                    else:                                                  # POZ-2 (DÜZELTME-4): kapının payı kadar basamak haftası
                        pay = int(math.floor((YR_YUK_ESIK - v["bant_govde"]) / YR_SENT_ADIM + 1e-9))
                        o["basamak_izin"] = pay
                        o["sozlu_tuttu"] = bool(bul) and all(
                            Dd[d]["YUK_GOVDE_S"] <= YR_YUK_ESIK + 1e-9 and d[2] >= a0 - pay and (a0 - d[2] if d[2] < a0 else 0) <= pay
                            and (d[2] - (a0 - 14)) >= 12 and _yr_madde4(d, a0, a1) for d in bul if d in Dd)
            else:
                o[f"p{p}"] = {"kutu_var": bool(ilgili), "donemler": [(d[0] - a0 + 1, d[1] - a0 + 1, d[2] - a0 + 1) for d in ilgili]}
                if p == E["p_ana"]:
                    o["sozlu_tuttu"] = not ilgili
                    if v.get("alt_pencere"):                               # segment içindeki BÜTÜN alt pencereler (L >= 9), ANA
                        gecen = _yr_alt_pencere(b, O, C, H, Lo, a0, a1, p)
                        o["alt_pencere_gecen"] = gecen
                        o["sozlu_tuttu"] = o["sozlu_tuttu"] and not gecen
                    if v.get("yk3_goster"):                                # karşılaştırma: YK3 yazımı (G5 yok)
                        M3 = yr_matris(b, O, C, H, Lo, (p,), g5=np.inf)[p]
                        d3 = [d for d in _yr_oracle_donem(list(M3)) if len(seg & set(range(d[2], d[1] + 1))) >= len(seg) / 2]
                        o["yk3_ile"] = {"bulundu": bool(d3), "donemler": [(d[0] - a0 + 1, d[1] - a0 + 1, d[2] - a0 + 1) for d in d3]}
                        o["sozlu_tuttu"] = o["sozlu_tuttu"] and bool(d3)
        o["segment_yuk_fitil_S"] = round(yr_yukseklik(O, C, H, Lo, a0, a1, "fitil") / YR_ESIK["sentetik_S"], 3)
        o["segment_yuk_govde_S"] = round(yr_yukseklik(O, C, H, Lo, a0, a1, "govde") / YR_ESIK["sentetik_S"], 3)
        o["dedektor_bagimsiz_esit"] = esit
        sent.append(o)
        T.append({"test": f"T-SENT {v['ad']} (dedektör = bağımsız hesap, üç eşik)", "gecti": esit})
        if v["ad"] == "POZ":
            T.append({"test": "T-POZ-YUK POZ kutusunun fitil yüksekliği < 3 x S (kuruluş gereği; EK2)", "gecti": bool(o.get("kutu_yuk_fitil_3_alti")),
                      "not": str(o.get(f"p{E['p_ana']}", {}).get("YUK_FITIL_S"))})
        T.append({"test": f"T-SÖZ {v['ad']} sözlü beklenti ANA eşikte ('{v['beklenti']}'; ek iş tanımı: ZORUNLU)", "gecti": bool(o.get("sozlu_tuttu")),
                  "not": str(o.get(f"p{E['p_ana']}"))})
    # ---- T-K3: hacimsiz / kilitli gün haftaya girmez
    gun = pd.bdate_range("2020-01-06", periods=10)
    d = pd.DataFrame({"Open": 10.0, "High": 10.5, "Low": 9.5, "Close": 10.0, "Adj Close": 10.0, "Volume": 1000.0}, index=gun)
    d.loc[gun[2], ["High", "Volume"]] = [30.0, 0.0]               # hacimsiz gün, sahte tepe
    d.loc[gun[3], ["High", "Low"]] = [10.0, 10.0]                 # kilitli gün (H = L)
    d.loc[gun[3], ["Open", "Close", "Adj Close"]] = 10.0
    w = yr_haftalik(d)
    ok = abs(float(w["High"].iloc[0]) - 10.5) < 1e-12 and int(w["n"].iloc[0]) == 3 and int(w["n"].iloc[1]) == 5
    # ---- T-G4: yükseklik ölçüsü elle (iki ölçü, küçük örnek)
    Oo = np.array([10.0, 10.4, 10.1]); Cc = np.array([10.4, 10.1, 10.6]); Hh = np.array([10.9, 10.5, 11.5]); Ll = np.array([9.5, 9.9, 10.0])
    g_ok = (abs(yr_yukseklik(Oo, Cc, Hh, Ll, 0, 2, "fitil") - (11.5 - 9.5) / 10.4) < 1e-12
            and abs(yr_yukseklik(Oo, Cc, Hh, Ll, 0, 2, "govde") - (10.6 - 10.0) / 10.4) < 1e-12)
    T.append({"test": f"T-G4 yükseklik ölçüsü elle (fitil / gövde); kapı ölçüsü {YR_YUK_OLCU}, eşik {_f(YR_YUK_ESIK)} x S", "gecti": bool(g_ok)})
    T.append({"test": "T-K3 hacimsiz / kilitli gün haftaya girmez", "gecti": bool(ok)})
    # ---- gerçek veri gerekenler
    try:
        V, PZ, _ = yr_veri()
    except YRHata as ex:
        T.append({"test": "T-VERİ (önce indir)", "gecti": False, "not": str(ex)})
        V = {}
    if V:
        semb = sorted(V, key=lambda s: (-len(V[s]), s))[:E["yt1_sembol_n"]]
        # T-HAM: haftalık bar = geçerli düzeltilmiş günlük satırların ilk / en yüksek / en düşük / son (elle döngü)
        ham_ok = True
        ham_not = []
        for s in semb[:3]:
            dd = V[s]; w = yr_haftalik(dd)
            hf = w.index[len(w) // 2]
            bas = hf - pd.Timedelta(days=6)
            sat = dd[(dd.index > bas) & (dd.index <= hf)]
            Oh = Hh = Lh = Ch = None
            for t_, r in sat.iterrows():
                if not (r["Volume"] > 0 and r["High"] > r["Low"]):
                    continue
                f = r["Adj Close"] / r["Close"]
                if Oh is None:
                    Oh = r["Open"] * f; Hh = r["High"] * f; Lh = r["Low"] * f
                Hh = max(Hh, r["High"] * f); Lh = min(Lh, r["Low"] * f); Ch = r["Adj Close"]
            x = w.loc[hf]
            e = all(abs(a - bb) <= 1e-9 * abs(bb) for a, bb in ((Oh, x["Open"]), (Hh, x["High"]), (Lh, x["Low"]), (Ch, x["Close"])))
            ham_ok = ham_ok and e
            ham_not.append(f"{s} {_d(hf)}: {'aynı' if e else 'FARKLI'} ({len(sat)} ham gün)")
        T.append({"test": "T-HAM 3 sembolde haftalık bar = ham günlük satırlar (elle döngü)", "gecti": ham_ok, "not": "; ".join(ham_not)})
        # T-ESIT gerçek: yr_karar yürüyüşü = yr_matris (3 sembol)
        es_ok = True
        for s in semb[:3]:
            w = yr_haftalik(V[s]); Y = yr_yuru(w)
            M = yr_matris(*yr_dizi(w))
            for p in E["p_merdiven"]:
                Lk = np.zeros(len(w), int); Lk[Y["t"].to_numpy(int)] = Y[f"L_{p}"].fillna(0).astype(int).to_numpy()
                es_ok = es_ok and bool((Lk == M[p]).all())
        T.append({"test": "T-ESIT gerçek 3 sembol: yr_karar yürüyüşü = vektör sürüm (üç eşik)", "gecti": es_ok})
        # Y-T1: veri T_son'da kesilip yeniden koşulduğunda kutu birebir
        yt_ok, yt_say, yt_not = True, 0, []
        for s in semb:
            dd = V[s]; w = yr_haftalik(dd); Y = yr_yuru(w)
            for p in E["p_merdiven"]:
                for x in yr_donemler(w, Y, p):
                    dk = dd[dd.index <= x["T_son"]]
                    wk = yr_haftalik(dk)
                    Dk = yr_donemler(wk, yr_yuru(wk), p)
                    y = Dk[-1] if Dk else None
                    e = (y is not None and y["T_son"] == x["T_son"] and y["T_ilk"] == x["T_ilk"] and y["bas"] == x["bas"]
                         and y["KM"] == x["KM"] and y["S"] == x["S"] and y["L"] == x["L"])
                    yt_say += 1
                    if not e:
                        yt_ok = False
                        yt_not.append(f"{s} p={p} {_d(x['T_son'])}")
        T.append({"test": f"Y-T1 kesme testi ({len(semb)} gerçek sembol, {yt_say} kutu, üç eşik): veri T_son'da kesilince kutu birebir",
                  "gecti": yt_ok and yt_say > 0, "not": ("FARKLI: " + ", ".join(yt_not[:10])) if yt_not else f"semboller: {', '.join(semb)}"})
        # T-K2: veri 2026-12-04 sonrasını içermez
        T.append({"test": "T-K2 veri 2026-12-04 sonrası bar içermez", "gecti": all(d.index.max() <= pd.Timestamp(E["veri_son"]) for d in V.values())})
    # ---- T-ORNEK (çalışma örneği iş tanımı §5): `ornek` kutu listesi = csv satırları (sembol, eşik, kutu_bas, T_son), 0,75 ve 1,00
    if os.path.exists(YR_KOS_SON) and os.path.exists(YR_CSV):
        try:
            Xk = pd.read_pickle(YR_KOS_SON)["sonuc"]
            sem_o = [s for s in YR_ORN_SEMBOL if s in Xk["DON"]]
            es_o, not_o = yr_orn_csv_esit(yr_orn_kutular(Xk, sem_o), sem_o)
            es_o = es_o and len(sem_o) == len(YR_ORN_SEMBOL)
        except Exception as ex:
            es_o, not_o = False, f"hata: {ex}"
        T.append({"test": "T-ORNEK çalışma örneği kutuları = csv satırları (6 hisse; 0,75 ve 1,00; sembol, eşik, kutu_bas, T_son)",
                  "gecti": bool(es_o), "not": not_o})
    else:
        T.append({"test": "T-ORNEK çalışma örneği kutuları = csv (kos öncesi: uygulanmaz; `ornek` aynı denetimi kapı olarak koşar)", "gecti": True})
    hepsi = all(x["gecti"] for x in T)
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": YR_SURUM, "hepsi": hepsi, "testler": T, "sentetik": sent}
    _yr_json(YR_TEST_SON, sonuc)
    for x in T:
        log_yr.info("%s %s%s", "GEÇTİ" if x["gecti"] else "KALDI", x["test"], f" ({x['not']})" if x.get("not") else "")
    for o in sent:
        log_yr.info("sentetik %s: sözlü beklenti '%s' -> %s; %s", o["ad"], o["sozlu_beklenti"], "tuttu" if o.get("sozlu_tuttu") else "TUTMADI",
                    {k: v for k, v in o.items() if k.startswith("p")})
    if not hepsi:
        raise YRHata(f"test KALDI: {[x['test'] for x in T if not x['gecti']]}")
    return sonuc


# ============================================================ 4) KOŞU
def _yr_cuma(t: Any) -> pd.Timestamp:
    return pd.Period(pd.Timestamp(t), freq="W-FRI").end_time.normalize()


def yr_cemal_kutu(w: pd.DataFrame, ilk: str, son: str) -> Dict[str, Any]:
    """Cemal'in kutusu (YK3): kutu sonunda (son geçerli hafta <= son günün haftası), L = 9 .. kutu uzunluğu. Bilgi: en küçük KM / S (L),
    tam kutuda (L = kutu uzunluğu, en az 9) küçük hafta / L, ilk hafta küçük mü (ANA), YON / S, gövde ve fitil yüksekliği / S.
    Kapı: G2', G3 ve G4'ü (YR_YUK_OLCU <= YR_YUK_ESIK x S) birlikte geçen L var mı; yoksa hangi kapı hiçbir L'de geçmiyor."""
    E = YR_ESIK
    fi, fs = _yr_cuma(ilk), _yr_cuma(son)
    hafta = [i for i, t in enumerate(w.index) if fi <= t <= fs]
    if not hafta:
        return {"durum": "veri yok"}
    t = hafta[-1]; n_c = len(hafta)
    b, O, C, H, Lo = yr_dizi(w)
    Ls = list(range(E["L_min"], max(E["L_min"], n_c) + 1))
    rows = []
    for L in Ls:
        s = t - L + 1
        if s < E["ref_min"]:
            continue
        ref = b[max(0, s - E["ref_n"]):s]
        S = float(np.median(ref)); win = b[s:t + 1]
        KM = (win.sum() - np.sort(win)[::-1][:2].sum()) / (L - 2)
        izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * L + 1e-9)))
        r = {"L": L, "KM_S": KM / S, "YON_S": float(np.log(C[t] / O[s]) / S),
             "GOVDE_S": yr_yukseklik(O, C, H, Lo, s, t, "govde") / S, "FITIL_S": yr_yukseklik(O, C, H, Lo, s, t, "fitil") / S}
        r["g4"] = bool((r["GOVDE_S"] if YR_YUK_OLCU == "govde" else r["FITIL_S"]) <= YR_YUK_ESIK + E["eps"])
        for p in E["p_merdiven"]:
            es = p * S + E["eps"]
            ks = int((win <= es).sum())
            r[f"ks_{p}"] = ks; r[f"ilk_{p}"] = bool(win[0] <= es); r[f"g2_{p}"] = bool(win[0] <= es and L - ks <= izin)
        rows.append(r)
    if not rows:
        return {"durum": "REF yetersiz", "hafta": hafta, "n": n_c}
    R = pd.DataFrame(rows)
    en = R.loc[R["KM_S"].idxmin()]
    tam = R.iloc[-1]
    o: Dict[str, Any] = {"durum": "ok", "hafta": hafta, "n": n_c, "t": t, "T": w.index[t], "L_en": int(en["L"]), "KM_S": float(en["KM_S"]),
                         "YON_S": float(en["YON_S"]), "g1": n_c >= E["L_min"], "L_tam": int(tam["L"]),
                         "kucuk_tam": f"{int(tam['ks_' + str(E['p_ana'])])} / {int(tam['L'])}", "ilk_kucuk_tam": bool(tam['ilk_' + str(E['p_ana'])]),
                         "YON_S_tam": float(tam["YON_S"]), "GOVDE_S_tam": float(tam["GOVDE_S"]), "FITIL_S_tam": float(tam["FITIL_S"]),
                         "KM_S_tam": float(tam["KM_S"])}
    for p in E["p_merdiven"]:
        o[f"kucuk_tam_{p}"] = f"{int(tam['ks_' + str(p)])} / {int(tam['L'])}"
        gec = R[R[f"g2_{p}"] & (R["YON_S"] >= E["g3"] - E["eps"]) & R["g4"] & (R["YON_S"] <= E["g5"] + E["eps"])]
        if len(gec):
            o[f"kapi_{p}"] = f"geçti (L {int(gec['L'].max())})"
        else:
            k = []
            if not o["g1"]:
                k.append("G1 (kutu < 9 hafta)")
            if not R[f"g2_{p}"].any():
                k.append("G2'")
            if not (R["YON_S"] >= E["g3"] - E["eps"]).any():
                k.append("G3")
            if not R["g4"].any():
                k.append("G4")
            if not (R["YON_S"] <= E["g5"] + E["eps"]).any():
                k.append("G5")
            if not k:                                                       # her kapı bir L'de geçiyor: tek kalan kapıyı göster
                tek = []
                mk = {"G2'": R[f"g2_{p}"].to_numpy(bool), "G3": (R["YON_S"] >= E["g3"] - E["eps"]).to_numpy(bool), "G4": R["g4"].to_numpy(bool),
                      "G5": (R["YON_S"] <= E["g5"] + E["eps"]).to_numpy(bool)}
                for g_ in mk:                                               # bir L'de yalnız bu kapı kalıyor mu
                    if (~mk[g_] & np.logical_and.reduce([mk[h] for h in mk if h != g_])).any():
                        tek.append(g_)
                k = [f"yalnız {'/'.join(tek)} (bir L'de öteki kapılar geçiyor)"] if tek else ["kapılar farklı L'lerde"]
            o[f"kapi_{p}"] = "kaldı: " + ", ".join(k)
    return o


def yr_yakala(D: List[Dict[str, Any]], c: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """U1: T_ilk <= Cemal'in son haftası VE kod bölgesi (birleşim) Cemal haftalarının en az yarısıyla örtüşür."""
    if c.get("durum") != "ok":
        return None
    hs = set(c["hafta"]); t_c = c["t"]
    for x in D:
        if x["t_ilk"] <= t_c and len(hs & set(range(x["s_birlesim"], x["t_son"] + 1))) >= len(hs) / 2:
            return x
    return None


def yr_rastgele(W: Dict[str, pd.DataFrame], ek: Optional[List[Tuple[str, float, str, float]]] = None) -> Dict[str, Any]:
    """U6 rastgele taban: sembolün haftaları (açılış boşluğu, getiri, b, H / C, L / C birlikte; bar biçimi korunur) karıştırılır; 200 tekrar;
    vektör dedektör. ek: bilgi yapılandırmaları (ad, küçük mum eşiği p, yükseklik ölçüsü, yükseklik eşiği); aynı karıştırmalarla."""
    E = YR_ESIK
    rng = np.random.default_rng(E["rastgele_tohum"])
    P = list(E["p_merdiven"]) + [k[0] for k in (ek or [])]

    def olc(b, O, C, H, Lo):
        M = dict(yr_matris(b, O, C, H, Lo))
        for ad, pp, olcu, es in (ek or []):
            M[ad] = yr_matris(b, O, C, H, Lo, (pp,), es, olcu)[pp]
        n = len(b)
        kv = np.arange(n) >= (E["ref_min"] + E["L_min"] - 1)
        yr_ = np.arange(n) >= E["yuru_bas"]
        return {p: (int((M[p][kv] > 0).sum()), int(kv.sum()), _yr_kosu_say(M[p][yr_] > 0), int(yr_.sum())) for p in P}

    gercek = {p: [0, 0, 0, 0] for p in P}
    for s, w in W.items():
        o = olc(*yr_dizi(w))
        for p in P:
            gercek[p] = [a + bb for a, bb in zip(gercek[p], o[p])]
    rast = {p: {"pay": [], "yil": []} for p in P}
    hazir = {}
    for s, w in W.items():
        b, O, C, H, Lo = yr_dizi(w)
        hazir[s] = (np.log(O[1:] / C[:-1]), np.log(C[1:] / C[:-1]), b[1:], H[1:] / C[1:], Lo[1:] / C[1:], C[0], O[0], b[0], H[0], Lo[0])
    for k in range(E["rastgele_n"]):
        top = {p: [0, 0, 0, 0] for p in P}
        for s, (gp, rt, bb, hh, ll, c0, o0, b0, h0, l0) in hazir.items():
            ix = rng.permutation(len(rt))
            Cn = c0 * np.exp(np.concatenate([[0.0], np.cumsum(rt[ix])]))
            On = np.concatenate([[o0], Cn[:-1] * np.exp(gp[ix])])
            bn = np.concatenate([[b0], bb[ix]])
            Hn = np.concatenate([[h0], Cn[1:] * hh[ix]])
            Ln = np.concatenate([[l0], Cn[1:] * ll[ix]])
            o = olc(bn, On, Cn, Hn, Ln)
            for p in P:
                top[p] = [a + x for a, x in zip(top[p], o[p])]
        for p in P:
            rast[p]["pay"].append(top[p][0] / max(top[p][1], 1))
            rast[p]["yil"].append(top[p][2] / max(top[p][3] / 52.18, 1e-9))
    out = {}
    for p in P:
        g = gercek[p]
        gp_, gy = g[0] / max(g[1], 1), g[2] / max(g[3] / 52.18, 1e-9)
        rp, ry = np.array(rast[p]["pay"]), np.array(rast[p]["yil"])
        out[p] = {"gercek_pay": gp_, "gercek_yil": gy, "rast_pay_ort": float(rp.mean()), "rast_pay_5": float(np.quantile(rp, 0.05)),
                  "rast_pay_95": float(np.quantile(rp, 0.95)), "rast_yil_ort": float(ry.mean()), "rast_yil_5": float(np.quantile(ry, 0.05)),
                  "rast_yil_95": float(np.quantile(ry, 0.95)), "pay_ust_oran": float((rp >= gp_).mean()),
                  "ayirt_etmiyor": bool(gp_ <= rp.mean()), "aktif": g[0], "karar_hafta": g[1], "donem": g[2], "yurunen": g[3]}
    return out


YR_BILGI_KONFIG: List[Tuple[str, float, str, float]] = [         # bilgi merdiveni (ANA küçük mum eşiğinde) + küçük mum kapısı olmadan
    ("govde_2.00", 0.75, "govde", 2.00), ("govde_2.50", 0.75, "govde", 2.50), ("govde_3.00", 0.75, "govde", 3.00), ("fitil_3.00", 0.75, "fitil", 3.00),
    ("kapisiz", np.inf, "govde", 2.50)]
YR_A_RED = ("2017-02-24", "2017-08-04")                           # Hisse 1 (A): Cemal'in reddettiği YK2 kod kutusu bölgesi (EK2)
YR_A_CEMAL = {"geniş": ("2016-09-12", "2017-01-13"), "dar": ("2016-09-12", "2016-12-30")}   # Cemal'in s.3'te çizdiği kutu (EK2)


def _yr_m_donem(w: pd.DataFrame, M: np.ndarray) -> List[Dict[str, Any]]:
    """Vektör sürümün (en uzun L dizisi) kutu dönemleri: art arda aktif haftalar; kutu = T_son penceresi (yalnız bilgi yapılandırmaları)."""
    b, O, C, H, Lo = yr_dizi(w)
    D, t = [], 0
    while t < len(M):
        if M[t] > 0:
            u = t
            while u + 1 < len(M) and M[u + 1] > 0:
                u += 1
            s = u - int(M[u]) + 1
            bir = min(k - int(M[k]) + 1 for k in range(t, u + 1))
            Sx = float(np.median(b[max(0, s - YR_ESIK["ref_n"]):s]))
            D.append({"t_ilk": t, "t_son": u, "s": s, "s_birlesim": bir, "T_ilk": w.index[t], "T_son": w.index[u], "bas": w.index[s],
                      "birlesim_bas": w.index[bir], "L": int(M[u]), "YUK_GOVDE_S": yr_yukseklik(O, C, H, Lo, s, u, "govde") / Sx,
                      "YUK_FITIL_S": yr_yukseklik(O, C, H, Lo, s, u, "fitil") / Sx, "YON_S": float(np.log(C[u] / O[s]) / Sx)})
            t = u + 1
        else:
            t += 1
    return D


def yr_rapor_yaz(sonuc: Dict[str, Any]) -> None:
    """Rapor + BITTI_YURUYEN4 (bağımsız denetim yalnız YK4 için yazılmışsa okunur)."""
    bag = None
    if os.path.exists(YR_BAGIMSIZ):
        bb = json.load(open(YR_BAGIMSIZ, encoding="utf-8"))
        bag = bb if bb.get("dedektor") == "YK4" else None
    pm = json.load(open(YR_PDF_META_YK2, encoding="utf-8")) if os.path.exists(YR_PDF_META_YK2) else None
    _yr_yaz(YR_RAPOR, yr_rapor(sonuc, pm, bag))
    _yr_yaz(YR_BITTI, yr_bitti(sonuc, pm, bag, {}))


def yr_kos() -> Dict[str, Any]:
    import IZ_KARNE
    E = YR_ESIK
    kap = IZ_KARNE.ik_kontrol_kapisi(YR_KONTROL)
    log_yr.info("kontrol kapısı açık (%d madde): %s", kap["n"], YR_KONTROL)
    ts = json.load(open(YR_TEST_SON, encoding="utf-8")) if os.path.exists(YR_TEST_SON) else None
    if not (ts and ts.get("hepsi")):
        raise YRHata("önce `test` geçmeli; kos koşulmadı")
    V, PZ, inmeyen = yr_veri()
    J = json.load(open(YR_ORNEK, encoding="utf-8"))
    W: Dict[str, pd.DataFrame] = {}; Ys: Dict[str, pd.DataFrame] = {}; DON: Dict[str, Dict[float, List[Dict[str, Any]]]] = {}
    sembol_tab, supheli = [], {}
    for s in sorted(V):
        w = yr_haftalik(V[s])
        if len(w) <= E["yuru_bas"] + E["L_min"]:
            log_yr.warning("%s: %d geçerli hafta; yürüyüş yok", s, len(w))
        Y = yr_yuru(w)
        W[s], Ys[s] = w, Y
        DON[s] = {p: yr_donemler(w, Y, p) for p in E["p_merdiven"]}
        supheli[s] = yr_supheli(w)
        r: Dict[str, Any] = {"sembol": s, "pazar": PZ.get(s), "ilk_hafta": _d(w.index[0]) if len(w) else "-", "hafta": len(w),
                             "yurunen": len(Y), "karar_hafta": int(Y["karar_var"].sum()) if len(Y) else 0}
        for p in E["p_merdiven"]:
            D = DON[s][p]
            r[f"kutu_{p}"] = len(D)
            r[f"aktif_pay_{p}"] = float(Y[f"aktif_{p}"].sum() / max(r["karar_hafta"], 1)) if len(Y) else np.nan
            r[f"L_ort_{p}"] = float(np.median([x["L"] for x in D])) if D else np.nan
        sembol_tab.append(r)
        log_yr.info("%s: %d hafta, kutu (0,75 / 0,90 / 1,00) = %d / %d / %d", s, len(w), *[len(DON[s][p]) for p in E["p_merdiven"]])
    # ---- csv (bütün kutular, üç eşik)
    rows = []
    for s in sorted(DON):
        for p in E["p_merdiven"]:
            for x in DON[s][p]:
                rows.append({"esik": p, "pazar": PZ.get(s), "sembol": s, "kutu_no": x["kutu_no"], "T_ilk": _d(x["T_ilk"]), "T_son": _d(x["T_son"]),
                             "kutu_bas": _d(x["bas"]), "kutu_bit": _d(x["T_son"]), "birlesim_bas": _d(x["birlesim_bas"]), "L": x["L"],
                             "aktif_hafta": x["aktif_hafta"], "KM": round(x["KM"], 6), "S": round(x["S"], 6), "KM_S": round(x["KM_S"], 4),
                             "KUCUK_L": round(x["KUCUK_L"], 4), "YON_S": round(x["YON_S"], 4),
                             "YUKSEKLIK_GOVDE_S": round(x["YUK_GOVDE_S"], 4), "YUKSEKLIK_FITIL_S": round(x["YUK_FITIL_S"], 4),
                             "ORAN_ONCEKI": round(x["ORAN_ONCEKI"], 4) if np.isfinite(x["ORAN_ONCEKI"]) else "",
                             "ONCE26_S": round(x["ONCE26_S"], 4) if np.isfinite(x["ONCE26_S"]) else "", "cikis": x["cikis"],
                             "fon_krizi_donemi": bool(PZ.get(s) == "BIST" and x["T_son"] > pd.Timestamp(E["fon_krizi"]))})
    K = pd.DataFrame(rows)
    _yr_yaz(YR_CSV, K.to_csv(index=False))
    # ---- §5: Cemal'in '1' kutuları
    ci = J["cemal_isaret_2026_12_06"]
    bir = []
    for o in ci["olumlu"]:
        s = o["sembol"]
        if s not in W:
            bir.append({"kod": o["kod"], "sembol": s, "panel": o.get("panel"), "durum": "veri yok"}); continue
        c = yr_cemal_kutu(W[s], o["bolge_ilk"], o["bolge_son"])
        r = {"kod": o["kod"], "sembol": s, "pazar": o["pazar"], "panel": o.get("panel"), "ilk": o["bolge_ilk"], "son": o["bolge_son"], **{
            k: v for k, v in c.items() if k not in ("hafta",)}}
        for p in E["p_merdiven"]:
            x = yr_yakala(DON[s][p], c)
            r[f"yakala_{p}"] = x is not None
            r[f"yakala_donem_{p}"] = f"{_d(x['T_ilk'])} .. {_d(x['T_son'])} (kutu {_d(x['bas'])} .. {_d(x['T_son'])}, L {x['L']})" if x else ""
        bir.append(r)
    # ---- '2' ve ✓: 2026-12-04 haftasında aktif mi
    def _aktif(s: str, gun: str) -> Dict[str, Any]:
        if s not in Ys or not len(Ys[s]):
            return {"durum": "veri yok"}
        Y = Ys[s]; fs = _yr_cuma(gun)
        Yk = Y[Y["hafta"] <= fs]
        if not len(Yk):
            return {"durum": "yürüyüş yok"}
        r = Yk.iloc[-1]
        o = {"durum": "ok", "hafta": _d(r["hafta"])}
        for p in E["p_merdiven"]:
            o[f"aktif_{p}"] = bool(r[f"aktif_{p}"])
            o[f"L_{p}"] = r[f"L_{p}"]
            o[f"KM_S_{p}"] = r[f"KM_{p}"] / r[f"S_{p}"] if r[f"aktif_{p}"] else np.nan
            if r[f"aktif_{p}"]:
                w_ = W[s]; b_, O_, C_, H_, L_ = yr_dizi(w_); s_, t_ = int(r[f"s_{p}"]), int(r["t"])
                o[f"GOVDE_S_{p}"] = yr_yukseklik(O_, C_, H_, L_, s_, t_, "govde") / r[f"S_{p}"]
                o[f"FITIL_S_{p}"] = yr_yukseklik(O_, C_, H_, L_, s_, t_, "fitil") / r[f"S_{p}"]
            else:
                o[f"GOVDE_S_{p}"] = o[f"FITIL_S_{p}"] = np.nan
        return o
    iki = [{"kod": o["kod"], "sembol": o["sembol"], "kesinlik": o.get("kesinlik"), **_aktif(o["sembol"], o["karar"])} for o in ci["olumsuz"]]
    onay = [{"kod": o["kod"], "sembol": o["sembol"], **_aktif(o["sembol"], o["karar"])} for o in ci["onay"]]
    eski = [{"kod": o["kod"], "sembol": o["sembol"], "tur": o["tur"], "gun": o["zorunlu_karar"], **_aktif(o["sembol"], o["zorunlu_karar"])}
            for o in J["ornekler"]]
    try:                                                    # YK3 ile karşılaştırma + aktif değilse hangi kapı (L = 9 .. 30, karar haftası)
        e3 = {r["kod"]: r for r in pd.read_pickle(YR_KOS_YK3)["sonuc"]["eski"]}
    except Exception:
        e3 = {}
    for r in eski:
        for p in E["p_merdiven"]:
            r[f"yk3_aktif_{p}"] = bool(e3.get(r["kod"], {}).get(f"aktif_{p}"))
        if r.get("durum") == "ok" and r["sembol"] in W:
            fs = _yr_cuma(r["gun"])
            c = yr_cemal_kutu(W[r["sembol"]], _d(fs - pd.Timedelta(weeks=E["L_max"] - 1)), _d(fs))
            for p in E["p_merdiven"]:
                r[f"kapi_{p}"] = c.get(f"kapi_{p}", c.get("durum"))
    # ---- rastgele taban
    log_yr.info("rastgele taban: %d tekrar ...", E["rastgele_n"])
    rast = yr_rastgele({s: w for s, w in W.items() if len(w) > E["yuru_bas"] + E["L_min"]}, YR_BILGI_KONFIG)
    # ---- bilgi: küçük mum kapısı OLMADAN (G1 + G3 + G4 gövde) etiketlerle (kural değil; csv / PDF / skill'e girmez)
    pk = E["p_ana"]
    KAP: Dict[str, List[Dict[str, Any]]] = {}
    for s_, w_ in W.items():
        Mk = yr_matris(*yr_dizi(w_), (np.inf,), YR_YUK_ESIK, YR_YUK_OLCU)[np.inf]
        KAP[s_] = _yr_m_donem(w_, Mk)
    ci = J["cemal_isaret_2026_12_06"]
    kapisiz = {"bir_h": 0, "bir_g": 0, "iki": 0, "onay": 0}
    for o in ci["olumlu"]:
        if o["sembol"] in W:
            c = yr_cemal_kutu(W[o["sembol"]], o["bolge_ilk"], o["bolge_son"])
            if yr_yakala(KAP[o["sembol"]], c) is not None:
                kapisiz["bir_h" if o.get("panel") == "haftalik" else "bir_g"] += 1
    for tur, rr in (("iki", ci["olumsuz"]), ("onay", ci["onay"])):
        for o in rr:
            if o["sembol"] in W:
                fs = _yr_cuma(o["karar"]); ix = [i for i, t_ in enumerate(W[o["sembol"]].index) if t_ <= fs]
                if ix and any(x["t_ilk"] <= ix[-1] <= x["t_son"] for x in KAP[o["sembol"]]):
                    kapisiz[tur] += 1
    # ---- PDF'teki 4 hisse (anahtar), A'da Cemal'in reddettiği bölge ve çizdiği kutu
    anahtar = json.load(open(YR_ANAHTAR, encoding="utf-8")) if os.path.exists(YR_ANAHTAR) else {}
    p0, p1 = pd.Timestamp(E["pdf_bas"]), pd.Timestamp(E["pdf_son"])
    pdf4 = []
    for h, sm in sorted(anahtar.items()):
        for p in E["p_merdiven"]:
            for x in DON.get(sm, {}).get(p, []):
                if p0 <= x["T_son"] <= p1:
                    pdf4.append({"hisse": h, "sembol": sm, "esik": p, "bas": _d(x["bas"]), "T_ilk": _d(x["T_ilk"]), "T_son": _d(x["T_son"]),
                                 "L": x["L"], "KM_S": x["KM_S"], "KUCUK_L": x["KUCUK_L"], "GOVDE_S": x["YUK_GOVDE_S"], "FITIL_S": x["YUK_FITIL_S"],
                                 "YON_S": x["YON_S"]})
    A = {}
    if "A" in W:
        r0, r1 = pd.Timestamp(YR_A_RED[0]), pd.Timestamp(YR_A_RED[1])
        red = {}
        for k_, Dk in [(p, DON["A"][p]) for p in E["p_merdiven"]] + [("kapisiz", KAP["A"])]:
            red[str(k_)] = [{"birlesim_bas": _d(x["birlesim_bas"]), "bas": _d(x["bas"]), "T_ilk": _d(x["T_ilk"]), "T_son": _d(x["T_son"]), "L": x["L"],
                             "GOVDE_S": x.get("YUK_GOVDE_S"), "FITIL_S": x.get("YUK_FITIL_S"), "YON_S": x.get("YON_S")}
                            for x in Dk if x["birlesim_bas"] <= r1 and x["T_son"] >= r0]
        ck = {}
        for ad, (i_, s_) in YR_A_CEMAL.items():
            c = yr_cemal_kutu(W["A"], i_, s_)
            c2 = {k: v for k, v in c.items() if k != "hafta"}
            for p in E["p_merdiven"]:
                x = yr_yakala(DON["A"][p], c)
                c2[f"yakala_{p}"] = f"{_d(x['T_ilk'])} .. {_d(x['T_son'])} (kutu {_d(x['bas'])} .., L {x['L']})" if x else ""
            x = yr_yakala(KAP["A"], c)
            c2["yakala_kapisiz"] = f"{_d(x['T_ilk'])} .. {_d(x['T_son'])} (kutu {_d(x['bas'])} .., L {x['L']})" if x else ""
            ck[ad] = {"ilk": i_, "son": s_, **c2}
        A = {"red": red, "cemal": ck}
    # ---- K10: bütün sembollerde yürüyüş = vektör sürüm
    es = []
    for s, w in W.items():
        M = yr_matris(*yr_dizi(w))
        for p in E["p_merdiven"]:
            Lk = np.zeros(len(w), int)
            if len(Ys[s]):
                Lk[Ys[s]["t"].to_numpy(int)] = Ys[s][f"L_{p}"].fillna(0).astype(int).to_numpy()
            if not (Lk == M[p]).all():
                es.append(f"{s} p={p}")
    if es:
        YR_HATA.append(f"K10: yürüyüş ile vektör sürüm {len(es)} sembol-eşikte farklı: {es[:5]}")
    sonuc = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": YR_SURUM, "sembol_tab": sembol_tab, "supheli": supheli, "bir": bir,
             "iki": iki, "onay": onay, "eski": eski, "rastgele": rast, "inmeyen": inmeyen, "esitlik_farki": es, "DON": DON,
             "kutu_say": {p: int((K["esik"] == p).sum()) if len(K) else 0 for p in E["p_merdiven"]},
             "kapisiz": kapisiz, "pdf4": pdf4, "A": A, "yuk": {"olcu": YR_YUK_OLCU, "esik": YR_YUK_ESIK}}
    _yr_pkl({"sonuc": sonuc, "W": W, "Y": Ys}, YR_KOS_SON)
    yr_rapor_yaz(sonuc)
    log_yr.info("kos bitti: kutu (0,75 / 0,90 / 1,00) = %s; csv %s; rapor %s", sonuc["kutu_say"], YR_CSV, YR_RAPOR)
    return sonuc


# ============================================================ 5) PDF
def yr_pdf_secim(V: Dict[str, pd.DataFrame], PZ: Dict[str, str]) -> Dict[str, Any]:
    """Mekanik hisse seçimi (sonuca bakmadan): 2014-01-01'den önce başlayan, 2014-2018'de geçerli hafta payı >= %95 (U3); pazar başına
    işlem değeri ortancası en yüksek 2; eksik pazar öteki pazardan tamamlanır. Hisse no sırası sembol sha256 sırası (pazar gizli)."""
    E = YR_ESIK
    b0, b1 = pd.Timestamp(E["pdf_secim_bas"]), pd.Timestamp(E["pdf_secim_son"])
    hafta_pazar: Dict[str, set] = {}
    for s, d in V.items():
        x = d[(d.index >= b0) & (d.index <= b1)]
        hafta_pazar.setdefault(PZ[s], set()).update(set(x.index.to_period("W-FRI")))
    tab = []
    for s, d in V.items():
        x = d[(d.index >= b0) & (d.index <= b1)]
        g = x[(x["Volume"] > 0) & (x["High"] > x["Low"])]
        payda = len(hafta_pazar.get(PZ[s], set()))
        pay = len(set(g.index.to_period("W-FRI"))) / payda if payda else 0.0
        tab.append({"sembol": s, "pazar": PZ[s], "ilk": _d(d.index.min()), "gecerli_pay": pay,
                    "islem_degeri_ort": float((g["Close"] * g["Volume"]).median()) if len(g) else np.nan,
                    "uygun": bool(d.index.min() < b0 and pay >= E["pdf_gecerli_min"])})
    T = pd.DataFrame(tab)
    sec: List[str] = []
    yedek: List[str] = []
    for pz in ("BIST", "ABD"):
        u = T[(T["pazar"] == pz) & T["uygun"]].sort_values("islem_degeri_ort", ascending=False)["sembol"].tolist()
        sec += u[:E["pdf_pazar_n"]]; yedek += u[E["pdf_pazar_n"]:]
    hedef = 2 * E["pdf_pazar_n"]
    if len(sec) < hedef:
        sec += yedek[:hedef - len(sec)]
    sec = sorted(sec, key=lambda s: hashlib.sha256(s.encode()).hexdigest())
    return {"secim": sec, "tablo": T.to_dict("records"), "anahtar": {f"Hisse {i + 1}": s for i, s in enumerate(sec)}}


def yr_pdf_noktalar(w: pd.DataFrame, Y: pd.DataFrame, D: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """U4 açılma noktaları: (i) dönemdeki kutu T_son'ları; (ii) son sayfadan 26 hafta geçtiyse boş bölüm; (iii) dönem sonu.
    4 haftadan yakın kutu noktaları tek sayfada (sonraki tarihte); kutu sayfasına 4 haftadan yakın boş / son nokta düşer."""
    E = YR_ESIK
    p0, p1 = pd.Timestamp(E["pdf_bas"]), pd.Timestamp(E["pdf_son"])
    ix = [i for i, t in enumerate(w.index) if p0 <= t <= p1]
    if not ix:
        return []
    kutu = sorted({x["t_son"] for x in D if p0 <= x["T_son"] <= p1})
    gruplar: List[List[int]] = []
    for t in kutu:
        if gruplar and t - gruplar[-1][-1] < E["pdf_birles"]:
            gruplar[-1].append(t)
        else:
            gruplar.append([t])
    kn = {g[-1]: g for g in gruplar}
    N: List[Dict[str, Any]] = []
    son = ix[0]
    for t in ix:
        if t in kn:
            N.append({"t": t, "tur": "kutu", "kutular": kn[t]}); son = t
        elif t - son >= E["pdf_bos"]:
            N.append({"t": t, "tur": "bos", "kutular": []}); son = t
    if not N or N[-1]["t"] != ix[-1]:
        N.append({"t": ix[-1], "tur": "son", "kutular": []})
    elif N[-1]["tur"] == "bos":                     # 26 hafta noktası dönem sonuna denk geldi: dönem sonu sayfası
        N[-1]["tur"] = "son"
    kt = [x["t"] for x in N if x["tur"] == "kutu"]
    N = [x for x in N if x["tur"] == "kutu" or all(abs(x["t"] - k) >= E["pdf_birles"] for k in kt)]
    out: List[Dict[str, Any]] = []
    for x in N:                                     # iki kutusuz nokta 4 haftadan yakınsa sonraki kalır
        if out and out[-1]["tur"] != "kutu" and x["tur"] != "kutu" and x["t"] - out[-1]["t"] < E["pdf_birles"]:
            out[-1] = x
        else:
            out.append(x)
    return out


def _yr_tik_yil(tarih: List[pd.Timestamp]) -> Tuple[List[int], List[str]]:
    tk, et, son = [], [], None
    for i, t in enumerate(tarih):
        if son is not None and t.year != son:
            tk.append(i); et.append(str(t.year))
        son = t.year
    return tk, et


def _yr_tik_ay(tarih: List[pd.Timestamp], adim: int = 2) -> Tuple[List[int], List[str]]:
    tk, et, son = [], [], None
    for i, t in enumerate(tarih):
        ay = (t.year, t.month)
        if son is not None and ay != son and (t.month - 1) % adim == 0:
            tk.append(i); et.append(f"{YR_AY[t.month - 1]} {t.strftime('%y')}")
        son = ay
    return tk, et


def yr_sayfa(h_ad: str, w: pd.DataFrame, Y: pd.DataFrame, D: List[Dict[str, Any]], nk: Dict[str, Any], no_map: Dict[int, int],
             sayfa: int, toplam: int, plt: Any) -> Any:
    """Bir açılma noktası sayfası. Grafik YALNIZ sayfa tarihine kadarki haftalardan kurulur (x ekseni sayfa tarihinde biter);
    fiyat endeksi: sayfa günü kapanışı = 100 (U5)."""
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter
    E = YR_ESIK
    t = nk["t"]
    Wk = w.iloc[:t + 1]                                   # sonrası yok
    g0 = pd.Timestamp(E["pdf_grafik_bas"])
    i0 = int(np.searchsorted(Wk.index, g0))
    ref = float(Wk["Close"].iloc[-1])
    X = Wk.iloc[i0:]
    Oi, Hi, Li, Ci = (X[k].to_numpy(float) / ref * 100 for k in ("Open", "High", "Low", "Close"))
    fig = plt.figure(figsize=E["pdf_sayfa"])
    tarih = Wk.index[-1]
    fig.text(0.06, 0.967, f"{h_ad} · {_gun(tarih)}", fontsize=15, fontweight="bold", va="center")
    for x0_, et_ in ((0.66, "✓"), (0.81, "✗")):
        fig.add_artist(Rectangle((x0_, 0.952), 0.045, 0.030, transform=fig.transFigure, fill=False, lw=1.4, edgecolor="black"))
        fig.text(x0_ + 0.055, 0.967, et_, fontsize=15, va="center")
    bu = [x for x in D if x["t_son"] in nk["kutular"]]
    onceki = [x for x in D if x["t_son"] < t and x["t_son"] not in nk["kutular"]]
    yr_ = Y[Y["t"] == t]
    suren = None
    if len(yr_) and bool(yr_.iloc[0][f"aktif_{E['p_ana']}"]) and not bu:
        r = yr_.iloc[0]
        suren = {"s": int(r[f"s_{E['p_ana']}"]), "t_son": t, "L": int(r[f"L_{E['p_ana']}"]), "KM_S": r[f"KM_{E['p_ana']}"] / r[f"S_{E['p_ana']}"]}
    y = 0.925
    if bu:
        for x in bu:
            fig.text(0.06, y, f"Kutu {no_map[x['t_son']]}: {_gun(x['bas'])} – {_gun(x['T_son'])} · {x['L']} hafta · KM / S {_f(x['KM_S'])}",
                     fontsize=11.5, va="center"); y -= 0.024
    elif suren:
        fig.text(0.06, y, f"Kod bu haftada kutu görüyor (sürüyor): {_gun(w.index[suren['s']])} – {_gun(tarih)} · {suren['L']} hafta · "
                          f"KM / S {_f(suren['KM_S'])}", fontsize=11, va="center"); y -= 0.024
    else:
        fig.text(0.06, y, "Kod bu bölümde kutu görmedi; sen görüyorsan çiz.", fontsize=11.5, fontweight="bold", va="center"); y -= 0.024
    if nk["tur"] == "son":
        fig.text(0.06, y, "Dönem sonu (2019).", fontsize=10.5, va="center"); y -= 0.022
    fig.text(0.06, y, "Dolu mavi = bu sayfanın kutusu · kesikli gri = önceki kutular · endeks: sayfa günü kapanışı = 100", fontsize=9, va="center",
             color="#444444")

    def ciz(ax, a: int, etiket_yil: bool):
        n = len(Oi) - a
        xx = np.arange(n)
        KMH._km_mum(ax, xx, Oi[a:], Hi[a:], Li[a:], Ci[a:], gen=0.62 if n < 80 else 0.75, lw=0.6 if n > 120 else 0.9)
        ax.set_xlim(-1, n - 0.4)                        # sağ uç = sayfa haftası
        ust = Hi[a:].max(); alt = Li[a:].min(); pay = (ust - alt) * 0.06
        ax.set_ylim(alt - pay, ust + pay * 2.2)

        def kutu(x, dolu: bool, etiket: str):
            s_, e_ = x["s"] - i0 - a, x["t_son"] - i0 - a
            if e_ < 0:
                return
            s_c = max(s_, -0.5)
            ta = float(w["Low"].iloc[x["s"]:x["t_son"] + 1].min()) / ref * 100
            tv = float(w["High"].iloc[x["s"]:x["t_son"] + 1].max()) / ref * 100
            if dolu:
                ax.add_patch(Rectangle((s_c - 0.5, ta), e_ - s_c + 1, tv - ta, facecolor="#2c7bb6", alpha=0.22, edgecolor="#2c7bb6", lw=1.6))
            else:
                ax.add_patch(Rectangle((s_c - 0.5, ta), e_ - s_c + 1, tv - ta, fill=False, edgecolor="#888888", lw=0.9, ls=(0, (3, 2))))
            if etiket:
                ax.text((s_c + e_) / 2, tv, etiket, ha="center", va="bottom", fontsize=10 if dolu else 8,
                        color="#1a4f8a" if dolu else "#666666", fontweight="bold" if dolu else "normal")
        for x in onceki:
            kutu(x, False, str(no_map[x["t_son"]]) if x["t_son"] in no_map else "")
        for x in bu:
            kutu(x, True, str(no_map[x["t_son"]]))
        if suren:
            kutu(suren, True, "sürüyor")
        if etiket_yil:
            tk, et = _yr_tik_yil(list(X.index[a:]))
        else:
            tk, et = _yr_tik_ay(list(X.index[a:]), 2)
        ax.set_xticks(tk); ax.set_xticklabels(et)
        ax.tick_params(labelsize=10); ax.grid(alpha=0.15)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _q: f"{v:g}".replace(".", ",")))

    ust1 = min(0.84, y - 0.040)                         # başlık satırı sayısına göre üst grafik (başlıkla çakışmasın)
    ax1 = fig.add_axes([0.10, 0.50, 0.86, ust1 - 0.50])
    ciz(ax1, 0, True)
    ax1.set_title(f"Haftalık · {X.index[0].year}'ten sayfa gününe", fontsize=10, loc="left", pad=3)
    ax2 = fig.add_axes([0.10, 0.08, 0.86, 0.34])
    a2 = max(0, len(Oi) - E["pdf_yakin"])
    ciz(ax2, a2, False)
    ax2.set_title("Yakın görünüm · son 52 hafta", fontsize=10, loc="left", pad=3)
    fig.text(0.95, 0.025, f"s. {sayfa} / {toplam}", fontsize=10, ha="right")
    return fig


def _yr_metin_sayfa(baslik: str, satirlar: List[Tuple[str, bool]], sayfa: int, toplam: int, plt: Any) -> Any:
    import textwrap
    fig = plt.figure(figsize=YR_ESIK["pdf_sayfa"])
    y = 0.955
    for parca in textwrap.wrap(baslik, 52):
        fig.text(0.07, y, parca, fontsize=14, fontweight="bold", va="top"); y -= 0.034
    y -= 0.010
    for t, kalin in satirlar:
        for parca in textwrap.wrap(t, 66) or [""]:
            fig.text(0.07, y, parca, fontsize=11, fontweight="bold" if kalin else "normal", va="top")
            y -= 0.0235
    if y < 0.05:
        raise YRHata(f"metin sayfası taştı: {baslik}")
    fig.text(0.95, 0.025, f"s. {sayfa} / {toplam}", fontsize=10, ha="right")
    return fig


def yr_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    E = YR_ESIK
    if os.path.exists(YR_PDF) and KMH._km_git_izli(YR_PDF):      # DÜZELTME-2 / 3: Cemal'in işaretlediği YK2 PDF'i değişmez
        raise YRHata(f"commit'li PDF'in üzerine yazılmaz (Cemal işaretliyor): {YR_PDF}")
    if not os.path.exists(YR_KOS_SON):
        raise YRHata("önce `kos`")
    X = pd.read_pickle(YR_KOS_SON)
    sonuc, W, Ys = X["sonuc"], X["W"], X["Y"]
    V, PZ, _ = yr_veri()
    sec = yr_pdf_secim(V, PZ)
    p = E["p_ana"]
    plan = []
    for i, s in enumerate(sec["secim"]):
        D = sonuc["DON"][s][p]
        N = yr_pdf_noktalar(W[s], Ys[s], D)
        p0, p1 = pd.Timestamp(E["pdf_bas"]), pd.Timestamp(E["pdf_son"])
        no_map = {x["t_son"]: k + 1 for k, x in enumerate([y for y in D if p0 <= y["T_son"] <= p1])}
        plan.append({"ad": f"Hisse {i + 1}", "sembol": s, "noktalar": N, "no_map": no_map, "D": D})
    kapak = [
        (YR_UYARI, True), ("", False),
        ("Ne bu? Kod her hisseyi 2014'ten ileriye hafta hafta yürüdü; her hafta YALNIZ o haftaya kadarki veriyi gördü. "
         "Kutu bulduğunda sayfa açıldı: grafik o günde biter, sonrası yok. Kutu yoksa en geç 52 haftada bir 'boş bölüm' sayfası gelir.", False),
        ("", False), ("Nasıl işaretlenir?", True),
        ("Sayfadaki dolu mavi kutu doğruysa ✓, yanlışsa ✗. Kodun görmediği bir kutu görüyorsan grafiğe çiz. "
         "'Kod bu bölümde kutu görmedi' sayfalarında kutu görürsen onu da çiz.", False),
        ("", False), ("Kural özeti (kodun kutusu)", True),
        ("Uzun: en az 9 haftalık mum.", False),
        ("Küçük mum: kutudaki haftalık mumların en az %80'i, hissenin kutudan önceki 3 yıllık haftalık mum boyu ortancasının 0,75'inden "
         "küçük; kutunun ilk mumu küçük. Bir iki uzun mum bozmaz.", False),
        ("Aşağı kaymıyor: kutu boyunca düşüş en çok bir normal haftalık mum boyu.", False),
        ("Aynı kutu haftalarca sürerse tek kutu sayılır; sayfa kutunun bittiği haftada açılır.", False),
        ("", False), ("Grafik", True),
        ("Üstte 2014'ten sayfa gününe haftalık mumlar, altta son 52 hafta. Kesikli gri = önceki kutular. Fiyat endeks (sayfa günü "
         "kapanışı = 100); hisse adı ve fiyat düzeyi gizli.", False),
        ("", False), ("Hisseler ve sayfalar", True),
    ]
    for x in plan:
        kapak.append((f"{x['ad']}: {len(x['noktalar'])} sayfa, {len(x['no_map'])} kutu (2016 – 2019)", False))
    toplam = 1 + sum(len(x["noktalar"]) for x in plan)
    meta: List[Dict[str, Any]] = []
    no = 0
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(
            YR_PDF, metadata={"Title": "Küçük mum kutusu — yürüyen işaretleme (2016 – 2019)", "Author": "", "Subject": YR_UYARI}) as pdf:
        no += 1
        fig = _yr_metin_sayfa("Küçük mum kutusu — yürüyen işaretleme (2016 – 2019)", kapak, no, toplam, plt)
        KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "kapak")
        pdf.savefig(fig); plt.close(fig)
        for x in plan:
            s = x["sembol"]
            for nk in x["noktalar"]:
                no += 1
                fig = yr_sayfa(x["ad"], W[s], Ys[s], x["D"], nk, x["no_map"], no, toplam, plt)
                metin = " ".join(t.get_text() for t in fig.texts) + " " + " ".join(
                    tt.get_text() for a in fig.axes for tt in a.texts + [a.title] + a.get_xticklabels())
                KMH.km_sizinti_kapisi(metin, f"sayfa {no}")
                for sm in sec["secim"]:            # ad sızıntı kapısı
                    if f" {sm} " in f" {metin} " or f" {sm}." in metin:
                        raise YRHata(f"PDF sayfa {no}: sembol adı metinde")
                pdf.savefig(fig); plt.close(fig)
                tarih = W[s].index[nk["t"]]
                meta.append({"sayfa": no, "hisse": x["ad"], "tarih": _d(tarih), "tur": nk["tur"],
                             "kutu_no": [x["no_map"][k] for k in nk["kutular"]],
                             "kutu": [f"{_d(W[s].index[y['s']])} .. {_d(y['T_son'])} (L {y['L']}, KM / S {_f(y['KM_S'])})"
                                      for y in x["D"] if y["t_son"] in nk["kutular"]],
                             "x_son": _d(tarih)})
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise YRHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(YR_PDF) / 1e6
    if mb > E["pdf_mb"]:
        raise YRHata(f"PDF {mb:.2f} MB > {E['pdf_mb']} MB")
    lev = yr_levha(YR_PDF)
    _yr_json(YR_ANAHTAR, sec["anahtar"])
    pm = {"pdf": YR_PDF, "sayfa": n_sayfa, "mb": round(mb, 3), "sayfalar": meta, "secim_tablo": sec["tablo"],
          "hisse": [{"ad": x["ad"], "sayfa": len(x["noktalar"]), "kutu": len(x["no_map"]),
                     "bos": sum(1 for n in x["noktalar"] if n["tur"] in ("bos", "son") and not n["kutular"])} for x in plan], "levha": lev,
          "hedef_disi": not (E["pdf_sayfa_hedef"][0] <= n_sayfa <= E["pdf_sayfa_hedef"][1])}
    _yr_json(YR_PDF_META, pm)
    bag = json.load(open(YR_BAGIMSIZ, encoding="utf-8")) if os.path.exists(YR_BAGIMSIZ) else None
    _yr_yaz(YR_RAPOR, yr_rapor(sonuc, pm, bag))
    _yr_yaz(YR_BITTI, yr_bitti(sonuc, pm, bag, sec["anahtar"]))
    log_yr.info("pdf: %s (%d sayfa, %.2f MB); levha %d; rapor %s", YR_PDF, n_sayfa, mb, len(lev), YR_RAPOR)
    return pm


def yr_levha(pdf: str) -> List[str]:
    """Ana model için levhalar: PDF sayfaları 65 dpi PNG, 6 sayfa / levha (KM_SCR/yuruyen/levha_NN.png)."""
    from PIL import Image
    E = YR_ESIK
    kl = os.path.join(YR_ARA, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(YR_ARA):
        if f.startswith("levha_") and f.endswith(".png"):
            os.remove(os.path.join(YR_ARA, f))
    r = subprocess.run(["pdftoppm", "-r", str(E["levha_dpi"]), "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise YRHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    out = []
    for i in range(0, len(S), E["levha_n"]):
        im = [Image.open(x) for x in S[i:i + E["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 3, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 3) * gw, (j // 3) * gh))
        yol = os.path.join(YR_ARA, f"levha_{i // E['levha_n'] + 1:02d}.png")
        lv.save(yol); out.append(yol)
    return out


# ============================================================ 6) RAPOR
def _yr_kontrol_tablo() -> List[str]:
    m = open(YR_KONTROL, encoding="utf-8").read().splitlines()
    return [x for x in m if x.startswith("| K") or x.startswith("| Kod") or x.startswith("|---")]


def _yr_ozet(s: Dict[str, Any]) -> Dict[float, Dict[str, Any]]:
    """Bir koşunun (YK1 ya da YK2) üç eşikteki özet sayıları."""
    out = {}
    for p in YR_ESIK["p_merdiven"]:
        rs = s["rastgele"][p]
        out[p] = {"h": sum(1 for r in s["bir"] if r.get("panel") == "haftalik" and r.get(f"yakala_{p}")),
                  "g": sum(1 for r in s["bir"] if r.get("panel") == "gunluk" and r.get(f"yakala_{p}")),
                  "iki": sum(1 for r in s["iki"] if r.get(f"aktif_{p}")), "ok": sum(1 for r in s["onay"] if r.get(f"aktif_{p}")),
                  "gp": rs["gercek_pay"], "rp": rs["rast_pay_ort"], "gy": rs["gercek_yil"], "ry": rs["rast_yil_ort"],
                  "kutu": s["kutu_say"][p], "ayirt": not rs["ayirt_etmiyor"]}
    return out


def yr_yk_ozet(s: Dict[str, Any]) -> List[str]:
    """Rapor başı: YK1 / YK2 / YK3 / YK4 yan yana özet (üç eşik)."""
    L = ["## 0. YK1 / YK2 / YK3 / YK4 yan yana özet", ""]
    try:
        y1 = _yr_ozet(pd.read_pickle(YR_KOS_YK1)["sonuc"])
        y2 = _yr_ozet(pd.read_pickle(YR_KOS_YK2)["sonuc"])
        y3 = _yr_ozet(pd.read_pickle(YR_KOS_YK3)["sonuc"])
    except Exception as ex:
        return L + [f"(YK1 / YK2 / YK3 özeti okunamadı: {type(ex).__name__})"]
    y4 = _yr_ozet(s)
    L += ["| Eşik | Sürüm | '1' yakalanan haftalık / 10 | günlük / 5 | '2' aktif / 14 (istenen 0) | ✓ aktif / 5 (istenen 5) | "
          "Aktif hafta payı gerçek / rastgele | Kutu / sembol-yıl gerçek / rastgele | Kutu dönemi |", "|---|---|---|---|---|---|---|---|---|"]
    for p in YR_ESIK["p_merdiven"]:
        for ad, y in (("YK1", y1[p]), ("YK2", y2[p]), ("YK3", y3[p]), ("YK4", y4[p])):
            L.append(f"| {_f(p)} | {ad} | {y['h']} | {y['g']} | {y['iki']} | {y['ok']} | {_yuz(y['gp'])} / {_yuz(y['rp'])} | "
                     f"{_f(y['gy'])} / {_f(y['ry'])} | {y['kutu']} |")
    return L


def yr_yk3_ek(s: Dict[str, Any]) -> List[str]:
    """EK2 + EK3 rapor ekleri: yükseklik merdiveni, küçük mum kapısı olmadan bilgi satırı, PDF'teki 4 hisse, Hisse 1 (A) bölgeleri."""
    E = YR_ESIK
    rs = s["rastgele"]
    L = ["## 0b. Yükseklik merdiveni (BİLGİ; ANA küçük mum eşiği 0,75; aynı 200 karıştırma)", "",
         "| Yükseklik kapısı | Kutu dönemi (gerçek) | Kutu / sembol-yıl gerçek / rastgele | Aktif hafta payı gerçek / rastgele |", "|---|---|---|---|"]
    for ad, pp, olcu, es in YR_BILGI_KONFIG:
        if ad == "kapisiz":
            continue
        x = rs[ad]
        L.append(f"| {olcu} <= {_f(es)} x S{' (ANA)' if (olcu, es) == (YR_YUK_OLCU, YR_YUK_ESIK) else ''}{' (EK2 yazımı)' if olcu == 'fitil' else ''} | "
                 f"{x['donem']} | {_f(x['gercek_yil'])} / {_f(x['rast_yil_ort'])} | {_yuz(x['gercek_pay'])} / {_yuz(x['rast_pay_ort'])} |")
    k, x = s["kapisiz"], rs["kapisiz"]
    ac = s.get("A", {}).get("cemal", {})
    L += ["", "BİLGİ SATIRI (kural DEĞİL; karar için; csv / PDF / skill'e girmez): küçük mum kapısı OLMADAN (yalnız G1 uzunluk + G3 + G4 gövde "
          f"<= {_f(YR_YUK_ESIK)} x S + G5): '1' yakalanan haftalık {k['bir_h']} / 10, günlük {k['bir_g']} / 5; '2' aktif {k['iki']} / 14; ✓ aktif "
          f"{k['onay']} / 5; Hisse 1'deki Cemal kutusu geniş {'YAKALADI' if ac.get('geniş', {}).get('yakala_kapisiz') else 'hayır'}, dar "
          f"{'YAKALADI' if ac.get('dar', {}).get('yakala_kapisiz') else 'hayır'}; aktif hafta payı gerçek {_yuz(x['gercek_pay'])} / rastgele "
          f"{_yuz(x['rast_pay_ort'])}; kutu dönemi {x['donem']} ({_f(x['gercek_yil'])} / sembol-yıl; rastgele {_f(x['rast_yil_ort'])}).", "",
          "## 0c. PDF'teki 4 hissenin 2016-01-01 .. 2019-12-31 YK3 kutuları (T_son bu aralıkta)", "",
          "| Hisse | Sembol | Eşik | Kutu (pencere) | Dönem T_ilk .. T_son | L | Küçük / L | KM / S | GÖVDE / S | FİTİL / S | YON / S |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    if s.get("pdf4"):
        for r in s["pdf4"]:
            L.append(f"| {r['hisse']} | {r['sembol']} | {_f(r['esik'])} | {r['bas']} .. {r['T_son']} | {r['T_ilk']} .. {r['T_son']} | {r['L']} | "
                     f"{_f(r['KUCUK_L'])} | {_f(r['KM_S'])} | {_f(r['GOVDE_S'])} | {_f(r['FITIL_S'])} | {_f(r['YON_S'], 2, True)} |")
    else:
        L.append("| (hiçbir eşikte kutu yok) | | | | | | | | | | |")
    L += ["", "Hisse sayısı ve sırası YK2 PDF'inin anahtarından (anahtar.json); dört hissenin hepsi listelendi, kutusu olmayanlar tabloda yok: " +
          ", ".join(f"{h} {sum(1 for r in s.get('pdf4', []) if r['hisse'] == h and r['esik'] == E['p_ana'])} (0,75)"
                    for h in sorted({r['hisse'] for r in s.get('pdf4', [])} | set(json.load(open(YR_ANAHTAR, encoding='utf-8')) if os.path.exists(YR_ANAHTAR) else {}))) + "."]
    A = s.get("A", {})
    L += ["", f"## 0d. Hisse 1 (A): Cemal'in reddettiği bölge ({YR_A_RED[0]} .. {YR_A_RED[1]}) ve çizdiği kutu", ""]
    for k_, Dk in (A.get("red") or {}).items():
        ad = "küçük mum kapısı olmadan (bilgi)" if k_ == "kapisiz" else f"eşik {_f(float(k_))}"
        L.append(f"- Reddedilen bölgeyle örtüşen YK3 kutu dönemi, {ad}: " + ("; ".join(
            f"{x['birlesim_bas']} .. {x['T_son']} (kutu {x['bas']} .. {x['T_son']}, L {x['L']}, gövde {_f(x['GOVDE_S'])}, fitil {_f(x['FITIL_S'])}, "
            f"YON {_f(x['YON_S'], 2, True)})" for x in Dk)
            or "YOK"))
    L += ["", "| Okuma | Cemal kutusu | Hafta | Küçük / L (tam; 0,75; 0,90; 1,00) | KM / S (tam) | YON / S (tam) | GÖVDE / S (tam) | FİTİL / S (tam) | "
          "Kapı 0,75 | Kapı 0,90 | Kapı 1,00 | Yakaladı 0,75 / 0,90 / 1,00 | Kapısız (bilgi) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for ad, c in (A.get("cemal") or {}).items():
        if c.get("durum") != "ok":
            L.append(f"| {ad} | {c['ilk']} .. {c['son']} | {c.get('durum')} | | | | | | | | | | |"); continue
        L.append(f"| {ad} | {c['ilk']} .. {c['son']} | {c['n']} | " + "; ".join(c[f"kucuk_tam_{p}"] for p in E["p_merdiven"]) +
                 f" | {_f(c['KM_S_tam'])} | {_f(c['YON_S_tam'], 2, True)} | {_f(c['GOVDE_S_tam'])} | {_f(c['FITIL_S_tam'])} | "
                 + " | ".join(c[f"kapi_{p}"] for p in E["p_merdiven"]) + " | " +
                 " / ".join("EVET" if c[f"yakala_{p}"] else "hayır" for p in E["p_merdiven"]) + f" | {'EVET' if c['yakala_kapisiz'] else 'hayır'} |")
    L += ["", "Cemal'in kutusunun uçları ana modelin ekran görüntüsü okumasıdır (EK2); kutu grafikte sonrası görünürken çizildi (geriye bakışlı etiket)."]
    return L


def yr_rapor(s: Dict[str, Any], pm: Optional[Dict[str, Any]], bag: Optional[Dict[str, Any]]) -> str:
    E = YR_ESIK
    P = E["p_merdiven"]
    ts = json.load(open(YR_TEST_SON, encoding="utf-8")) if os.path.exists(YR_TEST_SON) else {}
    ind = json.load(open(YR_INDIR_DURUM, encoding="utf-8")) if os.path.exists(YR_INDIR_DURUM) else {}
    L: List[str] = [f"# KÜÇÜK MUM — YÜRÜYEN KUTU ({YR_ETIKET})", "",
                    f"**{YR_UYARI}** Bu rapor tespit + betimlemedir: kutudan sonraki getiri / isabet ölçülmedi.", "",
                    "İş tanımı: KUCUK_MUM_YURUYEN_IS_TANIMI_2026-12-06.md · ön kayıt + kontrol: KUCUK_MUM_YURUYEN_KONTROL.md · kod: "
                    "kucuk_mum_yuruyen.py (indir, test, kos, pdf) · kutular: " + os.path.basename(YR_CSV) + ".", "",
                    "Dedektör YK4 (DÜZELTME-6; EK6) = YK3 + G5 YUKARI KAYMA: ln(son kapanış / ilk açılış) <= +1,00 x S (G3'ün aynası; mutlak "
                    "YON <= 1 S). YK3 çıktıları '_yk3' ekiyle saklı.", "",
                    f"YK3 (DÜZELTME-2 .. 5; ek iş tanımları EK2 - EK5): YK2'nin bütün kapıları + G4 YÜKSEKLİK: (penceredeki en yüksek "
                    f"max(O, C) - en düşük min(O, C)) / kapanış ortancası <= {_f(YR_YUK_ESIK)} x S (ölçü: {YR_YUK_OLCU}; ADAY eşik, sonuca göre "
                    "oynatılmadı); fitil yüksekliği yalnız bilgi. YK2 çıktıları '_yk2', YK1 çıktıları '_yk1' ekiyle saklı. PDF YK2 ile üretildi "
                    "(Cemal işaretliyor); YK3 PDF üretilmedi.", "",
                    "YK2 tanımı (DÜZELTME-1; ek iş tanımı KUCUK_MUM_YURUYEN_EK_IS_TANIMI_2026-12-06.md): L = 9 .. 30 hafta; S = pencereden "
                    "önceki 156 haftanın (en az 52) haftalık mum boyu ortancası; küçük hafta = b <= e x S (ANA 0,75; merdiven 0,90 / 1,00); "
                    "G2' ilk hafta küçük VE küçük olmayan hafta <= max(2, floor(0,20 L)); G3 ln(son kapanış / ilk açılış) >= -1 x S; en uzun "
                    "geçen pencere; art arda aktif haftalar tek kutu dönemi. KM / S (en büyük 2 atılmış ortalama) ve küçük / L yalnız bilgi. "
                    "YK1 (G2 = KM <= p x S) çıktıları '_yk1' ekiyle saklı.", ""] + yr_yk_ozet(s) + [""] + yr_yk3_ek(s) + ["",
                    "## 1. Veri", ""]
    L.append(f"Yahoo günlük, {E['veri_bas']} .. {E['veri_son']}; istenen {ind.get('istenen', '-')}, inen {ind.get('inen', '-')}; inmeyen: "
             f"{', '.join(f'{k} ({v})' for k, v in (ind.get('inmeyen') or {}).items()) or 'yok'}.")
    L += ["", "| Sembol | Pazar | İlk gün | Son gün | Bar | Geçerli gün | Geçerli hafta | Yürünen hafta | Şüpheli hafta (mutlak ln > 0,70) |",
          "|---|---|---|---|---|---|---|---|---|"]
    st = {r["sembol"]: r for r in s["sembol_tab"]}
    for sm, x in sorted((ind.get("semboller") or {}).items()):
        r = st.get(sm, {})
        sp = s["supheli"].get(sm, [])
        L.append(f"| {sm} | {x['pazar']} | {x['ilk']} | {x['son']} | {x['bar']} | {x['gecerli_gun']} | {r.get('hafta', '-')} | "
                 f"{r.get('yurunen', '-')} | {'; '.join(f'{a} ({_f(b, 2, True)})' for a, b in sp) or '-'} |")
    L += ["", "Tutarlılık (son 2 yıl, mevcut KM_SCR fiyat.pkl ile aynı tarih aralığı; haftalık b ortancası):", "",
          "| Sembol | Aralık | Hafta yeni / eski | b ortanca yeni | b ortanca eski | Fark |", "|---|---|---|---|---|---|"]
    for x in ind.get("tutarlilik", []):
        if x.get("durum"):
            L.append(f"| {x['sembol']} | {x['durum']} | | | | |")
        else:
            L.append(f"| {x['sembol']} | {x['bas']} .. {x['son']} | {x['hafta_yeni']} / {x['hafta_eski']} | {_f(x['b_ort_yeni'], 4)} | "
                     f"{_f(x['b_ort_eski'], 4)} | {_yuz(x['fark'], 2)} |")
    L += ["", "## 2. Testler (§4; gerçek sonuç okunmadan önce)", "", "| Test | Sonuç | Not |", "|---|---|---|"]
    for x in ts.get("testler", []):
        L.append(f"| {x['test']} | {'GEÇTİ' if x['gecti'] else 'KALDI'} | {x.get('not', '')} |")
    L += ["", "Sentetik vakalar (beklenen = bağımsız düz Python hesabı; sözlü beklenti iş tanımından). Dönemler kutu haftası numarasıyla "
          "(segmentin 1. haftası = 1): (T_ilk, T_son, pencere başı).", "",
          "| Vaka | Tanım | Sözlü beklenti | 0,75 | 0,90 | 1,00 | Sözlü beklenti tuttu mu (0,75) |", "|---|---|---|---|---|---|---|"]
    for o in ts.get("sentetik", []):
        h = []
        for p in P:
            x = o.get(f"p{p}", {})
            if "bulundu" in x:
                h.append(f"{'bulundu' if x['bulundu'] else 'bulunmadı'}; T_ilk {x['T_ilk_kutu_haftasi']}; {x['donemler']}")
            else:
                h.append(f"{'KUTU VAR' if x.get('kutu_var') else 'yok'} {x.get('donemler', '')}")
        L.append(f"| {o['ad']} | {o['aciklama']} | {o['sozlu_beklenti']} | " + " | ".join(h) + f" | {'tuttu' if o.get('sozlu_tuttu') else 'TUTMADI (DÜZELTME notu)'} |")
    rs = s["rastgele"]
    L += ["", f"Rastgele taban (U6; {E['rastgele_n']} tekrar; havuz: bütün semboller):", "",
          "| Eşik | Gerçek aktif hafta payı | Rastgele ort. [%5; %95] | Rastgele >= gerçek payı | Gerçek kutu / sembol-yıl | Rastgele ort. [%5; %95] | Sonuç |",
          "|---|---|---|---|---|---|---|"]
    for p in P:
        x = rs[p]
        L.append(f"| {_f(p)} | {_yuz(x['gercek_pay'])} ({x['aktif']} / {x['karar_hafta']}) | {_yuz(x['rast_pay_ort'])} [{_yuz(x['rast_pay_5'])}; "
                 f"{_yuz(x['rast_pay_95'])}] | {_yuz(x['pay_ust_oran'])} | {_f(x['gercek_yil'])} ({x['donem']} dönem) | {_f(x['rast_yil_ort'])} "
                 f"[{_f(x['rast_yil_5'])}; {_f(x['rast_yil_95'])}] | {'DEDEKTÖR AYIRT ETMİYOR' if x['ayirt_etmiyor'] else 'gerçek > rastgele ortalaması'} |")
    L += ["", "## 3. Bilinen etiketlerle mekanik karşılaştırma (§5; eşik oynatılmadı)", "",
          "### 3a. Cemal'in 15 '1' kutusu", "",
          "YAKALADI (U1): kodun kutu dönemi, T_ilk <= Cemal'in son haftası ve kod bölgesi (dönemdeki pencerelerin birleşimi) Cemal haftalarının "
          "en az yarısıyla örtüşüyor. KM / S: Cemal'in kutu sonunda, L = 9 .. kutu uzunluğu içinde en küçük (bilgi). Küçük / L ve ilk hafta: "
          "Cemal'in tam kutusunda (L = kutu uzunluğu, en az 9; ANA). Kapı: G2', G3 ve G4'ü birlikte geçen L var mı (U2, DÜZELTME-1 / 2 / 3). "
          "GÖVDE / S (kapı) ve FİTİL / S (bilgi): tam kutuda.", "",
          "| Kod | Panel | Cemal kutusu | Hafta | KM / S (L) | Küçük / L (tam kutu; ilk hafta küçük mü) | YON / S (tam) | GÖVDE / S | FİTİL / S | Kapı 0,75 | Kapı 0,90 | Kapı 1,00 | Yakaladı 0,75 / 0,90 / 1,00 | Kod dönemi (0,75) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in s["bir"]:
        if r.get("durum") != "ok":
            L.append(f"| {r['kod']} | {r.get('panel')} | | | {r.get('durum')} | | | | | | | | | |"); continue
        L.append(f"| {r['kod']} | {r['panel']} | {r['ilk']} .. {r['son']} | {r['n']} | {_f(r['KM_S'])} ({r['L_en']}) | "
                 f"{r['kucuk_tam']}; {'evet' if r['ilk_kucuk_tam'] else 'hayır'} | {_f(r['YON_S_tam'], 2, True)} | "
                 f"{_f(r.get('GOVDE_S_tam'))} | {_f(r.get('FITIL_S_tam'))} | "
                 f"{r['kapi_0.75']} | {r['kapi_0.9']} | {r['kapi_1.0']} | "
                 + " / ".join("EVET" if r[f"yakala_{p}"] else "hayır" for p in P) + f" | {r['yakala_donem_0.75'] or '-'} |")
    L += ["", "| Eşik | Haftalık panel (10) | Günlük panel (5) | Toplam (15) |", "|---|---|---|---|"]
    for p in P:
        hp = sum(1 for r in s["bir"] if r.get("panel") == "haftalik" and r.get(f"yakala_{p}"))
        gp = sum(1 for r in s["bir"] if r.get("panel") == "gunluk" and r.get(f"yakala_{p}"))
        nh = sum(1 for r in s["bir"] if r.get("panel") == "haftalik"); ng = sum(1 for r in s["bir"] if r.get("panel") == "gunluk")
        L.append(f"| {_f(p)} | {hp} / {nh} | {gp} / {ng} | {hp + gp} / {nh + ng} |")
    L += ["", "### 3b. 14 '2' kutusu ve 5 ✓ (2026-12-04 haftasında kodun kutusu aktif mi; istenen: '2' hayır, ✓ evet)", "",
          "| Kod | Tür | Hafta | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | L (0,75) | KM / S (0,75) |", "|---|---|---|---|---|---|---|---|"]
    for tur, rr in (("2", s["iki"]), ("✓", s["onay"])):
        for r in rr:
            if r.get("durum") != "ok":
                L.append(f"| {r['kod']} | {tur} | {r.get('durum')} | | | | | |"); continue
            L.append(f"| {r['kod']} | {tur} | {r['hafta']} | " + " | ".join("EVET" if r[f"aktif_{p}"] else "hayır" for p in P) +
                     f" | {int(r['L_0.75']) if r['aktif_0.75'] else '-'} | {_f(r['KM_S_0.75'])} |")
    L += ["", "| Eşik | '2' aktif (istenen 0) | ✓ aktif (istenen 5) |", "|---|---|---|"]
    for p in P:
        L.append(f"| {_f(p)} | {sum(1 for r in s['iki'] if r.get(f'aktif_{p}'))} / {len(s['iki'])} | "
                 f"{sum(1 for r in s['onay'] if r.get(f'aktif_{p}'))} / {len(s['onay'])} |")
    L += ["", "### 3c. Eski örnek günleri (ornekler; zorunlu karar günü)", "",
          "GÖVDE / FİTİL / S: aktif kutunun (ilk aktif eşik) penceresinde; aktif değilse '-'.", "",
          "Kapı (YK4, L = 9 .. 30, karar haftasında biten pencereler): 'geçti' ya da hiçbir L'de geçmeyen kapılar; her kapı bir L'de geçiyorsa "
          "yalnız hangi kapı yüzünden kaldığı. YK3 aktif: '_yk3' koşusundan.", "",
          "| Kod | Tür | Gün (hafta) | Aktif 0,75 | Aktif 0,90 | Aktif 1,00 | YK3 aktif 0,75 / 0,90 / 1,00 | Kapı 0,75 | Kapı 1,00 | L (0,75) | GÖVDE / S | FİTİL / S |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in s["eski"]:
        if r.get("durum") != "ok":
            L.append(f"| {r['kod']} | {r['tur']} | {r['gun']} | {r.get('durum')} | | | | | | | | |"); continue
        pa = next((p for p in P if r[f"aktif_{p}"]), None)
        L.append(f"| {r['kod']} | {r['tur']} | {r['gun']} ({r['hafta']}) | " + " | ".join("EVET" if r[f"aktif_{p}"] else "hayır" for p in P) +
                 " | " + " / ".join("E" if r.get(f"yk3_aktif_{p}") else "h" for p in P) + f" | {r.get('kapi_0.75', '-')} | {r.get('kapi_1.0', '-')}"
                 f" | {int(r['L_0.75']) if r['aktif_0.75'] else '-'} | {_f(r.get(f'GOVDE_S_{pa}')) if pa else '-'} | "
                 f"{_f(r.get(f'FITIL_S_{pa}')) if pa else '-'} |")
    L += ["", "ESAB_B1 7 haftalık zikzak örneğidir (G1'den kalması beklenir); olduğu gibi yazıldı.", "",
          "### 3d. Sembol başına", "",
          "| Sembol | Pazar | İlk geçerli hafta | Yürünen | Karar haftası | Kutu 0,75 / 0,90 / 1,00 | Aktif pay 0,75 / 0,90 / 1,00 | L ortanca 0,75 |",
          "|---|---|---|---|---|---|---|---|"]
    for r in s["sembol_tab"]:
        L.append(f"| {r['sembol']} | {r['pazar']} | {r['ilk_hafta']} | {r['yurunen']} | {r['karar_hafta']} | "
                 + " / ".join(str(r[f"kutu_{p}"]) for p in P) + " | " + " / ".join(_yuz(r[f"aktif_pay_{p}"]) for p in P) + f" | {_f(r['L_ort_0.75'], 0)} |")
    fk = [(sm, x) for sm, D in s["DON"].items() for x in D[E["p_ana"]] if x["T_son"] > pd.Timestamp(E["fon_krizi"]) and
          next((r["pazar"] for r in s["sembol_tab"] if r["sembol"] == sm), "") == "BIST"]
    L += ["", f"Fon krizi dönemi (BIST, T_son > {E['fon_krizi']}; eleme yok; 0,75): " +
          (", ".join(f"{sm} {_d(x['bas'])} .. {_d(x['T_son'])}" for sm, x in fk) or "yok") + ".", "",
          "Hayatta kalma: semboller bugün işlem gören örnek dosyası adlarıdır (23); sayılar bu hisselere özgüdür, evren genellemesi yapılmaz."]
    L += ["", "## 4. PDF (YK2 ile üretildi; Cemal işaretliyor; DEĞİŞMEDİ; YK3 PDF üretilmedi)", ""]
    if pm:
        L.append(f"Dosya: {os.path.basename(pm['pdf'])} · {pm['sayfa']} sayfa ({pm['mb']} MB) · hedef 20 - 36 "
                 f"{'DIŞINDA' if pm['hedef_disi'] else 'içinde'} · levha {len(pm['levha'])} (KM_SCR/yuruyen/levha_NN.png) · anahtar yalnız "
                 "KM_SCR/yuruyen/anahtar.json.")
        L += ["", "Hisse seçimi (mekanik; U3): 2014-01-01'den önce başlayan, 2014-2018 geçerli hafta payı >= %95; pazar başına işlem değeri "
              "ortancası en yüksek 2. Uygun aday sayısı: " + ", ".join(
                  f"{pz} {sum(1 for x in pm['secim_tablo'] if x['pazar'] == pz and x['uygun'])}" for pz in ("BIST", "ABD")) + ".", "",
              "| Hisse | Sayfa | Kutu (2016 – 2019) | Boş bölüm sayfası |", "|---|---|---|"]
        for h in pm["hisse"]:
            L.append(f"| {h['ad']} | {h['sayfa']} | {h['kutu']} | {h.get('bos', '-')} |")
        L += ["", "| Sayfa | Hisse | Sayfa tarihi (x ekseni sonu) | Tür | Kutu no | Kutu |", "|---|---|---|---|---|---|"]
        for m in pm["sayfalar"]:
            L.append(f"| {m['sayfa']} | {m['hisse']} | {m['tarih']} | {m['tur']} | {', '.join(map(str, m['kutu_no'])) or '-'} | {'; '.join(m['kutu']) or '-'} |")
    else:
        L.append("(henüz üretilmedi; `pdf` komutu)")
    L += ["", "## 5. Bağımsız denetim (§7; kucuk_mum_yuruyen içe aktarılmadan; YK4: KM_SCR/yuruyen/bagimsiz4.py; YK3: bagimsiz3.py -> bagimsiz_yk3.json; YK2: bagimsiz2.py -> bagimsiz_yk2.json; "
          "YK1: bagimsiz.py -> bagimsiz_yk1.json)", ""]
    if bag:
        for x in bag.get("hucreler", []):
            L.append(f"- {x['hucre']}: bağımsız {x['bagimsiz']} · kod {x['kod']} · {'AYNI' if x['ayni'] else 'FARKLI'}")
    else:
        L.append("(henüz koşulmadı)")
    L += ["", "## 6. KONTROL LİSTESİ (ön kayıttan)", ""] + _yr_kontrol_tablo()
    L += ["", "## 7. HATA", ""]
    hata = list(YR_HATA)
    for o in ts.get("sentetik", []):
        if not o.get("sozlu_tuttu"):
            hata.append(f"Sentetik {o['ad']}: iş tanımının sözlü beklentisi ('{o['sozlu_beklenti']}') bağımsız hesapla tutmadı; dedektör kendi "
                        "tanımını birebir uyguluyor (T-SENT eşit); beklenti DÜZELTME notuyla ön kayda yazıldı, eşik değişmedi.")
    if s.get("esitlik_farki"):
        hata.append(f"K10 eşitlik farkı: {s['esitlik_farki']}")
    L += [f"- {h}" for h in hata] if hata else ["- yok"]
    return "\n".join(L) + "\n"


def yr_bitti(s: Dict[str, Any], pm: Optional[Dict[str, Any]], bag: Optional[Dict[str, Any]], anahtar: Dict[str, str]) -> str:
    """KM_SCR/yuruyen/BITTI_YURUYEN4.md (en çok 50 satır)."""
    E = YR_ESIK
    P = E["p_merdiven"]
    ind = json.load(open(YR_INDIR_DURUM, encoding="utf-8")) if os.path.exists(YR_INDIR_DURUM) else {}
    ts = json.load(open(YR_TEST_SON, encoding="utf-8")) if os.path.exists(YR_TEST_SON) else {}
    G = json.load(open(YR_GUNLUK, encoding="utf-8")) if os.path.exists(YR_GUNLUK) else []
    rs = s["rastgele"]
    L = [f"# BITTI_YURUYEN4 ({YR_ETIKET}; YK4 = YK2 + G4 {YR_YUK_OLCU} <= {_f(YR_YUK_ESIK)} x S + G5 YON <= +{_f(YR_ESIK['g5'])} x S; DÜZELTME-2 .. 6)", "",
         "Komut günlüğü (son): " + "; ".join(f"{g['komut']} EXIT {g['exit']}" for g in G[-6:]),
         f"Veri: {ind.get('inen')} / {ind.get('istenen')} sembol; inmeyen: {', '.join(ind.get('inmeyen', {})) or 'yok'}.",
         f"Test: {'hepsi geçti' if ts.get('hepsi') else 'KALDI'} ({len(ts.get('testler', []))} test); sentetik sözlü beklenti: " +
         ", ".join(f"{o['ad']} {'tuttu' if o.get('sozlu_tuttu') else 'TUTMADI'}" for o in ts.get("sentetik", [])) + ".", ""]
    for p in P:
        x = rs[p]
        L.append(f"Eşik {_f(p)}: '1' haftalık {sum(1 for r in s['bir'] if r.get('panel') == 'haftalik' and r.get(f'yakala_{p}'))} / 10, günlük "
                 f"{sum(1 for r in s['bir'] if r.get('panel') == 'gunluk' and r.get(f'yakala_{p}'))} / 5; '2' aktif "
                 f"{sum(1 for r in s['iki'] if r.get(f'aktif_{p}'))} / 14; ✓ aktif {sum(1 for r in s['onay'] if r.get(f'aktif_{p}'))} / 5; aktif pay "
                 f"{_yuz(x['gercek_pay'])} / rastgele {_yuz(x['rast_pay_ort'])}; kutu {s['kutu_say'][p]}.")
    L.append("Merdiven (0,75): " + "; ".join(f"{ad} kutu {rs[ad]['donem']}, pay {_yuz(rs[ad]['gercek_pay'])} / {_yuz(rs[ad]['rast_pay_ort'])}"
                                             for ad, *_ in YR_BILGI_KONFIG if ad != "kapisiz"))
    k = s["kapisiz"]; x = rs["kapisiz"]
    L.append(f"Kapısız BİLGİ: '1' {k['bir_h']} / 10 + {k['bir_g']} / 5; '2' {k['iki']} / 14; ✓ {k['onay']} / 5; pay {_yuz(x['gercek_pay'])} / "
             f"{_yuz(x['rast_pay_ort'])}; kutu {x['donem']}.")
    L += ["", "PDF 4 hisse 2016-2019 (0,75): " + ("; ".join(f"{r['hisse']} {r['bas']} .. {r['T_son']} L {r['L']} KM/S {_f(r['KM_S'])} gövde "
                                                       f"{_f(r['GOVDE_S'])} fitil {_f(r['FITIL_S'])} YON {_f(r['YON_S'], 2, True)}" for r in s.get("pdf4", [])
                                                       if r["esik"] == E["p_ana"]) or "yok")]
    A = s.get("A", {})
    for k_, Dk in (A.get("red") or {}).items():
        L.append(f"A reddedilen bölge, {k_}: " + ("; ".join(f"{x['birlesim_bas']} .. {x['T_son']} (L {x['L']}, gövde {_f(x['GOVDE_S'])}, YON "
                                                           f"{_f(x['YON_S'], 2, True)})" for x in Dk) or "YOK"))
    for ad, c in (A.get("cemal") or {}).items():
        if c.get("durum") == "ok":
            L.append(f"A Cemal kutusu {ad} ({c['ilk']} .. {c['son']}): yakaladı " + "/".join("E" if c[f"yakala_{p}"] else "h" for p in P) +
                     f"; kapı {c['kapi_0.75']} | {c['kapi_0.9']} | {c['kapi_1.0']}; küçük/L {c['kucuk_tam_0.75']}; gövde {_f(c['GOVDE_S_tam'])}, fitil "
                     f"{_f(c['FITIL_S_tam'])}, YON {_f(c['YON_S_tam'], 2, True)}; kapısız {'E' if c['yakala_kapisiz'] else 'h'}.")
    L += ["", "Eski örnekler YK4 aktif (0,75/0,90/1,00) [YK3]; kapı 1,00: " + "; ".join(
        f"{r['kod']} " + "/".join("E" if r.get(f"aktif_{p}") else "h" for p in P) + " [" + "/".join("E" if r.get(f"yk3_aktif_{p}") else "h" for p in P)
        + f"] {r.get('kapi_1.0', '-')}" for r in s["eski"]),
          "Cemal '1' (tam kutu gövde / fitil; kapı 0,75): " + "; ".join(
              f"{r['kod']} {_f(r.get('GOVDE_S_tam'))}/{_f(r.get('FITIL_S_tam'))} {r.get('kapi_0.75', '-')}" for r in s["bir"]), ""]
    if bag:
        L.append("Bağımsız denetim (bagimsiz4.py): " + "; ".join(f"{x['hucre']} {'AYNI' if x['ayni'] else 'FARKLI'}" for x in bag.get("hucreler", [])))
    else:
        L.append("Bağımsız denetim: (henüz yok)")
    hata = list(YR_HATA) + [f"sentetik {o['ad']} sözlü beklenti tutmadı" for o in ts.get("sentetik", []) if not o.get("sozlu_tuttu")]
    L += ["HATA: " + ("; ".join(h.split(":")[0] for h in hata) if hata else "yok") + " (ayrıntı raporda)",
          f"Rapor: {YR_RAPOR}", f"CSV: {YR_CSV}", f"PDF (YK2, değişmedi): {YR_PDF}"]
    if len(L) > 50:
        L = L[:50]
    return "\n".join(L) + "\n"


# ============================================================ 6b) ÇALIŞMA ÖRNEĞİ (KUCUK_MUM_ORNEK_IS_TANIMI_2026-12-06.md)
# Cemal'in isteği: birkaç hissede kodun YK4 kutuları + Cemal'in kendi kutuları aynı grafikte. ONAY SETİ DEĞİL (sonrası görünür, ad var).
# Dedektör DEĞİŞMEZ: kutular `kos` çıktısından (kos_sonuc.pkl) okunur; csv ile birebir olduğu mekanik olarak denetlenir (T-ORNEK).
YR_ORN_SEMBOL: Tuple[str, ...] = ("TEHOL", "KOCMT", "GSDDE", "OZYSR", "ESAB", "RKLB")
YR_ORN_EK: List[Dict[str, str]] = [                 # iş tanımı §3 ek sabitler (json'da uçları olmayan Cemal kutuları)
    {"kod": "TEHOL_B02", "sembol": "TEHOL", "ilk": "2024-10-07", "son": "2024-12-13", "tur": "olumlu"},
    {"kod": "RKLB_DAIRE", "sembol": "RKLB", "ilk": "2026-02-09", "son": "2026-03-20", "tur": "olumlu"},
    {"kod": "OZYSR_0412", "sembol": "OZYSR", "ilk": "2026-10-26", "son": "2026-12-04", "tur": "olumsuz"},
]
YR_ORN_DUZEY: Tuple[Tuple[float, str, str], ...] = ((0.75, "SIKI", "K"), (1.00, "GEVŞEK", "g"))   # 0,90 çizilmez
YR_ORN_PANEL: Tuple[Tuple[int, int], ...] = ((2019, 2020), (2021, 2022), (2023, 2024), (2025, 2026))
YR_ORN_ESIK: Dict[str, Any] = {"karar_yok_n": 61, "supheli_ln": 1.0, "sayfa": (8.27, 11.69), "levha_uzun": 2400, "levha_n": 2,
                               "pdf_mb": 15.0, "ciz_bas": "2019-01-01", "satir_h": 0.0150, "yazi": 7.5}
YR_ORN_PDF = os.path.join(YR_KLASOR, f"KUCUK_MUM_ORNEK_{YR_ETIKET}.pdf")
YR_ORN_MD = os.path.join(YR_KLASOR, f"KUCUK_MUM_ORNEK_{YR_ETIKET}.md")
YR_ORN_META = os.path.join(YR_ARA, "ornek_meta.json")
YR_ORN_BITTI = os.path.join(YR_ARA, "BITTI_ORNEK.md")
YR_ORN_RENK = {"SIKI": "#1f4e9c", "GEVŞEK": "#4a9fd8", "C": "#d62728"}
YR_ORN_CIKIS = {"YUKARI": "↑", "AŞAĞI": "↓", "İÇERİDE": "→", "VERİ SONU": "…"}
YR_ORN_HATA: List[str] = []                          # bu iş sırasında bulunan hatalar (md 'HATA' başlığı)


def yr_orn_semboller(arg: Optional[str]) -> List[str]:
    """--semboller (virgüllü) ya da varsayılan 6 hisse. Yürüyen PDF'in 4 hissesi (anahtar.json) bu dosyaya giremez."""
    S = [x.strip().upper() for x in arg.split(",") if x.strip()] if arg else list(YR_ORN_SEMBOL)
    if not S:
        raise YRHata("--semboller boş")
    an = json.load(open(YR_ANAHTAR, encoding="utf-8")) if os.path.exists(YR_ANAHTAR) else {}
    yasak = sorted(set(S) & set(an.values()))
    if yasak:
        raise YRHata(f"yürüyen PDF'in kör hisseleri çalışma örneğine giremez: {yasak}")
    return S


def yr_orn_kutular(sonuc: Dict[str, Any], semboller: List[str]) -> List[Dict[str, Any]]:
    """Kutular = `kos` çıktısının YK4 dönemleri (SIKI 0,75 ve GEVŞEK 1,00); yeniden hesap YOK."""
    out = []
    for s in semboller:
        if s not in sonuc["DON"]:
            raise YRHata(f"{s}: kos sonucunda yok (önce indir, sonra kos)")
        for p, ad, on in YR_ORN_DUZEY:
            for x in sonuc["DON"][s][p]:
                out.append({**x, "sembol": s, "esik": p, "duzey": ad, "on": on})
    return out


def yr_orn_csv_esit(kut: List[Dict[str, Any]], semboller: List[str]) -> Tuple[bool, str]:
    """T-ORNEK: örnek kutu listesi = csv satırları (sembol, esik, kutu_bas, T_son birebir; 0,75 ve 1,00)."""
    if not os.path.exists(YR_CSV):
        raise YRHata(f"csv yok: {os.path.basename(YR_CSV)} (önce kos)")
    K = pd.read_csv(YR_CSV, dtype={"sembol": str, "kutu_bas": str, "T_son": str})
    K = K[K["sembol"].isin(semboller) & K["esik"].round(6).isin([round(p, 6) for p, _a, _o in YR_ORN_DUZEY])]
    a = sorted((str(r.sembol), round(float(r.esik), 6), str(r.kutu_bas), str(r.T_son)) for r in K.itertuples())
    b = sorted((x["sembol"], round(float(x["esik"]), 6), _d(x["bas"]), _d(x["T_son"])) for x in kut)
    fark = sorted(set(a) ^ set(b))
    return a == b, f"csv {len(a)} satır, örnek {len(b)} kutu" + (f"; FARK {fark[:6]}" if fark else "")


def yr_orn_cemal(semboller: List[str]) -> List[Dict[str, Any]]:
    """Cemal'in kutuları (YALNIZ OKUNUR): ornekler (bolge_ilk / bolge_son olanlar) + cemal_isaret_2026_12_06 olumlu / olumsuz + ek sabitler.
    Aynı (sembol, ilk, son, tür) bir kez."""
    J = json.load(open(YR_ORNEK, encoding="utf-8"))
    out: List[Dict[str, Any]] = []
    gor = set()

    def ekle(kod: str, s: str, ilk: str, son: str, tur: str, kaynak: str) -> None:
        if s not in semboller:
            return
        if tur not in ("olumlu", "olumsuz"):
            raise YRHata(f"Cemal kutusu {kod}: bilinmeyen tür {tur}")
        k = (s, ilk, son, tur)
        if k in gor:
            return
        gor.add(k)
        out.append({"kod": kod, "sembol": s, "ilk": ilk, "son": son, "tur": tur, "kaynak": kaynak})
    for o in J.get("ornekler", []):
        if o.get("bolge_ilk") and o.get("bolge_son"):
            ekle(o["kod"], str(o["sembol"]).upper(), o["bolge_ilk"], o["bolge_son"], o["tur"], "ornekler")
    ci = J.get("cemal_isaret_2026_12_06", {})
    for tur in ("olumlu", "olumsuz"):
        for o in ci.get(tur, []):
            ekle(o["kod"], str(o["sembol"]).upper(), o["bolge_ilk"], o["bolge_son"], tur, "cemal_isaret_2026_12_06")
    for o in YR_ORN_EK:
        ekle(o["kod"], o["sembol"], o["ilk"], o["son"], o["tur"], "iş tanımı §3")
    return sorted(out, key=lambda x: (x["sembol"], x["ilk"]))


def yr_orn_olcu(w: pd.DataFrame, ilk: str, son: str) -> Dict[str, Any]:
    """Cemal kutusunun ölçüleri TAM kendi haftalarında (ilk .. son haftası); skala S kutudan önceki 156 hafta (en az 52).
    Her düzeyde kapıların tek tek sonucu (G1 uzunluk 9 .. 30, G2' ilk mum + küçük mum sayısı, G3 / G5 kayma, G4 gövde yüksekliği)."""
    E = YR_ESIK
    fi, fs = _yr_cuma(ilk), _yr_cuma(son)
    ix = [i for i, t in enumerate(w.index) if fi <= t <= fs]
    if not ix:
        return {"durum": "veri yok"}
    s, t = ix[0], ix[-1]
    n = t - s + 1
    b, O, C, H, Lo = yr_dizi(w)
    o: Dict[str, Any] = {"durum": "ok", "s": s, "t": t, "hafta": ix, "bas": w.index[s], "son": w.index[t], "n": n}
    ref = b[max(0, s - E["ref_n"]):s]
    if len(ref) < E["ref_min"]:
        o["durum"] = "skala yok (geçmiş < 52 hafta)"
        return o
    S = float(np.median(ref))
    o.update({"S": S, "GOVDE_S": yr_yukseklik(O, C, H, Lo, s, t, "govde") / S, "FITIL_S": yr_yukseklik(O, C, H, Lo, s, t, "fitil") / S,
              "YON_S": float(np.log(C[t] / O[s]) / S)})
    win = b[s:t + 1]
    izin = max(E["fazla_min"], int(math.floor(E["fazla_pay"] * n + 1e-9)))
    for p, _a, _o in YR_ORN_DUZEY:
        es = p * S + E["eps"]
        ks = int((win <= es).sum())
        o[f"ks_{p}"] = ks
        kal = []
        if n < E["L_min"]:
            kal.append(f"kısa ({n} < 9 hafta)")
        if n > E["L_max"]:
            kal.append(f"uzun ({n} > 30 hafta)")
        if win[0] > es:
            kal.append("ilk mum küçük değil")
        if n - ks > izin:
            kal.append(f"küçük mum az ({ks} / {n})")
        if o["YON_S"] < E["g3"] * 1.0 - E["eps"]:
            kal.append(f"aşağı kayma ({_f(o['YON_S'], 2, True)})")
        if o["YON_S"] > E["g5"] + E["eps"]:
            kal.append(f"yukarı kayma ({_f(o['YON_S'], 2, True)})")
        if (o["GOVDE_S"] if YR_YUK_OLCU == "govde" else o["FITIL_S"]) > YR_YUK_ESIK + E["eps"]:
            kal.append(f"yüksek ({_f(o['GOVDE_S'])})")
        o[f"kal_{p}"] = kal
    return o


def yr_orn_numara(kut: List[Dict[str, Any]]) -> None:
    """Çizilen kutular (T_son >= 2019) hisse ve düzey içinde tarih sırasıyla K1, K2 / g1, g2 ...; daha eskiler numarasız (çizilmez)."""
    c0 = pd.Timestamp(YR_ORN_ESIK["ciz_bas"])
    sayac: Dict[Tuple[str, str], int] = {}
    for x in sorted(kut, key=lambda y: (y["sembol"], y["esik"], y["bas"], y["T_son"])):
        if x["T_son"] >= c0:
            k = (x["sembol"], x["duzey"])
            sayac[k] = sayac.get(k, 0) + 1
            x["no"] = f"{x['on']}{sayac[k]}"
        else:
            x["no"] = ""


def yr_orn_gordu(kut: List[Dict[str, Any]], c: Dict[str, Any], w: pd.DataFrame) -> Dict[str, Any]:
    """Kod gördü mü (U1 yakalama, yr_yakala): her düzeyde evet (kutu no) / hayır (tam pencerede kalan şartlar)."""
    out: Dict[str, Any] = {}
    for p, ad, _o in YR_ORN_DUZEY:
        D = sorted([x for x in kut if x["sembol"] == c["sembol"] and x["esik"] == p], key=lambda y: y["t_ilk"])
        x = yr_yakala(D, {"durum": "ok", "hafta": c["olcu"].get("hafta", []), "t": c["olcu"].get("t", -1)}) if c["olcu"].get("hafta") else None
        if x is not None:
            out[ad] = {"gordu": True, "no": x.get("no") or "(2019 öncesi)", "metin": f"evet ({x.get('no')})"}
        else:
            kal = c["olcu"].get(f"kal_{p}")
            if kal is None:
                neden = c["olcu"].get("durum", "-")
            elif kal:
                neden = "; ".join(kal)
            else:
                neden = "tam pencere şartları geçiyor; kod başka pencere seçti"
            out[ad] = {"gordu": False, "no": "", "metin": f"hayır ({neden})"}
    return out


def _yr_orn_ytik(lo: float, hi: float) -> List[float]:
    """Log eksen tikleri: 1-1,5-2-3-5-7 x 10^k; aralıkta en az 3 tik."""
    for m in ((1, 2, 5), (1, 1.5, 2, 3, 5, 7), (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9)):
        tk = [mm * 10 ** k for k in range(-4, 7) for mm in m if lo <= mm * 10 ** k <= hi]
        if len(tk) >= 3:
            return tk
    yuv = lambda v: float(f"{v:.2g}")                       # noqa: E731  (2 anlamlı basamak)
    return sorted({yuv(lo * (hi / lo) ** q) for q in (0.15, 0.5, 0.85)})


def _yr_orn_sayi(v: float) -> str:
    if v >= 100:
        return f"{v:.0f}"
    if v >= 10:
        return f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def yr_orn_panel(ax: Any, axv: Any, sembol: str, pazar: str, w: pd.DataFrame, yil: Tuple[int, int], kut: List[Dict[str, Any]],
                 cem: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Bir panel: 2 takvim yılı haftalık mum (log), hacim şeridi, kutular, Cemal kutuları, zeminler. Veri DÜZELTİLMEZ."""
    import matplotlib.dates as mdates
    from matplotlib.patches import Rectangle
    from matplotlib.ticker import FuncFormatter, NullFormatter, FixedLocator
    EO = YR_ORN_ESIK
    x0, x1 = pd.Timestamp(f"{yil[0]}-01-01"), pd.Timestamp(f"{yil[1]}-12-31")
    m = (w.index >= x0) & (w.index <= x1)
    X = w[m]
    xn = mdates.date2num(X.index.to_pydatetime())
    O_, H_, L_, C_ = (X[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    ax.set_yscale("log")
    lo, hi = float(L_.min()), float(H_.max())
    span = float(np.log(hi * 1.10 / (lo / 1.06)))            # log eksen boyu (ln); etiket adımı eksen payıyla
    adim = span * 0.062
    ax.set_ylim(lo / 1.06, hi * 1.10 * float(np.exp(0.10 * span)))
    ax.set_xlim(mdates.date2num(x0) - 4, mdates.date2num(x1) + 4)
    axv.set_xlim(ax.get_xlim())
    gx = lambda t: float(mdates.date2num(pd.Timestamp(t).to_pydatetime()))   # noqa: E731
    # zeminler
    if len(w) > EO["karar_yok_n"] - 1:
        kz = w.index[EO["karar_yok_n"] - 1]
        if kz >= x0 and w.index[0] <= x1:
            a_, b_ = max(gx(w.index[0]) - 3.5, gx(x0) - 4), min(gx(kz) + 3.5, gx(x1) + 4)
            ax.axvspan(a_, b_, color="#d9d9d9", alpha=0.55, lw=0, zorder=0)
            sag = a_ > gx(x1) - 330                              # dar gri şeritte yazı sola taşar (panel dışına değil)
            ax.text(b_ - 3 if sag else a_ + 3, ax.get_ylim()[1] / 1.01, "kod burada karar veremez (geçmiş kısa)", fontsize=7.5, color="#444444",
                    va="top", ha="right" if sag else "left", zorder=6)
    if pazar == "BIST":
        fk = pd.Timestamp(YR_ESIK["fon_krizi"])
        if fk <= x1:
            ax.axvspan(gx(fk), gx(x1) + 4, color="#fff3b0", alpha=0.8, lw=0, zorder=0)
            ax.text(gx(fk) + 3, lo / 1.045, "fon krizi dönemi", fontsize=7.5, color="#7a6a00", va="bottom", zorder=6)
    r = np.log(w["Close"] / w["Close"].shift(1))
    sup = [t for t, v in r.items() if np.isfinite(v) and abs(v) > EO["supheli_ln"] and x0 <= t <= x1]
    for t in sup:
        ax.axvline(gx(t), color="#7f7f7f", ls=(0, (3, 2)), lw=0.9, zorder=1)
        ax.text(gx(t) + 2, hi * 1.02, "veri şüpheli", fontsize=7, rotation=90, va="top", color="#555555", zorder=6)
    KMH._km_mum(ax, xn, O_, H_, L_, C_, gen=4.6, lw=0.7)
    axv.bar(xn, X["Volume"].to_numpy(float), width=4.6, color="#9e9e9e", lw=0)
    axv.set_yticks([]); axv.set_ylabel("hacim", fontsize=7, rotation=0, ha="right", va="center")
    b, O, C, H, Lo = yr_dizi(w)
    yer: List[Tuple[float, float]] = []                     # konan etiketler (x, y) — üst üste binmesin

    y_ust, y_alt = ax.get_ylim()[1] / float(np.exp(adim * 0.7)), ax.get_ylim()[0] * float(np.exp(adim * 0.7))

    def etiket_yer(xc: float, y: float, yukari: bool, y_ters: Optional[float] = None) -> float:
        """Üst üste binmeyen yer; eksenin dışına taşacaksa kutunun öbür yanına (y_ters) geçer."""
        for _ in range(12):
            if (yukari and y > y_ust) or (not yukari and y < y_alt):
                if y_ters is None:
                    break
                y, yukari, y_ters = y_ters, not yukari, None
                continue
            if not any(abs(xc - a) < 34 and abs(np.log(y / bb)) < adim for a, bb in yer):
                break
            y = y * float(np.exp(adim if yukari else -adim))
        yer.append((xc, y))
        return y
    cizilen = []
    # kod kutuları: önce GEVŞEK (altta), sonra SIKI (üstte)
    for ad in ("GEVŞEK", "SIKI"):
        for x in sorted([k for k in kut if k["sembol"] == sembol and k["duzey"] == ad and k["no"]], key=lambda y: (y["bas"], y["T_son"])):
            if x["T_son"] < x0 or x["bas"] > x1:
                continue
            s_, t_ = x["s"], x["t_son"]
            ust = float(np.maximum(O[s_:t_ + 1], C[s_:t_ + 1]).max()); alt = float(np.minimum(O[s_:t_ + 1], C[s_:t_ + 1]).min())
            xa, xb = gx(x["bas"]) - 3.5, gx(x["T_son"]) + 3.5
            rk = YR_ORN_RENK[ad]
            if ad == "SIKI":
                ax.add_patch(Rectangle((xa, alt), xb - xa, ust - alt, facecolor=rk, alpha=0.28, edgecolor=rk, lw=1.4, zorder=3))
            else:
                ax.add_patch(Rectangle((xa, alt), xb - xa, ust - alt, fill=False, edgecolor=rk, lw=1.3, ls=(0, (4, 2)), zorder=3))
            xc = min(max((xa + xb) / 2, gx(x0) + 22), gx(x1) - 22)
            ax.plot([gx(x["T_ilk"])], [ust * 1.012], marker="^", ms=5.5, color=rk, zorder=5, clip_on=True)
            orta = x["bas"] + (x["T_son"] - x["bas"]) / 2              # etiket yalnız kutunun ortasının düştüğü panelde
            if x0 <= orta <= x1:
                ye = etiket_yer(xc, ust * float(np.exp(adim * 0.45)), True, alt / float(np.exp(adim * 0.9)))
                ax.text(xc, ye, x["no"], ha="center", va="center", fontsize=9, fontweight="bold", color=rk, zorder=7,
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
                cizilen.append(x["no"])
            if xb <= gx(x1) + 4:
                ax.text(xb + 1.5, (ust * alt) ** 0.5, YR_ORN_CIKIS.get(x["cikis"], "?"), ha="left", va="center", fontsize=9, color=rk,
                        fontweight="bold", zorder=7)
    # Cemal kutuları (kırmızı; olumlu düz 'C', olumsuz kesikli 'C✗'); etiket kutunun altında
    for c in cem:
        o = c["olcu"]
        if c["sembol"] != sembol or not o.get("hafta"):
            continue
        if o["son"] < x0 or o["bas"] > x1:
            continue
        s_, t_ = o["s"], o["t"]
        ust = float(np.maximum(O[s_:t_ + 1], C[s_:t_ + 1]).max()); alt = float(np.minimum(O[s_:t_ + 1], C[s_:t_ + 1]).min())
        xa, xb = gx(o["bas"]) - 3.5, gx(o["son"]) + 3.5
        ax.add_patch(Rectangle((xa, alt), xb - xa, ust - alt, fill=False, edgecolor=YR_ORN_RENK["C"], lw=1.7,
                               ls="-" if c["tur"] == "olumlu" else (0, (3, 2)), zorder=4))
        xc = min(max((xa + xb) / 2, gx(x0) + 22), gx(x1) - 22)
        orta = o["bas"] + (o["son"] - o["bas"]) / 2
        if x0 <= orta <= x1:
            ye = etiket_yer(xc, alt / float(np.exp(adim * 0.45)), False, ust * float(np.exp(adim * 0.9)))
            ax.text(xc, ye, c["no"], ha="center", va="center", fontsize=9, fontweight="bold", color=YR_ORN_RENK["C"], zorder=7,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
            cizilen.append(c["no"])
    # eksenler
    tk = _yr_orn_ytik(*ax.get_ylim())
    ax.yaxis.set_major_locator(FixedLocator(tk)); ax.yaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _q: _yr_orn_sayi(v)))
    ay_tk = [pd.Timestamp(f"{y}-{mm:02d}-01") for y in range(yil[0], yil[1] + 1) for mm in (1, 4, 7, 10)]
    for a in (ax, axv):
        a.set_xticks([gx(t) for t in ay_tk])
        a.grid(alpha=0.18, lw=0.6)
    ax.set_xticklabels([])
    axv.set_xticklabels([(f"{YR_AY[t.month - 1]}\n{t.year}" if t.month == 1 else YR_AY[t.month - 1]) for t in ay_tk], fontsize=8)
    ax.tick_params(labelsize=8)
    return {"cizilen": cizilen, "supheli": [_d(t) for t in sup], "hafta": int(m.sum())}


def _yr_orn_satirlar(sembol: str, y0: int, y1: int, kut: List[Dict[str, Any]], cem: List[Dict[str, Any]]) -> List[List[str]]:
    """Sayfa altı tablo satırları: sayfanın yıllarına değen çizili kutular (SIKI, GEVŞEK) + Cemal kutuları."""
    x0, x1 = pd.Timestamp(f"{y0}-01-01"), pd.Timestamp(f"{y1}-12-31")
    R: List[List[str]] = []
    for ad in ("SIKI", "GEVŞEK"):
        for x in sorted([k for k in kut if k["sembol"] == sembol and k["duzey"] == ad and k["no"]], key=lambda y: (y["bas"], y["T_son"])):
            if x["T_son"] < x0 or x["bas"] > x1:
                continue
            R.append(["K", x["no"], f"{_d(x['bas'])} – {_d(x['T_son'])}", str(x["L"]), f"{int(round(x['KUCUK_L'] * x['L']))} / {x['L']}",
                      _f(x["YUK_GOVDE_S"]), _f(x["YON_S"], 2, True), _d(x["T_ilk"]), x["cikis"].lower()])
    for c in cem:
        o = c["olcu"]
        if c["sembol"] != sembol or not o.get("hafta") or o["son"] < x0 or o["bas"] > x1:
            continue
        ks = f"{o.get('ks_0.75', '-')}·{o.get('ks_1.0', '-')} / {o['n']}" if "S" in o else "-"
        g = c["gordu"]
        R.append(["C", c["no"], f"{_d(o['bas'])} – {_d(o['son'])}", str(o["n"]), ks, _f(o.get("GOVDE_S")), _f(o.get("YON_S"), 2, True),
                  f"SIKI {g['SIKI']['metin']} · GEVŞEK {g['GEVŞEK']['metin']}"])
    return R


def yr_orn_sayfa(sembol: str, pazar: str, w: pd.DataFrame, paneller: List[Tuple[int, int]], kut: List[Dict[str, Any]],
                 cem: List[Dict[str, Any]], sayfa: int, toplam: int, plt: Any) -> Tuple[Any, Dict[str, Any]]:
    EO = YR_ORN_ESIK
    fig = plt.figure(figsize=EO["sayfa"])
    y0, y1 = paneller[0][0], paneller[-1][1]
    fig.text(0.05, 0.972, f"{sembol} ({pazar}) · {y0} – {y1}", fontsize=14, fontweight="bold", va="center")
    fig.text(0.05, 0.950, "Dolu koyu mavi K = SIKI (0,75) · kesikli açık mavi g = GEVŞEK (1,00) · kırmızı düz C = Cemal olumlu · "
                          "kırmızı kesikli C✗ = Cemal olumsuz", fontsize=7.5, va="center", color="#333333")
    fig.text(0.05, 0.936, "▲ = kodun kutuyu ilk gördüğü hafta (yalnız o haftaya kadarki veriyle) · kutu sağında çıkış: ↑ yukarı, ↓ aşağı, "
                          "→ içeride · log eksen", fontsize=7.5, va="center", color="#333333")
    import textwrap
    R = _yr_orn_satirlar(sembol, y0, y1, kut, cem)
    for r in R:                                             # C satırı: 'kod gördü mü' alt satır(lar)a sarılır (sağdan taşmasın)
        r.append(textwrap.wrap("kod gördü mü: " + r[7], 118) if r[0] == "C" else [])
    sh = EO["satir_h"]
    n_sat = len(R) + sum(len(r[-1]) for r in R)
    tab_ust = 0.045 + (n_sat + 1) * sh + 0.012
    alan_ust, alan_alt = 0.915, tab_ust + 0.070
    n_p = len(paneller)
    ph = (alan_ust - alan_alt - 0.045 * (n_p - 1)) / n_p
    bilgi = []
    for k, yl in enumerate(paneller):
        ust = alan_ust - k * (ph + 0.045)
        ax = fig.add_axes([0.085, ust - ph * 0.80, 0.885, ph * 0.80])
        axv = fig.add_axes([0.085, ust - ph, 0.885, ph * 0.15])
        ax.set_title(f"{sembol} · {yl[0]} – {yl[1]} · haftalık", fontsize=9, loc="left", pad=2)
        bilgi.append(yr_orn_panel(ax, axv, sembol, pazar, w, yl, kut, cem))
    # tablo
    fs = EO["yazi"]
    y = tab_ust
    bas = ["", "no", "tarih aralığı (kutu başı – son hafta)", "hafta", "küçük mum", "yükseklik", "kayma", "kodun gördüğü", "çıkış"]
    xs = [0.035, 0.050, 0.095, 0.375, 0.425, 0.515, 0.590, 0.660, 0.790]
    for xx, t in zip(xs, bas):
        fig.text(xx, y, t, fontsize=fs, fontweight="bold", va="top")
    fig.text(0.035, y + 0.018, "Tablo · küçük mum = küçük hafta / hafta (C: SIKI·GEVŞEK) · yükseklik gövdeden, kayma = ln(son kapanış / "
                               "ilk açılış); ikisi normal mum katı", fontsize=7, va="top", color="#333333")
    fig.add_artist(plt.Line2D([0.035, 0.97], [y - sh * 0.92, y - sh * 0.92], color="#999999", lw=0.6, transform=fig.transFigure))
    for r in R:
        y -= sh
        rk = YR_ORN_RENK["C"] if r[0] == "C" else (YR_ORN_RENK["SIKI"] if r[1].startswith("K") else "#2b6fa8")
        if r[0] == "C":
            for xx, t in zip(xs[1:7], r[1:7]):
                fig.text(xx, y, t, fontsize=fs, va="top", color=rk, fontweight="bold" if xx == xs[1] else "normal")
            fig.text(xs[7], y, "(Cemal'in kutusu)", fontsize=fs, va="top", color=rk)
            for parca in r[-1]:
                y -= sh
                fig.text(xs[2], y, parca, fontsize=fs, va="top", color=rk)
        else:
            for xx, t in zip(xs[1:], r[1:9]):
                fig.text(xx, y, t, fontsize=fs, va="top", color=rk, fontweight="bold" if xx == xs[1] else "normal")
    if not R:
        fig.text(xs[1], y - sh, "Bu yıllarda kodun kutusu ve Cemal kutusu yok.", fontsize=fs, va="top")
    fig.text(0.97, 0.018, f"s. {sayfa} / {toplam}", fontsize=9, ha="right")
    return fig, {"satir": len(R), "panel": bilgi}


def _yr_orn_metin(baslik: str, satirlar: List[Tuple[str, bool]], sayfa: int, toplam: int, plt: Any, genis: int = 78, fs: float = 10.5, alt: float = 0.20) -> Any:
    import textwrap
    fig = plt.figure(figsize=YR_ORN_ESIK["sayfa"])
    y = 0.960
    for parca in textwrap.wrap(baslik, 60):
        fig.text(0.07, y, parca, fontsize=15, fontweight="bold", va="top"); y -= 0.030
    y -= 0.008
    for t, kalin in satirlar:
        for parca in textwrap.wrap(t, genis) or [""]:
            fig.text(0.07, y, parca, fontsize=fs, fontweight="bold" if kalin else "normal", va="top", family="DejaVu Sans Mono" if t.startswith("  ") else None)
            y -= 0.0205 * fs / 10.5
    if y < alt:
        raise YRHata(f"metin sayfası taştı: {baslik}")
    fig.text(0.97, 0.018, f"s. {sayfa} / {toplam}", fontsize=9, ha="right")
    fig._yr_y = y
    return fig


def yr_orn_levha(pdf: str) -> List[str]:
    """Ana modelin bakışı için: PDF sayfaları yan yana 2'li levha (uzun kenar ~2400 px) KM_SCR/yuruyen/ornek_levha_NN.png.
    Yürüyen PDF'in levhalarına (levha_NN.png) DOKUNMAZ."""
    from PIL import Image
    EO = YR_ORN_ESIK
    kl = os.path.join(YR_ARA, "ornek_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        if f.startswith("s") and f.endswith(".png"):
            os.remove(os.path.join(kl, f))
    for f in os.listdir(YR_ARA):
        if f.startswith("ornek_levha_") and f.endswith(".png"):
            os.remove(os.path.join(YR_ARA, f))
    gen_in = EO["sayfa"][0] * EO["levha_n"]
    dpi = int(round(EO["levha_uzun"] / max(gen_in, EO["sayfa"][1])))
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise YRHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.startswith("s") and f.endswith(".png"))
    out = []
    for i in range(0, len(S), EO["levha_n"]):
        im = [Image.open(x) for x in S[i:i + EO["levha_n"]]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * EO["levha_n"], gh), "white")
        for j, x in enumerate(im):
            lv.paste(x, (j * gw, 0))
        yol = os.path.join(YR_ARA, f"ornek_levha_{i // EO['levha_n'] + 1:02d}.png")
        lv.save(yol); out.append(yol)
    return out


def yr_ornek(semboller: Optional[List[str]] = None) -> Dict[str, Any]:
    """Çalışma örneği: kutular `kos` çıktısından; csv eşitliği (T-ORNEK) mekanik kapı; PDF + md + meta + levha."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    EO = YR_ORN_ESIK
    sem = semboller or list(YR_ORN_SEMBOL)
    for yol in (YR_ORN_PDF, YR_ORN_MD):
        if os.path.exists(yol) and KMH._km_git_izli(yol):
            raise YRHata(f"commit'li dosyanın üzerine yazılmaz: {os.path.basename(yol)}")
    if not os.path.exists(YR_KOS_SON):
        raise YRHata("önce `kos`")
    X = pd.read_pickle(YR_KOS_SON)
    sonuc, W = X["sonuc"], X["W"]
    if "YK4" not in str(sonuc.get("surum", "")):
        raise YRHata(f"kos sonucu YK4 değil: {sonuc.get('surum')}")
    V, PZ, _ = yr_veri()
    eksik = [s for s in sem if s not in V or s not in W]
    if eksik:
        raise YRHata(f"fiyat dosyasında yok: {eksik} (önce indir; bu iş indirme yapmaz)")
    kut = yr_orn_kutular(sonuc, sem)
    esit, not_ = yr_orn_csv_esit(kut, sem)
    if not esit:
        raise YRHata(f"T-ORNEK: örnek kutuları csv'den farklı: {not_}")
    log_yr.info("T-ORNEK geçti: %s", not_)
    yr_orn_numara(kut)
    for x in kut:                                          # K2: hiçbir kutu veri sonundan sonra değil
        if x["T_son"] > pd.Timestamp(YR_ESIK["veri_son"]):
            raise YRHata(f"K2: {x['sembol']} kutusu veri sonundan sonra")
    cem = yr_orn_cemal(sem)
    say: Dict[str, int] = {}
    for c in cem:
        say[c["sembol"]] = say.get(c["sembol"], 0) + 1
        c["no"] = f"C{say[c['sembol']]}" + ("" if c["tur"] == "olumlu" else "✗")
        c["olcu"] = yr_orn_olcu(W[c["sembol"]], c["ilk"], c["son"])
        c["gordu"] = yr_orn_gordu(kut, c, W[c["sembol"]])
    # sayfa planı: veri olan paneller, sayfa başına 2
    plan = []
    for s in sem:
        w = W[s]
        pan = [yl for yl in YR_ORN_PANEL if ((w.index >= pd.Timestamp(f"{yl[0]}-01-01")) & (w.index <= pd.Timestamp(f"{yl[1]}-12-31"))).any()]
        for i in range(0, len(pan), 2):
            plan.append((s, pan[i:i + 2]))
    toplam = 1 + len(plan) + 1
    kapak = [
        ("Bu bir ÇALIŞMA ÖRNEĞİ; onay seti değil. Hisse adları ve sonrası görünüyor. Getiri, yön ve isabet yazılmaz; karar senin.", True),
        ("", False),
        ("Ne bu? Kod her hisseyi 2014'ten ileriye hafta hafta yürüdü; her kutuyu YALNIZ o haftaya kadarki veriyle buldu (▲ işareti). "
         "Sen grafiğin tamamını görüyorsun: senin kutuların (kırmızı) sonrası bilinerek çizilmiş sayılır.", False),
        ("", False), ("Kural özeti (kodun kutusu)", True),
        ("• Uzun: en az 9 haftalık mum (en çok 30).", False),
        ("• Küçük mum: kutudaki mumların en az %80'i, hissenin kutudan önceki 3 yıllık haftalık mum boyu ortancasının 0,75'inden küçük "
         "(SIKI); GEVŞEK düzeyde 1,00. Kutunun ilk mumu küçük. Bir iki uzun mum bozmaz.", False),
        ("• Alçak: kutu yüksekliği mum GÖVDELERİNDEN (fitil değil) en çok 2,5 normal mum.", False),
        ("• Kaymıyor: kutu boyunca net kayma (son kapanış / ilk açılış) yukarı ya da aşağı en çok 1 normal mum.", False),
        ("• 'Normal mum' = hissenin kendi skalası (önceki 3 yıllık haftalık mum boyu ortancası); evrende tek ölçü yok.", False),
        ("", False), ("Nasıl işaretlenir?", True),
        ("Her kutu numarasının yanına ✓ ya da ✗. İstersen tek kelime neden: yüksek, kısa, mum büyük, eğimli, yer yanlış ... "
         "Kodun görmediği kutuyu grafiğe çiz.", False),
        ("", False), ("Gösterim (aşağıdaki örnekler)", True),
    ]
    meta: Dict[str, Any] = {"zaman": pd.Timestamp.now(tz="UTC").isoformat(), "surum": YR_SURUM, "semboller": sem, "csv_esit": not_, "sayfalar": []}
    no = 0
    with matplotlib.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}), PdfPages(
            YR_ORN_PDF, metadata={"Title": "Küçük mum kutusu — çalışma örneği (6 hisse)", "Author": "", "Subject": YR_UYARI}) as pdf:
        no += 1
        fig = _yr_orn_metin("Küçük mum kutusu — çalışma örneği (6 hisse, YK4)", kapak, no, toplam, plt)
        ax = fig.add_axes([0.07, 0.04, 0.86, max(0.10, fig._yr_y - 0.07)])
        ax.axis("off")
        H = [Patch(facecolor=YR_ORN_RENK["SIKI"], alpha=0.45, edgecolor=YR_ORN_RENK["SIKI"], label="K1, K2 … SIKI kutu (0,75; ANA)"),
             Patch(fill=False, edgecolor=YR_ORN_RENK["GEVŞEK"], ls="--", lw=1.3, label="g1, g2 … GEVŞEK kutu (1,00; bilgi)"),
             Patch(fill=False, edgecolor=YR_ORN_RENK["C"], lw=1.7, label="C1 … Cemal'in olumlu kutusu"),
             Patch(fill=False, edgecolor=YR_ORN_RENK["C"], ls="--", lw=1.7, label="C2✗ … Cemal'in olumsuz kutusu"),
             Line2D([], [], marker="^", color=YR_ORN_RENK["SIKI"], ls="none", ms=7, label="▲ kodun kutuyu ilk gördüğü hafta"),
             Line2D([], [], color="none", label="↑ / ↓ / → kutudan sonraki hafta: yukarı / aşağı / içeride"),
             Patch(facecolor="#d9d9d9", label="gri zemin: kod burada karar veremez (geçmiş kısa)"),
             Patch(facecolor="#fff3b0", label="sarı zemin: fon krizi dönemi (BIST, 31.08.2026 sonrası)"),
             Line2D([], [], color="#7f7f7f", ls="--", label="kesikli dikey: veri şüpheli (haftada fiyat 2,7 katı oynamış); düzeltilmedi")]
        ax.legend(handles=H, loc="upper left", fontsize=9.5, frameon=False, handlelength=2.6)
        KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "kapak")
        pdf.savefig(fig); plt.close(fig)
        for s, pan in plan:
            no += 1
            fig, bl = yr_orn_sayfa(s, PZ.get(s, "?"), W[s], pan, kut, cem, no, toplam, plt)
            metin = " ".join(t.get_text() for t in fig.texts) + " " + " ".join(tt.get_text() for a in fig.axes for tt in a.texts + [a.title])
            KMH.km_sizinti_kapisi(metin, f"sayfa {no}")
            if "/" in metin.replace(" / ", " ").replace("/ ", " ") and ("/home" in metin or "/tmp" in metin):
                raise YRHata(f"sayfa {no}: dosya yolu metinde")
            pdf.savefig(fig); plt.close(fig)
            meta["sayfalar"].append({"sayfa": no, "sembol": s, "paneller": [f"{a}-{b}" for a, b in pan], **bl})
        # özet sayfası
        no += 1
        oz: List[Tuple[str, bool]] = [("Kutu sayıları (kodun kutuları; YK4)", True),
                                      ("  hisse   pazar  SIKI çizilen/toplam  GEVŞEK çizilen/toplam", True)]
        ozet_tab = []
        for s in sem:
            r = {"sembol": s, "pazar": PZ.get(s)}
            for p, ad, _o in YR_ORN_DUZEY:
                D = [x for x in kut if x["sembol"] == s and x["esik"] == p]
                r[f"{ad}_cizilen"] = sum(1 for x in D if x["no"]); r[f"{ad}_toplam"] = len(D)
            ozet_tab.append(r)
            oz.append((f"  {s:<7} {str(PZ.get(s)):<6} {r['SIKI_cizilen']:>6} / {r['SIKI_toplam']:<10} {r['GEVŞEK_cizilen']:>6} / {r['GEVŞEK_toplam']}", False))
        oz += [("'çizilen' = 2019 – 2026 grafiklerinde görünen; 'toplam' = 2014'ten yürüyüşün bütün kutuları.", False), ("", False),
               ("Cemal'in kutuları: kod gördü mü?", True)]
        for c in cem:
            o = c["olcu"]
            oz.append((f"{c['sembol']} {c['no']} ({'olumlu' if c['tur'] == 'olumlu' else 'olumsuz'}) {c['ilk']} – {c['son']}, {o.get('n', '-')} hafta, "
                       f"gövde {_f(o.get('GOVDE_S'))}, kayma {_f(o.get('YON_S'), 2, True)}:", True))
            oz.append((f"→ SIKI {c['gordu']['SIKI']['metin']}; GEVŞEK {c['gordu']['GEVŞEK']['metin']}", False))
        oz += [("", False), ("Ölçüler hissenin normal mumu cinsinden (önceki 3 yıllık haftalık mum boyu ortancası). Getiri ve isabet yazılmadı.", False)]
        fig = _yr_orn_metin("Özet", oz, no, toplam, plt, genis=88, fs=9.0, alt=0.04)
        KMH.km_sizinti_kapisi(" ".join(t.get_text() for t in fig.texts), "özet")
        pdf.savefig(fig); plt.close(fig)
        n_sayfa = pdf.get_pagecount()
    if n_sayfa != toplam:
        raise YRHata(f"PDF sayfa sayısı {n_sayfa} != {toplam}")
    mb = os.path.getsize(YR_ORN_PDF) / 1e6
    if mb > EO["pdf_mb"]:
        raise YRHata(f"PDF {mb:.2f} MB > {EO['pdf_mb']} MB")
    lev = yr_orn_levha(YR_ORN_PDF)
    meta.update({"pdf": os.path.basename(YR_ORN_PDF), "sayfa": n_sayfa, "mb": round(mb, 3), "levha": lev, "ozet": ozet_tab,
                 "kutular": [{"sembol": x["sembol"], "no": x["no"], "duzey": x["duzey"], "esik": x["esik"], "bas": _d(x["bas"]), "T_son": _d(x["T_son"]),
                              "T_ilk": _d(x["T_ilk"]), "L": x["L"], "kucuk": int(round(x["KUCUK_L"] * x["L"])), "KUCUK_L": x["KUCUK_L"],
                              "GOVDE_S": x["YUK_GOVDE_S"], "FITIL_S": x["YUK_FITIL_S"], "YON_S": x["YON_S"], "S": x["S"], "cikis": x["cikis"]}
                             for x in sorted(kut, key=lambda y: (y["sembol"], y["esik"], y["bas"], y["T_son"]))],
                 "cemal": [{**{k: v for k, v in c.items() if k not in ("olcu", "gordu")},
                            "olcu": {k: (_d(v) if isinstance(v, pd.Timestamp) else v) for k, v in c["olcu"].items() if k != "hafta"},
                            "gordu": c["gordu"]} for c in cem]})
    _yr_json(YR_ORN_META, meta)
    _yr_yaz(YR_ORN_MD, yr_orn_md(meta))
    log_yr.info("ornek: %s (%d sayfa, %.2f MB); levha %d; md %s", YR_ORN_PDF, n_sayfa, mb, len(lev), YR_ORN_MD)
    return meta


def yr_orn_md(m: Dict[str, Any]) -> str:
    bag = None
    yb = os.path.join(YR_ARA, "bagimsiz_ornek.json")
    if os.path.exists(yb):
        try:
            bag = json.load(open(yb, encoding="utf-8"))
        except Exception:
            bag = None
    L = [f"# Küçük mum kutusu — çalışma örneği ({YR_ETIKET})", "",
         f"Sürüm: {m['surum']} · kutular `kos` çıktısından (YK4; dedektör değişmedi) · {m['csv_esit']} (T-ORNEK: birebir).",
         "ÇALIŞMA ÖRNEĞİ, ONAY SETİ DEĞİL: sonrası görünür, hisse adı var. Getiri, yön ve isabet ölçülmedi ve yazılmadı.",
         f"PDF: KUCUK_MUM_ORNEK_{YR_ETIKET}.pdf ({m['sayfa']} sayfa, {m['mb']} MB).", "",
         "## Kutu sayıları", "", "| hisse | pazar | SIKI çizilen (2019-2026) | SIKI toplam | GEVŞEK çizilen | GEVŞEK toplam |", "|---|---|---|---|---|---|"]
    for r in m["ozet"]:
        L.append(f"| {r['sembol']} | {r['pazar']} | {r['SIKI_cizilen']} | {r['SIKI_toplam']} | {r['GEVŞEK_cizilen']} | {r['GEVŞEK_toplam']} |")
    L += ["", "## Kutular (çizilenler; ölçüler hissenin normal mumu S cinsinden)", "",
          "| hisse | no | düzey | uçlar (kutu başı .. son hafta) | L | küçük / L | gövde / S | fitil / S | kayma / S | T_ilk (kodun gördüğü) | çıkış |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in m["kutular"]:
        if not x["no"]:
            continue
        L.append(f"| {x['sembol']} | {x['no']} | {x['duzey']} | {x['bas']} .. {x['T_son']} | {x['L']} | {x['kucuk']} / {x['L']} | {_f(x['GOVDE_S'])} | "
                 f"{_f(x['FITIL_S'])} | {_f(x['YON_S'], 2, True)} | {x['T_ilk']} | {x['cikis']} |")
    L += ["", "## Cemal'in kutuları ve 'kod gördü mü'", "",
          "Ölçüler TAM Cemal'in haftalarında (S = kutudan önceki 156 hafta). 'Gördü' = kod kutusu Cemal'in son haftasına kadar başlamış ve "
          "Cemal haftalarının en az yarısıyla örtüşüyor (U1). 'Hayır' yanında tam pencerede kalan şartlar.", "",
          "| hisse | no | tür | kaynak | uçlar | hafta | küçük (SIKI / GEVŞEK) | gövde / S | fitil / S | kayma / S | SIKI | GEVŞEK |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in m["cemal"]:
        o = c["olcu"]
        L.append(f"| {c['sembol']} | {c['no']} | {c['tur']} | {c['kod']} ({c['kaynak']}) | {o.get('bas', c['ilk'])} .. {o.get('son', c['son'])} | "
                 f"{o.get('n', '-')} | {o.get('ks_0.75', '-')} / {o.get('ks_1.0', '-')} | {_f(o.get('GOVDE_S'))} | {_f(o.get('FITIL_S'))} | "
                 f"{_f(o.get('YON_S'), 2, True)} | {c['gordu']['SIKI']['metin']} | {c['gordu']['GEVŞEK']['metin']} |")
    L += ["", "## Bağımsız denetim (modül import edilmeden, iki hücre)", ""]
    if bag:
        for k in bag.get("hucreler", []):
            L.append(f"- {k.get('ad')}: bağımsız {k.get('bagimsiz')} · örnek {k.get('ornek')} -> {'AYNI' if k.get('ayni') else 'FARKLI'}")
    else:
        L.append("- (henüz koşulmadı)")
    L += ["", "## Gösterim notları", "",
          "- Panel 2 takvim yılı, log eksen; ilk 61 geçerli hafta gri ('kod burada karar veremez'); BIST'te 31.08.2026 sonrası sarı (fon krizi); "
          "mutlak haftalık ln > 1 olan hafta kesikli çizgi ('veri şüpheli'), veri düzeltilmedi.",
          "- Kutu yüksekliği çizimde ve tabloda gövde uçlarıdır (en yüksek max(açılış, kapanış) .. en düşük min(açılış, kapanış)).",
          "- Kodun 2019 öncesi kutuları çizilmedi ve numaralanmadı (toplam sütununda sayılı).", "",
          "## HATA", ""]
    L += [f"- {h}" for h in YR_ORN_HATA] or ["- yok"]
    if not YR_ORN_HATA:
        L[-1] = "- Bu işte yeni hata bulunmadı (dedektör, eşik ve csv değişmedi)."
    L += ["", "## KONTROL LİSTESİ", "", "Ön kayıt: KUCUK_MUM_YURUYEN_KONTROL.md ('ÖRNEK' notu: K2 çizilen kutular yürüyüş çıktısı; K12 çalışma örneği, onay "
          "seti değil).", ""] + _yr_kontrol_tablo()
    return "\n".join(L) + "\n"


# ============================================================ 7) ÇAKIŞMA KAPISI + ANA
def _cakisma_kontrol_yr(_once=_CK_ONCE_YR, _dosya="kucuk_mum_yuruyen.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_YR", "_CK_KAYIT", "_cakisma_kontrol_yr", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "math", "hashlib", "statistics", "subprocess", "logging", "argparse", "traceback", "annotations",
           "Any", "Dict", "List", "Optional", "Tuple", "KY", "KMH", "_p", "_h", "_f", "_d")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_yr()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=YR_SURUM)
    ap.add_argument("komut", choices=["indir", "test", "kos", "rapor", "pdf", "ornek"])
    ap.add_argument("--yeniden", action="store_true", help="indir: mevcut fiyat dosyasını yenile")
    ap.add_argument("--semboller", default=None, help="ornek: virgüllü sembol listesi (varsayılan TEHOL,KOCMT,GSDDE,OZYSR,ESAB,RKLB)")
    a = ap.parse_args()
    try:
        if a.yeniden and a.komut != "indir":
            raise YRHata("--yeniden yalnız indir ile")
        if a.semboller and a.komut != "ornek":
            raise YRHata("--semboller yalnız ornek ile")
        if a.komut == "indir":
            yr_indir(a.yeniden)
        elif a.komut == "test":
            yr_test()
        elif a.komut == "kos":
            yr_kos()
        elif a.komut == "rapor":
            if not os.path.exists(YR_KOS_SON):
                raise YRHata("önce `kos`")
            yr_rapor_yaz(pd.read_pickle(YR_KOS_SON)["sonuc"])
        elif a.komut == "ornek":
            yr_ornek(yr_orn_semboller(a.semboller))
        else:
            yr_pdf()
        _yr_gunluk_kayit(a.komut, 0)
    except Exception as ex:
        log_yr.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        try:
            _yr_gunluk_kayit(a.komut, 1, str(ex))
        except Exception:
            pass
        sys.exit(1)
