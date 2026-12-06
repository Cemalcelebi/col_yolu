# -*- coding: utf-8 -*-
"""
kucuk_mum_kor_secki.py - KÜÇÜK MUM SEÇKİ SETİ (göz uyumu + etiket toplama; YALNIZ GÖSTERİM) - 6 Aralık 2026 gece

İş tanımı (commit'li, bağlayıcı): arastirma_cikti/oneri/KUCUK_MUM_KOR_SECKI_IS_TANIMI_2026-12-06.md (cd0115e)
Set 2 (6 sayfa) ve set 3'ten (6 sayfa) seçili 12 sayfa, set 2 / set 3 ile AYNI görünümde (kucuk_mum_kor_set.ks_sayfa_ciz; karar
haftası T'de fiziksel kesik veri; aynı çerçeve) yeniden çizilir, tohum 20261209 ile karıştırılıp 1..12 numaralanır.
Yeni kutu arama, eşik, getiri / sonrası YOK. Eşleme yalnız KM_SCR/secki/anahtar_secki.json'da.

Komut (KM_SCR=<scratchpad>/oneri_secki zorunlu; oneri_kor / oneri_kor2 / oneri_kor3 yalnız okunur):
  python arastirma_cikti/oneri/kucuk_mum_kor_secki.py pdf
Denetim (EXIT 1 ile durur): çizilen haftalık OHLCV = kaynak (tam seri öneki ve bağımsız haftalama), son hafta = T, çerçeve = anahtar
(s, L, pencere_bas), kaynak anahtar sha256 = kaynak kos sonucu; grafik sayfalarının metninde sembol / ad / tarih yok.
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
import traceback
from typing import Any, Dict, List

import numpy as np
import pandas as pd

_CK_ONCE_SK = {k: id(v) for k, v in globals().items()}

try:
    _SK_DOSYA = os.path.abspath(__file__)
except NameError:   # Colab exec()
    _SK_DOSYA = os.path.abspath(os.path.join("arastirma_cikti", "oneri", "kucuk_mum_kor_secki.py"))
SK_KLASOR = os.path.dirname(_SK_DOSYA)
SK_KOK = os.path.dirname(os.path.dirname(SK_KLASOR))
for _p in (SK_KOK, SK_KLASOR):
    if _p not in sys.path:
        sys.path.insert(0, _p)
SK_SCR = os.environ.get("KM_SCR", "").strip()
if not SK_SCR:
    raise RuntimeError("KM_SCR ortam değişkeni yok (bu iş için kök: <scratchpad>/oneri_secki)")
SK_SCR = os.path.abspath(SK_SCR)
if os.path.basename(os.path.normpath(SK_SCR)) != "oneri_secki":
    raise RuntimeError("KM_SCR oneri_secki olmalı (eski kökler yalnız okunur)")
os.environ["KM_SCR"] = SK_SCR
_SK_UST = os.path.dirname(SK_SCR)

import kucuk_mum_kor_set as KS            # noqa: E402  (yalnız okunur; sayfa çizimi, metin taraması)
import kucuk_mum_yuruyen as YR            # noqa: E402  (yalnız okunur; haftalama)
import kucuk_mum_kesme_denetim as BD      # noqa: E402  (yalnız okunur; kes, bağımsız haftalama)

SK_SURUM = "kucuk_mum_kor_secki 1.0 (2026-12-06)"
SK_ETIKET = "2026-12-06"
SK_DIR = os.path.join(SK_SCR, "secki")
os.makedirs(SK_DIR, exist_ok=True)
SK_PDF = os.path.join(SK_KLASOR, f"KUCUK_MUM_KOR_SECKI_{SK_ETIKET}.pdf")
SK_SAYFA_PDF = os.path.join(SK_DIR, "yalniz_grafik_sayfalari.pdf")     # metin taraması için (kapaksız)
SK_ANAHTAR = os.path.join(SK_DIR, "anahtar_secki.json")
SK_META = os.path.join(SK_DIR, "pdf_meta_secki.json")
SK_GUNLUK = os.path.join(SK_DIR, "komut_gunlugu_secki.json")
SK_BITTI = os.path.join(SK_DIR, "BITTI_SECKI.md")
SK_TOHUM = 20261209
SK_KAYNAK = [   # (küme, kök, anahtar, kos sonucu, fiyat, eski sayfa, etiket) - iş tanımı §2 aynen
    *[("set2", os.path.join(_SK_UST, "oneri_kor2", "kor2"), "anahtar_kor2.json", "kos_sonuc2.pkl", "fiyat_kor2.pkl", n, "KUTU")
      for n in (9, 11, 13, 14, 24, 25)],
    *[("set3", os.path.join(_SK_UST, "oneri_kor3", "kor3"), "anahtar_kor3.json", "kos_sonuc3.pkl", "fiyat_kor3.pkl", n, "KUTU")
      for n in (13, 21, 7, 27)],
    *[("set3", os.path.join(_SK_UST, "oneri_kor3", "kor3"), "anahtar_kor3.json", "kos_sonuc3.pkl", "fiyat_kor3.pkl", n, "KISMEN (sınır)")
      for n in (4, 20)],
]
SK_KAPAK = [   # iş tanımı §4 aynen
    ("Küçük mum: 12 sayfa (6 Aralık 2026)", True),
    ("", False),
    ("Yeni hisseler; ad yok, tarih yok, sonrası yok (grafik karar haftasında kesik).", False),
    ("Kodun son iki denemesinde bulduğu kutuların çoğunu ben de kutu bulmadım; onları göndermedim.", False),
    ("Bu 12 sayfa, o denemelerde benim gözümle \"kutu\" ya da \"kutuya yakın\" dediklerim.", False),
    ("Soru: mavi çerçevedeki bölge senin aradığın kutu mu?  ✓ / ✗  (istersen kendi kutunu çiz).", True),
]
SK_KAPAK_IZIN = {"yil": ["2026"], "ay": ["Aralık"]}   # kapak metnindeki tarih sözcükleri (iş tanımı §4; grafik sayfalarında yok)
SK_YASAK = KS.KS_YASAK + ["arastirma_cikti/oneri/kucuk_mum_kor_set.py", "arastirma_cikti/oneri/kucuk_mum_kor_set2.py",
                          "arastirma_cikti/oneri/kucuk_mum_kor_set3.py", "arastirma_cikti/oneri/kucuk_mum_kor_betim.py"]
SK_HATA: List[str] = []

log_sk = logging.getLogger("kucuk_mum_kor_secki")
if not log_sk.handlers:
    log_sk.setLevel(logging.INFO)
    log_sk.propagate = False
    _fmt_sk = logging.Formatter("%(asctime)s %(levelname)s secki: %(message)s", "%H:%M:%S")
    for _h in (logging.StreamHandler(sys.stderr), logging.FileHandler(os.path.join(SK_DIR, "secki.log"), encoding="utf-8")):
        _h.setFormatter(_fmt_sk)
        log_sk.addHandler(_h)


class SKHata(RuntimeError):
    pass


def _sk_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def _sk_json(yol: str, veri: Any) -> None:
    gec = yol + ".yaziliyor"
    with open(gec, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=str)
    os.replace(gec, yol)


def _sk_gunluk(komut: str, kod: int, not_: str = "") -> None:
    try:
        G = json.load(open(SK_GUNLUK, encoding="utf-8")) if os.path.exists(SK_GUNLUK) else []
    except Exception:
        G = []
    G.append({"komut": komut, "exit": kod, "zaman": pd.Timestamp.now(tz="UTC").isoformat(), "not": not_[:400]})
    _sk_json(SK_GUNLUK, G)


def _sk_git_yasak() -> List[str]:
    r = subprocess.run(["git", "status", "--porcelain", "--"] + SK_YASAK, cwd=SK_KOK, capture_output=True, text=True, timeout=60)
    deg = [x for x in r.stdout.splitlines() if x.strip()]
    r2 = subprocess.run(["git", "status", "--porcelain", "--", "arastirma_cikti/oneri/"], cwd=SK_KOK, capture_output=True, text=True, timeout=60)
    deg += [x for x in r2.stdout.splitlines() if ("_IS_TANIMI_" in x or "_GOZ_" in x or "_KONTROL" in x) and not x.startswith("??")]
    return deg


# ============================================================ 1) kaynak sayfaları + denetim
def sk_kaynak() -> List[Dict[str, Any]]:
    """Her kaynak sayfa için kesik haftalık dizi (çizilecek) + denetim sayıları."""
    onbel: Dict[str, Any] = {}
    out = []
    for kume, kok, anf, kosf, fif, no, et in SK_KAYNAK:
        if kok not in onbel:
            for f in (anf, kosf, fif):
                if not os.path.exists(os.path.join(kok, f)):
                    raise SKHata(f"{kume}: {f} yok")
            K = pd.read_pickle(os.path.join(kok, kosf))
            if _sk_sha(os.path.join(kok, anf)) != K["sonuc"]["anahtar_sha256"]:
                raise SKHata(f"{kume}: anahtar sha256 kos sonucuyla uyuşmuyor")
            A = {int(p["sayfa"]): p for p in json.load(open(os.path.join(kok, anf), encoding="utf-8"))["sayfalar"]}
            onbel[kok] = (A, pd.read_pickle(os.path.join(kok, fif)), K["sonuc"]["anahtar_sha256"])
        A, X, asha = onbel[kok]
        p = A[no]
        g = X["veri"][p["sembol"]]
        T = pd.Timestamp(p["T"]); t = int(p["t"]); L = int(p["L"]); s = int(p["s"])
        # kaynak modülün işleviyle (set 2 / set 3 k*_pdf ile aynı): fiziksel kesik -> yr_haftalik -> son goster_n
        gk = BD.kes(g, T)
        wk = YR.yr_haftalik(gk)
        d = {"fark_ohlcv": 0, "fark_bagimsiz": 0}
        if gk.index.max() > T or wk.index[-1] != T or len(wk) != t + 1:
            raise SKHata(f"{kume} s.{no}: kesik seri T / t ile uyuşmuyor")
        if s != t - L + 1 or str(wk.index[s].date()) != str(pd.Timestamp(p["pencere_bas"]).date()):
            raise SKHata(f"{kume} s.{no}: çerçeve (s, L, pencere_bas) anahtarla uyuşmuyor")
        # tam seri öneki (kesmesiz yr_haftalik) ile bire bir
        wf = YR.yr_haftalik(g).iloc[:t + 1]
        kol = ["Open", "High", "Low", "Close", "Volume"]
        if not (wf.index.equals(wk.index) and np.array_equal(wf[kol].to_numpy(float), wk[kol].to_numpy(float))):
            d["fark_ohlcv"] += 1
        # bağımsız haftalama ile (OHLC)
        wb = BD.haftalik(BD.gunluk_gecerli(BD.kes(g, T)))
        if not (len(wb) == len(wk) and bool((wb.index == wk.index).all())
                and all(np.allclose(wk[x].to_numpy(float), wb[y].to_numpy(float), rtol=1e-10, atol=0)
                        for x, y in (("Open", "O"), ("High", "H"), ("Low", "L"), ("Close", "C")))):
            d["fark_bagimsiz"] += 1
        ciz = wk.iloc[max(0, len(wk) - KS.KS_E["goster_n"]):].copy()
        if ciz.index[-1] != T:
            raise SKHata(f"{kume} s.{no}: çizilen son hafta T değil")
        out.append({"kume": kume, "eski_sayfa": no, "etiket": et, "sembol": p["sembol"], "pazar": p["pazar"], "kol": p["kol"],
                    "T": str(T.date()), "t": t, "s": s, "L": L, "pencere_bas": str(pd.Timestamp(p["pencere_bas"]).date()),
                    "kaynak_anahtar_sha256": asha, "denetim": d, "_ciz": ciz, "_hafta": len(ciz)})
    return out


# ============================================================ 2) PDF
def sk_kapak(plt: Any) -> Any:
    fig = plt.figure(figsize=KS.KS_E["sayfa_inc"])
    y = 0.86
    for m, kalin in SK_KAPAK:
        fig.text(0.07, y, m, ha="left", va="top", fontsize=13 if kalin else 11, fontweight="bold" if kalin else "normal", wrap=True)
        y -= 0.075
    return fig


def sk_levha(pdf: str, n: int) -> List[str]:
    from PIL import Image
    kl = os.path.join(SK_DIR, "sayfa_png")
    os.makedirs(kl, exist_ok=True)
    for f in os.listdir(kl):
        os.remove(os.path.join(kl, f))
    for f in os.listdir(SK_DIR):
        if f.startswith("secki_levha_") and f.endswith(".png"):
            os.remove(os.path.join(SK_DIR, f))
    dpi = int(round(KS.KS_E["levha_uzun"] / 2 / KS.KS_E["sayfa_inc"][1]))
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", "2", "-png", pdf, os.path.join(kl, "s")], capture_output=True, timeout=600)
    if r.returncode != 0:
        raise SKHata(f"pdftoppm: {r.stderr.decode(errors='ignore')[:300]}")
    S = sorted(os.path.join(kl, f) for f in os.listdir(kl) if f.endswith(".png"))
    if len(S) != n:
        raise SKHata(f"levha: {len(S)} PNG ({n} bekleniyor)")
    out = []
    for i in range(0, n, 4):
        im = [Image.open(x) for x in S[i:i + 4]]
        gw, gh = max(x.width for x in im), max(x.height for x in im)
        lv = Image.new("RGB", (gw * 2, gh * 2), "white")
        for j, x in enumerate(im):
            lv.paste(x, ((j % 2) * gw, (j // 2) * gh))
        yol = os.path.join(SK_DIR, f"secki_levha_{i // 4 + 1:02d}.png")
        lv.save(yol)
        out.append(yol)
    return out


def sk_pdf() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    S = sk_kaynak()
    random.Random(SK_TOHUM).shuffle(S)
    for i, p in enumerate(S):
        p["sayfa"] = i + 1
    fark = {k: sum(p["denetim"][k] for p in S) for k in ("fark_ohlcv", "fark_bagimsiz")}
    if any(fark.values()):
        raise SKHata(f"denetim: çizilen dizi kaynakla aynı değil {fark}")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    md = {"Title": "Seçki", "Author": "", "Subject": "", "Keywords": "", "Creator": "", "Producer": ""}
    gec, gec2 = SK_PDF + ".yaziliyor.pdf", SK_SAYFA_PDF + ".yaziliyor.pdf"
    with PdfPages(gec, metadata=md) as pp, PdfPages(gec2, metadata=md) as pp2:
        f = sk_kapak(plt); pp.savefig(f); plt.close(f)
        for p in S:
            f = KS.ks_sayfa_ciz(plt, p["sayfa"], p["_ciz"], p["L"])
            pp.savefig(f); pp2.savefig(f); plt.close(f)
    os.replace(gec, SK_PDF); os.replace(gec2, SK_SAYFA_PDF)
    npg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", SK_PDF], capture_output=True, text=True).stdout).group(1))
    if npg != len(S) + 1:
        raise SKHata(f"PDF {npg} sayfa ({len(S) + 1} bekleniyor)")
    tar_sayfa = KS.ks_metin_tara(SK_SAYFA_PDF)          # grafik sayfaları: hiçbir bulgu olmamalı
    tar_tum = KS.ks_metin_tara(SK_PDF)                  # kapak dahil: yalnız kapağın izinli tarih sözcükleri
    fazla = {k: [x for x in v if x not in SK_KAPAK_IZIN.get(k, [])] for k, v in tar_tum["_bulgu"].items()}
    tum_temiz = (not tar_tum["_sembol"]) and not any(fazla.values())
    lev = sk_levha(SK_PDF, len(S))
    Aj = {"surum": SK_SURUM, "tohum": SK_TOHUM, "aciklama": "yeni sayfa -> küme, eski sayfa, ana modelin etiketi, kaynak. YALNIZ ana model açar.",
          "sayfalar": [{k: v for k, v in p.items() if not k.startswith("_")} for p in S]}
    _sk_json(SK_ANAHTAR, Aj)
    meta = {"pdf_sayfa": npg, "pdf_mb": round(os.path.getsize(SK_PDF) / 1e6, 2), "pdf_sha256": _sk_sha(SK_PDF), "anahtar_sha256": _sk_sha(SK_ANAHTAR),
            "denetim": {"sayfa": len(S), **fark, "son_hafta_T": len(S), "cerceve_anahtar": len(S),
                        "gosterilen_hafta_min": min(p["_hafta"] for p in S), "gosterilen_hafta_max": max(p["_hafta"] for p in S)},
            "tarama_sayfa": {"temiz": tar_sayfa["temiz"], "sembol": tar_sayfa["sembol_sayi"], "bulgu": tar_sayfa["bulgu_sayi"]},
            "tarama_tum": {"temiz_kapak_izni_ile": tum_temiz, "sembol": tar_tum["sembol_sayi"], "bulgu": tar_tum["bulgu_sayi"],
                           "kapak_izinli": SK_KAPAK_IZIN},
            "levha": [os.path.basename(x) for x in lev], "kume_sayi": {k: sum(1 for p in S if p["kume"] == k) for k in ("set2", "set3")},
            "zaman": pd.Timestamp.now(tz="UTC").isoformat()}
    _sk_json(SK_META, meta)
    if not tar_sayfa["temiz"] or not tum_temiz:
        raise SKHata(f"PDF metin taraması TEMİZ DEĞİL: sayfa {tar_sayfa['bulgu_sayi']} / tüm fazla {fazla}")
    yasak = _sk_git_yasak()
    if yasak:
        raise SKHata(f"yasak dosyalar değişmiş: {yasak}")
    log_sk.info("pdf: %d sayfa, %.2f MB, levha %d; denetim %s", npg, meta["pdf_mb"], len(lev), meta["denetim"])
    return meta


def sk_bitti() -> str:
    G = json.load(open(SK_GUNLUK, encoding="utf-8")) if os.path.exists(SK_GUNLUK) else []
    M = json.load(open(SK_META, encoding="utf-8")) if os.path.exists(SK_META) else None
    s = [f"# BITTI_SECKI ({SK_SURUM})", "",
         "Yalnız gösterim (iş tanımı KUCUK_MUM_KOR_SECKI_IS_TANIMI_2026-12-06.md, cd0115e): yeni kutu arama, eşik, getiri / sonrası yok.", ""]
    if M:
        d = M["denetim"]
        s += ["## Çıktı", "",
              f"- arastirma_cikti/oneri/KUCUK_MUM_KOR_SECKI_{SK_ETIKET}.pdf: {M['pdf_sayfa']} sayfa (kapak + {M['pdf_sayfa'] - 1}), {M['pdf_mb']} MB; "
              f"sha256 `{M['pdf_sha256']}`.",
              f"- Kaynak: set 2'den {M['kume_sayi']['set2']}, set 3'ten {M['kume_sayi']['set3']} sayfa; tohum {SK_TOHUM} ile karıştırıldı, 1..12 numaralandı.",
              f"- Levhalar: KM_SCR/secki/{', '.join(M['levha'])} (dörder sayfa).",
              f"- Anahtar (eşleme yalnız burada): KM_SCR/secki/anahtar_secki.json (sha256 `{M['anahtar_sha256']}`).", "",
              "## Denetim", "",
              f"- {d['sayfa']} sayfa: çizilen haftalık OHLCV = kaynak (kesmesiz tam seri öneki) fark {d['fark_ohlcv']}; bağımsız haftalama "
              f"(kucuk_mum_kesme_denetim) OHLC fark {d['fark_bagimsiz']}; son çizilen hafta = T: {d['son_hafta_T']} / {d['sayfa']}; çerçeve "
              f"(s = t - L + 1, pencere_bas) anahtarla aynı: {d['cerceve_anahtar']} / {d['sayfa']}; gösterilen hafta {d['gosterilen_hafta_min']} .. "
              f"{d['gosterilen_hafta_max']}.",
              "- Kaynak anahtarların sha256'sı kaynak kos sonuçlarıyla aynı (set 2, set 3).",
              f"- Metin taraması (grafik sayfaları, kapaksız): sembol {M['tarama_sayfa']['sembol']}, "
              + ", ".join(f"{k} {v}" for k, v in M["tarama_sayfa"]["bulgu"].items()) + f": {'TEMİZ' if M['tarama_sayfa']['temiz'] else 'TEMİZ DEĞİL'}.",
              f"- Metin taraması (kapak dahil): sembol {M['tarama_tum']['sembol']}, " + ", ".join(f"{k} {v}" for k, v in M["tarama_tum"]["bulgu"].items())
              + "; bulunan tarih sözcükleri yalnız kapağın iş tanımı §4'teki başlığından ('6 Aralık 2026'): "
              + ("TEMİZ (kapak izniyle)." if M["tarama_tum"]["temiz_kapak_izni_ile"] else "TEMİZ DEĞİL."), ""]
    s += ["## KONTROL LİSTESİ", "", "| Kod | Madde | Yanıt | Kanıt |", "|---|---|---|---|",
          "| K1 | kontrol grubu | UYGULANMAZ | Gösterim; kontrol kolu yok (iş tanımı §1: dedektör onay seti değil) |",
          "| K2 | geleceğe bakma | EVET | Her sayfa karar haftası T'de fiziksel kesik veriden; son çizilen hafta = T 12 / 12 |",
          "| K3 | geçerli bar | EVET | Haftalık bar yalnız geçerli günlerden (yr_haftalik; bağımsız haftalamayla fark 0) |",
          "| K4 | tekilleştirme | EVET | 12 ayrı kaynak sayfa (set 2: 6, set 3: 6) |",
          "| K5 | giriş fiyatı | UYGULANMAZ | Getiri yok |",
          "| K6 | veri birimi | EVET | Kaynakla aynı tek kip düzeltilmiş fiyat; sayfa fiyatı son hafta kapanışı = 100 |",
          "| K7 | hayatta kalma | UYGULANMAZ | Ölçüm yok |",
          "| K8 | örneklem ve dönem | EVET | 12 sayfa; sonuç iş tanımı §1'deki önceden yazılı iki okumayla okunur; 'bulgu' denmez |",
          "| K9 | ön kayıt | EVET | İş tanımı commit'li (cd0115e) koşudan önce; tohum 20261209 sabit |",
          "| K10 | ayrıştırma | EVET | Kaynak anahtar sha256 = kos sonucu; sayfa numarası / T / s / L anahtardan, kesik veriyle denetlendi |",
          "| K11 | yeniden üretim | EVET | Çizilen dizi tam seri öneki ve bağımsız haftalamayla yeniden üretildi (fark 0) |",
          "| K12 | ifade | EVET | Kapak iş tanımı §4 aynen; PDF ve raporda eşleme yok |",
          "| K13 | süreç | EVET | Çakışma kapısı dosyada; yasak dosyalar değişmedi (git status); eski köklere yazılmadı; ağ isteği yok; commit / push yok |",
          "| K14 | boyut (gerçek para) | UYGULANMAZ | Öneri yok |", "",
          "## HATA", ""] + ([f"- {h}" for h in SK_HATA] or ["- Yok."])
    s += ["", "## Not", "",
          "- İş tanımı §3 'PDF metninde tarih yok' der, §4 kapak başlığı ise '(6 Aralık 2026)' içerir. Kapak §4'e göre aynen yazıldı; tarih "
          "sözcükleri ('2026', 'Aralık') yalnız kapakta ve hazırlanma tarihidir (grafik tarihi değil). Grafik sayfaları ayrıca kapaksız taranır "
          "ve TEMİZ olmalıdır.",
          "- kucuk_mum_kor_set içe aktarılırken kendi günlük klasörünü KM_SCR altında açar (KM_SCR/kor; yalnız günlük)."]
    s += ["", "## Komutlar ve EXIT", ""] + [f"- {g['zaman'][:19]} `{g['komut']}` EXIT {g['exit']}" + (f" ({g['not']})" if g.get("not") else "") for g in G]
    metin = "\n".join(s) + "\n"
    with open(SK_BITTI, "w", encoding="utf-8") as f:
        f.write(metin)
    return metin


# ============================================================ çakışma kapısı + ana
def _cakisma_kontrol_sk(_once=_CK_ONCE_SK, _dosya="kucuk_mum_kor_secki.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_SK", {})
    atla = ("_CK_ONCE_SK", "_CK_KAYIT_SK", "_cakisma_kontrol_sk", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "re", "random", "hashlib", "subprocess", "logging", "argparse", "traceback",
           "annotations", "Any", "Dict", "List", "KS", "YR", "BD", "_p", "_h")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_sk()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description=SK_SURUM)
    ap.add_argument("komut", choices=["pdf"])
    a = ap.parse_args()
    try:
        sk_pdf()
        _sk_gunluk(a.komut, 0)
        sk_bitti()
    except Exception as ex:
        log_sk.error("%s: %s\n%s", a.komut, ex, traceback.format_exc())
        try:
            _sk_gunluk(a.komut, 1, str(ex))
            sk_bitti()
        except Exception:
            pass
        sys.exit(1)
