"""BK aile F10 — KISA YAPI (sinyal öncesi 20-120 barın mum ve bant yapısı). İş tanımı: arastirma_cikti/buyuk_kazanan/BK_AILE_IS_TANIMI.md.

Bütün tanımlar MEKANİK TANIMDIR (Cemal'in görsel onayı yok). Kaynak yalnız veri['O'|'H'|'L'|'C'|'V'] matrislerinin t_i satırı ve öncesi.
Geçerli bar (K3): O, H, L, C, V beşi de sonlu (paket geçersiz barı NaN yapar). Her olayda pencere = t_i'ye kadarki son 400 matris satırından
GEÇERLİ barlar (NaN satırlar atılır, sıra korunur); 'son N bar' = son N geçerli bar. t_i barının kendisi geçersizse olayın bütün özellikleri NaN.

Komutlar (sıra değişmez):
  python aile/F10_yapi.py onliste      ön liste (bir kez; değiştirilemez)
  python aile/F10_yapi.py ozellik      ozellik(tam) + gelecek testi (3 kesik) + /root/.kasa/ham/bk/ozellik/F10.pkl
  python aile/F10_yapi.py denetim      dolu pay (K1 / K2), yüzdelikler, 3 rastgele olayda bağımsız yeniden hesap (sonuca bakmaz)
  python aile/F10_yapi.py degerlendir  her özellik bk_degerlendir (yalnız bir kez) -> aile/F10_sonuc.json + aile/F10_rapor.md
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit. Ağ isteği yok.
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time

import numpy as np
import pandas as pd

_BKD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _BKD)
import bk_ortak as BK  # noqa: E402

AILE = "F10"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_F10: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False

PENCERE = 400          # t_i dahil geriye bakılan matris satırı (geçerli bar 250+ yetsin diye)
_MT = "mekanik tanım; son N = son N geçerli bar (t dahil)"

ONLISTE = [
    {"ad": "bb_genislik", "formul": "Bollinger(20, 2 std, ddof 0) bant genişliği = 4 x std20(C) / sma20(C), t barında; >= 20 geçerli bar; " + _MT,
     "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Bollinger sıkışması / VCP (BK_WEB_UYGULAYICI H9; F10 kapsamı): dar bant büyük hareketten önce gelir"},
    {"ad": "bb_gen_yuzdelik", "formul": "t barındaki bant genişliğinin kendi son 120 değeri (t dahil) içindeki payı = ortalama(w_k <= w_t), "
     "k = son 120 geçerli bar; >= 139 geçerli bar; " + _MT, "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "hipotez": "daralma hissenin kendi normaline göre (H9 'ATR / 60 gün ATR düşük' göreli sürümü)"},
    {"ad": "pct_b", "formul": "%B = (C_t - alt bant) / (üst bant - alt bant), Bollinger(20, 2); " + _MT, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "bant üstü kapanış güç (momentum) mu, aşırı uzama (dönüş) mu: kaynaklar çelişir -> iki yön"},
    {"ad": "ust_bant_ustu_10", "formul": "son 10 barda C_k > üst bant_k olan bar sayısı (0-10); >= 29 geçerli bar; " + _MT, "yon": "yuksek",
     "duzey": "hisse", "tur": "surekli", "hipotez": "bandı yukarı 'yürüyen' hisse (Bollinger band walk) güçlü trend başlangıcı"},
    {"ad": "kirilim20_bugun", "formul": "C_t > max(C_{t-20..t-1}) (önceki 20 kapanışın en yükseği) ise 1, değilse 0; >= 21 geçerli bar; " + _MT,
     "yon": "yuksek", "duzey": "hisse", "tur": "ikili", "hipotez": "20 günlük kırılım (Donchian / O'Neil pivot) büyük hareketin başlangıcı"},
    {"ad": "kirilim20_son5", "formul": "son 5 barın (t dahil) herhangi birinde C_k > önceki 20 kapanışın en yükseği ise 1; >= 25 geçerli bar; " + _MT,
     "yon": "yuksek", "duzey": "hisse", "tur": "ikili", "hipotez": "taze kırılım (sinyal günü tam kırılım olmasa da)"},
    {"ad": "kirilim_yasi", "formul": "son 20 gün kapanış kırılımından bu yana geçen bar (0 = t); son 121 barda (t, t-1, ..., t-120) kırılım yoksa 121; "
     ">= 141 geçerli bar; " + _MT, "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "hipotez": "kırılım ne kadar tazeyse hareketin başı o kadar yakın (yaşlı kırılım = uzamış trend)"},
    {"ad": "daralma_kirilim", "formul": "1 = (C_t > önceki 20 kapanışın en yükseği) VE (t-1 barındaki bant genişliği, t-1'de biten son 120 genişlik "
     "içinde payı ortalama(w_k <= w_{t-1}) <= 0,20, yani en dar beşte bir); >= 141 geçerli bar; " + _MT, "yon": "yuksek", "duzey": "hisse",
     "tur": "ikili", "hipotez": "sıkışma + kırılım (H9; Cemal'in çöl kırılımı; projede 15 mumda ayrışmadı, burada soru 60 günde büyük kazanan)"},
    {"ad": "taban_uzunluk", "formul": "en büyük N (20..120): son N kapanışta (max - min) / min <= 0,15; N = 20 bile tutmazsa 0; >= 120 geçerli bar; " + _MT,
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "uzun taban (O'Neil base; Cemal'in aylarca süren dip sıkışması) büyük hareketin yakıtı"},
    {"ad": "taban_derinlik", "formul": "son 60 kapanışta (max - min) / max (tabanın / düzeltmenin derinliği); >= 60 geçerli bar; " + _MT,
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "O'Neil: sığ taban (%12-33) güçlü; derin taban da dipten dönüş olabilir -> iki yön"},
    {"ad": "taban_yeri", "formul": "(son 20 kapanış ortalaması - min L son 250) / (max H son 250 - min L son 250); 0 = 250 günün dibi, 1 = tepesi; "
     ">= 250 geçerli bar; " + _MT, "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Cemal: çöl dipte olur, tepede sıkışma dağıtımdır; momentum kaynakları ise tepede tabanı över -> iki yön"},
    {"ad": "mum_boyu_oran", "formul": "ortalama((H-L)/C) son 10 bar / ortalama((H-L)/C) önceki 50 bar (t-59..t-10); >= 60 geçerli bar; " + _MT,
     "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "hipotez": "küçük mum (Cemal: mum boyu H-L, fitil dahil) ve H9 'son 10 gün (H-L)/C düşük' -> daralma"},
    {"ad": "govde_boy_10", "formul": "ortalama(|C-O| / (H-L)) son 10 bar; >= 10 geçerli bar; " + _MT, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "küçük gövde = kararsızlık / birikim; büyük gövde = yönlü baskı; yön bilinmiyor -> iki"},
    {"ad": "alt_fitil_10", "formul": "ortalama((min(O,C) - L) / (H-L)) son 10 bar; >= 10 geçerli bar; " + _MT, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "Cemal (17 Kas): alt fitili az mumlar + dip savunması = yukarı; klasik okuma: uzun alt fitil = alıcı savunması -> iki"},
    {"ad": "alt_fitil_20", "formul": "ortalama((min(O,C) - L) / (H-L)) son 20 bar; >= 20 geçerli bar; " + _MT, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "alt_fitil_10 ile aynı, 20 bar"},
    {"ad": "ust_fitil_10", "formul": "ortalama((H - max(O,C)) / (H-L)) son 10 bar; >= 10 geçerli bar; " + _MT, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "uzun üst fitil = satıcı baskısı (aşağı) ya da Cemal'in mum parmak izi denemesindeki üst fitil (yukarı) -> iki"},
    {"ad": "ust_fitil_20", "formul": "ortalama((H - max(O,C)) / (H-L)) son 20 bar; >= 20 geçerli bar; " + _MT, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "ust_fitil_10 ile aynı, 20 bar"},
    {"ad": "dip_savunma_20", "formul": "m = min(L son 20 bar); son 20 barda L_k <= 1,03 x m VE C_k >= L_k + 0,5 x (H_k - L_k) (dibe %3'ten yakın gelip "
     "mumun üst yarısında kapanan) bar sayısı (0-20); >= 20 geçerli bar; " + _MT, "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Cemal: dip savunulur (dip savunması = yön yukarı)"},
    {"ad": "ardisik_yukselen", "formul": "t'de biten ardışık C_k > C_{k-1} bar sayısı (0 = t'de düşüş / eşit); >= 21 geçerli bar (en çok 20 sayılır); " + _MT,
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "ardışık yükseliş = sürekli talep (H8 bilgi sürekliliği kısa ufuk)"},
    {"ad": "bosluk_yukari_5", "formul": "son 5 barda (t dahil) L_k > H_{k-1} (önceki geçerli barın tepesinin üstünde açılıp kalan, yukarı boşluk) varsa 1; "
     ">= 6 geçerli bar; " + _MT, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "kopuş boşluğu (breakaway gap) yeni bilgi / kurumsal talep; büyük hareket başlangıcı"},
    {"ad": "cep_pivotu", "formul": "1 = C_t > C_{t-1} VE V_t > max(V_k: k = t-10..t-1, C_k < C_{k-1}) (son 10 günde düşen gün yoksa max = 0); "
     ">= 12 geçerli bar; " + _MT, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "Morales / Kacher 'pocket pivot' vekili: yükselen gün hacmi son 10 günün en büyük düşen gün hacmini aşar = kurumsal alım"},
    {"ad": "raf_sma20", "formul": "1 = C_t > sma20_t VE sma20_t > sma20_{t-10} (yükselen ortalama) VE (max H son 10 - min L son 10) / min L son 10 < 0,10; "
     ">= 30 geçerli bar; " + _MT, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "Cemal'in çöl evre 2: kırılım sonrası yükselen SMA üstünde oturan dar raf"},
    {"ad": "vcp_daralma", "formul": "r_i = (max H - min L) / min L üç ardışık 20 barlık pencerede (t-59..t-40, t-39..t-20, t-19..t); 1 = r1 > r2 > r3; "
     ">= 60 geçerli bar; " + _MT, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "Minervini VCP vekili (H9): ardışık düzeltmeler küçülür, arz kurur"},
    {"ad": "bilgi_surekliligi", "formul": "ID = işaret(C_t / C_{t-60} - 1) x (son 60 günlük getiride negatif gün payı - pozitif gün payı); "
     ">= 61 geçerli bar; " + _MT, "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "hipotez": "Da, Gurun, Warachka (BK_WEB_AKADEMIK H8): sürekli (düşük ID) bilgiyle gelen hareket sürer; ani sıçramalı hareket sürmez"},
]
ADLAR = [o["ad"] for o in ONLISTE]


# ================================================================ ÖZELLİK
def _roll(x: np.ndarray, w: int):
    """Sonu k'da biten w'lik pencerenin ortalaması ve std'si (ddof 0); k < w-1 NaN."""
    n = len(x); m = np.full(n, np.nan); s = np.full(n, np.nan)
    if n < w:
        return m, s
    cs = np.concatenate([[0.0], np.cumsum(x)]); cs2 = np.concatenate([[0.0], np.cumsum(x * x)])
    mm = (cs[w:] - cs[:-w]) / w; vv = (cs2[w:] - cs2[:-w]) / w - mm * mm
    m[w - 1:] = mm; s[w - 1:] = np.sqrt(np.maximum(vv, 0.0))
    return m, s


