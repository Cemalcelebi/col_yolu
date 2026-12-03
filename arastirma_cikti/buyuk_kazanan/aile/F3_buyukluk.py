"""BK aile F3 — BÜYÜKLÜK, LİKİDİTE, FİYAT (aile/F3_buyukluk.py; bk_aile_sablon.py düzeni).

Sıra (değişmez): (1) ön liste (bir kez) -> (2) ozellik(veri) -> (3) gelecek testi (3 kesik) -> (4) özellik denetimi (sonuca bakmadan)
-> (5) değerlendirme (her özellik bir kez) -> (6) sonuç json + rapor md + özellik pkl (/root/.kasa/ham/bk/ozellik/F3.pkl; repo DIŞI).

Komutlar:  python aile/F3_buyukluk.py onliste | gelecek | denetim | degerlendir
  onliste     : ön listeyi yazar (zaten varsa okur, değiştirmez)
  gelecek     : bk_gelecek_testi + özellik pkl
  denetim     : dolu pay (K1 / K2 ayrı), yüzdelikler, bölünme sızıntısı ölçümü (sonuç sütunları OKUNMAZ) -> aile/F3_denetim.json
  degerlendir : ön listede 'DEĞERLENDİRİLMEZ' işaretli olmayan her özellik için bk_degerlendir (bir kez) -> aile/F3_sonuc.json

VERİ BİRİMİ (K6; ön karar, sonuçtan önce): paket fiyatı (V_ABD / fi_k1_veri) bölünme + temettü DÜZELTMELİ, hacim bölünme düzeltmeli
(AAPL 2016-06-01 C = 22,40; ham ~97,7 / 4). Düzeltilmiş fiyat DÜZEYİ, t'den SONRAKİ bölünmeleri taşır (ileri bölünme: sonradan yükselen
hisse geçmişte 'ucuz' görünür; ters bölünme: sonradan çöken mikro hisse geçmişte 'pahalı' görünür). Bu bir geleceğe bakmadır ve paket
kesikle dilimlendiği için bk_gelecek_testi bunu YAKALAMAZ. Bu yüzden fiyat düzeyine ya da SEC pay sayısı x düzeltilmiş fiyata dayanan
özellikler hesaplanır, denetim tablosunda gösterilir ama DEĞERLENDİRİLMEZ. İşlem değeri (C x V) bölünmeden bağımsızdır (yalnız temettü
çarpanı kalır: <= birkaç %), oranlar (getiri, H/L) bağımsızdır; bunlar değerlendirilir.
"""
from __future__ import annotations

import json
import logging
import os
import sys

import numpy as np
import pandas as pd

_CK_ONCE_F3 = {k: id(v) for k, v in globals().items()}

_BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_BURA))
import bk_ortak as BK  # noqa: E402

AILE = "F3"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s bk_F3: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False

_SIZ = ("[ÖN KARAR: düzeltilmiş fiyat düzeyine dayanır; paket fiyatı bölünme + temettü düzeltmeli olduğundan t sonrası bölünmeyi taşır "
        "(geleceğe bakma, K2 / K6) -> DEĞERLENDİRİLMEZ; yalnız denetim tablosu (dolu pay, yüzdelik, bölünme sızıntısı payı)]")

