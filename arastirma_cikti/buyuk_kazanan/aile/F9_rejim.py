"""BK aile F9 — PİYASA REJİMİ VE OLAY KÜMESİ (aile/F9_rejim.py; 3 Aralık 2026). Şablon: bk_aile_sablon.py. Ön kayıt: BK_ON_KAYIT.md §5-§7.

Özelliklerin hepsi ZAMAN düzeyindedir: aynı gün (t) bütün olaylarda aynıdır. Etkin örneklem ay sayısıdır (keşifte 109 ay), olay sayısı değil.
§5 ölçüsü aynı takvim ayındaki olaylar içinde sıraya dayandığı için özellikler GÜNLÜK çözünürlükte kurulur (ay içinde günden güne değişir);
ay içinde hiç değişmeyen özellik (yılın ayı, Ocak ikilisi) DEĞERLENDİRİLMEZ ('ölçü uygun değil'); onlar için yalnız betimleyici tablo
(ay başına P(BK) ile ayın özellik ortalaması arasındaki Spearman sıra korelasyonu, ay sayısıyla) verilir.

Her özellik bir günlük seri X[t] (veri['tarih'] satırları) olarak, yalnız t ve öncesindeki matris satırlarından / yayin <= t yan satırlarından
kurulur; olay değeri X[t_i]. Kaynaklar: veri['C'] (geçerli bar dışı NaN), veri['ruzgar'] / veri['ruz'], veri['evren'] (evren_bas_i),
veri['sektor'] (endustri = alt sektör), veri['yan']['k36_surucu'] (^TNX, CL=F; DXY seride YOK -> dolar özelliği kurulamadı).
olaylar tablosu özellikte KULLANILMAZ (olay seçimi r60'ın ölçülebilmesine bağlı: geleceği taşır); olay kümesi vekili rüzgâr panelinden.

Komutlar:  python aile/F9_rejim.py denetim   (özellik denetimi; sonuç sütunu okunmaz)
           python aile/F9_rejim.py kos       (ön liste -> gelecek testi -> değerlendirme, YALNIZ BİR KEZ -> sonuç json + pkl)
           python aile/F9_rejim.py betim     (betimleyici aylık tablo; değerlendirmeden sonra)
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit. Ağ isteği yok.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from typing import Any, Dict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bk_ortak as BK  # noqa: E402

AILE = "F9"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s F9: %(message)s", "%H:%M:%S"))
    log.addHandler(_h); log.setLevel(logging.INFO); log.propagate = False

YILLIK = np.sqrt(252.0)
FFILL = 5            # geçmiş fiyat için en çok 5 satır geriye taşıma (gecikmeli kapanış)
AY_SABIT = ["yil_ay", "ocak"]   # ay içinde değişmez -> değerlendirilmez

_PIY = "piyasa = evren ortancası (eşit ağırlık); evren = o gün geçerli kapanışı olan ve evren_bas_i <= t olan hisseler"
ONLISTE = [
    {"ad": "piy_r20", "formul": "evrendeki hisselerin C[t]/C[t-20]-1 ortancası (C[t] geçerli; C[t-20] en çok 5 satır ffill). " + _PIY,
     "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "kısa vade piyasa geri dönüşü / devamı; yön belirsiz (akıl yürütme: zayıf piyasadan sonra toparlanma kuyruğu, H15 ile ilişkili)"},
    {"ad": "piy_r60", "formul": "aynı tanım, 60 satır", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "orta vade piyasa durumu; rüzgâr panelinin piy serisiyle aynı ufuk; yön belirsiz"},
    {"ad": "piy_r250", "formul": "aynı tanım, 250 satır", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "BK_WEB_AKADEMIK H15 (Daniel-Moskowitz): düşüşte geçen yıldan sonra kaybedenler patlar; yön belirsiz"},
    {"ad": "piy_r500", "formul": "aynı tanım, 500 satır (~24 ay; H15'in özgün penceresi)", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "BK_WEB_AKADEMIK H15 özgün tanım (24 ay kümülatif piyasa getirisi); veri 2015-06'da başladığı için 2017-06 öncesi boş"},
    {"ad": "piy_dd250", "formul": "piyasa endeksi I[t] = toplam(günlük ln getiri ortancası); I[t] - max(I[t-249..t]) (ln; <= 0)",
     "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "H15: düşüş sonrası rejimde iki kuyruk da kalınlaşır; derin düşüşten toparlanma büyük kazanan üretir; yön belirsiz"},
    {"ad": "piy_oyn20", "formul": "günlük ln getiri ortancası serisinin son 20 satır std'si x kök 252 (en az 15)", "yon": "iki",
     "duzey": "zaman", "tur": "surekli", "hipotez": "H15: yüksek piyasa oynaklığı panik rejimi bileşeni; yön belirsiz"},
    {"ad": "piy_oyn60", "formul": "aynı, 60 satır (en az 45)", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "H15 (oynaklık bileşeni, Daniel-Moskowitz 'yüksek varyans' daha uzun pencere); yön belirsiz"},
    {"ad": "piy_oyn_deg", "formul": "ln(piy_oyn20 / piy_oyn60)", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "oynaklık artışı (şok başlangıcı) ya da sönmesi (toparlanma); yön belirsiz"},
    {"ad": "gen_sma50", "formul": "evrende C[t] > son 50 satırın geçerli kapanış ortalaması (en az 40 geçerli) olan hisse payı",
     "yon": "iki", "duzey": "zaman", "tur": "surekli", "hipotez": "piyasa genişliği; geniş katılımlı yükseliş ya da dipten dönüş; yön belirsiz"},
    {"ad": "gen_sma200", "formul": "aynı, 200 satır (en az 160 geçerli)", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "uzun vade genişlik (boğa / ayı rejimi vekili); yön belirsiz"},
    {"ad": "gen_zirve250", "formul": "evrende C[t] >= son 250 satırın geçerli kapanış en yükseği (en az 200 geçerli) olan hisse payı",
     "yon": "iki", "duzey": "zaman", "tur": "surekli", "hipotez": "yeni zirve yapan hisse payı (sıcak / geniş boğa piyasası); yön belirsiz"},
    {"ad": "gen_dip250", "formul": "evrende C[t] <= son 250 satırın geçerli kapanış en düşüğü (en az 200 geçerli) olan hisse payı",
     "yon": "iki", "duzey": "zaman", "tur": "surekli", "hipotez": "yeni dip yapan hisse payı (kapitülasyon; H15 panik); yön belirsiz"},
    {"ad": "kesit_std20", "formul": "evrende ln(C[t]/C[t-20]) değerlerinin o gün %1-%99 kırpılmış std'si", "yon": "iki", "duzey": "zaman",
     "tur": "surekli", "hipotez": "kesit dağılımı yüksekken iki kuyruk da kalın (mekanik: sabit +%50 çizgisi); yön belirsiz"},
    {"ad": "panik", "formul": "1 ise piy_r250 < 0 VE piy_oyn60 > piy_oyn60'ın önceki 500 satırlık (t hariç; en az 120) ortancası",
     "yon": "yuksek", "duzey": "zaman", "tur": "ikili",
     "hipotez": "BK_WEB_AKADEMIK H15 (Daniel-Moskowitz panik rejimi): kaybedenler opsiyon gibi yukarı patlar -> BK artar"},
    {"ad": "ruz_pay", "formul": "t günü rüzgâr bayrağı (veri['ruzgar']) olan hisse sayısı / ruz değeri sonlu hisse sayısı",
     "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "aynı gün olay kümesi (olaylar tablosu yerine panel: olay seçimi geleceğe bağlı); kalabalık rüzgâr = yaygın tema mı gürültü mü; yön belirsiz"},
    {"ad": "ruz_yeni20", "formul": "son 20 satırda (t dahil) yeni rüzgâr bayrağı (ruzgar[s] ve değil ruzgar[s-1]) toplamı / t günü ruz sonlu hisse sayısı",
     "yon": "iki", "duzey": "zaman", "tur": "surekli", "hipotez": "son 20 günde olay yoğunluğu (olay kümesi); yön belirsiz"},
    {"ad": "ruz_sektor_n", "formul": "t günü en az bir hissesi rüzgâr bayraklı farklı alt sektör (veri['sektor'].endustri) sayısı",
     "yon": "iki", "duzey": "zaman", "tur": "surekli", "hipotez": "aynı anda rüzgârlı alt sektör sayısı: dar tema (az sektör) mı geniş piyasa mı; yön belirsiz"},
    {"ad": "sicak50", "formul": "evrende C[t]/C[t-60]-1 >= 0,50 olan hisse payı (C[t-60] en çok 5 satır ffill)",
     "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "sıcak piyasa vekili (spekülatif dönem büyük kazanan sıklığını artırır; sonra kayıp da); yön belirsiz"},
    {"ad": "kucuk_buyuk60", "formul": "işlem değeri üçlükleri (C*V ortancası, satır t-120..t-61; en az 30 geçerli) t günü kesitte; "
     "alt üçlüğün C[t]/C[t-60]-1 ortancası - üst üçlüğün ortancası", "yon": "iki", "duzey": "zaman", "tur": "surekli",
     "hipotez": "küçük hisse rejimi (küçük hisse önde iken küçük / oynak rüzgâr hisseleri büyük kazanır); yön belirsiz"},
    {"ad": "faiz_deg60", "formul": "^TNX (k36_surucu, yayin <= t, son değer) X[t] - X[t-60 satır] (yüzde puan)", "yon": "iki",
     "duzey": "zaman", "tur": "surekli", "hipotez": "BK_WEB_UYGULAYICI H22 (Yartseva: faiz artışında multibagger getirisi düşük); yön ikili satırda"},
    {"ad": "faiz_artis60", "formul": "1 ise faiz_deg60 > 0", "yon": "dusuk", "duzey": "zaman", "tur": "ikili",
     "hipotez": "BK_WEB_UYGULAYICI H22: faiz artış dummy'si; UÇ = faiz artmıyor (dusuk) -> BK artar"},
    {"ad": "petrol_deg60", "formul": "CL=F (k36_surucu, yayin <= t) X[t]/X[t-60 satır]-1; X <= 0 ise NaN (Nisan 2020)", "yon": "iki",
     "duzey": "zaman", "tur": "surekli", "hipotez": "emtia rejimi (enerji / maden rüzgârları); yön belirsiz. DXY seride yok: dolar özelliği yerine"},
    {"ad": "yil_ay", "formul": "t'nin takvim ayı (1-12). AY İÇİNDE SABİT: §5 ay içi sıra ölçüsüyle DEĞERLENDİRİLMEZ; yalnız betimleyici",
     "yon": "iki", "duzey": "zaman", "tur": "kategorik", "siniflar": list(range(1, 13)),
     "hipotez": "mevsimsellik (betimleyici; ölçü uygun değil)"},
    {"ad": "ocak", "formul": "1 ise t Ocak'ta. AY İÇİNDE SABİT: DEĞERLENDİRİLMEZ; yalnız betimleyici", "yon": "yuksek", "duzey": "zaman",
     "tur": "ikili", "hipotez": "Ocak etkisi (küçük hisse); betimleyici; ölçü uygun değil"},
]


# ================================================================ YARDIMCI
def _ffill_lim(A: np.ndarray, lim: int) -> np.ndarray:
    return pd.DataFrame(A).ffill(limit=lim).to_numpy()


def _gun_seri(veri: Dict[str, Any]) -> pd.DataFrame:
    """Günlük zaman serileri (index = matris satırı). Her satır yalnız <= o satır bilgisinden."""
    tarih = pd.DatetimeIndex(veri["tarih"]); n = len(tarih)
    C = np.asarray(veri["C"], dtype=np.float64)                     # geçerli bar dışı NaN (mmap dilimden kopya)
    V = np.asarray(veri["V"], dtype=np.float64)
    evb = veri["evren"].sort_values("j").evren_bas_i.to_numpy()
    if len(evb) != C.shape[1]:
        raise BK.BKHata(f"evren uzunluğu {len(evb)} != sembol {C.shape[1]}")
    ev = np.arange(n)[:, None] >= evb[None, :]                      # evrene girmiş
    gec = np.isfinite(C) & (C > 0) & ev                            # o gün kesitte
    Cf = _ffill_lim(np.where(np.isfinite(C) & (C > 0), C, np.nan), FFILL)
    S: Dict[str, np.ndarray] = {}

    def lag(A, k):
        out = np.full_like(A, np.nan); out[k:] = A[:-k]; return out

    with np.errstate(invalid="ignore", divide="ignore"):
        for k in (20, 60, 250, 500):
            R = np.where(gec, C / lag(Cf, k) - 1.0, np.nan)
            R[~np.isfinite(R)] = np.nan
            S[f"piy_r{k}"] = _nanmedian_rows(R, 30)
            if k == 60:
                R60 = R
            if k == 20:
                L20 = np.where(np.isfinite(R) & (R > -1), np.log1p(R), np.nan)
        # günlük piyasa getirisi ve endeks
        g1 = np.where(gec, np.log(C / lag(Cf, 1)), np.nan); g1[~np.isfinite(g1)] = np.nan
        m1 = _nanmedian_rows(g1, 30)
        I = pd.Series(np.where(np.isfinite(m1), m1, 0.0)).cumsum()
        I[~np.isfinite(m1)] = np.nan
        I = I.to_numpy()
        S["piy_dd250"] = I - pd.Series(I).rolling(250, min_periods=200).max().to_numpy()
        ms = pd.Series(m1)
        S["piy_oyn20"] = ms.rolling(20, min_periods=15).std(ddof=1).to_numpy() * YILLIK
        S["piy_oyn60"] = ms.rolling(60, min_periods=45).std(ddof=1).to_numpy() * YILLIK
        S["piy_oyn_deg"] = np.log(S["piy_oyn20"] / S["piy_oyn60"])
        # genişlik
        Cv = np.where(np.isfinite(C) & (C > 0), C, np.nan)
        D = pd.DataFrame(Cv)
        for w, mp, ad in ((50, 40, "gen_sma50"), (200, 160, "gen_sma200")):
            sma = D.rolling(w, min_periods=mp).mean().to_numpy()
            ok = gec & np.isfinite(sma)
            S[ad] = _pay(np.where(ok, C > sma, False), ok, 30)
        mx = D.rolling(250, min_periods=200).max().to_numpy()
        ok = gec & np.isfinite(mx); S["gen_zirve250"] = _pay(np.where(ok, C >= mx, False), ok, 30)
        mn = D.rolling(250, min_periods=200).min().to_numpy()
        ok = gec & np.isfinite(mn); S["gen_dip250"] = _pay(np.where(ok, C <= mn, False), ok, 30)
        del mx, mn
        # kesit dağılımı (kırpılmış std)
        S["kesit_std20"] = _kirp_std_rows(L20, 0.01, 0.99, 30)
        # panik
        o60 = pd.Series(S["piy_oyn60"])
        esik = o60.shift(1).rolling(500, min_periods=120).median().to_numpy()
        pk = (S["piy_r250"] < 0) & (S["piy_oyn60"] > esik)
        S["panik"] = np.where(np.isfinite(S["piy_r250"]) & np.isfinite(S["piy_oyn60"]) & np.isfinite(esik), pk.astype(float), np.nan)
        # rüzgâr kümesi
        RZ = np.asarray(veri["ruzgar"], dtype=bool); RU = np.asarray(veri["ruz"], dtype=np.float64)
        fin = np.isfinite(RU)
        nfin = fin.sum(1).astype(float)
        nrz = (RZ & fin).sum(1).astype(float)
        S["ruz_pay"] = np.where(nfin >= 30, nrz / np.where(nfin > 0, nfin, 1), np.nan)
        yeni = RZ & fin & ~lag_bool(RZ)
        yn = pd.Series(yeni.sum(1).astype(float)).rolling(20, min_periods=20).sum().to_numpy()
        S["ruz_yeni20"] = np.where(nfin >= 30, yn / np.where(nfin > 0, nfin, 1), np.nan)
        endu = _endustri_kod(veri)
        sn = np.full(n, np.nan)
        for t in range(n):
            if nfin[t] < 30:
                continue
            jj = np.where(RZ[t] & fin[t] & (endu >= 0))[0]
            sn[t] = float(len(np.unique(endu[jj])))
        S["ruz_sektor_n"] = sn
        # sıcak piyasa
        ok = np.isfinite(R60)
        S["sicak50"] = _pay(np.where(ok, R60 >= 0.5, False), ok, 30)
        # küçük - büyük (işlem değeri üçlükleri; ölçüm penceresi t-120..t-61)
        DV = pd.DataFrame(np.where(np.isfinite(C) & (C > 0) & np.isfinite(V) & (V > 0), C * V, np.nan))
        dvm = DV.rolling(60, min_periods=30).median().shift(60).to_numpy()
        S["kucuk_buyuk60"] = _kb(R60, dvm)
        del DV, dvm
    # yan seriler (yayin <= t)
    Y = veri["yan"]["k36_surucu"]
    for seri, ad in (("^TNX", "tnx"), ("CL=F", "cl")):
        x = Y[Y.seri == seri][["yayin", "deger"]].dropna().sort_values("yayin")
        x = x.groupby("yayin").deger.last()
        # yayin > t satırı asla girmez: reindex(tarih) t günü ve öncesindeki son değeri taşır (ilk yayından önce NaN)
        X = x.reindex(x.index.union(tarih)).ffill().reindex(tarih).to_numpy(np.float64).copy() if len(x) else np.full(n, np.nan)
        S[ad] = X
    tnx = S.pop("tnx"); cl = S.pop("cl")
    S["faiz_deg60"] = tnx - lag1d(tnx, 60)
    S["faiz_artis60"] = np.where(np.isfinite(S["faiz_deg60"]), (S["faiz_deg60"] > 0).astype(float), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        cl_ = np.where(cl > 0, cl, np.nan)
        S["petrol_deg60"] = cl_ / lag1d(cl_, 60) - 1.0
    S["yil_ay"] = tarih.month.to_numpy().astype(float)
    S["ocak"] = (tarih.month == 1).astype(float)
    return pd.DataFrame(S, index=np.arange(n))


def lag_bool(A: np.ndarray) -> np.ndarray:
    out = np.zeros_like(A); out[1:] = A[:-1]; return out


def lag1d(x: np.ndarray, k: int) -> np.ndarray:
    out = np.full_like(x, np.nan); out[k:] = x[:-k]; return out


def _nanmedian_rows(A: np.ndarray, en_az: int) -> np.ndarray:
    cnt = np.isfinite(A).sum(1)
    out = np.full(A.shape[0], np.nan)
    ok = cnt >= en_az
    if ok.any():
        out[ok] = np.nanmedian(A[ok], axis=1)
    return out


def _pay(b: np.ndarray, ok: np.ndarray, en_az: int) -> np.ndarray:
    n = ok.sum(1).astype(float)
    return np.where(n >= en_az, (b & ok).sum(1) / np.where(n > 0, n, 1), np.nan)


def _kirp_std_rows(A: np.ndarray, a: float, b: float, en_az: int) -> np.ndarray:
    out = np.full(A.shape[0], np.nan)
    for t in range(A.shape[0]):
        x = A[t][np.isfinite(A[t])]
        if len(x) < en_az:
            continue
        lo, hi = np.quantile(x, [a, b])
        out[t] = float(np.std(np.clip(x, lo, hi), ddof=1))
    return out


def _kb(R60: np.ndarray, dvm: np.ndarray) -> np.ndarray:
    out = np.full(R60.shape[0], np.nan)
    for t in range(R60.shape[0]):
        ok = np.isfinite(R60[t]) & np.isfinite(dvm[t])
        if ok.sum() < 90:
            continue
        d = dvm[t][ok]; r = R60[t][ok]
        q1, q2 = np.quantile(d, [1 / 3, 2 / 3])
        out[t] = float(np.median(r[d <= q1]) - np.median(r[d > q2]))
    return out


def _endustri_kod(veri: Dict[str, Any]) -> np.ndarray:
    sk = veri["sektor"]; m = dict(zip(sk.sembol.map(BK.bk_sembol), sk.endustri))
    kod: Dict[str, int] = {}
    out = np.full(len(veri["sembol"]), -1)
    for j, s in enumerate(veri["sembol"]):
        e = m.get(BK.bk_sembol(s))
        if isinstance(e, str) and e:
            out[j] = kod.setdefault(e, len(kod))
    return out


def ozellik(veri: dict) -> pd.DataFrame:
    """Olay değeri = günlük seri[t_i]. t_i satırından sonraki hiçbir satır okunmaz (bütün seriler nedensel)."""
    G = _gun_seri(veri); O = veri["olaylar"]
    ti = O.t_i.to_numpy(int)
    if (ti >= len(G)).any() or (ti < 0).any():
        raise BK.BKHata("t_i matris dışında")
    F = pd.DataFrame({c: G[c].to_numpy()[ti] for c in G.columns}, index=O.index)
    return F[[o["ad"] for o in ONLISTE]]


# ================================================================ DENETİM (sonuç sütunu okunmaz)
def denetim(V: Dict[str, Any] = None, F: pd.DataFrame = None) -> Dict[str, Any]:
    V = V or BK.bk_veri_yukle(); F = F if F is not None else ozellik(V)
    O = V["olaylar"]; out = {}
    ay = BK._bk_ay(O.tarih)
    for c in F.columns:
        x = F[c]
        r = {"dolu_K1": float(x[O.hucre == "K1"].notna().mean()), "dolu_K2": float(x[O.hucre == "K2"].notna().mean()),
             "dolu_ruzgar": float(x[O.tur == "ruzgar"].notna().mean()), "dolu_kontrol": float(x[O.tur == "kontrol"].notna().mean())}
        q = x.dropna().quantile([.01, .25, .5, .75, .99]).to_numpy()
        r["yuzdelik"] = [float(v) for v in q]
        r["sonsuz"] = int(np.isinf(x.to_numpy(float)).sum()); r["tekil_deger"] = int(x.nunique())
        xr = x[O.tur == "ruzgar"]; ar = ay[(O.tur == "ruzgar").to_numpy()]
        d = pd.DataFrame({"x": xr.to_numpy(float), "ay": ar}).dropna()
        tv = d.x.var(); wv = (d.x - d.groupby("ay").x.transform("mean")).var() if len(d) else np.nan
        r["ay_ici_varyans_payi"] = float(wv / tv) if tv and tv > 0 else 0.0
        r["ay_ici_degisen_ay"] = int((d.groupby("ay").x.nunique() > 1).sum()); r["ay"] = int(d.ay.nunique())
        out[c] = r
    return out


def elle_kontrol(V: Dict[str, Any], F: pd.DataFrame, k: int = 3, tohum: int = 9) -> list:
    """Ayrı (döngülü, yavaş) kodla 3 rastgele olayda birkaç özellik yeniden hesap."""
    O = V["olaylar"]; rng = np.random.default_rng(tohum); ids = rng.choice(O.index.to_numpy(), k, replace=False)
    evb = V["evren"].sort_values("j").evren_bas_i.to_numpy(); C = V["C"]; RZ = V["ruzgar"]; RU = V["ruz"]
    sk = dict(zip(V["sektor"].sembol, V["sektor"].endustri)); out = []
    for oid in ids:
        t = int(O.loc[oid, "t_i"]); row = np.asarray(C[t], float)
        r20 = []; r60 = []; s50 = []
        for j in range(len(row)):
            if not (np.isfinite(row[j]) and row[j] > 0 and t >= evb[j]):
                continue
            for k_, lst in ((20, r20), (60, r60)):
                p = np.nan
                for b in range(0, FFILL + 1):
                    if t - k_ - b < 0:
                        break
                    v = float(C[t - k_ - b, j])
                    if np.isfinite(v) and v > 0:
                        p = v; break
                if np.isfinite(p):
                    lst.append(row[j] / p - 1)
            w = np.asarray(C[max(0, t - 49):t + 1, j], float); w = w[np.isfinite(w) & (w > 0)]
            if len(w) >= 40:
                s50.append(row[j] > w.mean())
        rz = [j for j in range(len(row)) if np.isfinite(RU[t, j]) and RZ[t, j]]
        Y = V["yan"]["k36_surucu"]; tnx = Y[(Y.seri == "^TNX") & (Y.yayin <= V["tarih"][t])].sort_values("yayin")
        tnx0 = Y[(Y.seri == "^TNX") & (Y.yayin <= V["tarih"][t - 60])].sort_values("yayin")
        el = {"piy_r20": float(np.median(r20)) if len(r20) >= 30 else np.nan, "piy_r60": float(np.median(r60)) if len(r60) >= 30 else np.nan,
              "gen_sma50": float(np.mean(s50)) if len(s50) >= 30 else np.nan,
              "sicak50": float(np.mean(np.array(r60) >= 0.5)) if len(r60) >= 30 else np.nan,
              "ruz_sektor_n": float(len({sk.get(V["sembol"][j]) for j in rz} - {None})),
              "faiz_deg60": float(tnx.deger.iloc[-1] - tnx0.deger.iloc[-1]) if len(tnx) and len(tnx0) else np.nan}
        out.append({"olay": oid, "tarih": str(O.loc[oid, "tarih"].date()),
                    "fark": {a: [el[a], float(F.loc[oid, a])] for a in el}})
    return out


# ================================================================ KOŞU (değerlendirme yalnız bir kez)
def calistir() -> dict:
    yol_json = os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json")
    if os.path.exists(yol_json):
        raise BK.BKHata(f"{yol_json} var: değerlendirme yalnız bir kez yapılır")
    yol_ol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    L = BK.bk_onliste_oku(AILE) if os.path.exists(yol_ol) else BK.bk_onliste_yaz(AILE, ONLISTE)
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    if G["red"]:
        log.warning("gelecek testi reddetti: %s", G["red"])
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"]}, "ozellik": {}}
    for o in L["liste"]:
        if o["ad"] in AY_SABIT:
            sonuc["ozellik"][o["ad"]] = {"durum": "ÖLÇÜ UYGUN DEĞİL — ay içinde sabit; değerlendirilmedi (betimleyici tablo)"}; continue
        if o["ad"] not in G["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        log.info("değerlendirme: %s", o["ad"])
        R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"], "tablo": _tablo_ek(t)} for t in R["testler"]]
    os.makedirs(BK.BK_AYAR["yol"]["aile"], exist_ok=True)
    with open(yol_json, "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


def _tablo_ek(t: Dict[str, Any]) -> Dict[str, Any]:
    b = t["ruzgar"]["birlesik"]
    return {"UC": b["UC"], "DIS": b["DIS"], "KAT95": b.get("KAT95"), "NET95": b.get("NET95"), "ay": b.get("ay")}


def betim(V: Dict[str, Any] = None, F: pd.DataFrame = None) -> pd.DataFrame:
    """Ay düzeyi: rüzgâr olaylarında ay başına P(BK), P(BKy) ile ayın özellik ortalaması arasında Spearman (ay sayısıyla)."""
    V = V or BK.bk_veri_yukle()
    if F is None:
        F = pd.read_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    O = V["olaylar"]; r = O.tur == "ruzgar"
    d = F[r].copy(); d["ay"] = BK._bk_ay(O.tarih[r]); d["BK"] = O.BK[r]; d["BKy"] = O.BKy[r]; d["hucre"] = O.hucre[r]
    M = d.groupby("ay").mean(numeric_only=True); n = d.groupby("ay").size(); M = M[n >= 10]
    hc = d.groupby("ay").hucre.first().reindex(M.index)
    sat = []
    for c in F.columns:
        for etk in ("BK", "BKy"):
            row = {"ozellik": c, "etiket": etk}
            for ad, m in (("hepsi", np.ones(len(M), bool)), ("K1", (hc == "K1").to_numpy()), ("K2", (hc == "K2").to_numpy())):
                x = M.loc[m, [c, etk]].dropna()
                row[f"rho_{ad}"] = float(x[c].rank().corr(x[etk].rank())) if len(x) >= 5 else np.nan
                row[f"ay_{ad}"] = int(len(x))
            sat.append(row)
    T = pd.DataFrame(sat)
    # Ocak ve yılın ayı: ay grupları
    d["ayno"] = pd.DatetimeIndex(O.tarih[r]).month
    A = d.groupby("ayno").agg(olay=("BK", "size"), P_BK=("BK", "mean"), P_BKy=("BKy", "mean"), ay_sayisi=("ay", "nunique"))
    T.attrs["ayno"] = A
    return T


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else "denetim"
    if kom == "denetim":
        V = BK.bk_veri_yukle(); F = ozellik(V)
        print(json.dumps(denetim(V, F), ensure_ascii=False, indent=1))
        print(json.dumps(elle_kontrol(V, F), ensure_ascii=False, indent=1, default=str))
    elif kom == "kos":
        s = calistir()
        print(json.dumps({k: v for k, v in s.items() if k != "ozellik"}, ensure_ascii=False, indent=1, default=str))
    elif kom == "betim":
        T = betim(); print(T.to_string()); print(T.attrs["ayno"].to_string())
    else:
        raise SystemExit(f"komut bilinmiyor: {kom}")