def _kirilim(c: np.ndarray) -> np.ndarray:
    """brk[k] = c[k] > max(c[k-20..k-1]); k < 20 False."""
    n = len(c); b = np.zeros(n, bool)
    if n > 20:
        from numpy.lib.stride_tricks import sliding_window_view
        mx = sliding_window_view(c[:-1], 20).max(axis=1)   # mx[i] = max(c[i..i+19]) -> karşılaştırılan k = i + 20
        b[20:] = c[20:] > mx
    return b


def _olay_ozellik(o, h, l, c, v) -> dict:
    n = len(c); r = {a: np.nan for a in ADLAR}
    if n < 1:
        return r
    rng_ = h - l
    sma, sd = _roll(c, 20)
    w = 4.0 * sd / sma
    up = sma + 2 * sd; lo = sma - 2 * sd
    if n >= 20:
        r["bb_genislik"] = w[-1]
        r["pct_b"] = (c[-1] - lo[-1]) / (up[-1] - lo[-1]) if up[-1] > lo[-1] else np.nan
    if n >= 139:
        r["bb_gen_yuzdelik"] = float(np.mean(w[-120:] <= w[-1]))
    if n >= 29:
        r["ust_bant_ustu_10"] = float(np.sum(c[-10:] > up[-10:]))
    brk = _kirilim(c)
    if n >= 21:
        r["kirilim20_bugun"] = float(brk[-1])
        # ardışık yükselen (en çok 20)
        d = np.diff(c[-21:]) > 0
        k = 0
        for x in d[::-1]:
            if not x:
                break
            k += 1
        r["ardisik_yukselen"] = float(k)
    if n >= 25:
        r["kirilim20_son5"] = float(brk[-5:].any())
    if n >= 141:
        idx = np.where(brk[-121:][::-1])[0]
        r["kirilim_yasi"] = float(idx[0]) if len(idx) else 121.0
        pay_onceki = float(np.mean(w[-121:-1] <= w[-2]))
        r["daralma_kirilim"] = float(bool(brk[-1]) and pay_onceki <= 0.20)
    if n >= 120:
        cr = c[::-1][:120]
        mx = np.maximum.accumulate(cr); mn = np.minimum.accumulate(cr)
        ok = (mx - mn) / mn <= 0.15           # ok[N-1]: son N kapanış
        Ns = np.arange(1, 121)
        gec = ok & (Ns >= 20)
        r["taban_uzunluk"] = float(Ns[gec].max()) if gec.any() else 0.0
    if n >= 60:
        c60 = c[-60:]
        r["taban_derinlik"] = float((c60.max() - c60.min()) / c60.max())
        mb = rng_ / c
        r["mum_boyu_oran"] = float(mb[-10:].mean() / mb[-60:-10].mean())
        rr = [(h[a:b].max() - l[a:b].min()) / l[a:b].min() for a, b in ((n - 60, n - 40), (n - 40, n - 20), (n - 20, n))]
        r["vcp_daralma"] = float(rr[0] > rr[1] > rr[2])
    if n >= 250:
        lmin = l[-250:].min(); hmax = h[-250:].max()
        r["taban_yeri"] = float((c[-20:].mean() - lmin) / (hmax - lmin)) if hmax > lmin else np.nan
    if n >= 10:
        r["govde_boy_10"] = float((np.abs(c - o)[-10:] / rng_[-10:]).mean())
        r["alt_fitil_10"] = float(((np.minimum(o, c) - l)[-10:] / rng_[-10:]).mean())
        r["ust_fitil_10"] = float(((h - np.maximum(o, c))[-10:] / rng_[-10:]).mean())
    if n >= 20:
        r["alt_fitil_20"] = float(((np.minimum(o, c) - l)[-20:] / rng_[-20:]).mean())
        r["ust_fitil_20"] = float(((h - np.maximum(o, c))[-20:] / rng_[-20:]).mean())
        m = l[-20:].min()
        r["dip_savunma_20"] = float(np.sum((l[-20:] <= 1.03 * m) & (c[-20:] >= l[-20:] + 0.5 * rng_[-20:])))
    if n >= 6:
        r["bosluk_yukari_5"] = float(np.any(l[-5:] > h[-6:-1]))
    if n >= 12:
        ck = c[-12:]                          # c_{t-11..t}
        dus = ck[1:-1] < ck[:-2]              # k = t-10..t-1: c_k < c_{k-1}
        vk = v[-11:-1]                        # V_{t-10..t-1}
        mxv = float(vk[dus].max()) if dus.any() else 0.0
        r["cep_pivotu"] = float(c[-1] > c[-2] and v[-1] > mxv)
    if n >= 30:
        r["raf_sma20"] = float(c[-1] > sma[-1] and sma[-1] > sma[-11]
                               and (h[-10:].max() - l[-10:].min()) / l[-10:].min() < 0.10)
    if n >= 61:
        lr = np.diff(np.log(c[-61:]))
        r["bilgi_surekliligi"] = float(np.sign(c[-1] / c[-61] - 1) * (np.mean(lr < 0) - np.mean(lr > 0)))
    return r


