"""BK aile F4 — HACİM DAVRANIŞI (aile/F4_hacim.py). Şablon: bk_aile_sablon.py (sıra aynen).

Sıra (değişmez): (1) ön liste (bir kez; değiştirilemez) -> (2) ozellik(veri) -> (3) gelecek testi (3 kesik) -> (4) değerlendirme (her özellik,
ön listedeki yön(ler)le; bir kez) -> (5) sonuç json + rapor md + özellik pkl (/root/.kasa/ham/bk/ozellik/F4.pkl; repo DIŞI).

Hacim hep hissenin KENDİ geçmişine göre. Pencereler matris SATIRI (işlem günü takvimi) cinsindendir; geçersiz bar (NaN) pencere içinde
atlanır; pencerede geçerli bar < %80 ise özellik NaN. Hiçbir hesap t_i satırından sonraki satırı okumaz (rolling = yalnız geçmiş + t).
Yan veri (sec_bildirim) yalnız yayin <= t satırlarıyla kullanılır.
Komutlar:  python aile/F4_hacim.py onliste | denetim | kos
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; muhur dizini; git commit.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from typing import Any, Dict, List

import numpy as np
import pandas as pd

_KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _KOK)
import bk_ortak as BK  # noqa: E402

AILE = "F4"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(); _h.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
    log.addHandler(_h); log.setLevel(logging.INFO)

ASGARI_PAY = 0.8        # pencerede geçerli bar payı
PATLAMA_KAT = 3.0       # hacim patlaması: V_d > 3 x (d'den önceki 60 satırın hacim ortancası)
FH_SINIF = ["fiyat_yukari_hacim_artan", "fiyat_yukari_hacim_azalan", "fiyat_asagi_hacim_artan", "fiyat_asagi_hacim_azalan"]

_H_IKI = ("yön belirsiz: dikkat / yüksek hacim primi (yüksek hacim sonrası getiri artı) ile ilgi-aşırı alım (sonra eksi) çelişir; "
          "O'Neil / CAN SLIM (BK_WEB_UYGULAYICI K6) kırılımda artan hacim ister")
ONLISTE: List[Dict[str, Any]] = [
    {"ad": "v5_60", "formul": "ort V (t-4..t) / ort V (t-64..t-5); satır penceresi, geçerli barlar", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "son 5 gün hacim artışı (önceki 60 güne göre). " + _H_IKI},
    {"ad": "v5_250", "formul": "ort V (t-4..t) / ort V (t-254..t-5)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "son 5 gün hacim artışı (önceki 250 güne göre). " + _H_IKI},
    {"ad": "v20_60", "formul": "ort V (t-19..t) / ort V (t-79..t-20)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "son 20 gün hacim artışı (önceki 60 güne göre). " + _H_IKI},
    {"ad": "v20_250", "formul": "ort V (t-19..t) / ort V (t-269..t-20)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "son 20 gün hacim artışı (önceki 250 güne göre). " + _H_IKI},
    {"ad": "dv20_250", "formul": "ort (C x V) (t-19..t) / ort (C x V) (t-269..t-20); işlem değeri", "yon": "iki", "duzey": "hisse",
     "tur": "surekli", "hipotez": "işlem değeri artışı (fiyat değişimini de taşır; pay hacmiyle ayrışır mı). " + _H_IKI},
    {"ad": "vsin_60", "formul": "V_t / ortanca V (t-60..t-1)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "sinyal günü hacmi (kırılım günü hacmi; CAN SLIM) ya da tek günlük ilgi sıçraması. " + _H_IKI},
    {"ad": "patl20", "formul": "t-19..t içinde V_d > 3 x ortanca V (d-60..d-1) olan gün sayısı", "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "yakın dönemde hacim patlamaları = yeni bilgi / kurumsal giriş; büyük hareket olasılığı (iki kuyruk) artar"},
    {"ad": "patl60", "formul": "t-59..t içinde patlama günü sayısı (tanım patl20 ile aynı)", "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "patl20 ile aynı, 60 gün"},
    {"ad": "patl20_yuk", "formul": "t-19..t içinde patlama günü VE C_d / C_(d-1) - 1 > 0 olan gün sayısı", "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "yükselen günde hacim patlaması = alım baskısı (birikim) -> BK"},
    {"ad": "patl20_dus", "formul": "t-19..t içinde patlama günü VE günlük getiri < 0 olan gün sayısı", "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "düşen günde hacim patlaması = satış baskısı (dağıtım) -> BKy; yüksek uç sınanır (NET eksi beklenir)"},
    {"ad": "patl60_yuk", "formul": "t-59..t içinde patlama VE yükselen gün sayısı", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "patl20_yuk ile aynı, 60 gün"},
    {"ad": "patl60_dus", "formul": "t-59..t içinde patlama VE düşen gün sayısı", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "patl20_dus ile aynı, 60 gün"},
    {"ad": "yd_oran20", "formul": "ln( toplam V (getiri>0 günleri) / toplam V (getiri<0 günleri) ), t-19..t; payda 0 ise NaN",
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "yükselen gün hacmi düşen gün hacminden büyük = birikim (uygulayıcı; O'Neil 'up/down volume')"},
    {"ad": "yd_oran60", "formul": "yd_oran20 tanımı, t-59..t", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "yd_oran20 ile aynı, 60 gün"},
    {"ad": "obv_egim60", "formul": "OBV = birikimli sign(günlük getiri) x V; t-59..t satırlarında OBV'nin satır indeksine EKK eğimi / ort V (t-59..t)",
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "getiri işaretli hacim birikimi (OBV, Granville) yükseliyorsa birikim -> BK"},
    {"ad": "fh_uyum", "formul": "r20 = C_t / C_(t-20) - 1 (C en çok 5 satır ileri taşınır); dV = ln(ort V t-19..t / ort V t-79..t-20); "
     "sınıf = işaret(r20) x işaret(dV); sıfır ya da NaN -> NaN", "yon": "yuksek", "duzey": "hisse", "tur": "kategorik",
     "siniflar": FH_SINIF, "hipotez": "fiyat yükselirken hacim artıyorsa sağlıklı yükseliş (uygulayıcı); yükselişte hacim azalıyorsa zayıf; "
     "düşüşte hacim azalması satışın bitmesi; her sınıf ayrı test"},
    {"ad": "kuruma10", "formul": "ort V (t-9..t) / ortanca V (t-59..t)", "yon": "dusuk", "duzey": "hisse", "tur": "surekli",
     "hipotez": "hacim kuruması (Minervini VCP: kırılım öncesi satıcı tükenmesi) -> BK; en düşük dilim"},
    {"ad": "maxv_getiri60", "formul": "t-59..t içinde en yüksek V günündeki günlük getiri C_d / C_(d-1) - 1 (işaret ve büyüklük)",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "en büyük hacimli gün yükselişse kurumsal alım (BK), düşüşse dağıtım / kötü haber (BKy); iki uç ayrı test"},
    {"ad": "maxv_oran60", "formul": "en yüksek V (t-59..t) / ortanca V (t-59..t)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "tek bir dev hacim gününün büyüklüğü (olay / haber yoğunluğu); yön belirsiz"},
    {"ad": "hacim_oyn60", "formul": "std( ln V ), t-59..t geçerli barlar (ddof 1)", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "hacim oynaklığı (Chordia-Subrahmanyam-Anshuman 2001: likidite oynaklığı ile getiri ters); BK kuyruğu için yön belirsiz"},
    {"ad": "clv_hacim20", "formul": "toplam(CLV x V) / toplam V, t-19..t; CLV = (2C - H - L) / (H - L)", "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "kapanış gün aralığının üstünde ve hacimli = birikim (Chaikin A/D vekili) -> BK"},
    {"ad": "clv_hacim60", "formul": "clv_hacim20 tanımı, t-59..t", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "clv_hacim20 ile aynı, 60 gün"},
    {"ad": "bil_hacim", "formul": "son 8-K (items 2.02, bilanço sonucu) yayin <= t; tepki barı b = yayin gününe eşit ya da sonraki ilk satır; "
     "t_i - b <= 62 değilse NaN; V_b / ort V (b-20..b-1)", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "BK_WEB_UYGULAYICI H17 (Frazzini-Lamont 2007): bildirim günü hacim sıçraması yüksek = sonraki prim yüksek (F8 / F4)"},
]


# ================================================================ yardımcılar
def _ort(df: pd.DataFrame, w: int) -> pd.DataFrame:
    return df.rolling(w, min_periods=int(np.ceil(ASGARI_PAY * w))).mean()


def _ortanca(df: pd.DataFrame, w: int) -> pd.DataFrame:
    return df.rolling(w, min_periods=int(np.ceil(ASGARI_PAY * w))).median()


def _pencere(A: np.ndarray, t: np.ndarray, c: np.ndarray, w: int) -> np.ndarray:
    """(n_olay, w) pencere: satırlar t-w+1..t (t dahil); t-w+1 < 0 olan hücre NaN."""
    rr = t[:, None] + np.arange(-w + 1, 1)[None, :]
    ok = rr >= 0
    out = A[np.where(ok, rr, 0), c[:, None]]
    out = np.where(ok, out, np.nan)
    return out


def _sec_bilanco(veri: Dict[str, Any]) -> pd.DataFrame:
    s = veri["yan"]["sec_bildirim"]
    m = (s["form"].astype(str) == "8-K") & s["items"].astype(str).str.contains(r"(?:^|,)\s*2\.02(?:,|$)", regex=True)
    e = s.loc[m, ["sembol", "yayin"]].copy()
    e["sembol"] = e["sembol"].astype(str).map(BK.bk_sembol)
    return e.drop_duplicates().sort_values(["sembol", "yayin"]).reset_index(drop=True)


# ================================================================ özellikler
def ozellik(veri: Dict[str, Any]) -> pd.DataFrame:
    """F4 özellikleri; yalnız veri sözlüğü; t_i'den sonraki satır okunmaz (rolling geçmişe bakar; pencere gather t'de biter)."""
    O = veri["olaylar"]
    T = len(veri["tarih"])
    t_all = O["t_i"].to_numpy(int)
    if (t_all >= T).any():
        raise BK.BKHata("olay t_i matris boyunu aşıyor")
    kols = np.unique(O["j"].to_numpy(int))
    ci = {j: k for k, j in enumerate(kols)}
    c_ev = np.array([ci[j] for j in O["j"].to_numpy(int)])

    def _al(a: str) -> pd.DataFrame:
        return pd.DataFrame(np.asarray(veri[a][:, kols], dtype=np.float64))

    C = _al("C"); H = _al("H"); L = _al("L"); Vm = _al("V")
    gec = Vm.notna() & C.notna()
    Vm = Vm.where(gec); C = C.where(gec)
    r = C / C.shift(1) - 1.0                                  # iki ardışık satır geçerliyse
    yuk = r > 0; dus = r < 0

    # --- ortalama oranlar
    m5, m10, m20, m60 = _ort(Vm, 5), _ort(Vm, 10), _ort(Vm, 20), _ort(Vm, 60)
    m250 = _ort(Vm, 250)
    DV = C * Vm
    d20, d250 = _ort(DV, 20), _ort(DV, 250)
    with np.errstate(divide="ignore", invalid="ignore"):
        Fm = {
            "v5_60": m5 / m60.shift(5), "v5_250": m5 / m250.shift(5),
            "v20_60": m20 / m60.shift(20), "v20_250": m20 / m250.shift(20),
            "dv20_250": d20 / d250.shift(20),
        }
    med60_once = _ortanca(Vm, 60).shift(1)                     # d-60..d-1
    Fm["vsin_60"] = Vm / med60_once
    patl = (Vm > PATLAMA_KAT * med60_once) & med60_once.notna()
    patl_ok = med60_once.notna()
    for w in (20, 60):
        say_ok = patl_ok.astype(float).rolling(w, min_periods=1).sum() >= np.ceil(ASGARI_PAY * w)
        Fm[f"patl{w}"] = patl.astype(float).rolling(w, min_periods=1).sum().where(say_ok)
        Fm[f"patl{w}_yuk"] = (patl & yuk).astype(float).rolling(w, min_periods=1).sum().where(say_ok)
        Fm[f"patl{w}_dus"] = (patl & dus).astype(float).rolling(w, min_periods=1).sum().where(say_ok)
        vy = Vm.where(yuk, 0.0).fillna(0.0).rolling(w, min_periods=1).sum()
        vd = Vm.where(dus, 0.0).fillna(0.0).rolling(w, min_periods=1).sum()
        okw = gec.astype(float).rolling(w, min_periods=1).sum() >= np.ceil(ASGARI_PAY * w)
        with np.errstate(divide="ignore", invalid="ignore"):
            Fm[f"yd_oran{w}"] = np.log(vy / vd).where(okw & (vy > 0) & (vd > 0))
        rng_ = (H - L).where(gec)
        clv = ((2 * C - H - L) / rng_).where(rng_ > 0)
        cv = (clv * Vm).fillna(0.0).rolling(w, min_periods=1).sum()
        vv = Vm.where(clv.notna()).fillna(0.0).rolling(w, min_periods=1).sum()
        okc = clv.notna().astype(float).rolling(w, min_periods=1).sum() >= np.ceil(ASGARI_PAY * w)
        with np.errstate(divide="ignore", invalid="ignore"):
            Fm[f"clv_hacim{w}"] = (cv / vv).where(okc & (vv > 0))
    with np.errstate(divide="ignore", invalid="ignore"):
        Fm["kuruma10"] = m10 / _ortanca(Vm, 60)

    # fiyat-hacim uyumu (kategorik)
    Cf = C.ffill(limit=5)
    r20 = Cf / Cf.shift(20) - 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        dV = np.log(m20 / m60.shift(20))

    out = pd.DataFrame(index=O.index)
    for k, M in Fm.items():
        a = M.to_numpy(np.float64)
        out[k] = a[t_all, c_ev]
    out = out.replace([np.inf, -np.inf], np.nan)
    a_r = r20.to_numpy()[t_all, c_ev]; a_d = dV.to_numpy()[t_all, c_ev]
    sinif = np.full(len(O), None, dtype=object)
    ok = np.isfinite(a_r) & np.isfinite(a_d) & (a_r != 0) & (a_d != 0)
    sinif[ok & (a_r > 0) & (a_d > 0)] = FH_SINIF[0]
    sinif[ok & (a_r > 0) & (a_d < 0)] = FH_SINIF[1]
    sinif[ok & (a_r < 0) & (a_d > 0)] = FH_SINIF[2]
    sinif[ok & (a_r < 0) & (a_d < 0)] = FH_SINIF[3]
    out["fh_uyum"] = pd.Series(sinif, index=O.index, dtype=object)

    # --- pencere (gather) özellikleri: t-59..t
    Va = Vm.to_numpy(); Ra = r.to_numpy()
    W = 60
    Vw = _pencere(Va, t_all, c_ev, W); Rw = _pencere(Ra, t_all, c_ev, W)
    nv = np.isfinite(Vw).sum(1); okw = nv >= np.ceil(ASGARI_PAY * W)
    # OBV eğimi: OBV pencere içinde birikimli (sabit başlangıç eğimi değiştirmez); NaN katkı 0
    s = np.where(np.isfinite(Vw) & np.isfinite(Rw), np.sign(Rw) * Vw, 0.0)
    obv = np.cumsum(s, axis=1)
    x = np.arange(W, dtype=float) - (W - 1) / 2.0
    egim = (obv * x[None, :]).sum(1) / (x ** 2).sum()
    mv = np.nanmean(np.where(np.isfinite(Vw), Vw, np.nan), axis=1) if Vw.size else np.array([])
    with np.errstate(divide="ignore", invalid="ignore"):
        out["obv_egim60"] = np.where(okw & (mv > 0), egim / mv, np.nan)
    # en yüksek hacim günü
    Vz = np.where(np.isfinite(Vw), Vw, -np.inf)
    am = Vz.argmax(1)
    vmax = Vz[np.arange(len(am)), am]
    rmax = Rw[np.arange(len(am)), am]
    with np.errstate(all="ignore"):
        med = np.nanmedian(np.where(np.isfinite(Vw), Vw, np.nan), axis=1)
        out["maxv_getiri60"] = np.where(okw & np.isfinite(vmax), rmax, np.nan)
        out["maxv_oran60"] = np.where(okw & (med > 0), vmax / med, np.nan)
        lv = np.log(np.where(np.isfinite(Vw) & (Vw > 0), Vw, np.nan))
        out["hacim_oyn60"] = np.where(okw, np.nanstd(lv, axis=1, ddof=1), np.nan)

    # --- bilanço günü hacmi (8-K 2.02; yayin <= t)
    out["bil_hacim"] = _bil_hacim(veri, O, Va, kols, ci)
    out = out.replace([np.inf, -np.inf], np.nan)
    return out[[o["ad"] for o in ONLISTE]]


def _bil_hacim(veri: Dict[str, Any], O: pd.DataFrame, Va: np.ndarray, kols: np.ndarray, ci: Dict[int, int]) -> np.ndarray:
    tarih = pd.DatetimeIndex(veri["tarih"])
    e = _sec_bilanco(veri)
    gr = {s: g.yayin.to_numpy("datetime64[ns]") for s, g in e.groupby("sembol", observed=True)}
    res = np.full(len(O), np.nan)
    sem = O["sembol"].astype(str).map(BK.bk_sembol).to_numpy()
    tt = pd.DatetimeIndex(O["tarih"]).to_numpy("datetime64[ns]")
    ti = O["t_i"].to_numpy(int); jj = O["j"].to_numpy(int)
    tnp = tarih.to_numpy("datetime64[ns]")
    for k in range(len(O)):
        d = gr.get(sem[k])
        if d is None:
            continue
        p = np.searchsorted(d, tt[k], side="right") - 1          # yayin <= t
        if p < 0:
            continue
        b = int(np.searchsorted(tnp, d[p], side="left"))          # yayin günü ya da sonraki ilk satır
        if b > ti[k] or ti[k] - b > 62 or b < 20:
            continue
        c = ci[jj[k]]
        vb = Va[b, c]
        base = Va[b - 20:b, c]
        if not np.isfinite(vb) or np.isfinite(base).sum() < 16:
            continue
        mb = np.nanmean(base)
        if mb > 0:
            res[k] = vb / mb
    return res


# ================================================================ denetim (sonuca bakmadan)
def _elle(veri: Dict[str, Any], oid: str) -> Dict[str, float]:
    """Bağımsız (düz döngü) yeniden hesap: 3 rastgele olay denetimi için seçili özellikler."""
    o = veri["olaylar"].loc[oid]; t = int(o.t_i); j = int(o.j)
    V = np.asarray(veri["V"][: t + 1, j], float); C = np.asarray(veri["C"][: t + 1, j], float)
    H = np.asarray(veri["H"][: t + 1, j], float); L = np.asarray(veri["L"][: t + 1, j], float)
    g = np.isfinite(V) & np.isfinite(C); V[~g] = np.nan; C[~g] = np.nan
    def ort(a, b):  # satır a..b dahil
        x = V[max(a, 0): b + 1]; return np.nanmean(x) if np.isfinite(x).sum() >= np.ceil(0.8 * (b - a + 1)) else np.nan
    res = {"v5_60": ort(t - 4, t) / ort(t - 64, t - 5), "v20_250": ort(t - 19, t) / ort(t - 269, t - 20)}
    x = V[t - 60:t]; res["vsin_60"] = V[t] / np.nanmedian(x) if np.isfinite(x).sum() >= 48 else np.nan
    rr = np.full(t + 1, np.nan); rr[1:] = C[1:] / C[:-1] - 1
    vy = np.nansum([V[d] for d in range(t - 19, t + 1) if rr[d] > 0]); vd = np.nansum([V[d] for d in range(t - 19, t + 1) if rr[d] < 0])
    res["yd_oran20"] = np.log(vy / vd) if vy > 0 and vd > 0 else np.nan
    cnt = 0
    for d in range(t - 59, t + 1):
        m = V[d - 60:d]
        if np.isfinite(m).sum() >= 48 and np.isfinite(V[d]) and V[d] > 3 * np.nanmedian(m):
            cnt += 1
    res["patl60"] = cnt
    num = den = 0.0
    for d in range(t - 19, t + 1):
        if np.isfinite(V[d]) and H[d] > L[d]:
            num += (2 * C[d] - H[d] - L[d]) / (H[d] - L[d]) * V[d]; den += V[d]
    res["clv_hacim20"] = num / den
    w = V[t - 59:t + 1]; a = int(np.nanargmax(w)); res["maxv_getiri60"] = rr[t - 59 + a]
    obv = np.cumsum([np.sign(rr[d]) * V[d] if np.isfinite(rr[d]) and np.isfinite(V[d]) else 0.0 for d in range(t - 59, t + 1)])
    res["obv_egim60"] = np.polyfit(np.arange(60), obv, 1)[0] / np.nanmean(w)
    return res


def denetim() -> Dict[str, Any]:
    V = BK.bk_veri_yukle()
    F = ozellik(V); O = V["olaylar"]
    sat = []
    for c in F.columns:
        for tur in ("ruzgar", "kontrol"):
            m = (O.tur == tur).to_numpy()
            for h in ("K1", "K2"):
                mm = m & (O.hucre == h).to_numpy()
                sat.append({"ozellik": c, "tur": tur, "hucre": h, "dolu": float(F.loc[mm, c].notna().mean())})
    dolu = pd.DataFrame(sat).pivot_table(index="ozellik", columns=["tur", "hucre"], values="dolu")
    yuzde = {}
    for c in F.columns:
        if c == "fh_uyum":
            yuzde[c] = F[c].value_counts(dropna=False).to_dict(); continue
        x = F[c].dropna().to_numpy(float)
        yuzde[c] = {f"p{q}": float(np.percentile(x, q)) for q in (1, 25, 50, 75, 99)} | {
            "sonsuz": int((~np.isfinite(F[c].to_numpy(float)) & F[c].notna().to_numpy()).sum()), "tekil": int(len(np.unique(x)))}
    rng = np.random.default_rng(404)
    adaylar = F.dropna(subset=["v20_250", "patl60", "obv_egim60"]).index
    ornek = list(rng.choice(adaylar, 3, replace=False))
    elle = {}
    for oid in ornek:
        e = _elle(V, oid)
        elle[oid] = {k: {"elle": float(v), "kod": float(F.loc[oid, k]),
                         "esit": bool(np.isclose(v, F.loc[oid, k], rtol=1e-6, equal_nan=True))} for k, v in e.items()}
    return {"dolu": dolu, "yuzde": yuzde, "elle": elle}


# ================================================================ koşu
def calistir() -> dict:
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
        if o["ad"] not in G["gecti"]:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        try:
            R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        except Exception as ex:  # noqa: BLE001
            log.exception("değerlendirme hatası %s", o["ad"])
            sonuc["ozellik"][o["ad"]] = {"durum": f"HATA: {type(ex).__name__}: {ex}"}; continue
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"], "tablo": t["ruzgar"]} for t in R["testler"]]
        log.info("değerlendirildi: %s (%d test)", o["ad"], len(R["testler"]))
    os.makedirs(BK.BK_AYAR["yol"]["aile"], exist_ok=True)
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


def _f(x: Any, d: int = 2) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{x:.{d}f}"


def rapor_tablosu() -> pd.DataFrame:
    """F4_sonuc.json + F4.pkl -> test başına bir satır (rapor tablosu). Yeni değerlendirme YAPMAZ."""
    s = json.load(open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), encoding="utf-8"))
    F = pd.read_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    Ol = BK.bk_veri_yukle()["olaylar"]
    ruz = Ol.index[Ol.tur == "ruzgar"]
    sat = []
    for ad, tl in s["ozellik"].items():
        if not isinstance(tl, list):
            sat.append({"ozellik": ad, "durum": tl.get("durum")}); continue
        for t in tl:
            b = t["tablo"]["birlesik"]; u, d = b["UC"], b["DIS"]
            sat.append({"ozellik": ad, "yon": t["yon"] if t["sinif"] is None else t["sinif"], "dolu": float(F.loc[ruz, ad].notna().mean()),
                        "n_UC": u["n"], "PBK_UC": u["P_BK"], "PBK_DIS": d["P_BK"], "KAT": t["KAT"], "p_KAT": t["p_KAT"],
                        "PBKy_UC": u["P_BKy"], "PBKy_DIS": d["P_BKy"], "NET": t["NET"], "p_NET": t["p_NET"], "OYN_KAT": t["OYN_KAT"],
                        "K1_KAT": t["K1"]["KAT"], "K1_NET": t["K1"]["NET"], "K2_KAT": t["K2"]["KAT"], "K2_NET": t["K2"]["NET"],
                        "fark_UC": u["ort_fark"], "fark_DIS": d["ort_fark"], "r60m_UC": u["ortanca_r60"], "r60m_DIS": d["ortanca_r60"],
                        "kon_KAT": t["kontrol"].get("KAT"), "kon_NET": t["kontrol"].get("NET"), **{f"S_{k}": v for k, v in t["S"].items()}})
    return pd.DataFrame(sat)


def rapor_md_satirlari(R: pd.DataFrame) -> List[str]:
    bas = ("| özellik | yön/sınıf | dolu % | UÇ n | P(BK) UÇ / dışı | KAT | p_KAT | P(BKy) UÇ / dışı | NET | p_NET | OYN-KAT | K1 KAT / NET | "
           "K2 KAT / NET | ort fark UÇ / dışı | ortanca r60 UÇ / dışı | kontrol KAT / NET |")
    out = [bas, "|" + "---|" * 16]
    for _, r in R.sort_values("NET", ascending=False).iterrows():
        out.append(f"| {r.ozellik} | {r.yon} | {100*r.dolu:.1f} | {r.n_UC} | {100*r.PBK_UC:.2f} / {100*r.PBK_DIS:.2f} | {_f(r.KAT)} | "
                   f"{_f(r.p_KAT, 3)} | {100*r.PBKy_UC:.2f} / {100*r.PBKy_DIS:.2f} | {_f(100*r.NET)} | {_f(r.p_NET, 3)} | {_f(r.OYN_KAT)} | "
                   f"{_f(r.K1_KAT)} / {_f(100*r.K1_NET)} | {_f(r.K2_KAT)} / {_f(100*r.K2_NET)} | {_f(100*r.fark_UC)} / {_f(100*r.fark_DIS)} | "
                   f"{_f(100*r.r60m_UC)} / {_f(100*r.r60m_DIS)} | {_f(r.kon_KAT)} / {_f(100*r.kon_NET) if r.kon_NET is not None else '-'} |")
    return out


if __name__ == "__main__":
    kom = sys.argv[1] if len(sys.argv) > 1 else "kos"
    if kom == "tablo":
        R = rapor_tablosu(); print("\n".join(rapor_md_satirlari(R)))
        R.to_csv(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}_tablo.csv"), index=False)
        sys.exit(0)
    if kom == "onliste":
        print(BK.bk_onliste_yaz(AILE, ONLISTE)["sha"])
    elif kom == "denetim":
        D = denetim()
        pd.set_option("display.width", 200)
        print(D["dolu"].round(3)); print(json.dumps(D["yuzde"], indent=0, default=str)); print(json.dumps(D["elle"], indent=1))
    else:
        s = calistir(); print(json.dumps(s["gelecek"], ensure_ascii=False)[:2000])