ONLISTE = [
    {"ad": "fiyat_duzey", "formul": "C[t] (düzeltilmiş kapanış, $). " + _SIZ, "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H3 (uygulayıcı; Krieger vd. 2012): düşük fiyat aşırı getiri olasılığını iki yönde artırır"},
    {"ad": "fiyat_lt5", "formul": "1[C[t] < 5 $] " + _SIZ, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H3: 5 $ altı (penny) iki kuyruk; ikilide UÇ = sınıfın kendisi (tersi aynı testin aynası)"},
    {"ad": "fiyat_lt10", "formul": "1[C[t] < 10 $] " + _SIZ, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H3: düşük fiyat kovası (iki kuyruk)"},
    {"ad": "islem_degeri_20", "formul": "son 20 geçerli barın (t dahil) C x V ortancası ($); 20 geçerli bar yoksa NaN",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H12 (akademik): düşük likidite = kazanan kuyruğu ve kayıp kuyruğu birlikte (Krieger: iki yön)"},
    {"ad": "islem_degeri_60", "formul": "son 60 geçerli barın C x V ortancası ($); 60 geçerli bar yoksa NaN", "yon": "iki",
     "duzey": "hisse", "tur": "surekli", "hipotez": "H12: likidite (daha uzun pencere)"},
    {"ad": "piyasa_degeri", "formul": "pay_sayisi(t) x C[t] ($). " + _SIZ, "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H1 (uygulayıcı; Mayer, Yartseva) ve H12: küçük şirket büyük kazanan olasılığı (ve kayıp; Krieger)"},
    {"ad": "pd_lt250m", "formul": "1[piyasa_degeri < 250 milyon $] " + _SIZ, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H12 (S4: < 250 milyon $ grubu kazananlarda baskın), iki kuyruk"},
    {"ad": "pd_lt2b", "formul": "1[piyasa_degeri < 2 milyar $] " + _SIZ, "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H1 (Mayer: çoğu başlangıçta < 2 milyar $), iki kuyruk"},
    {"ad": "amihud_60", "formul": "son 60 geçerli getirinin ortalaması |C_k / C_(k-1) - 1| / (C_k x V_k) x 1e6 (ardışık geçerli barlar; 61 geçerli kapanış)",
     "yon": "iki", "duzey": "hisse", "tur": "surekli", "hipotez": "H12: Amihud illikiditesi (iki yön)"},
    {"ad": "devir_hizi_60", "formul": "islem_degeri_60 / piyasa_degeri (günlük devir). " + _SIZ, "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "likidite / ilgi; yön belirsiz (iki)"},
    {"ad": "gecersiz_gun_payi_250", "formul": "son 250 matris satırında (t dahil; hissenin ilk geçerli barından önceki satırlar hariç) C'si NaN "
     "(H<=L, V<=0 ya da kayıt yok) satır payı; en az 60 satır yoksa NaN", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "işlem görmeyen gün payı (illikidite; iki yön)"},
    {"ad": "veri_yasi", "formul": "t_i - (hissenin ilk geçerli bar satırı), işlem günü; panel 2015-06-01'de başladığı için SANSÜRLÜ "
     "(ilk bar satır 0 olanlar en az bu kadar yaşlı)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H21 (Krieger): genç firma aşırı getiriye yatkın (iki yön); vekil"},
    {"ad": "ilgi_artisi_20_250", "formul": "son 20 geçerli barın C x V ortalaması / ondan önceki 250 geçerli barın C x V ortalaması "
     "(270 geçerli bar yoksa NaN)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "ilgi artışı (dikkat): yeni ilgi büyük hareketin öncüsü olabilir; yön belirsiz"},
    {"ad": "evren_sira_islem_degeri", "formul": "BK.bk_evren_sira: t günü evrendeki (geçerli bar, evren_bas sonrası) hisseler arasında "
     "islem_degeri_20'nin orta sıra yüzdeliği", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H12; kural biçimi (o günkü evren içi yüzdelik) için likidite sırası"},
    {"ad": "evren_sira_piyasa_degeri", "formul": "BK.bk_evren_sira: t günü evren içi piyasa_degeri yüzdeliği. " + _SIZ, "yon": "iki",
     "duzey": "hisse", "tur": "surekli", "hipotez": "H1 / H12; büyüklük sırası"},
    {"ad": "pay_sayisi", "formul": "SEC sec_temel, birim 'shares', yayin <= t olan EN SON başvuru: öncelik dei EntityCommonStockSharesOutstanding "
     "(aynı başvuruda sınıflar toplanır, en geç 'end'), yoksa us-gaap CommonStockSharesOutstanding, yoksa WeightedAverageNumberOfSharesOutstandingBasic "
     "(başvurudaki en geç 'end'); akla yatkınlık: 1e5 <= pay <= 3e10 ve sembolün önceki en çok 8 kaydının ortancasına oranı 1/300..300 "
     "(en az 2 önceki kayıt varsa; XBRL ölçek hatası); 'end' t'den 400 günden eski ise NaN. Ham pay sayısı (o günkü), fiyat kullanmaz",
     "yon": "iki", "duzey": "hisse", "tur": "surekli", "hipotez": "H16 (O'Neil / Reinganum): küçük pay sayısı (float vekili) hareketi büyütür; iki kuyruk"},
    {"ad": "pay_lt20m", "formul": "1[pay_sayisi < 20 milyon]", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H16: < 20 M pay (iki kuyruk); ikilide UÇ = sınıfın kendisi"},
    {"ad": "sirket_yasi_sec", "formul": "t - (sec_bildirim'de sembolün yayin <= t olan ilk başvuru günü), takvim günü; EDGAR 1993'te başladığı için sansürlü",
     "yon": "iki", "duzey": "hisse", "tur": "surekli", "hipotez": "H21 (Krieger): genç firma (ilk SEC bildirimi vekil) iki yön"},
    {"ad": "cs_spread_60", "formul": "Corwin-Schultz (2012) yüksek-düşük alım-satım aralığı tahmini, ardışık geçerli bar çiftleri, eksi değer 0, "
     "son 60 çiftin ortalaması (gece boşluğu düzeltmesi yok; H/L oranı bölünmeden bağımsız)", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "likidite / işlem maliyeti (H12 ailesi); iki yön"},
]
DEGERLENDIRILMEZ = {"fiyat_duzey", "fiyat_lt5", "fiyat_lt10", "piyasa_degeri", "pd_lt250m", "pd_lt2b", "devir_hizi_60", "evren_sira_piyasa_degeri"}
_PAY_ETIKET = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]
_PAY_BAYAT_GUN = 400
_PAY_ALT, _PAY_UST = 1e5, 3e10          # mutlak sınır (pay adedi)
_PAY_GORELI_PENCERE, _PAY_GORELI_ORAN = 8, 300.0


# ------------------------------------------------------------------ yardımcılar
def _roll(x: np.ndarray, w: int, f: str) -> np.ndarray:
    s = pd.Series(x)
    r = s.rolling(w, min_periods=w)
    return (r.median() if f == "median" else r.mean()).to_numpy()


def _cs_spread(h: np.ndarray, l: np.ndarray) -> np.ndarray:
    """Corwin-Schultz çift tahmini (k ile k-1 geçerli barları); dizi boyu len(h), ilk eleman NaN."""
    out = np.full(len(h), np.nan)
    if len(h) < 2:
        return out
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.log(h[1:] / l[1:]) ** 2 + np.log(h[:-1] / l[:-1]) ** 2
        g = np.log(np.maximum(h[1:], h[:-1]) / np.minimum(l[1:], l[:-1])) ** 2
        k = 3.0 - 2.0 * np.sqrt(2.0)
        a = (np.sqrt(2.0 * b) - np.sqrt(b)) / k - np.sqrt(g / k)
        s = 2.0 * (np.exp(a) - 1.0) / (1.0 + np.exp(a))
    out[1:] = np.maximum(s, 0.0)
    return out


def _pay_tablosu(veri: dict) -> pd.DataFrame:
    """Sembol x başvuru (yayin) -> pay sayısı (öncelik sırası; yalnız birim 'shares'). Yan veri zaten kesikle (yayin <= kesik) gelir;
    olay başına yayin <= t ayrıca _pay_olay'da uygulanır."""
    S = veri["yan"]["sec_temel"]
    S = S[(S.birim == "shares") & S.etiket.isin(_PAY_ETIKET) & S.val.notna() & (S.val > 0)]
    S = S[["sembol", "etiket", "accn", "start", "end", "val", "yayin"]].copy()
    S["end"] = pd.to_datetime(S["end"], errors="coerce"); S["start"] = pd.to_datetime(S["start"], errors="coerce")
    S = S[S["end"].notna()]
    S["onc"] = S.etiket.map({e: i for i, e in enumerate(_PAY_ETIKET)})
    # başvuru içinde: en geç 'end'; dei / CSO'da sınıflar toplanır (aynı accn, end, val tekrarları bir kez)
    S = S.drop_duplicates(["sembol", "etiket", "accn", "end", "val"])
    mx = S.groupby(["sembol", "accn", "etiket"])["end"].transform("max")
    S = S[S["end"] == mx]
    # ağırlıklı ortalama (dönem ölçüsü): aynı 'end'de 3 aylık ve yıl başından beri satırları TOPLANMAZ; en kısa dönem (en geç start) tek satır
    wa = S.etiket == _PAY_ETIKET[2]
    W = S[wa].sort_values(["sembol", "accn", "start", "val"], ascending=[True, True, False, False], kind="mergesort")
    W = W.drop_duplicates(["sembol", "accn"], keep="first")
    S = pd.concat([S[~wa], W], ignore_index=True).drop(columns=["start"])
    G = S.groupby(["sembol", "accn", "etiket", "onc", "end", "yayin"], as_index=False, observed=True)["val"].sum()
    G = G[(G.val >= _PAY_ALT) & (G.val <= _PAY_UST)]          # mutlak akla yatkınlık (XBRL ölçek hatası: x1e3 / x1e6; halka arz öncesi)
    G = G.sort_values(["sembol", "accn", "onc"], kind="mergesort").drop_duplicates(["sembol", "accn"], keep="first")
    G = G.sort_values(["sembol", "yayin", "end", "accn"], kind="mergesort").reset_index(drop=True)
    # göreli akla yatkınlık: sembolün ÖNCEKİ (sırada daha önce) en çok 8 kaydının ortancasına oranı [1/300, 300] dışında ise at
    # (yalnız geçmiş kayıtlar; en az 2 önceki kayıt yoksa denetlenmez)
    lv = np.log(G.val.to_numpy())
    onc_med = G.assign(lv=lv).groupby("sembol", observed=True).lv.transform(
        lambda x: x.shift(1).rolling(_PAY_GORELI_PENCERE, min_periods=2).median()).to_numpy()
    kotu = np.isfinite(onc_med) & (np.abs(lv - onc_med) > np.log(_PAY_GORELI_ORAN))
    if kotu.any():
        log.info("pay sayısı: göreli akla yatkınlık %d kaydı attı", int(kotu.sum()))
    return G[~kotu].sort_values(["sembol", "yayin", "end", "accn"], kind="mergesort").reset_index(drop=True)


def _pay_olay(O: pd.DataFrame, P: pd.DataFrame) -> pd.Series:
    """Olay başına yayin <= t olan en son başvurunun pay sayısı; 'end' t'den 400 günden eski ise NaN."""
    out = pd.Series(np.nan, index=O.index)
    if P.empty:
        return out
    L = O[["sembol", "tarih"]].reset_index().rename(columns={"index": "olay_id"})
    L["tarih"] = pd.to_datetime(L["tarih"]).astype("datetime64[ns]"); L["sembol"] = L["sembol"].astype(str)
    L = L.sort_values("tarih")
    R = P[["sembol", "yayin", "end", "accn", "val"]].copy()
    R["yayin"] = pd.to_datetime(R["yayin"]).astype("datetime64[ns]"); R["end"] = pd.to_datetime(R["end"]).astype("datetime64[ns]")
    R["sembol"] = R["sembol"].astype(str)
    # aynı gün birden çok başvuru: en geç 'end', sonra en büyük accn sonda kalır (merge_asof eşit anahtarda SONUNCUYU alır); kararlı sıra
    R = R.sort_values(["yayin", "end", "accn"], kind="mergesort").drop(columns=["accn"])
    M = pd.merge_asof(L, R, left_on="tarih", right_on="yayin", by="sembol", direction="backward", allow_exact_matches=True)
    ok = M.val.notna() & ((M.tarih - M["end"]).dt.days <= _PAY_BAYAT_GUN)
    out.loc[M.loc[ok, "olay_id"].to_numpy()] = M.loc[ok, "val"].to_numpy()
    return out


def _pay_matris(veri: dict, P: pd.DataFrame) -> np.ndarray:
    """tarih x sembol pay sayısı (yayin satırından itibaren ileri taşınır; 'end' 400 günden eskiyse NaN). Yalnız <= t bilgisi."""
    T = veri["tarih"]; kol = veri["kol"]
    M = np.full((len(T), len(veri["sembol"])), np.nan)
    Tn = T.values.astype("datetime64[D]")
    for s, g in P.groupby("sembol", observed=True):
        j = kol.get(s)
        if j is None:
            continue
        r = T.searchsorted(pd.DatetimeIndex(g.yayin), side="left")
        k = r < len(T)
        if not k.any():
            continue
        r, v, e = r[k], g.val.to_numpy()[k], g["end"].to_numpy()[k].astype("datetime64[D]")
        col = np.full(len(T), np.nan); en = np.full(len(T), np.datetime64("NaT", "D"), dtype="datetime64[D]")
        col[r] = v; en[r] = e   # aynı satıra düşen birden çok başvuru: sıralı geldiği için sonuncusu kalır
        sv = pd.Series(col).ffill().to_numpy().copy(); se = pd.Series(en).ffill().to_numpy().astype("datetime64[D]")
        bayat = (Tn - se).astype("timedelta64[D]").astype(float) > _PAY_BAYAT_GUN
        sv[bayat | np.isnat(se)] = np.nan
        M[:, j] = sv
    return M


# ------------------------------------------------------------------ ÖZELLİK
def ozellik(veri: dict) -> pd.DataFrame:
    """Yalnız veri sözlüğü; olay t_i satırından sonraki matris satırı okunmaz (her pencere t_i'de biter); yan veride yayin <= t."""
    O = veri["olaylar"]
    nT, nS = len(veri["tarih"]), len(veri["sembol"])
    Cm, Vm, Hm, Lm = veri["C"], veri["V"], veri["H"], veri["L"]
    ad = [o["ad"] for o in ONLISTE]
    F = pd.DataFrame(np.nan, index=O.index, columns=ad)
    DV20 = np.full((nT, nS), np.nan)     # evren sırası için (bütün semboller)
    ev_j = set(O.j.astype(int).unique())
    tj = {j: g for j, g in O.groupby("j")}
    for j in range(nS):
        c = np.asarray(Cm[:, j], dtype=np.float64)
        ok = np.isfinite(c)
        if not ok.any():
            continue
        v = np.asarray(Vm[:, j], dtype=np.float64)
        ri = np.flatnonzero(ok)                 # geçerli bar satırları
        cv, vv = c[ri], v[ri]
        dv = cv * vv
        d20 = _roll(dv, 20, "median")
        DV20[ri, j] = d20
        if j not in ev_j:
            continue
        g = tj[j]
        d60 = _roll(dv, 60, "median")
        r = np.full(len(ri), np.nan); r[1:] = cv[1:] / cv[:-1] - 1.0
        with np.errstate(invalid="ignore", divide="ignore"):
            ami = np.abs(r) / dv * 1e6
        ami60 = _roll(ami, 60, "mean")
        m20 = _roll(dv, 20, "mean"); m250 = _roll(dv, 250, "mean")
        ilgi = np.full(len(ri), np.nan)
        if len(ri) > 20:
            with np.errstate(invalid="ignore", divide="ignore"):
                ilgi[20:] = m20[20:] / m250[:-20]
        cs = _cs_spread(np.asarray(Hm[:, j], dtype=np.float64)[ri], np.asarray(Lm[:, j], dtype=np.float64)[ri])
        cs60 = _roll(cs, 60, "mean")
        ilk = int(ri[0])
        ti = g.t_i.to_numpy(int)
        k = np.searchsorted(ri, ti, side="right") - 1        # t_i'de ya da öncesinde son geçerli bar
        kok = (k >= 0)
        kk = np.where(kok, k, 0)
        tam = kok & (ri[kk] == ti)                          # olay günü geçerli bar (olaylar geçerli barda olmalı)
        idx = g.index

        def yaz(ad_, dizi):
            F.loc[idx, ad_] = np.where(tam, dizi[kk], np.nan)
        F.loc[idx, "fiyat_duzey"] = np.where(tam, cv[kk], np.nan)
        yaz("islem_degeri_20", d20); yaz("islem_degeri_60", d60); yaz("amihud_60", ami60)
        yaz("ilgi_artisi_20_250", ilgi); yaz("cs_spread_60", cs60)
        # geçersiz gün payı: son 250 satır (ilk geçerli bardan itibaren), en az 60 satır
        bas = np.maximum(ti - 249, ilk)
        nsat = ti - bas + 1
        cum_inv = np.concatenate([[0], np.cumsum(~ok)])
        inv = cum_inv[ti + 1] - cum_inv[bas]
        F.loc[idx, "gecersiz_gun_payi_250"] = np.where(nsat >= 60, inv / np.maximum(nsat, 1), np.nan)
        F.loc[idx, "veri_yasi"] = np.where(ti >= ilk, ti - ilk, np.nan).astype(float)
    F["fiyat_lt5"] = np.where(F.fiyat_duzey.notna(), (F.fiyat_duzey < 5).astype(float), np.nan)
    F["fiyat_lt10"] = np.where(F.fiyat_duzey.notna(), (F.fiyat_duzey < 10).astype(float), np.nan)
    # SEC pay sayısı
    P = _pay_tablosu(veri)
    F["pay_sayisi"] = _pay_olay(O, P)
    F["pay_lt20m"] = np.where(F.pay_sayisi.notna(), (F.pay_sayisi < 20e6).astype(float), np.nan)
    F["piyasa_degeri"] = F.pay_sayisi * F.fiyat_duzey
    F["pd_lt250m"] = np.where(F.piyasa_degeri.notna(), (F.piyasa_degeri < 250e6).astype(float), np.nan)
    F["pd_lt2b"] = np.where(F.piyasa_degeri.notna(), (F.piyasa_degeri < 2e9).astype(float), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        F["devir_hizi_60"] = F.islem_degeri_60 / F.piyasa_degeri
    # evren içi sıralar (yalnız t satırı okunur)
    F["evren_sira_islem_degeri"] = BK.bk_evren_sira(veri, DV20, O)
    del DV20
    PM = _pay_matris(veri, P)
    satir = np.unique(O.t_i.to_numpy(int))
    PDm = np.full((nT, nS), np.nan)
    PDm[satir] = PM[satir] * np.asarray(Cm[satir], dtype=np.float64)
    del PM
    F["evren_sira_piyasa_degeri"] = BK.bk_evren_sira(veri, PDm, O)
    # şirket yaşı (ilk SEC başvurusu, yayin <= t)
    B = veri["yan"]["sec_bildirim"]
    ilkb = B.groupby("sembol", observed=True).yayin.min()
    ib = O.sembol.map(ilkb)
    ib = pd.to_datetime(ib)
    yas = (O.tarih - ib).dt.days.astype(float)
    F["sirket_yasi_sec"] = np.where(ib.notna() & (ib <= O.tarih), yas, np.nan)
    F = F.replace([np.inf, -np.inf], np.nan)
    return F[ad].astype(float)


# ------------------------------------------------------------------ ÖZELLİK DENETİMİ (sonuç sütunları okunmaz)
def _bolunme_sizinti(veri: dict, O: pd.DataFrame) -> dict:
    """t sonrası (keşif verisinde) bölünme biçimli pay sıçraması: sembolün ardışık iki SEC kaydında pay oranı, tipik bölünme oranlarından
    birine (k ya da 1/k; k = 1,5 2 3 4 5 6 7 8 10 12 15 20 25 30 40 50) %2'den yakın ve ikinci kaydın yayini panel içinde (> 2015-06-01).
    Düzeltilmiş fiyattan bölünme ile ihraç ayırt edilemez (ikisinde de düzeltilmiş fiyat sürekli); oran ölçütü ALT SINIR tahminidir.
    Bu payı ölçmek için t SONRASI veri okunur: yalnız denetim, özellik değil."""
    P = _pay_tablosu(veri); T = veri["tarih"]
    ks = np.array([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50], float)
    lk = np.log(np.concatenate([ks, 1.0 / ks]))
    sat = []
    for s, g in P.groupby("sembol", observed=True):
        if len(g) < 2:
            continue
        pv = g.val.to_numpy(); yy = pd.DatetimeIndex(g.yayin)
        lo = np.log(pv[1:] / pv[:-1])
        yakin = np.min(np.abs(lo[:, None] - lk[None, :]), axis=1) < np.log(1.02)
        for a in np.flatnonzero(yakin & (yy[1:] > T[0])):
            sat.append((s, yy[a + 1], float(np.exp(lo[a]))))
    B = pd.DataFrame(sat, columns=["sembol", "tarih", "oran"])
    Or = O[O.tur == "ruzgar"]
    if B.empty:
        return {"bolunme_say": 0}
    son = B.groupby("sembol").tarih.max()
    ilk_sonra = Or.sembol.map(son)
    etk = ilk_sonra.notna() & (ilk_sonra > Or.tarih)
    out = {"bolunme_bicimli_sicrama": int(len(B)), "sembol": int(B.sembol.nunique()),
           "ileri_bolunme": int((B.oran > 1).sum()), "ters_bolunme": int((B.oran < 1).sum()),
           "ruzgar_olay_t_sonrasi_bolunme_pay": float(etk.mean())}
    for h in ("K1", "K2"):
        m = Or.hucre == h
        out[f"{h}_pay"] = float(etk[m].mean())
    out["not"] = "alt sınır: 2025-03-31 sonrası bölünmeler (paket düzeltmesinde VAR) ve SEC pay verisi olmayan semboller sayılmadı"
    out["ornek"] = B.sort_values("tarih").head(8).astype(str).values.tolist()
    return out


def denetim(V: dict, F: pd.DataFrame) -> dict:
    O = V["olaylar"]
    out = {"ozellik": {}}
    for c in F.columns:
        x = F[c]
        d = {"dolu_ruzgar": float(x[O.tur == "ruzgar"].notna().mean()), "dolu_kontrol": float(x[O.tur == "kontrol"].notna().mean())}
        for h in ("K1", "K2"):
            d[f"dolu_{h}"] = float(x[(O.tur == "ruzgar") & (O.hucre == h)].notna().mean())
        q = x[O.tur == "ruzgar"].dropna()
        d["yuzdelik"] = {str(p): float(np.percentile(q, p)) for p in (1, 25, 50, 75, 99)} if len(q) else {}
        d["sonsuz"] = int(np.isinf(x.to_numpy()).sum()); d["essiz"] = int(q.nunique())
        if set(q.unique()) <= {0.0, 1.0}:
            d["bir_payi"] = float(q.mean()) if len(q) else None
        out["ozellik"][c] = d
    Or = O[O.tur == "ruzgar"]
    out["veri_yasi_sansur_pay"] = float((F.loc[Or.index, "veri_yasi"] == Or.t_i).mean())   # ilk bar satır 0
    out["bolunme"] = _bolunme_sizinti(V, O)
    return out


# ------------------------------------------------------------------ AKIŞ
def _onliste() -> dict:
    yol_ol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    return BK.bk_onliste_oku(AILE) if os.path.exists(yol_ol) else BK.bk_onliste_yaz(AILE, ONLISTE)


def calistir(adim: str) -> dict:
    L = _onliste()
    if adim == "onliste":
        return {"sha": L["sha"], "n": len(L["liste"])}
    V = BK.bk_veri_yukle()
    yol_oz = os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl")
    if adim == "gelecek":
        G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
        if G["red"]:
            log.warning("gelecek testi reddetti: %s", G["red"])
        F = ozellik(V)
        os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
        F.to_pickle(yol_oz)
        with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_gelecek.json"), "w", encoding="utf-8") as f:
            json.dump({"gecti": G["gecti"], "red": G["red"], "kesikler": G["kesikler"]}, f, ensure_ascii=False, indent=1, default=str)
        return {"gecti": G["gecti"], "red": G["red"]}
    F = pd.read_pickle(yol_oz)
    if adim == "denetim":
        D = denetim(V, F)
        with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_denetim.json"), "w", encoding="utf-8") as f:
            json.dump(D, f, ensure_ascii=False, indent=1, default=str)
        return D
    if adim == "degerlendir":
        G = json.load(open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_gelecek.json"), encoding="utf-8"))
        sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"]}, "ozellik": {}}
        for o in L["liste"]:
            a = o["ad"]
            if a in DEGERLENDIRILMEZ:
                sonuc["ozellik"][a] = {"durum": "BÖLÜNME SIZINTISI (ön karar) — değerlendirilmedi"}; continue
            if a not in G["gecti"]:
                sonuc["ozellik"][a] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
            try:
                R = BK.bk_degerlendir(AILE, a, F[a], veri=V)
                sonuc["ozellik"][a] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"], "tam": t["ruzgar"]} for t in R["testler"]]
            except Exception as ex:  # noqa: BLE001
                log.exception("değerlendirme hatası %s", a)
                sonuc["ozellik"][a] = {"durum": f"HATA: {type(ex).__name__}: {ex}"}
        with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
            json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
        return {"yazildi": True}
    raise ValueError(f"adım bilinmiyor: {adim}")


def _cakisma_kontrol_f3(_once=_CK_ONCE_F3, _dosya="F3_buyukluk.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı ezdiyse durur."""
    g = globals()
    std = ("os", "sys", "np", "pd", "json", "logging", "annotations", "In", "Out", "_", "get_ipython", "exit", "quit", "_CK_ONCE_F3")
    ez = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in std)
    if ez:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ez} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_f3()

if __name__ == "__main__":
    try:
        r_ = calistir(sys.argv[1] if len(sys.argv) > 1 else "onliste")
        print(json.dumps(r_, ensure_ascii=False, indent=1, default=str)[:6000])
    except Exception:  # noqa: BLE001
        log.exception("F3 durdu")
        sys.exit(1)