def _pencere(veri: dict, t: int, j: int):
    """t_i dahil son PENCERE satırdan geçerli barlar (O,H,L,C,V sonlu, H>L, V>0). t barı geçersizse None."""
    a = max(0, t - PENCERE + 1)
    M = [np.asarray(veri[k][a:t + 1, j], dtype=np.float64) for k in ("O", "H", "L", "C", "V")]
    o, h, l, c, v = M
    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(l) & np.isfinite(c) & np.isfinite(v) & (h > l) & (v > 0) & (c > 0) & (l > 0)
    if not ok[-1]:
        return None
    return o[ok], h[ok], l[ok], c[ok], v[ok]


def ozellik(veri: dict) -> pd.DataFrame:
    """Yalnız veri sözlüğü; olayın t_i satırından sonraki hiçbir satır okunmaz (dilim a:t+1)."""
    O = veri["olaylar"]; t0 = time.time()
    rows = []
    for oid, t, j in zip(O.index, O.t_i.to_numpy(int), O.j.to_numpy(int)):
        p = _pencere(veri, int(t), int(j))
        rows.append(_olay_ozellik(*p) if p is not None else {a: np.nan for a in ADLAR})
    F = pd.DataFrame(rows, index=O.index, columns=ADLAR).astype(float)
    F = F.replace([np.inf, -np.inf], np.nan)
    log.info("ozellik: %d olay, %.1f sn", len(F), time.time() - t0)
    return F


