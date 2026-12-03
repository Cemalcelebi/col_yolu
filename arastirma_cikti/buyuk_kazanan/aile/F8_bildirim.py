"""BK aile F8 — TAKVİM, BİLDİRİM, İÇERİDEN ALIM (aile/F8_bildirim.py).

Şablon: bk_aile_sablon.py (sıra değişmez). Komutlar (repo kökünden ya da bu dizinden):
  python F8_bildirim.py onliste      ön listeyi bir kez yazar (değiştirilemez)
  python F8_bildirim.py denetim      gelecek testi + özellik denetimi (kapsama, yüzdelikler, elle yeniden hesap, K10) -> F8_denetim.json
  python F8_bildirim.py degerlendir  her özellik bk_degerlendir ile YALNIZ BİR KEZ (F8_sonuc.json varsa durur) + özellik pkl

Veri yalnız BK.bk_veri_yukle() sözlüğünden; yan tablolarda yalnız yayin <= t satırları; matrislerde yalnız t_i ve öncesi satırlar.
Yan tablolar: sec_bildirim (SEC başvuru geçmişi; form, items, yayin; 1993+), k30_alim (Form 4 açık piyasa alımı, >= 10.000 USD; 2022-01+),
k28_bilanco (analist sürprizi; 2022-12+). Takvim günleri 'gün', işlem günleri 'satır'.
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; mühür dizini; git commit.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from typing import Any, Dict, List

import numpy as np
import pandas as pd

_BU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_BU))
import bk_ortak as BK  # noqa: E402

AILE = "F8"
log = logging.getLogger(f"col.bk_{AILE}")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s F8: %(message)s", "%H:%M:%S"))
    log.addHandler(_h); log.setLevel(logging.INFO); log.propagate = False

# ---------------------------------------------------------------- sabitler (ön liste formülleriyle aynı; DEĞİŞMEZ)
F8_AYAR: Dict[str, Any] = {
    "periyodik": ["10-Q", "10-K", "10-K405", "10-KSB", "10-QSB", "10QSB", "10KSB", "10-KT", "10-QT"],
    "kume_gun": 50,          # bilanço olayı kümesi: 8-K 2.02 ∪ periyodik; önceki küme başından > 50 gün sonra gelen tarih yeni olay
    "bayat_gun": 400,        # son periyodik / bilanço olayı bundan eskiyse NaN (düzenli bildirim yapmıyor)
    "tepki_bayat_gun": 100,  # son tepkili bilanço olayı t'den bu kadar eskiyse tepki özellikleri NaN
    "arz": ["S-1", "S-3", "S-3ASR", "F-1", "F-3", "F-3ASR", "S-1MEF", "S-3MEF", "424B1", "424B4", "424B5", "424B7"],
    "nt": ["NT 10-Q", "NT 10-K", "NT 10-Q/A", "NT 10-K/A", "NTN 10Q", "NTN 10K"],
    "s13d": ["SC 13D", "SCHEDULE 13D"], "s13g": ["SC 13G", "SCHEDULE 13G"],
    "siklik_haric": ["3", "4", "5", "3/A", "4/A", "5/A", "144", "144/A", "SC 13D", "SC 13D/A", "SC 13G", "SC 13G/A", "SCHEDULE 13D",
                     "SCHEDULE 13D/A", "SCHEDULE 13G", "SCHEDULE 13G/A", "424B2", "FWP"],
    "sikinti": ["1.03", "2.04", "3.01"], "duyuru": ["7.01", "8.01"],
    "k30_bas": "2022-01-01", "k28_bas": "2022-12-01",
    "hacim_kat": 2.0, "hacim_pencere": 20, "hacim_min": 10,
}

_ORT = "SEC başvuru geçmişi (sec_bildirim), yayin <= t; sembolün tablodaki ilk başvurusu <= t - pencere değilse NaN"
ONLISTE: List[Dict[str, Any]] = [
    {"ad": "gun_son_rapor", "formul": "t - son periyodik başvuru (10-Q / 10-K ailesi) günü, takvim günü; > 400 ise NaN. " + _ORT,
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "bilgi tazeliği: rapordan hemen sonra belirsizlik düşük, rapor yaklaştıkça olay riski (iki kuyruk) artar; yön bilinmiyor"},
    {"ad": "gun_sonraki_bilanco", "formul": "bilanço olayları = 8-K madde 2.02 ∪ periyodik başvuru günleri, sırayla kümelenir (küme başından > 50 gün = "
     "yeni olay; olay günü = küme başı). Tahmini sonraki olay = (t-365, t] içindeki İLK olay günü + 365; özellik = o gün - t (1..365); "
     "pencerede olay yoksa NaN", "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H17 Frazzini-Lamont (bildirim ayı primi) ve bildirim günü sıçraması: yaklaşan bilanço iki kuyruğu birden açar; yön bilinmiyor"},
    {"ad": "bilanco_60g", "formul": "gun_sonraki_bilanco <= 60 (1/0; NaN gun_sonraki_bilanco NaN ise)", "yon": "yuksek", "duzey": "hisse",
     "tur": "ikili", "hipotez": "H17: 60 günlük ölçüm penceresinde bilanço günü varsa sıçrama (büyük kazanç) olasılığı yüksek"},
    {"ad": "bilanco_sonrasi_20g", "formul": "son bilanço olayının (yukarıdaki küme tanımı; olay <= t) matris satırından t_i'ye kadar < 20 işlem "
     "günü (1/0); son olay > 400 gün önceyse NaN", "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "PEAD (Bernard-Thomas): bilanço sonrası ilk haftalarda sürüklenme; yönü tepkiye bağlı, burada yön bilinmiyor"},
    {"ad": "n8k_30", "formul": "(t-30, t] içinde form '8-K' (8-K/A hariç) sayısı. " + _ORT, "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "H19 O'Neil katalizör (8-K sayısı vekil): yakın haber akışı büyük hareketin habercisi"},
    {"ad": "n8k_90", "formul": "(t-90, t] içinde form '8-K' sayısı. " + _ORT, "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "H19 O'Neil katalizör (8-K sayısı vekil)"},
    {"ad": "m101_90", "formul": "(t-90, t] içinde items alanında '1.01' (önemli kesin sözleşme) geçen 8-K var (1/0). " + _ORT,
     "yon": "yuksek", "duzey": "hisse", "tur": "ikili", "hipotez": "H19 katalizör: isimli / önemli sözleşme (YEOTK 'sıkı dosya' profili)"},
    {"ad": "m302_90", "formul": "(t-90, t] içinde items '3.02' (kayıtsız pay satışı, PIPE) geçen 8-K var (1/0). " + _ORT,
     "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "seyrelme (Loughran-Ritter: ihraç sonrası düşük getiri) ile finanse edilmiş büyüme (küçük biyoteknoloji) çelişir; yön bilinmiyor"},
    {"ad": "m502_90", "formul": "(t-90, t] içinde items '5.02' (yönetici / yönetim kurulu değişimi) geçen 8-K var (1/0). " + _ORT,
     "yon": "iki", "duzey": "hisse", "tur": "ikili", "hipotez": "yönetim değişimi: dönüş hikâyesi ya da sıkıntı; yön bilinmiyor"},
    {"ad": "m7801_90", "formul": "(t-90, t] içinde items '7.01' ya da '8.01' (duyuru) geçen 8-K sayısı. " + _ORT, "yon": "iki",
     "duzey": "hisse", "tur": "surekli", "hipotez": "H19 katalizör / duyuru akışı; çok sık duyuru tanıtım (promosyon) da olabilir: yön bilinmiyor"},
    {"ad": "sikinti_90", "formul": "(t-90, t] içinde items '1.03' (iflas), '2.04' (temerrüt tetikleyicisi) ya da '3.01' (kottan çıkma "
     "uyarısı) geçen 8-K var (1/0). " + _ORT, "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "sıkıntı işareti: piyango (iki kuyruk) — sıkıntıdaki hisse ya batar ya sert döner; yön bilinmiyor"},
    {"ad": "arz_90", "formul": "(t-90, t] içinde arz başvurusu (S-1, S-3, S-3ASR, F-1, F-3, F-3ASR, S-1MEF, S-3MEF, 424B1, 424B4, 424B5 "
     "(ATM / raf çekişi vekili), 424B7; değişiklikler ve 424B2 banka notları hariç) var (1/0). " + _ORT, "yon": "iki", "duzey": "hisse",
     "tur": "ikili", "hipotez": "seyrelme hazırlığı (Loughran-Ritter; uygulayıcı: ATM satış baskısı) ya da yükseliş sonrası sermaye artırımı; yön bilinmiyor"},
    {"ad": "arz_365_gun", "formul": "(t-365, t] içinde arz başvurusu (arz_90 form listesi) yapılan AYRI GÜN sayısı. " + _ORT,
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "seri ihraççı (ATM ağırlıklı küçük hisse): seyrelme baskısı ve piyango oynaklığı; UÇ = en sık ihraç edenler"},
    {"ad": "nt_365", "formul": "(t-365, t] içinde geç bildirim (NT 10-Q, NT 10-K ve /A, NTN) var (1/0). " + _ORT, "yon": "iki",
     "duzey": "hisse", "tur": "ikili", "hipotez": "geç bildirim sonrası olumsuz getiri (muhasebe sorunu) ile sıkıntı piyangosu; yön bilinmiyor"},
    {"ad": "siklik_oran", "formul": "(n90 + 1) / (n_onceki * 90 / 365 + 1); n90 = (t-90, t] başvuru sayısı, n_onceki = (t-455, t-90] başvuru "
     "sayısı; içeriden (3/4/5/144 ve /A), 13D / 13G, 424B2 ve FWP hariç bütün formlar. Pencere 455 gün. " + _ORT, "yon": "iki",
     "duzey": "hisse", "tur": "surekli", "hipotez": "başvuru sıklığının artışı = şirket olayı (birleşme, ihraç, sözleşme) yoğunlaşması; yön bilinmiyor"},
    {"ad": "ortak_13d_180", "formul": "(t-180, t] içinde SC 13D / SCHEDULE 13D (ilk başvuru; /A hariç) var (1/0). " + _ORT, "yon": "yuksek",
     "duzey": "hisse", "tur": "ikili", "hipotez": "aktivist / kontrol niyetli büyük ortak girişi (Brav ve diğ. 13D duyuru primi)"},
    {"ad": "ortak_13g_180", "formul": "(t-180, t] içinde SC 13G / SCHEDULE 13G (ilk başvuru; /A hariç) var (1/0). " + _ORT, "yon": "yuksek",
     "duzey": "hisse", "tur": "ikili", "hipotez": "yeni pasif büyük ortak (>%5) girişi: kurumsal alım baskısı (H20 kurumsal sponsorluk vekili)"},
    {"ad": "iceriden_90", "formul": "k30_alim (Form 4 açık piyasa alımı, >= 10.000 USD) yayin (başvuru günü) (t-90, t] içinde var (1/0); "
     "t - 90 < 2022-01-01 ise NaN", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H14 içeriden alım bilgilidir (Lakonishok-Lee; Cohen-Malloy-Pomorski fırsatçı alım); rutin / fırsatçı ayrımı 3 yıl geçmiş ister, k30 2022'de başlar: ayrım yapılamadı"},
    {"ad": "iceriden_180", "formul": "k30_alim yayin (t-180, t] içinde var (1/0); t - 180 < 2022-01-01 ise NaN", "yon": "yuksek",
     "duzey": "hisse", "tur": "ikili", "hipotez": "H14 içeriden alım (daha uzun pencere)"},
    {"ad": "iceriden_tutar_180", "formul": "log10(1 + (t-180, t] içindeki k30 alımlarının toplam 'deger' USD); alım yoksa 0; t - 180 < 2022-01-01 ise NaN",
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "H14: büyük tutarlı içeriden alım daha bilgili (inanç büyüklüğü)"},
    {"ad": "iceriden_alici_180", "formul": "(t-180, t] içinde k30 alımı yapan AYRI içeriden kişi (cik) sayısı; yoksa 0; t - 180 < 2022-01-01 ise NaN",
     "yon": "yuksek", "duzey": "hisse", "tur": "surekli", "hipotez": "H14: küme alımı (birden çok içeriden) tek alımdan bilgili"},
    {"ad": "bilanco_tepki", "formul": "tepkisi tamamlanmış son bilanço olayı (olay satırı e, e+1 <= t_i; olay günü >= t-100): C[e+1] / C[e-1] - 1 "
     "(C[e-1] geçersizse en çok 5 satır önceki son geçerli kapanış; C[e+1] geçersizse NaN); e = olay gününe eşit ya da sonraki ilk işlem satırı",
     "yon": "iki", "duzey": "hisse", "tur": "surekli",
     "hipotez": "PEAD: güçlü bilanço tepkisi sonrası sürüklenme (YEOTK 'bilanço günü güçlü tepki'); sert tepki iki kuyruk da olabilir"},
    {"ad": "bilanco_bosluk_yukari", "formul": "aynı olayda d = e ya da e+1 için O[d] > H[d-1] (gerçek yukarı boşluk) varsa 1, yoksa 0 (girdiler "
     "geçersizse NaN)", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H17 bilanço günü boşluğu; uygulayıcı 'earnings gap-up' (O'Neil / Minervini)"},
    {"ad": "bilanco_bosluk_hacim", "formul": "aynı olayda d = e ya da e+1 için O[d] > H[d-1] VE V[d] >= 2 x ortalama V (e-20..e-1, en az 10 geçerli "
     "bar) varsa 1, yoksa 0", "yon": "yuksek", "duzey": "hisse", "tur": "ikili",
     "hipotez": "H17 Frazzini-Lamont vekili: bildirim günü hacim sıçraması + boşluk = sonraki prim"},
    {"ad": "k28_surpriz", "formul": "k28_bilanco son satırı (yayin <= t, yayin >= t-100) 'surpriz' (analist beklentisine göre %); t-100 < 2022-12-01 ise "
     "NaN (yalnız K2)", "yon": "yuksek", "duzey": "hisse", "tur": "surekli",
     "hipotez": "SUE / PEAD: olumlu analist sürprizi sonrası sürüklenme (YEOTK 'son çeyrek ivmesi'); yalnız K2"},
]


# ---------------------------------------------------------------- yardımcılar
def _gun(x) -> np.ndarray:
    """datetime -> takvim günü tamsayı (1970'ten)."""
    return pd.DatetimeIndex(x).values.astype("datetime64[D]").astype(np.int64)


def _sozluk(sem: np.ndarray, gun: np.ndarray, *ek: np.ndarray) -> Dict[str, tuple]:
    """sembol -> (sıralı gün dizisi, ek diziler aynı sırayla)."""
    if len(sem) == 0:
        return {}
    s = pd.Series(np.asarray(sem).astype(str))
    sira = np.lexsort((gun, s.to_numpy()))
    s2 = s.to_numpy()[sira]; g2 = gun[sira]; e2 = [np.asarray(e)[sira] for e in ek]
    sinir = np.flatnonzero(np.r_[True, s2[1:] != s2[:-1], True])
    return {s2[a]: (g2[a:b], *[e[a:b] for e in e2]) for a, b in zip(sinir[:-1], sinir[1:])}


def _say(D: Dict[str, tuple], sem: np.ndarray, t: np.ndarray, W: int, ayri_gun: bool = False) -> np.ndarray:
    """(t-W, t] içindeki satır (ya da ayrı gün) sayısı; sembol sözlükte yoksa 0 (geçerlilik ayrıca)."""
    out = np.zeros(len(t))
    for s in np.unique(sem):
        if s not in D:
            continue
        m = sem == s; g = D[s][0]
        if ayri_gun:
            g = np.unique(g)
        out[m] = np.searchsorted(g, t[m], "right") - np.searchsorted(g, t[m] - W, "right")
    return out


def _kumele(g: np.ndarray, esik: int) -> np.ndarray:
    """Sıralı benzersiz günlerden olay başları (önceki olay başından > esik gün sonra gelen = yeni olay). Yalnız geriye bakar."""
    bas: List[int] = []
    for d in g:
        if not bas or d - bas[-1] > esik:
            bas.append(int(d))
    return np.asarray(bas, np.int64)


def _sec_hazirla(yan) -> Dict[str, Any]:
    x = yan["sec_bildirim"]
    sem = x.sembol.astype(str).to_numpy(); gun = _gun(x.yayin); form = x.form.astype(str).to_numpy()
    items = x["items"].astype(str).to_numpy()
    A = F8_AYAR
    ilk = pd.Series(gun).groupby(sem).min().to_dict()   # sembolün tablodaki ilk başvurusu (kesikte de aynı: yalnız <= t satırlar)
    is8k = form == "8-K"
    itset = pd.Series(items[is8k])
    def madde(kodlar):
        pat = r"(?:^|,)\s*(?:" + "|".join(k.replace(".", r"\.") for k in kodlar) + r")\s*(?:,|$)"
        b = np.zeros(len(x), bool); b[is8k] = itset.str.contains(pat, regex=True).to_numpy(); return b
    m = {"8k": is8k, "101": madde(["1.01"]), "202": madde(["2.02"]), "302": madde(["3.02"]), "502": madde(["5.02"]),
         "7801": madde(A["duyuru"]), "sikinti": madde(A["sikinti"]),
         "arz": np.isin(form, A["arz"]), "nt": np.isin(form, A["nt"]), "s13d": np.isin(form, A["s13d"]), "s13g": np.isin(form, A["s13g"]),
         "siklik": ~np.isin(form, A["siklik_haric"]), "periyodik": np.isin(form, A["periyodik"])}
    D = {k: _sozluk(sem[v], gun[v]) for k, v in m.items()}
    # bilanço olayları: 8-K 2.02 ∪ periyodik; sembol başına kümelenmiş olay başları
    b = m["202"] | m["periyodik"]
    Db = _sozluk(sem[b], gun[b])
    D["bilanco"] = {s: (_kumele(np.unique(v[0]), A["kume_gun"]),) for s, v in Db.items()}
    return {"D": D, "ilk": ilk}


def _son_once(D: Dict[str, tuple], sem: np.ndarray, t: np.ndarray) -> np.ndarray:
    """t ya da öncesindeki son gün (yoksa NaN)."""
    out = np.full(len(t), np.nan)
    for s in np.unique(sem):
        if s not in D:
            continue
        m = sem == s; g = D[s][0]; k = np.searchsorted(g, t[m], "right") - 1
        out[m] = np.where(k >= 0, g[np.clip(k, 0, None)], np.nan)
    return out


# ---------------------------------------------------------------- özellik
def ozellik(veri: dict) -> pd.DataFrame:
    """F8 özellikleri; yalnız veri sözlüğü, yan tablolarda yayin <= t, matrislerde satır <= t_i."""
    A = F8_AYAR
    O = veri["olaylar"]; n = len(O)
    sem = O.sembol.astype(str).map(BK.bk_sembol).to_numpy(); t = _gun(O.tarih); ti = O.t_i.to_numpy(np.int64); jj = O.j.to_numpy(np.int64)
    F = pd.DataFrame(index=O.index)
    yan = veri["yan"]
    # yan tablolar: geleceğe bakmaya karşı ikinci kilit — her olayda yalnız yayin <= t satırları sayılır (searchsorted 'right' t ile)
    S = _sec_hazirla(yan); D = S["D"]
    ilk = np.array([S["ilk"].get(s, np.nan) for s in sem], float)

    def gecerli(W: int) -> np.ndarray:
        return np.isfinite(ilk) & (ilk <= t - W)

    # --- periyodik rapor tazeliği
    son_p = _son_once(D["periyodik"], sem, t); g = t - son_p
    F["gun_son_rapor"] = np.where(np.isfinite(g) & (g <= A["bayat_gun"]), g, np.nan)
    # --- bilanço olayları (küme başları)
    Bo = D["bilanco"]
    tarih = veri["tarih"]; tgun = _gun(tarih)
    sonraki = np.full(n, np.nan); son_olay = np.full(n, np.nan); son_olay_satir = np.full(n, np.nan)
    tep = np.full(n, np.nan); bos = np.full(n, np.nan); bosh = np.full(n, np.nan)
    C, Om, H, Vm = veri["C"], veri["O"], veri["H"], veri["V"]
    for s in np.unique(sem):
        if s not in Bo:
            continue
        ev = Bo[s][0]; idx = np.flatnonzero(sem == s)
        ev_satir = np.searchsorted(tgun, ev, "left")   # olay gününe eşit ya da sonraki ilk işlem satırı
        for i in idx:
            k = np.searchsorted(ev, t[i], "right")    # olay <= t sayısı
            if k == 0:
                continue
            gecmis = ev[:k]
            p = gecmis[gecmis > t[i] - 365]
            if len(p):
                sonraki[i] = p[0] + 365 - t[i]
            if t[i] - gecmis[-1] <= A["bayat_gun"]:
                son_olay[i] = gecmis[-1]; son_olay_satir[i] = ev_satir[k - 1]
            # tepkisi tamamlanmış son olay: e + 1 <= t_i
            es = ev_satir[:k]; ok = np.flatnonzero((es + 1 <= ti[i]) & (es >= 21) & (gecmis >= t[i] - A["tepki_bayat_gun"]))
            if not len(ok):
                continue
            e = int(es[ok[-1]]); j = int(jj[i])
            c_on = np.asarray(C[e - 6:e, j], float)  # e-6..e-1
            c_on = c_on[np.isfinite(c_on)]
            c_son = float(C[e + 1, j])
            if len(c_on) and np.isfinite(c_son):
                tep[i] = c_son / c_on[-1] - 1.0
            o2 = np.asarray(Om[e:e + 2, j], float); h_on = np.asarray(H[e - 1:e + 1, j], float); v2 = np.asarray(Vm[e:e + 2, j], float)
            vp = np.asarray(Vm[e - A["hacim_pencere"]:e, j], float); vp = vp[np.isfinite(vp)]
            vm = vp.mean() if len(vp) >= A["hacim_min"] else np.nan
            gap = [(o2[d] > h_on[d]) if np.isfinite(o2[d]) and np.isfinite(h_on[d]) else np.nan for d in range(2)]
            gv = [float(gap[d] and v2[d] >= A["hacim_kat"] * vm) if np.isfinite(gap[d]) and np.isfinite(v2[d]) and np.isfinite(vm) else np.nan
                  for d in range(2)]
            if any(np.isfinite(gap)):
                bos[i] = float(np.nanmax(gap))
            if any(np.isfinite(gv)):
                bosh[i] = float(np.nanmax(gv))
    F["gun_sonraki_bilanco"] = sonraki
    F["bilanco_60g"] = np.where(np.isfinite(sonraki), (sonraki <= 60).astype(float), np.nan)
    F["bilanco_sonrasi_20g"] = np.where(np.isfinite(son_olay_satir), ((ti - son_olay_satir) < 20).astype(float), np.nan)
    # --- 8-K sayıları ve maddeler
    def say(k, W, ikili=False, ayri=False):
        v = _say(D[k], sem, t, W, ayri)
        if ikili:
            v = (v > 0).astype(float)
        return np.where(gecerli(W), v, np.nan)
    F["n8k_30"] = say("8k", 30); F["n8k_90"] = say("8k", 90)
    F["m101_90"] = say("101", 90, True); F["m302_90"] = say("302", 90, True); F["m502_90"] = say("502", 90, True)
    F["m7801_90"] = say("7801", 90); F["sikinti_90"] = say("sikinti", 90, True)
    F["arz_90"] = say("arz", 90, True); F["arz_365_gun"] = say("arz", 365, ayri=True)
    F["nt_365"] = say("nt", 365, True)
    n90 = _say(D["siklik"], sem, t, 90); n455 = _say(D["siklik"], sem, t, 455)
    F["siklik_oran"] = np.where(gecerli(455), (n90 + 1.0) / ((n455 - n90) * 90.0 / 365.0 + 1.0), np.nan)
    F["ortak_13d_180"] = say("s13d", 180, True); F["ortak_13g_180"] = say("s13g", 180, True)
    # --- içeriden alım (k30)
    k = yan["k30_alim"]
    k30 = _sozluk(k.sembol.astype(str).map(BK.bk_sembol).to_numpy(), _gun(k.yayin), k.deger.to_numpy(float), k.cik.astype(str).to_numpy())
    kb = int(_gun([pd.Timestamp(A["k30_bas"])])[0])
    var90 = np.zeros(n); var180 = np.zeros(n); tut = np.zeros(n); alc = np.zeros(n)
    for s in np.unique(sem):
        if s not in k30:
            continue
        g, dg, ck = k30[s]; idx = np.flatnonzero(sem == s)
        for i in idx:
            b = np.searchsorted(g, t[i], "right")
            a90 = np.searchsorted(g, t[i] - 90, "right"); a180 = np.searchsorted(g, t[i] - 180, "right")
            var90[i] = float(b > a90); var180[i] = float(b > a180)
            tut[i] = dg[a180:b].sum(); alc[i] = len(set(ck[a180:b]))
    F["iceriden_90"] = np.where(t - 90 >= kb, var90, np.nan)
    F["iceriden_180"] = np.where(t - 180 >= kb, var180, np.nan)
    F["iceriden_tutar_180"] = np.where(t - 180 >= kb, np.log10(1.0 + tut), np.nan)
    F["iceriden_alici_180"] = np.where(t - 180 >= kb, alc, np.nan)
    # --- bilanço tepkisi (fiyat matrisi)
    F["bilanco_tepki"] = tep; F["bilanco_bosluk_yukari"] = bos; F["bilanco_bosluk_hacim"] = bosh
    # --- k28 analist sürprizi
    q = yan["k28_bilanco"]
    k28 = _sozluk(q.sembol.astype(str).map(BK.bk_sembol).to_numpy(), _gun(q.yayin), q.surpriz.to_numpy(float))
    qb = int(_gun([pd.Timestamp(A["k28_bas"])])[0]); sur = np.full(n, np.nan)
    for s in np.unique(sem):
        if s not in k28:
            continue
        g, sp = k28[s]; idx = np.flatnonzero(sem == s)
        b = np.searchsorted(g, t[idx], "right") - 1
        okk = (b >= 0)
        bb = np.clip(b, 0, None)
        sur[idx] = np.where(okk & (g[bb] >= t[idx] - 100), sp[bb], np.nan)
    F["k28_surpriz"] = np.where(t - 100 >= qb, sur, np.nan)
    eksik = [o["ad"] for o in ONLISTE if o["ad"] not in F.columns]
    if eksik:
        raise BK.BKHata(f"ön listede olup hesaplanmayan özellik: {eksik}")
    return F[[o["ad"] for o in ONLISTE]].astype(float)


# ---------------------------------------------------------------- aşamalar
def _yol(ad: str) -> str:
    return os.path.join(BK.BK_AYAR["yol"]["aile"], ad)


def asama_onliste() -> Dict[str, Any]:
    yol_ol = os.path.join(BK.BK_AYAR["yol"]["onliste"], f"{AILE}_onliste.json")
    if os.path.exists(yol_ol):
        L = BK.bk_onliste_oku(AILE); log.info("ön liste zaten var (sha %s)", L["sha"][:12]); return L
    return BK.bk_onliste_yaz(AILE, ONLISTE)


def _elle(V: dict, oid: str) -> Dict[str, float]:
    """Bağımsız (pandas filtreli, döngüsüz sözlük kullanmayan) yeniden hesap: seçili özellikler."""
    o = V["olaylar"].loc[oid]; s = BK.bk_sembol(o.sembol); t = pd.Timestamp(o.tarih)
    x = V["yan"]["sec_bildirim"]; x = x[(x.sembol.astype(str) == s) & (x.yayin <= t)]
    f = x.form.astype(str); it = x["items"].astype(str)
    ilk = x.yayin.min()
    def pen(W):
        return (x.yayin > t - pd.Timedelta(days=W))
    r: Dict[str, float] = {}
    ok = lambda W: pd.notna(ilk) and ilk <= t - pd.Timedelta(days=W)  # noqa: E731
    r["n8k_90"] = float(((f == "8-K") & pen(90)).sum()) if ok(90) else np.nan
    r["m101_90"] = float((((f == "8-K") & pen(90)) & it.apply(lambda z: "1.01" in [u.strip() for u in z.split(",")])).any()) if ok(90) else np.nan
    r["arz_365_gun"] = float(x[f.isin(F8_AYAR["arz"]) & pen(365)].yayin.nunique()) if ok(365) else np.nan
    p = x[f.isin(F8_AYAR["periyodik"])].yayin.max()
    r["gun_son_rapor"] = float((t - p).days) if pd.notna(p) and (t - p).days <= 400 else np.nan
    k = V["yan"]["k30_alim"]; k = k[(k.sembol.astype(str) == s) & (k.yayin <= t) & (k.yayin > t - pd.Timedelta(days=180))]
    gec = t - pd.Timedelta(days=180) >= pd.Timestamp("2022-01-01")
    r["iceriden_alici_180"] = float(k.cik.nunique()) if gec else np.nan
    r["iceriden_tutar_180"] = float(np.log10(1 + k.deger.sum())) if gec else np.nan
    return r


def asama_denetim() -> Dict[str, Any]:
    L = asama_onliste()
    V = BK.bk_veri_yukle()
    G = BK.bk_gelecek_testi(ozellik, aile=AILE, veri_tam=V)
    log.info("gelecek testi: geçti %d, red %s", len(G["gecti"]), G["red"])
    F = ozellik(V); O = V["olaylar"]
    den: Dict[str, Any] = {"onliste_sha": L["sha"], "gelecek": {"gecti": G["gecti"], "red": G["red"], "kesikler": G["kesikler"]}, "ozellik": {}}
    for c in F.columns:
        d = {}
        for tur in ("ruzgar", "kontrol"):
            for h in ("K1", "K2"):
                m = (O.tur == tur) & (O.hucre == h)
                d[f"dolu_{tur}_{h}"] = round(float(F.loc[m, c].notna().mean()), 4)
        v = F.loc[O.tur == "ruzgar", c].dropna()
        d["yuzdelik_1_25_50_75_99"] = [round(float(z), 4) for z in np.percentile(v, [1, 25, 50, 75, 99])] if len(v) else None
        d["ortalama"] = round(float(v.mean()), 4) if len(v) else None
        d["sonsuz"] = int(np.isinf(F[c].to_numpy()).sum()); d["farkli_deger"] = int(v.nunique())
        den["ozellik"][c] = d
    # elle yeniden hesap: 3 rastgele olay (sec dolu) + 2 rastgele K2 olayı (k30 penceresi dolu)
    rng = np.random.default_rng(8)
    havuz = O.index[(O.tarih >= "2016-01-01")].to_numpy(); havuz2 = O.index[O.tarih >= "2022-07-01"].to_numpy()
    secim = list(rng.choice(havuz, 3, replace=False)) + list(rng.choice(havuz2, 2, replace=False))
    el = []
    for oid in secim:
        r = _elle(V, oid)
        el.append({"olay": str(oid), "sembol": str(O.loc[oid, "sembol"]), "tarih": str(O.loc[oid, "tarih"].date()),
                   **{k: {"elle": r[k], "kod": float(F.loc[oid, k])} for k in r}})
    den["elle"] = el
    den["elle_esit"] = bool(all(((np.isnan(v["elle"]) and np.isnan(v["kod"])) or abs(v["elle"] - v["kod"]) < 1e-9)
                                for e in el for k, v in e.items() if isinstance(v, dict)))
    # K10: 5 rastgele 8-K satırı, ham items ve ayrıştırma
    x = V["yan"]["sec_bildirim"]; e8 = x[(x.form.astype(str) == "8-K") & (x.yayin >= "2015-01-01")]
    ornek = e8.sample(5, random_state=10)
    k10 = []
    for _, r in ornek.iterrows():
        its = [u.strip() for u in str(r["items"]).split(",")]
        k10.append({"sembol": str(r.sembol), "cik": int(r.cik), "yayin": str(r.yayin.date()), "items_ham": str(r["items"]),
                    "1.01": "1.01" in its, "2.02": "2.02" in its, "3.02": "3.02" in its, "5.02": "5.02" in its,
                    "7.01/8.01": bool({"7.01", "8.01"} & set(its)), "sikinti": bool({"1.03", "2.04", "3.01"} & set(its))})
    den["K10"] = k10
    # K10 bağımsız sağlama: regex ayrıştırması ile split ayrıştırması bütün 8-K'larda aynı mı (madde 1.01, 3.02)
    its_all = e8["items"].astype(str)
    sp = its_all.str.split(",").apply(lambda z: {u.strip() for u in z})
    for kod in ("1.01", "3.02", "5.02", "2.02"):
        rx = its_all.str.contains(r"(?:^|,)\s*" + kod.replace(".", r"\.") + r"\s*(?:,|$)", regex=True)
        den.setdefault("K10_regex_split_fark", {})[kod] = int((rx != sp.apply(lambda z: kod in z)).sum())
    with open(_yol(f"{AILE}_denetim.json"), "w", encoding="utf-8") as f:
        json.dump(den, f, ensure_ascii=False, indent=1, default=str)
    return den


def asama_degerlendir() -> Dict[str, Any]:
    yol_s = _yol(f"{AILE}_sonuc.json")
    if os.path.exists(yol_s):
        raise BK.BKHata(f"{yol_s} var: değerlendirme yalnız bir kez yapılır")
    L = BK.bk_onliste_oku(AILE)
    V = BK.bk_veri_yukle()
    den = json.load(open(_yol(f"{AILE}_denetim.json"), encoding="utf-8"))
    gecti = set(den["gelecek"]["gecti"])
    F = ozellik(V)
    os.makedirs(BK.BK_AYAR["yol"]["ozellik"], exist_ok=True)
    F.to_pickle(os.path.join(BK.BK_AYAR["yol"]["ozellik"], f"{AILE}.pkl"))
    sonuc = {"aile": AILE, "onliste_sha": L["sha"], "gelecek": den["gelecek"], "ozellik": {}}
    for o in L["liste"]:
        if o["ad"] not in gecti:
            sonuc["ozellik"][o["ad"]] = {"durum": "GELECEĞE BAKIYOR — değerlendirilmedi"}; continue
        try:
            R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        except Exception as ex:  # noqa: BLE001
            log.error("%s değerlendirilemedi: %s", o["ad"], ex)
            sonuc["ozellik"][o["ad"]] = {"durum": f"HATA: {ex}"}; continue
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"], "tam": t["ruzgar"]} for t in R["testler"]]
        log.info("değerlendirildi: %s", o["ad"])
    with open(yol_s, "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    return sonuc


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "denetim"
    try:
        r = {"onliste": asama_onliste, "denetim": asama_denetim, "degerlendir": asama_degerlendir}[a]()
        print(json.dumps(r, ensure_ascii=False, indent=1, default=str)[:6000])
    except Exception:
        log.exception("F8 %s başarısız", a); sys.exit(1)