# ================================================================ AŞAMALAR
def _ozellik_yol() -> str:
    return os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl")


def asama_onliste() -> dict:
    yol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol):
        L = BK.bk_onliste_oku(AILE); log.info("ön liste zaten var (sha %s)", L["sha"][:12]); return L
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def asama_ozellik() -> dict:
    BK.bk_onliste_oku(AILE)
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    if G["red"]:
        log.warning("gelecek testi reddetti: %s", G["red"])
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(_ozellik_yol())
    log.info("gelecek testi: geçti %d, red %d", len(G["gecti"]), len(G["red"]))
    return {"gecti": G["gecti"], "red": G["red"], "kesikler": G["kesikler"], "olay_kesik": G["olay_kesik"]}


def asama_denetim(tohum: int = 1010) -> dict:
    """Sonuca bakmadan: dolu pay (K1, K2, kontrol), yüzdelikler, 3 rastgele olayda bağımsız hesap (ayrı kod: pandas rolling)."""
    V = BK.bk_veri_yukle(); F = pd.read_pickle(_ozellik_yol()); O = V["olaylar"]
    out = {"dolu": {}, "yuzdelik": {}, "elle": []}
    for a in ADLAR:
        x = F[a]
        out["dolu"][a] = {h: float(x[(O.tur == "ruzgar") & (O.hucre == h)].notna().mean()) for h in ("K1", "K2")}
        out["dolu"][a]["kontrol"] = float(x[O.tur == "kontrol"].notna().mean())
        out["yuzdelik"][a] = [float(v) for v in np.nanpercentile(x.to_numpy(), [1, 25, 50, 75, 99])] + [int(x.nunique())]
    rng = np.random.default_rng(tohum)
    for oid in rng.choice(O.index[O.tur == "ruzgar"].to_numpy(), 3, replace=False):
        out["elle"].append(_elle(V, oid, F.loc[oid]))
    return out


def _elle(V: dict, oid: str, f: pd.Series) -> dict:
    """Bağımsız yeniden hesap (pandas; ana koddan ayrı yazım) — 8 özellik."""
    e = V["olaylar"].loc[oid]; t, j = int(e.t_i), int(e.j)
    d = pd.DataFrame({k: np.asarray(V[k][max(0, t - PENCERE + 1):t + 1, j], float) for k in ("O", "H", "L", "C", "V")})
    d = d[(d.notna().all(axis=1)) & (d.H > d.L) & (d.V > 0)].reset_index(drop=True)
    C = d.C; ma = C.rolling(20).mean(); sd = C.rolling(20).std(ddof=0)
    bw = 4 * sd / ma; ust = ma + 2 * sd
    kir = C > C.shift(1).rolling(20).max()
    g = {}
    g["bb_genislik"] = bw.iloc[-1]
    g["pct_b"] = (C.iloc[-1] - (ma.iloc[-1] - 2 * sd.iloc[-1])) / (4 * sd.iloc[-1])
    g["bb_gen_yuzdelik"] = (bw.tail(120) <= bw.iloc[-1]).mean() if len(d) >= 139 else np.nan
    g["ust_bant_ustu_10"] = float((C.tail(10) > ust.tail(10)).sum())
    g["kirilim20_bugun"] = float(kir.iloc[-1])
    taban = 0
    for N in range(20, 121):
        s = C.tail(N)
        if len(d) >= 120 and (s.max() - s.min()) / s.min() <= 0.15:
            taban = N
    g["taban_uzunluk"] = float(taban) if len(d) >= 120 else np.nan
    mb = (d.H - d.L) / d.C
    g["mum_boyu_oran"] = mb.tail(10).mean() / mb.iloc[-60:-10].mean()
    g["alt_fitil_20"] = ((d[["O", "C"]].min(axis=1) - d.L) / (d.H - d.L)).tail(20).mean()
    son = {}
    for k, v in g.items():
        a = float(f[k]); b = float(v)
        son[k] = {"kod": a, "elle": b, "esit": bool((np.isnan(a) and np.isnan(b)) or abs(a - b) <= 1e-9 * max(1, abs(a)))}
    return {"olay": oid, "sonuc": son}


def asama_degerlendir() -> dict:
    L = BK.bk_onliste_oku(AILE)
    V = BK.bk_veri_yukle()
    F = pd.read_pickle(_ozellik_yol())
    G = {"gecti": [], "red": {}}
    for a in ADLAR:
        k = BK._bk_gelecek_kaydi(AILE, a)
        if k is not None and k["deger_sha"].get(a) == BK.bk_deger_sha(F[a]):
            G["gecti"].append(a)
        else:
            G["red"][a] = ["GELECEĞE BAKIYOR ya da değer gelecek testindekinden farklı"]
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": G, "ozellik": {}, "tam": {}}
    for o in L["liste"]:
        if o["ad"] not in G["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"]} for t in R["testler"]]
        sonuc["tam"][o["ad"]] = [{"yon": t["yon"], "ruzgar": t["ruzgar"], "kontrol": t["kontrol"], "S": t["S"]} for t in R["testler"]]
        log.info("değerlendirildi: %s", o["ad"])
    os.makedirs(BK.BK_AYAR["yol"]["aile"], exist_ok=True)
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if kom == "onliste":
            print(json.dumps(asama_onliste(), ensure_ascii=False)[:800])
        elif kom == "ozellik":
            print(json.dumps(asama_ozellik(), ensure_ascii=False, indent=1, default=str))
        elif kom == "denetim":
            print(json.dumps(asama_denetim(), ensure_ascii=False, indent=1, default=str))
        elif kom == "degerlendir":
            s = asama_degerlendir(); print(json.dumps({k: s[k] for k in ("aile", "onliste_sha", "gelecek")}, ensure_ascii=False, default=str))
        else:
            print(__doc__)
    except Exception:
        log.exception("F10 hata (%s)", kom)
        raise
