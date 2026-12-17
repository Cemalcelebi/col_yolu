# -*- coding: utf-8 -*-
"""GÖZ ÖĞREN — KOL B (SONRASI) ölçümü.

İş tanımı (harfiyen): arastirma_cikti/goz_ogren/GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md (ölçümden önce commit 65e69ec).
Soru: DONDURULMUŞ sınav modelinin (/tmp/goz_ogren/sinav/model.pkl; yeniden eğitilmez) 'Cemal'in çölü' dediği bölgeden sonra
fiyat, aynı gün aynı türden bölgesiz hisseden farklı mı (yön ve sertlik)?

Komutlar (SIRA ZORUNLU; her komut bir öncekinin diskteki çıktısı yoksa durur):
  python arastirma_cikti/goz_ogren/goz_ogren_kolb.py test         # yapay seri sınamaları + 1.000 kararlık kesme testi
  python arastirma_cikti/goz_ogren/goz_ogren_kolb.py olay         # bütün hisselerde puanlama + olay listesi (GETİRİ YOK)
  python arastirma_cikti/goz_ogren/goz_ogren_kolb.py plasebo      # olay yerine aynı gün aynı hücreden olaysız hisse (500)
  python arastirma_cikti/goz_ogren/goz_ogren_kolb.py kalibrasyon  # plasebo çekimlerine +%3 / +%5 gömülünce yakalama
  python arastirma_cikti/goz_ogren/goz_ogren_kolb.py olc          # gerçek sonuç (plasebo + kalibrasyon diskte yoksa durur)
  python arastirma_cikti/goz_ogren/goz_ogren_kolb.py rapor        # GOZ_OGREN_KOL_B_RAPOR.md + kolb_ozet.json

goz_ogren.py import edilir; onun çalışan koduna dokunulmaz (pencere üretimi, süzgeçler, özellik işlevi aynen kullanılır).
Mimari (KURAL_MOTORU): bütün sabitler GK_E'de; her adım bir işlev; hatalar GKHata ile durur; her adım loglanır.
Ara dosyalar /tmp/goz_ogren/kolb (repoya girmez). Repoya: bu kod, rapor, kolb_ozet.json.
"""
from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")   # 2 çekirdek: süreç başına tek iş parçacığı (iki süreçli puanlama)

import json
import logging
import pickle
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goz_ogren as GO  # noqa: E402

# ============================================================ 0) KURALLAR (ön kayıttan; sonuç görülmeden)
GK_SURUM = "goz_ogren_kolb v1.0 (2026-12-17)"
GK_E: Dict[str, Any] = {
    "tohum": 20261217,
    "kesim": "2026-08-31",                       # fiyatlar 31.08.2026'da kesilir (ön kayıt §2)
    "tekil": {"1D": 20, "1W": 10},              # aynı hisse + periyotta olaydan sonra bu kadar mum içinde yeni olay yok
    "egitim_ortusme": 20,                        # eğitim penceresiyle 20 mumdan ÇOK örtüşen olay 'eğitimde görülmüş'
    "ufuk": 15, "ufuk_uzun": 60,                  # M2 ufku; 60 yalnız günlükte (haftalıkta 15 hafta tek ufuk)
    "oyn_n": 60,                                  # son 60 mumun getiri oynaklığı
    "dusus_n": 250,                               # son 250 mumun tepesinden düşüş
    "mom_n": 60,                                  # ikinci eş: 60 mum momentum
    "es_min": 5,                                  # hücrede en az 5 eş; yoksa 'eşsiz'
    "es_olaysiz_mum": 20,                         # eş: son 20 mumda olayı yok
    "gun_once": 60, "esik10": 0.10,               # önce +%10 / önce -%10 (60 gün içinde; günlük mumla)
    "gun_uzun": 250, "kat2": 1.0, "yari": -0.5,   # 250 günde +%100 / -%50
    "donem": [("bas-2019", None, "2019-12-31"), ("2020-2022", "2020-01-01", "2022-12-31"), ("2023-2026.08", "2023-01-01", "2026-08-31")],
    "boot": 2000, "plasebo_n": 500, "kalib": [0.03, 0.05],
    "n_min": 100, "n_hucre": 30, "etki": 0.10,
    "plasebo_alt_pay": 0.10, "plasebo_yanlilik": 0.01, "kalib_guc": 0.80,
    "dus60": -0.20,                               # 'düşen hisse': son 60 mumda -%20 ve altı
    "fon_esik": 0.05,                             # 'fon payı yüksek': K25 eşiği (%5)
    "kilitli_esik": 0.20,                         # sınavdaki kilitli mum süzgeci
    "is_parcasi": 2,
    "tolerans": 1e-12,                            # kayan nokta: E'yi tanımlayan sayfa yeniden hesapta 1,1e-16 altta kaldı (HATA)
}
GK_KOK = GO.GO_KOK
GK_REPO = GO.GO_REPO
GK_SDIR = os.path.join(GO.GO_TMP, "sinav")
GK_DIR = os.path.join(GO.GO_TMP, "kolb")
GK_MODEL = os.path.join(GK_SDIR, "model.pkl")
GK_ANAHTAR = os.path.join(GK_KOK, "goz_ogren_sinav_anahtar.json")
GK_ONKAYIT = os.path.join(GK_KOK, "GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md")
GK_FON29 = os.path.join(GK_REPO, "arastirma_cikti", "iz_ara", "fon_tasfiye", "g9_ozet_v1.csv")
GK_RAPOR = os.path.join(GK_KOK, "GOZ_OGREN_KOL_B_RAPOR.md")
GK_OZET = os.path.join(GK_KOK, "kolb_ozet.json")
GK_SATIR = os.path.join(GK_DIR, "kolb_satir.csv.gz")
os.makedirs(GK_DIR, exist_ok=True)


class GKHata(Exception):
    """Bu modülün bütün durdurucu hataları."""


_LOG = logging.getLogger("goz_ogren_kolb")
if not _LOG.handlers:
    _LOG.setLevel(logging.INFO)
    _f = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    _h1 = logging.StreamHandler(sys.stdout)
    _h1.setFormatter(_f)
    _h2 = logging.FileHandler(os.path.join(GK_DIR, "kolb.log"), encoding="utf-8")
    _h2.setFormatter(_f)
    _LOG.addHandler(_h1)
    _LOG.addHandler(_h2)


def _yaz(ad: str, obj: Any) -> None:
    with open(os.path.join(GK_DIR, ad), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)


def _oku(ad: str) -> Any:
    yol = os.path.join(GK_DIR, ad)
    if not os.path.exists(yol):
        raise GKHata(f"dosya yok: {yol} (sıra: test -> olay -> plasebo -> kalibrasyon -> olc -> rapor)")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def _uzunluklar() -> Dict[str, List[int]]:
    """Sınav aday üretimindeki pencere uzunlukları (sınavla aynı)."""
    return {k: [int(x) for x in v] for k, v in GO._oku_json(os.path.join(GK_SDIR, "sonuc_aday.json"))["uzunluklar"].items()}


def _model() -> Tuple[Any, List[str]]:
    with open(GK_MODEL, "rb") as f:
        MP = pickle.load(f)
    if MP["ozellik"] != GO.go_ozellik_adlari():
        raise GKHata("model özellik listesi koddakinden farklı")
    return MP["model"], MP["ozellik"]


def gk_esik_E() -> Dict[str, Any]:
    """E = sınav EVET kolundaki 24 sayfanın EN DÜŞÜK puanı (tam değer sınav aday tablosundan; anahtar 6 basamak)."""
    A = GO._oku_json(GK_ANAHTAR)["sayfa"]
    ev = [v for v in A.values() if v["kol"] == "evet"]
    if len(ev) != 24:
        raise GKHata(f"sınav EVET kolu 24 değil ({len(ev)})")
    K = pd.read_csv(os.path.join(GK_SDIR, "aday_tum.csv.gz"), usecols=["pazar", "sembol", "periyot", "ilk", "son", "puan"])
    tam = []
    for v in ev:
        r = K[(K.pazar == v["pazar"]) & (K.sembol == v["sembol"]) & (K.periyot == v["periyot"]) & (K.ilk == v["ilk"]) & (K.son == v["son"])]
        if len(r) != 1:
            raise GKHata(f"EVET sayfası aday tablosunda tek satır değil: {v['sembol']}")
        tam.append((float(r["puan"].iloc[0]), v["sembol"], v["pazar"], v["periyot"], v["son"]))
    tam.sort()
    return {"E": tam[0][0], "E_kullanilan": tam[0][0] - GK_E["tolerans"], "sayfa": {"sembol": tam[0][1], "pazar": tam[0][2], "periyot": tam[0][3], "son": tam[0][4]},
            "anahtar_min_6basamak": min(v["puan"] for v in ev)}


# ============================================================ 1) PUANLAMA (go_cmd_aday'ın birebir aynısı; hisse / bölge hariç tutma YOK)
_G: Dict[str, Any] = {}


def _takvim(veri: Dict[str, pd.DataFrame]) -> Tuple[pd.DatetimeIndex, pd.DatetimeIndex, Dict[Any, int]]:
    takvim = pd.DatetimeIndex(sorted(set().union(*[set(d.index) for d in veri.values()])))
    bas, son = pd.Timestamp(GO.GO_E["aday_bas"]), pd.Timestamp(GO.GO_E["aday_son"])
    ay_son = pd.Series(takvim, index=takvim)
    ay_son = ay_son[(ay_son >= bas) & (ay_son <= son)].groupby([ay_son.dt.year, ay_son.dt.month]).max()
    return takvim, pd.DatetimeIndex(ay_son.values), {d: i for i, d in enumerate(takvim)}


def gk_puanla_hisse(pazar: str, sym: str, d: pd.DataFrame, takvim: pd.DatetimeIndex, ay_son: pd.DatetimeIndex,
                    tk_pos: Dict[Any, int], M: Any, ad: List[str], UZ: Dict[str, List[int]],
                    pers: Tuple[str, ...] = ("1D", "1W")) -> Tuple[List[tuple], Dict[str, int]]:
    """go_cmd_aday (P modu) döngüsünün aynısı: ay sonu karar günleri, işlem şartı, çerçeve boşluğu, kilitli mum süzgeci.
    Çıktı satırı: pencere + puan + ham + c_yer + karar ayı + mum etiketi."""
    say: Dict[str, int] = {}

    def sayac(k: str) -> None:
        say[k] = say.get(k, 0) + 1

    out: List[tuple] = []
    gun = d.index
    gb = np.cumsum(GO.go_bosluk_bayrak(d))
    duz = ((d["Open"] == d["High"]) & (d["High"] == d["Low"]) & (d["Low"] == d["Close"])).to_numpy(np.int64)
    duz_c = np.r_[0, np.cumsum(duz)]
    gidx = pd.DatetimeIndex(gun)
    for per in pers:
        A = GO.go_hazirla(d, per)
        X_e, meta = [], []
        lab = pd.DatetimeIndex(A["idx"])
        for D in ay_son:
            if per == "1D":
                if D not in gidx:
                    sayac(f"{pazar} {per}: karar gününde mum yok")
                    continue
                e = int(gidx.get_loc(D))
                karar = D
            else:
                e = int(lab.searchsorted(D, side="right")) - 1
                if e < 0 or lab[e].month != D.month or lab[e].year != D.year:
                    sayac(f"{pazar} {per}: ay içinde tamam hafta yok")
                    continue
                karar = pd.Timestamp(A["son_gun"][e])
            kp = tk_pos.get(karar)
            if kp is None:
                continue
            t20 = takvim[max(0, kp - GO.GO_E["islem_pencere"] + 1):kp + 1]
            if int(gidx.isin(t20).sum()) < GO.GO_E["islem_min"]:
                sayac(f"{pazar} {per}: işlem şartı (son 20 günün 15'i)")
                continue
            for L in UZ[per]:
                s = e - L + 1
                a = s - GO.GO_E["cerceve"][per]
                if a < GO.GO_E["bb_n"] - 1:
                    sayac(f"{pazar} {per}: çerçeve için veri yetersiz")
                    continue
                cer_bas = pd.Timestamp(A["ilk_gun"][a])
                i0 = int(gidx.searchsorted(cer_bas, side="left"))
                i1 = int(gidx.searchsorted(karar, side="right")) - 1
                if gb[i1] - gb[i0] > 0:
                    sayac(f"{pazar} {per}: çerçevede açılış boşluğu > 0,25")
                    continue
                bs, bsn = pd.Timestamp(A["ilk_gun"][s]), karar
                j0 = int(gidx.searchsorted(bs, side="left"))
                j1 = int(gidx.searchsorted(bsn, side="right"))
                if j1 > j0 and (duz_c[j1] - duz_c[j0]) / (j1 - j0) > GK_E["kilitli_esik"]:
                    sayac(f"{pazar} {per}: kilitli / tek fiyatlı mum > %20 (hariç)")
                    continue
                try:
                    f = GO.go_ozellik(A, s, e)
                except GO.GOHata:
                    sayac(f"{pazar} {per}: özellik hatası")
                    continue
                X_e.append([f[c] for c in ad])
                meta.append((pazar, sym, per, int(s), int(e), int(L), str(bs.date()), str(bsn.date()),
                             float(f["c_yer"]), str(D.date())[:7], str(pd.Timestamp(lab[e]).date())))
                sayac(f"{pazar} {per}: pencere")
        if X_e:
            Xa = np.asarray(X_e, float)
            p = M.predict_proba(Xa)[:, 1]
            hm = M.decision_function(Xa)
            for m_, pp, hh in zip(meta, p, hm):
                out.append(m_ + (float(pp), float(hh)))
    return out, say


GK_PEN_KOL = ["pazar", "sembol", "periyot", "s", "e", "L", "ilk", "son", "c_yer", "ay", "bar", "puan", "ham"]


def _isci(is_: List[Tuple[str, str]]) -> Tuple[List[tuple], Dict[str, int]]:
    out, say = [], {}
    for pazar, sym in is_:
        o, s_ = gk_puanla_hisse(pazar, sym, _G["veri"][pazar][sym], *_G["tk"][pazar], _G["M"], _G["ad"], _G["UZ"])
        out.extend(o)
        for k, v in s_.items():
            say[k] = say.get(k, 0) + v
    return out, say


def gk_puanla_hepsi() -> Tuple[pd.DataFrame, Dict[str, int]]:
    import multiprocessing as mp
    M, ad = _model()
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    _G.update({"veri": veri, "M": M, "ad": ad, "UZ": _uzunluklar(), "tk": {p: _takvim(v) for p, v in veri.items()}})
    isler = [(p, s) for p in veri for s in veri[p]]
    parca = [isler[i:i + 25] for i in range(0, len(isler), 25)]
    kayit, say = [], {}
    t0 = time.time()
    with mp.get_context("fork").Pool(GK_E["is_parcasi"]) as pool:
        for i, (o, s_) in enumerate(pool.imap(_isci, parca)):
            kayit.extend(o)
            for k, v in s_.items():
                say[k] = say.get(k, 0) + v
            if i % 10 == 0:
                _LOG.info("puanlama %d / %d parça (%d pencere, %.0f sn)", i + 1, len(parca), len(kayit), time.time() - t0)
    K = pd.DataFrame(kayit, columns=GK_PEN_KOL)
    return K, say


# ============================================================ 2) OLAY LİSTESİ (getiri yok)
def gk_gun_tablosu(K: pd.DataFrame, E: float) -> pd.DataFrame:
    """Hisse-gün (pazar, sembol, periyot, e): en yüksek puanlı pencere. olay_ham = puan >= E."""
    K = K.sort_values(["pazar", "sembol", "periyot", "e", "puan"], ascending=[True, True, True, True, False], kind="mergesort")
    G = K.drop_duplicates(["pazar", "sembol", "periyot", "e"], keep="first").reset_index(drop=True)
    G = G.rename(columns={"puan": "puan_max", "s": "s_best", "L": "L_best", "ilk": "ilk_best", "c_yer": "c_yer_best"})
    G["olay_ham"] = (G["puan_max"] >= E).astype(int)
    return G


def gk_tekillestir(G: pd.DataFrame) -> pd.DataFrame:
    """Aynı hisse + periyotta olaydan sonra 20 (1D) / 10 (1W) mum içinde yeni olay sayılmaz (kabul edilen olaya göre).
    Eş şartı için: 'son 20 mumda olayı var' (ham olaya göre; e' < e ve e - e' <= 20)."""
    G = G.sort_values(["pazar", "sembol", "periyot", "e"], kind="mergesort").reset_index(drop=True)
    olay = np.zeros(len(G), int)
    yakin = np.zeros(len(G), int)
    for (pz, sy, per), g in G.groupby(["pazar", "sembol", "periyot"], sort=False):
        idx = g.index.to_numpy()
        e = g["e"].to_numpy()
        oh = g["olay_ham"].to_numpy()
        son_kabul = -10 ** 9
        son_ham = -10 ** 9
        for j, i in enumerate(idx):
            if 0 < e[j] - son_ham <= GK_E["es_olaysiz_mum"]:
                yakin[i] = 1
            if oh[j]:
                if e[j] - son_kabul > GK_E["tekil"][per]:
                    olay[i] = 1
                    son_kabul = e[j]
                son_ham = e[j]
    G["olay"] = olay
    G["son20_olay"] = yakin
    return G


def gk_on_bilgi(G: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]], satirlar: np.ndarray) -> pd.DataFrame:
    """Seçili hisse-günler için karar anı bilgisi (yalnız e'ye kadar): düşüş (250), oynaklık (60), momentum (60).
    Ayrıca giriş mumu kilitli mi ve ufuk tarihleri (kesime göre ölçülebilirlik; getiri DEĞİL)."""
    kes = np.datetime64(pd.Timestamp(GK_E["kesim"]))
    S = G.loc[satirlar]
    dus, sig, mom, kilit, ok15, ok60, giris_gun = ([] for _ in range(7))
    ix = []
    for (pz, sy, per), g in S.groupby(["pazar", "sembol", "periyot"], sort=False):
        A = GO.go_hazirla(veri[pz][sy], per)
        H, L_, C = A["H"], A["L"], A["C"]
        sg = A["son_gun"]
        lc = np.log(C)
        N = len(C)
        for i, e in zip(g.index, g["e"].to_numpy()):
            ix.append(i)
            dus.append(1.0 - C[e] / np.max(H[max(0, e - GK_E["dusus_n"] + 1):e + 1]))
            r = np.diff(lc[max(0, e - GK_E["oyn_n"]):e + 1])
            sig.append(float(np.std(r, ddof=1)) if r.size == GK_E["oyn_n"] else np.nan)
            mom.append(float(C[e] / C[e - GK_E["mom_n"]] - 1.0) if e >= GK_E["mom_n"] else np.nan)
            if e + 1 < N and sg[e + 1] <= kes:
                kilit.append(int(H[e + 1] == L_[e + 1]))
                giris_gun.append(str(pd.Timestamp(A["ilk_gun"][e + 1]).date()))
            else:
                kilit.append(-1)
                giris_gun.append("")
            ok15.append(int(e + GK_E["ufuk"] < N and sg[e + GK_E["ufuk"]] <= kes))
            ok60.append(int(per == "1D" and e + GK_E["ufuk_uzun"] < N and sg[e + GK_E["ufuk_uzun"]] <= kes))
    B = pd.DataFrame({"dus250": dus, "sig60": sig, "mom60": mom, "giris_kilitli": kilit, "ok15": ok15, "ok60": ok60,
                      "giris_gun": giris_gun}, index=ix)
    return B


def _egitim_pencereleri() -> pd.DataFrame:
    F = pd.read_csv(os.path.join(GK_SDIR, "egitim_ozellik.csv"), usecols=["kimlik", "pazar", "sembol", "periyot", "s_tarih", "e_tarih"])
    if len(F) != 413:
        raise GKHata(f"eğitim kümesi 413 satır değil ({len(F)})")
    return F


def gk_egitim_ortusme(O: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """Olay penceresi (s_best..e) ile aynı hisse + periyottaki eğitim penceresi arasındaki ortak mum sayısı (en büyüğü).
    Mumun tarihi = mumun son işlem günü; eğitim penceresi [s_tarih, e_tarih]."""
    F = _egitim_pencereleri()
    grp = {k: g for k, g in F.groupby(["pazar", "sembol", "periyot"])}
    mx = np.zeros(len(O), int)
    for j, (i, r) in enumerate(O.iterrows()):
        g = grp.get((r["pazar"], r["sembol"], r["periyot"]))
        if g is None:
            continue
        A = GO.go_hazirla(veri[r["pazar"]][r["sembol"]], r["periyot"])
        tar = pd.DatetimeIndex(A["son_gun"][int(r["s_best"]):int(r["e"]) + 1])
        for _, t in g.iterrows():
            a, b = pd.Timestamp(t["s_tarih"]), pd.Timestamp(t["e_tarih"])
            mx[j] = max(mx[j], int(((tar >= a) & (tar <= b)).sum()))
    O = O.copy()
    O["egitim_ortak_mum"] = mx
    O["egitimde_gorulmus"] = (mx > GK_E["egitim_ortusme"]).astype(int)
    O["egitim_herhangi"] = (mx > 0).astype(int)
    return O


def gk_fon_pay(O: pd.DataFrame) -> pd.Series:
    """K25 hesabı (fi_k25_pay_tablo ile aynı): hisse x ay raporlu fon payı = nominal x bölünme oranı / sermaye lotu;
    olay gününde bilinen son rapor (bil <= karar günü). Veri yoksa NaN."""
    try:
        G = pd.read_pickle(os.path.join(GO.GO_VERI, "G.pkl"))
        oran = pd.read_pickle(os.path.join(GO.GO_VERI, "oran.pkl"))
        dol = pd.read_pickle(os.path.join(GO.GO_VERI, "dol.pkl"))
    except Exception as h:  # noqa: BLE001
        _LOG.warning("fon tabloları okunamadı: %s", h)
        return pd.Series(np.nan, index=O.index)
    M = G.groupby(["kod", "ay"]).agg(nominal=("nominal", "sum"), bil=("bilinme", "max")).reset_index()
    M = M.merge(oran, on=["kod", "ay"], how="left").merge(dol[["kod", "sermaye_lot"]], on="kod", how="left")
    M["pay"] = M.nominal * M.oran.fillna(1.0) / M.sermaye_lot
    M = M.dropna(subset=["pay"]).assign(bil=lambda x: pd.to_datetime(x.bil)).sort_values(["kod", "bil"])
    grp = {k: g for k, g in M.groupby("kod")}
    out = []
    for _, r in O.iterrows():
        g = grp.get(r["sembol"]) if r["pazar"] == "BIST" else None
        t = pd.Timestamp(r["son"]) + pd.Timedelta(hours=23, minutes=59)
        if g is None:
            out.append(np.nan)
            continue
        w = g[g.bil <= t]
        out.append(float(w.pay.iloc[-1]) if len(w) else np.nan)
    return pd.Series(out, index=O.index)


# ============================================================ 3) GETİRİ (yalnız plasebo / kalibrasyon / olc çağırır)
def gk_getiri(G: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]], satirlar: np.ndarray) -> pd.DataFrame:
    """Giriş = e+1 açılışı. M2 = ln(C[e+h] / O[e+1]) / (sig60 x kök h). Önce ±%10 ve 250 gün: günlük mumlarla, giriş gününden.
    Kesim: ufkun son mumu 31.08.2026'yı aşarsa o ufuk ölçülmez."""
    kes = np.datetime64(pd.Timestamp(GK_E["kesim"]))
    S = G.loc[satirlar]
    res: Dict[str, List[float]] = {k: [] for k in ("lr15", "lr60", "r15", "r60", "once_p10", "once_m10", "ayni_mum10",
                                                    "k2_250", "y_250")}
    ix = []
    for (pz, sy, per), g in S.groupby(["pazar", "sembol", "periyot"], sort=False):
        d = veri[pz][sy]
        A = GO.go_hazirla(d, per)
        O_, C = A["O"], A["C"]
        sg = A["son_gun"]
        N = len(C)
        dg = d.index.to_numpy()
        dH, dL = d["High"].to_numpy(float), d["Low"].to_numpy(float)
        nD = len(dg)
        for i, e in zip(g.index, g["e"].to_numpy()):
            ix.append(i)
            vals = {k: np.nan for k in res}
            if e + 1 < N and sg[e + 1] <= kes:
                g0 = O_[e + 1]
                for h, kl, kr in ((GK_E["ufuk"], "lr15", "r15"), (GK_E["ufuk_uzun"], "lr60", "r60")):
                    if h == GK_E["ufuk_uzun"] and per != "1D":
                        continue
                    if e + h < N and sg[e + h] <= kes:
                        vals[kl] = float(np.log(C[e + h] / g0))
                        vals[kr] = float(C[e + h] / g0 - 1.0)
                # günlük yol: giriş günü = ilk_gun[e+1]
                j = int(np.searchsorted(dg, A["ilk_gun"][e + 1]))
                for n_, ad_ in ((GK_E["gun_once"], "once"), (GK_E["gun_uzun"], "uzun")):
                    jj = j + n_
                    if jj <= nD and dg[jj - 1] <= kes:
                        hh, ll = dH[j:jj] / g0 - 1.0, dL[j:jj] / g0 - 1.0
                        if ad_ == "once":
                            up = np.nonzero(hh >= GK_E["esik10"])[0]
                            dn = np.nonzero(ll <= -GK_E["esik10"])[0]
                            iu = up[0] if up.size else 10 ** 9
                            idn = dn[0] if dn.size else 10 ** 9
                            vals["once_p10"] = float(iu < idn)
                            vals["once_m10"] = float(idn < iu)
                            vals["ayni_mum10"] = float(iu == idn and iu < 10 ** 9)
                        else:
                            vals["k2_250"] = float(np.max(hh) >= GK_E["kat2"])
                            vals["y_250"] = float(np.min(ll) <= GK_E["yari"])
            for k in res:
                res[k].append(vals[k])
    return pd.DataFrame(res, index=ix)


def gk_m2(R: pd.DataFrame) -> pd.DataFrame:
    R = R.copy()
    R["M2"] = R["lr15"] / (R["sig60"] * np.sqrt(GK_E["ufuk"]))
    R["M2_60"] = R["lr60"] / (R["sig60"] * np.sqrt(GK_E["ufuk_uzun"]))
    R.loc[~(R["sig60"] > 0), ["M2", "M2_60"]] = np.nan
    return R


def gk_hucre(G: pd.DataFrame) -> pd.DataFrame:
    """Her (pazar, periyot, bar) havuzunda (puanlanmış bütün hisse-günler): düşüş beşliği x oynaklık üçlüsü (ana eş);
    momentum beşliği x oynaklık üçlüsü (ikinci eş). Sınırlar o günün havuzundan."""
    G = G.copy()

    def _qb(x: pd.Series, q: int) -> pd.Series:
        r = x.rank(method="first", pct=True)
        return np.minimum(np.ceil(r * q), q).where(x.notna())

    gb = G.groupby(["pazar", "periyot", "bar"], sort=False)
    G["q_dus"] = gb["dus250"].transform(lambda x: _qb(x, 5))
    G["q_sig"] = gb["sig60"].transform(lambda x: _qb(x, 3))
    G["q_mom"] = gb["mom60"].transform(lambda x: _qb(x, 5))
    return G


def _sira(x: float, h: np.ndarray) -> float:
    return float((np.sum(h < x) + 0.5 * np.sum(h == x)) / h.size)


GK_PAY = ["once_p10", "once_m10", "k2_250", "y_250"]


_HAVUZ_ONB: Dict[Tuple[int, int, str], Dict[Any, pd.DataFrame]] = {}


def _havuz_grup(G: pd.DataFrame, qa: str) -> Dict[Any, pd.DataFrame]:
    """Eş havuzu (olaysız: puan < E, son 20 mumda olay yok; giriş kilitli değil; M2 ölçülebilir), hücreye göre gruplu (önbellekli)."""
    k = (id(G), len(G), qa)
    if k not in _HAVUZ_ONB:
        havuz = G[(G["puan_max"] < _G["E"]) & (G["son20_olay"] == 0) & (G["giris_kilitli"] == 0) & G["M2"].notna()]
        _HAVUZ_ONB[k] = {kk: g for kk, g in havuz.groupby(["pazar", "periyot", "bar", qa, "q_sig"], sort=False)}
    return _HAVUZ_ONB[k]


def gk_es_olc(G: pd.DataFrame, olay_ix: np.ndarray, es_tur: str = "ana", kaydir: Optional[Dict[int, float]] = None,
              haric_self: bool = True) -> pd.DataFrame:
    """Her olay için eşler (aynı pazar, periyot, bar; olaysız: puan < E ve son 20 mumda olay yok; aynı hücre; geçerli giriş;
    ölçülebilir M2). Döner: M2r, sertlik, 60 ufuk sıraları, eş ortalamaları. kaydir: olayın 15 mum log getirisine eklenecek (kalibrasyon)."""
    qa = "q_dus" if es_tur == "ana" else "q_mom"
    hv = _havuz_grup(G, qa)
    out = []
    for i in olay_ix:
        r = G.loc[i]
        rec: Dict[str, Any] = {"ix": i, "n_es": 0}
        h = hv.get((r["pazar"], r["periyot"], r["bar"], r[qa], r["q_sig"]))
        if h is not None and haric_self:
            h = h[h.index != i]
        if h is None or len(h) < GK_E["es_min"] or not np.isfinite(r["M2"]):
            out.append(rec)
            continue
        rec["n_es"] = int(len(h))
        m2 = float(r["M2"])
        if kaydir is not None and i in kaydir:
            m2 = (float(r["lr15"]) + kaydir[i]) / (float(r["sig60"]) * np.sqrt(GK_E["ufuk"]))
        hm = h["M2"].to_numpy(float)
        rec["M2r"] = _sira(m2, hm) - 0.5
        rec["SRT"] = _sira(abs(m2), np.abs(hm)) - 0.5
        rec["M2_k"] = m2
        rec["es_M2"] = float(np.mean(hm))
        rec["es_r15_ort"] = float(h["r15"].mean())
        rec["es_r15_med"] = float(h["r15"].median())
        for k in GK_PAY:
            rec[f"es_{k}"] = float(h[k].mean()) if h[k].notna().any() else np.nan
        h60 = h[h["M2_60"].notna()]
        if np.isfinite(r.get("M2_60", np.nan)) and len(h60) >= GK_E["es_min"]:
            rec["M2r60"] = _sira(float(r["M2_60"]), h60["M2_60"].to_numpy(float)) - 0.5
            rec["SRT60"] = _sira(abs(float(r["M2_60"])), np.abs(h60["M2_60"].to_numpy(float))) - 0.5
            rec["es_r60_ort"] = float(h60["r60"].mean())
            rec["es_r60_med"] = float(h60["r60"].median())
            rec["n_es60"] = int(len(h60))
        out.append(rec)
    return pd.DataFrame(out).set_index("ix")


# ============================================================ 4) İSTATİSTİK
def _donem(tarih: pd.Series) -> pd.Series:
    t = pd.to_datetime(tarih)
    out = pd.Series("", index=tarih.index)
    for ad, a, b in GK_E["donem"]:
        m = t <= pd.Timestamp(b)
        if a:
            m &= t >= pd.Timestamp(a)
        out[m] = ad
    return out


def gk_boot(x: np.ndarray, kume: np.ndarray, W_cache: Optional[Dict[int, np.ndarray]] = None) -> Dict[str, Any]:
    """Ay kümeli bootstrap (2.000; tohum 20261217): ay toplamları multinomial ağırlıkla. Döner n, ort, alt, üst, p (tek yönlü, <= 0)."""
    ok = np.isfinite(x)
    x, kume = x[ok], kume[ok]
    n = int(x.size)
    if n == 0:
        return {"n": 0, "ort": None, "alt": None, "ust": None, "p": None, "se": None, "ay": 0}
    u, inv = np.unique(kume, return_inverse=True)
    S = np.bincount(inv, weights=x)
    C = np.bincount(inv).astype(float)
    m = len(u)
    if m < 2:
        return {"n": n, "ort": float(x.mean()), "alt": None, "ust": None, "p": None, "se": None, "ay": m}
    if W_cache is not None and m in W_cache:
        W = W_cache[m]
    else:
        W = np.random.default_rng(GK_E["tohum"]).multinomial(m, np.full(m, 1.0 / m), size=GK_E["boot"]).astype(float)
        if W_cache is not None:
            W_cache[m] = W
    den = W @ C
    b = np.where(den > 0, (W @ S) / np.where(den > 0, den, 1), np.nan)
    b = b[np.isfinite(b)]
    return {"n": n, "ort": float(x.mean()), "alt": float(np.quantile(b, 0.025)), "ust": float(np.quantile(b, 0.975)),
            "p": float((1 + np.sum(b <= 0)) / (b.size + 1)), "se": float(np.std(b, ddof=1)), "ay": m}


def gk_karar(x: np.ndarray, kume: np.ndarray, donem: np.ndarray, bist: bool, W: Optional[Dict[int, np.ndarray]] = None) -> Dict[str, Any]:
    """Ön kayıt §4 karar kuralı. Dönem hücreleri birleşik; n < 100 -> ÖLÇÜLEMEDİ; alt > 0 ve n >= 30 hücrelerde anlamlı ters yok -> ADAY;
    üst < +0,10 -> TUTMADI; değilse ÖLÇÜLEMEDİ. Ayrıca dönemsel z (bilgi)."""
    B = gk_boot(x, kume, W)
    hc = {}
    for ad, _, _ in GK_E["donem"]:
        m = donem == ad
        hc[ad] = gk_boot(x[m], kume[m], W) if m.any() else {"n": 0, "not": "veride / olayda yok"}
    ters = [ad for ad, h in hc.items() if h.get("n", 0) >= GK_E["n_hucre"] and h.get("ust") is not None and h["ust"] < 0]
    if B["n"] < GK_E["n_min"] or B["alt"] is None:
        et, neden = "ÖLÇÜLEMEDİ", f"n {B['n']} < {GK_E['n_min']}" if B["n"] < GK_E["n_min"] else "aralık yok"
    elif B["alt"] > 0 and not ters:
        et, neden = ("BIST-ADAY" if bist else "ADAY"), "birleşik alt uç > 0; anlamlı ters hücre yok"
    elif B["ust"] < GK_E["etki"]:
        et, neden = "TUTMADI", f"üst uç {B['ust']:.3f} < +{GK_E['etki']}"
    else:
        et, neden = "ÖLÇÜLEMEDİ", "alt uç <= 0 ya da ters hücre; üst uç >= +0,10"
    zz = [(ad, h) for ad, h in hc.items() if h.get("n", 0) >= GK_E["n_hucre"] and h.get("se")]
    dz = None
    if len(zz) >= 2:
        hi = max(zz, key=lambda t: t[1]["ort"])
        lo = min(zz, key=lambda t: t[1]["ort"])
        dz = {"yuksek": hi[0], "dusuk": lo[0], "z": float((hi[1]["ort"] - lo[1]["ort"]) / np.sqrt(hi[1]["se"] ** 2 + lo[1]["se"] ** 2))}
    return {"birlesik": B, "hucre": hc, "ters_hucre": ters, "etiket": et, "neden": neden, "donemsel": dz}


def gk_holm(p: Dict[str, Optional[float]]) -> Dict[str, Optional[float]]:
    it = sorted([(k, v) for k, v in p.items() if v is not None], key=lambda t: t[1])
    m = len(it)
    out: Dict[str, Optional[float]] = {k: None for k in p}
    run = 0.0
    for j, (k, v) in enumerate(it):
        run = max(run, min(1.0, (m - j) * v))
        out[k] = run
    return out


# ============================================================ 5) KOMUTLAR
def _sentetik_seri(N: int, tohum: int) -> pd.DataFrame:
    rng = np.random.default_rng(tohum)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, N)))
    o = c * np.exp(rng.normal(0, 0.005, N))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.01, N)))
    l_ = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.01, N)))
    idx = pd.bdate_range("2015-01-01", periods=N)
    return pd.DataFrame({"Open": o, "High": h, "Low": l_, "Close": c, "Volume": 1e6}, index=idx)


def gk_cmd_test() -> Dict[str, Any]:
    R: Dict[str, Any] = {"surum": GK_SURUM, "sinama": []}

    def kayit(ad: str, ok: bool, bilgi: Any = "") -> None:
        R["sinama"].append({"ad": ad, "gecti": bool(ok), "bilgi": bilgi})
        _LOG.info("TEST %s: %s %s", ad, "GEÇTİ" if ok else "KALDI", bilgi)

    # (1) M2 ve giriş: sentetik seri, elle hesap
    d = _sentetik_seri(600, 1)
    veri = {"ABD": {"X": d}}
    G = pd.DataFrame({"pazar": ["ABD"], "sembol": ["X"], "periyot": ["1D"], "e": [300]})
    R_ = gk_getiri(G, veri, G.index.to_numpy())
    B_ = gk_on_bilgi(G, veri, G.index.to_numpy())
    C, O_ = d["Close"].to_numpy(), d["Open"].to_numpy()
    lr = np.log(C[315] / O_[301])
    sig = np.std(np.diff(np.log(C[240:301])), ddof=1)
    M2 = gk_m2(pd.concat([R_, B_], axis=1))["M2"].iloc[0]
    kayit("M2 elle hesapla aynı", abs(M2 - lr / (sig * np.sqrt(15))) < 1e-12, round(float(M2), 4))
    kayit("r60 elle hesapla aynı", abs(R_["r60"].iloc[0] - (C[360] / O_[301] - 1)) < 1e-12)
    # (2) gelecek değişince karar anı bilgisi aynı, getiri değişir
    d2 = d.copy()
    d2.iloc[301:] = d2.iloc[301:] * 3
    B2 = gk_on_bilgi(G, {"ABD": {"X": d2}}, G.index.to_numpy())
    kayit("gelecek x3: karar anı bilgisi aynı", np.allclose(B_[["dus250", "sig60", "mom60"]].to_numpy(), B2[["dus250", "sig60", "mom60"]].to_numpy()))
    # (3) kesim: ufku 31.08.2026'yı aşan ölçülmez
    d3 = d.copy()
    d3.index = pd.bdate_range("2025-11-01", periods=600)
    R3 = gk_getiri(G, {"ABD": {"X": d3}}, G.index.to_numpy())
    son = d3.index[300]
    kayit("kesim: ufku aşan ölçülmez", (d3.index[315] > pd.Timestamp("2026-08-31")) == bool(np.isnan(R3["r15"].iloc[0])), str(son.date()))
    # (4) kilitli giriş
    d4 = d.copy()
    d4.iloc[301, :4] = d4.iloc[301]["Close"]
    B4 = gk_on_bilgi(G, {"ABD": {"X": d4}}, G.index.to_numpy())
    kayit("kilitli giriş yakalanır", int(B4["giris_kilitli"].iloc[0]) == 1)
    # (5) tekilleştirme: 1D olaylar e=100, 115, 121, 150 -> kabul 100, 121, 150; son20: 115 (100'den 15), 121 (6), 150 değil (29)
    T = pd.DataFrame({"pazar": "ABD", "sembol": "X", "periyot": "1D", "e": [100, 115, 121, 150, 160],
                      "olay_ham": [1, 1, 1, 1, 0]})
    T = gk_tekillestir(T)
    kayit("tekilleştirme 20 mum", T["olay"].tolist() == [1, 0, 1, 1, 0] and T["son20_olay"].tolist() == [0, 1, 1, 0, 1],
          T[["e", "olay", "son20_olay"]].to_dict("list"))
    Tw = gk_tekillestir(pd.DataFrame({"pazar": "ABD", "sembol": "X", "periyot": "1W", "e": [100, 105, 111, 120], "olay_ham": 1}))
    kayit("tekilleştirme 10 mum (1W)", Tw["olay"].tolist() == [1, 0, 1, 0])
    # (6) sıra ölçüsü ve bootstrap
    kayit("sıra: en büyük = 1", _sira(5.0, np.array([1.0, 2, 3])) == 1.0 and _sira(2.0, np.array([1.0, 2, 3])) == 0.5)
    rng = np.random.default_rng(3)
    x = rng.normal(0.2, 0.1, 400)
    km = np.repeat(np.arange(40), 10)
    b1, b2 = gk_boot(x, km), gk_boot(x, km)
    kayit("bootstrap tohumlu ve tekrar aynı", b1 == b2 and b1["alt"] > 0.15, round(b1["alt"], 4))
    b0 = gk_boot(rng.normal(0.0, 0.1, 400), km)
    kayit("bootstrap: sıfır etki aralık sıfırı kapsar", b0["alt"] < 0 < b0["ust"], (round(b0["alt"], 3), round(b0["ust"], 3)))
    hh = gk_holm({"a": 0.01, "b": 0.02, "c": 0.04})
    kayit("Holm", abs(hh["a"] - 0.03) < 1e-12 and abs(hh["b"] - 0.04) < 1e-12 and abs(hh["c"] - 0.04) < 1e-12, hh)
    # (7) karar kuralı kenarları
    k1 = gk_karar(np.full(50, 0.3), np.arange(50) % 10, np.array(["2020-2022"] * 50), False)
    kayit("karar: n < 100 -> ÖLÇÜLEMEDİ", k1["etiket"] == "ÖLÇÜLEMEDİ")
    x2 = rng.normal(0.02, 0.02, 300)
    k2 = gk_karar(x2, np.arange(300) % 60, np.array(["bas-2019"] * 100 + ["2020-2022"] * 100 + ["2023-2026.08"] * 100), True)
    kayit("karar: pozitif -> BIST-ADAY", k2["etiket"] == "BIST-ADAY", k2["birlesik"]["alt"])
    x3 = rng.normal(0.0, 0.02, 300)
    k3 = gk_karar(x3, np.arange(300) % 60, np.array(["bas-2019"] * 100 + ["2020-2022"] * 100 + ["2023-2026.08"] * 100), False)
    kayit("karar: sıfır, dar -> TUTMADI", k3["etiket"] == "TUTMADI", k3["birlesik"]["ust"])
    # (8) kesme testi: 1.000 karar; veri karar gününde FİZİKSEL kesilir, puan / olay bayrağı tam veriyle aynı mı
    R["kesme"] = gk_kesme_testi()
    kayit("kesme testi fark 0", R["kesme"]["fark"] == 0, R["kesme"])
    R["gecti"] = all(s["gecti"] for s in R["sinama"])
    _yaz("test.json", R)
    if not R["gecti"]:
        raise GKHata("test kaldı")
    return {"gecti": R["gecti"], "kesme": R["kesme"]["fark"]}


def gk_kesme_testi() -> Dict[str, Any]:
    M, ad = _model()
    UZ = _uzunluklar()
    E = gk_esik_E()["E_kullanilan"]
    rng = np.random.default_rng(GK_E["tohum"])
    fark, n_ok, n_dene, ornek, n_olay = 0, 0, 0, [], 0
    for pazar in GO.GO_PAZAR_DOSYA:
        veri = GO.go_veri_yukle(pazar)
        takvim, ay_son, tk_pos = _takvim(veri)
        semb = sorted(veri)
        hedef = GK_E_KESME[pazar]
        k = 0
        while k < hedef and n_dene < 40 * GK_E_KESME["toplam"]:
            n_dene += 1
            sym = semb[int(rng.integers(len(semb)))]
            per = "1W" if rng.random() < 0.3 else "1D"
            D = ay_son[int(rng.integers(len(ay_son)))]
            d = veri[sym]
            tam, _ = gk_puanla_hisse(pazar, sym, d, takvim, ay_son[ay_son == D], tk_pos, M, ad, UZ, (per,))
            if not tam:
                continue
            karar = pd.Timestamp(tam[0][7])
            if karar >= d.index[-1]:
                continue
            kes, _ = gk_puanla_hisse(pazar, sym, d[d.index <= karar], takvim, ay_son[ay_son == D], tk_pos, M, ad, UZ, (per,))
            a = sorted((t[5], t[11]) for t in tam)
            b = sorted((t[5], t[11]) for t in kes)
            ola = max(t[11] for t in tam) >= E
            olb = (max(t[11] for t in kes) >= E) if kes else False
            n_olay += int(ola)
            if a != b or ola != olb:
                fark += 1
                ornek.append(f"{pazar}/{sym}/{per}/{D.date()}")
            k += 1
            n_ok += 1
        del veri
    return {"karar": n_ok, "fark": fark, "olay_bayragi_1": n_olay, "ornek": ornek[:10],
            "olcut": "pencere puanları birebir eşit ve olay bayrağı (puan >= E) aynı"}


GK_E_KESME = {"ABD": 700, "BIST": 300, "toplam": 1000}


def gk_cmd_olay() -> Dict[str, Any]:
    t0 = time.time()
    T = _oku("test.json")
    if not T.get("gecti"):
        raise GKHata("test geçmedi")
    Ei = gk_esik_E()
    E = Ei["E_kullanilan"]
    _G["E"] = E
    _LOG.info("E = %.10f (%s)", E, Ei["sayfa"])
    K, say = gk_puanla_hepsi()
    K.to_csv(os.path.join(GK_DIR, "pencere.csv.gz"), index=False)
    K.to_pickle(os.path.join(GK_DIR, "pencere.pkl"))
    # sınav havuzuyla eşitlik (görülmemiş hisselerde aynı pencere aynı puan olmalı)
    Ks = pd.read_csv(os.path.join(GK_SDIR, "aday_tum.csv.gz"), usecols=["pazar", "sembol", "periyot", "s", "e", "L", "puan", "ham"])
    J = Ks.merge(K[["pazar", "sembol", "periyot", "s", "e", "L", "puan", "ham"]], on=["pazar", "sembol", "periyot", "s", "e", "L"],
                 how="left", suffixes=("_s", "_k"))
    esit = {"sinav_pencere": int(len(Ks)), "bulunan": int(J["puan_k"].notna().sum()),
            "puan_max_fark": float(np.nanmax(np.abs(J["puan_s"] - J["puan_k"]))) if J["puan_k"].notna().any() else None,
            "ham_max_fark": float(np.nanmax(np.abs(J["ham_s"] - J["ham_k"]))) if J["puan_k"].notna().any() else None}
    if esit["bulunan"] != esit["sinav_pencere"] or esit["puan_max_fark"] > 1e-12:
        raise GKHata(f"sınav aday tablosuyla eşitlik tutmadı: {esit}")
    del Ks, J
    G = gk_tekillestir(gk_gun_tablosu(K, E))
    # akıl sağlığı: sınavın 24 EVET sayfasının her biri (hisse-gün) puanı >= E olan gün olmalı
    An = GO._oku_json(GK_ANAHTAR)["sayfa"]
    ev_kontrol = []
    for v in An.values():
        if v["kol"] != "evet":
            continue
        r_ = G[(G["pazar"] == v["pazar"]) & (G["sembol"] == v["sembol"]) & (G["periyot"] == v["periyot"]) & (G["son"] == v["son"])]
        ev_kontrol.append(int(len(r_) == 1 and int(r_["olay_ham"].iloc[0]) == 1))
    if sum(ev_kontrol) != 24:
        raise GKHata(f"sınav EVET sayfalarından olay sayılmayan var ({sum(ev_kontrol)} / 24)")
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    B = gk_on_bilgi(G, veri, G.index.to_numpy())
    G = G.join(B)
    G = gk_hucre(G)
    G["donem"] = _donem(G["son"])
    # yakın-olay (DOZ: 'neredeyse çöl'): her pazar-periyotta, ana sonuca giren olay sayısı kadar, E'nin hemen altındaki hisse-gün
    # (olaysız: puan < E, son 20 mumda olay yok; aynı 20 / 10 mum tekilleştirmesi)
    O = G[G["olay"] == 1].copy()
    O = gk_egitim_ortusme(O, veri)
    O["fon29"] = O["sembol"].isin(set(pd.read_csv(GK_FON29)["sembol"]) - {"XU100"}).astype(int) * (O["pazar"] == "BIST")
    O["fon_pay"] = gk_fon_pay(O)
    O["alinamaz"] = (O["giris_kilitli"] == 1).astype(int)
    O["giris_yok"] = (O["giris_kilitli"] == -1).astype(int)
    O["ana"] = ((O["alinamaz"] == 0) & (O["giris_yok"] == 0) & (O["egitimde_gorulmus"] == 0)).astype(int)
    G["neredeyse"] = 0
    for (pz, per), g in O.groupby(["pazar", "periyot"]):
        n_ana = int(g["ana"].sum())
        c = G[(G["pazar"] == pz) & (G["periyot"] == per) & (G["puan_max"] < E) & (G["son20_olay"] == 0) & (G["giris_kilitli"] == 0)]
        c = c.sort_values("puan_max", ascending=False, kind="mergesort")
        kab: Dict[str, List[int]] = {}
        sec = []
        for i, r in c.iterrows():
            if len(sec) >= n_ana:
                break
            lst = kab.setdefault(r["sembol"], [])
            if all(abs(r["e"] - x) > GK_E["tekil"][per] for x in lst):
                lst.append(r["e"])
                sec.append(i)
        G.loc[sec, "neredeyse"] = 1
    # ek kesme denetimi: her ham olay (puan >= E) için veri karar gününde fiziksel kesilir, en yüksek puan aynı mı
    M, ad = _model()
    UZ = _uzunluklar()
    kf, kn = 0, 0
    for pz in veri:
        tk = _takvim(veri[pz])
        for _, r in G[(G["pazar"] == pz) & (G["olay_ham"] == 1)].iterrows():
            D = pd.Timestamp(r["ay"] + "-01")
            ay1 = tk[1][(tk[1].year == D.year) & (tk[1].month == D.month)]
            d = veri[pz][r["sembol"]]
            kes, _ = gk_puanla_hisse(pz, r["sembol"], d[d.index <= pd.Timestamp(r["son"])], tk[0], ay1, tk[2], M, ad, UZ, (r["periyot"],))
            kn += 1
            if not kes or max(t[11] for t in kes) != r["puan_max"]:
                kf += 1
    _LOG.info("olay kesme denetimi: %d ham olay, fark %d", kn, kf)
    if kf:
        raise GKHata(f"olay kesme denetimi farkı {kf}")
    G.to_pickle(os.path.join(GK_DIR, "gun.pkl"))
    O.to_pickle(os.path.join(GK_DIR, "olay.pkl"))
    sy = {}
    for (pz, per), g in O.groupby(["pazar", "periyot"]):
        sy[f"{pz} {per}"] = {"olay": int(len(g)), "alinamaz": int(g["alinamaz"].sum()), "giris_yok_kesim": int(g["giris_yok"].sum()),
                             "egitimde_gorulmus": int(g["egitimde_gorulmus"].sum()), "egitim_herhangi_ortusme": int(g["egitim_herhangi"].sum()),
                             "ana": int(g["ana"].sum()), "ufuk15_olculebilir_ana": int(((g["ana"] == 1) & (g["ok15"] == 1)).sum()),
                             "neredeyse": int(((G["pazar"] == pz) & (G["periyot"] == per) & (G["neredeyse"] == 1)).sum())}
    ilk = {p: str(min(d.index.min() for d in v.values()).date()) for p, v in veri.items()}
    son = {p: str(max(d.index.max() for d in v.values()).date()) for p, v in veri.items()}
    gun_dagilim = {f"{a} {b}": int(v) for (a, b), v in G.groupby(["pazar", "periyot"]).size().items()}
    R = {"surum": GK_SURUM, "E": Ei, "pencere": int(len(K)), "olay_kesme": {"ham_olay": kn, "fark": kf}, "sinav_evet_olay": sum(ev_kontrol), "sayac": say, "sinav_esitlik": esit, "hisse_gun": gun_dagilim,
         "ham_olay": {f"{a} {b}": int(v) for (a, b), v in G.groupby(["pazar", "periyot"])["olay_ham"].sum().items()},
         "olay_sayilari": sy, "veri_ilk": ilk, "veri_son": son,
         "aday_aralik": [GO.GO_E["aday_bas"], GO.GO_E["aday_son"]],
         "olay_donem": {f"{a} {b} {c}": int(v) for (a, b, c), v in O[O["ana"] == 1].groupby(["pazar", "periyot", "donem"]).size().items()},
         "puan_dagilim_gun": {str(q): float(G["puan_max"].quantile(q)) for q in (0.5, 0.9, 0.99, 0.999)},
         "sure_sn": round(time.time() - t0, 1)}
    _yaz("olay.json", R)
    return {"E": E, "olay": sy, "sure": R["sure_sn"]}


def _yukle_gun() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Dict[str, pd.DataFrame]]]:
    oj = _oku("olay.json")
    _G["E"] = oj["E"]["E_kullanilan"]
    G = pd.read_pickle(os.path.join(GK_DIR, "gun.pkl"))
    O = pd.read_pickle(os.path.join(GK_DIR, "olay.pkl"))
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    return G, O, veri


def _es_havuz_getiri(G: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]], dahil_olay: bool) -> pd.DataFrame:
    """Olay (ve yakın-olay) barlarındaki hisse-günlerin getirisi. dahil_olay=False: olay satırlarının getirisi HESAPLANMAZ
    (plasebo / kalibrasyon gerçek sonucu okumadan koşar)."""
    barlar = G[(G["olay"] == 1) | (G["neredeyse"] == 1)][["pazar", "periyot", "bar"]].drop_duplicates()
    key = set(map(tuple, barlar.to_numpy()))
    m = np.array([k in key for k in zip(G["pazar"], G["periyot"], G["bar"])])
    if not dahil_olay:
        m &= (G["olay"] == 0).to_numpy()
    sat = G.index.to_numpy()[m]
    R = gk_getiri(G, veri, sat)
    H = G.loc[sat].join(R)
    return gk_m2(H)


def gk_plasebo_cek(H: pd.DataFrame, O: pd.DataFrame, rng: np.random.Generator, es_tur: str = "ana") -> Dict[str, List[Optional[int]]]:
    """Her ana olay için: aynı gün aynı hücreden olaysız rastgele hisse (geçerli M2). Döner pazar-periyot -> olay sırasıyla seçilen indeks."""
    qa = "q_dus" if es_tur == "ana" else "q_mom"
    grp = {k: g.index.to_numpy() for k, g in _havuz_grup(H, qa).items()}
    out: Dict[str, List[Optional[int]]] = {}
    for (pz, per), g in O[O["ana"] == 1].groupby(["pazar", "periyot"]):
        sec = []
        for _, r in g.iterrows():
            c = grp.get((r["pazar"], r["periyot"], r["bar"], r[qa], r["q_sig"]))
            # olayın hücresinde en az 5 + 1 (çekilen + kalan 5) olaysız hisse gerekir; değilse olay 'eşsiz' sayılır, plasebo da atlar
            sec.append(int(c[int(rng.integers(len(c)))]) if c is not None and len(c) >= GK_E["es_min"] + 1 else None)
        out[f"{pz} {per}"] = sec
    return out


def _plasebo_dongu(H: pd.DataFrame, O: pd.DataFrame, kaydir: Optional[float]) -> Dict[str, Any]:
    rng = np.random.default_rng(GK_E["tohum"])
    W: Dict[int, np.ndarray] = {}
    sonuc: Dict[str, Dict[str, List[Any]]] = {}
    for t in range(GK_E["plasebo_n"]):
        cek = gk_plasebo_cek(H, O, rng)
        for pp, sec in cek.items():
            ix = np.array([i for i in sec if i is not None], dtype=np.int64)
            s_ = sonuc.setdefault(pp, {"yon_ort": [], "yon_alt": [], "yon_karar": [], "srt_ort": [], "srt_alt": [], "srt_karar": [],
                                       "n": [], "yon_alt0_aralik": [], "srt_alt0_aralik": []})
            if ix.size == 0:
                s_["n"].append(0)
                continue
            kd = None
            if kaydir is not None:
                kd = {int(i): float(np.log1p(kaydir)) for i in ix}
            sk = None
            if kaydir is not None:   # sertlik kalibrasyonu: getirinin kendi yönünde
                sk = {int(i): float(np.sign(H.loc[i, "lr15"]) * np.log1p(kaydir)) for i in ix}
            P = gk_es_olc(H, ix, "ana", kd)
            P2 = gk_es_olc(H, ix, "ana", sk) if sk is not None else P
            P = P.join(H[["ay", "donem"]])
            P2 = P2.join(H[["ay", "donem"]])
            bist = pp.startswith("BIST")
            ky = gk_karar(P["M2r"].to_numpy(float), P["ay"].to_numpy(), P["donem"].to_numpy(), bist, W)
            ks = gk_karar(P2["SRT"].to_numpy(float), P2["ay"].to_numpy(), P2["donem"].to_numpy(), bist, W)
            s_["n"].append(int(ky["birlesik"]["n"]))
            s_["yon_ort"].append(ky["birlesik"]["ort"])
            s_["yon_alt"].append(ky["birlesik"]["alt"])
            s_["yon_karar"].append(ky["etiket"])
            s_["yon_alt0_aralik"].append(bool(ky["birlesik"]["alt"] is not None and ky["birlesik"]["alt"] > 0 and not ky["ters_hucre"]))
            s_["srt_ort"].append(ks["birlesik"]["ort"])
            s_["srt_alt"].append(ks["birlesik"]["alt"])
            s_["srt_karar"].append(ks["etiket"])
            s_["srt_alt0_aralik"].append(bool(ks["birlesik"]["alt"] is not None and ks["birlesik"]["alt"] > 0 and not ks["ters_hucre"]))
        if t % 100 == 0:
            _LOG.info("plasebo / kalibrasyon (%s) tekrar %d", kaydir, t)
    ozet = {}
    for pp, s_ in sonuc.items():
        def _pay(v: List[Any]) -> Optional[float]:
            v = [x for x in v if x is not None]
            return float(np.mean(v)) if v else None
        yo = [x for x in s_["yon_ort"] if x is not None]
        so = [x for x in s_["srt_ort"] if x is not None]
        ozet[pp] = {"tekrar": len(s_["n"]), "n_ortanca": float(np.median(s_["n"])) if s_["n"] else 0,
                    "yon_alt_uc_pozitif_pay": _pay(s_["yon_alt0_aralik"]), "yon_ortalama_yanlilik": float(np.mean(yo)) if yo else None,
                    "yon_karar_aday_pay": float(np.mean([str(x).endswith("ADAY") for x in s_["yon_karar"]])) if s_["yon_karar"] else None,
                    "srt_alt_uc_pozitif_pay": _pay(s_["srt_alt0_aralik"]), "srt_ortalama_yanlilik": float(np.mean(so)) if so else None,
                    "srt_karar_aday_pay": float(np.mean([str(x).endswith("ADAY") for x in s_["srt_karar"]])) if s_["srt_karar"] else None}
    return ozet


def gk_cmd_plasebo() -> Dict[str, Any]:
    t0 = time.time()
    G, O, veri = _yukle_gun()
    H = _es_havuz_getiri(G, veri, dahil_olay=False)
    if (H["olay"] == 1).any():
        raise GKHata("plasebo havuzunda olay satırı var")
    H.to_pickle(os.path.join(GK_DIR, "es_havuz.pkl"))
    oz = _plasebo_dongu(H, O, None)
    for pp, v in oz.items():
        kus = []
        if v["yon_alt_uc_pozitif_pay"] is not None and v["yon_alt_uc_pozitif_pay"] > GK_E["plasebo_alt_pay"]:
            kus.append("yön: alt uç > 0 payı > %10")
        if v["yon_ortalama_yanlilik"] is not None and abs(v["yon_ortalama_yanlilik"]) > GK_E["plasebo_yanlilik"]:
            kus.append("yön: ortalama yanlılık > 0,01")
        if v["srt_alt_uc_pozitif_pay"] is not None and v["srt_alt_uc_pozitif_pay"] > GK_E["plasebo_alt_pay"]:
            kus.append("sertlik: alt uç > 0 payı > %10")
        if v["srt_ortalama_yanlilik"] is not None and abs(v["srt_ortalama_yanlilik"]) > GK_E["plasebo_yanlilik"]:
            kus.append("sertlik: ortalama yanlılık > 0,01")
        v["cetvel_kusurlu"] = kus
    R = {"surum": GK_SURUM, "tekrar": GK_E["plasebo_n"], "ozet": oz, "havuz_satir": int(len(H)), "sure_sn": round(time.time() - t0, 1)}
    _yaz("plasebo.json", R)
    return R


def gk_cmd_kalibrasyon() -> Dict[str, Any]:
    t0 = time.time()
    _oku("plasebo.json")
    G, O, veri = _yukle_gun()
    H = pd.read_pickle(os.path.join(GK_DIR, "es_havuz.pkl"))
    R: Dict[str, Any] = {"surum": GK_SURUM, "tekrar": GK_E["plasebo_n"], "kaydir": {}}
    for k in GK_E["kalib"]:
        oz = _plasebo_dongu(H, O, k)
        for pp, v in oz.items():
            v["yon_guc_yetersiz"] = bool(v["yon_alt_uc_pozitif_pay"] is None or v["yon_alt_uc_pozitif_pay"] < GK_E["kalib_guc"])
        R["kaydir"][f"+{int(k * 100)}%"] = oz
    R["sure_sn"] = round(time.time() - t0, 1)
    _yaz("kalibrasyon.json", R)
    return {k: {pp: (v["yon_alt_uc_pozitif_pay"], v["yon_karar_aday_pay"]) for pp, v in oz.items()} for k, oz in R["kaydir"].items()}


def _alt_satir(D: pd.DataFrame, W: Dict[int, np.ndarray], bist: bool) -> Dict[str, Any]:
    """Bir alt küme için: yön / sertlik karar sayıları + mutlak paylar (olay / eş)."""
    out: Dict[str, Any] = {"n": int(len(D))}
    if len(D) == 0:
        return out
    ky = gk_karar(D["M2r"].to_numpy(float), D["ay"].to_numpy(), D["donem"].to_numpy(), bist, W)
    ks = gk_karar(D["SRT"].to_numpy(float), D["ay"].to_numpy(), D["donem"].to_numpy(), bist, W)
    out["yon"] = {k: ky["birlesik"][k] for k in ("n", "ort", "alt", "ust")}
    out["srt"] = {k: ks["birlesik"][k] for k in ("n", "ort", "alt", "ust")}
    out["yon_etiket"], out["srt_etiket"] = ky["etiket"], ks["etiket"]
    out["mutlak"] = _mutlak(D)
    return out


def _f(x: Any) -> Optional[float]:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if np.isfinite(x) else None


def _mutlak(D: pd.DataFrame) -> Dict[str, Any]:
    m: Dict[str, Any] = {"r15_ort": (_f(D["r15"].mean()), _f(D["es_r15_ort"].mean())),
                         "r15_med": (_f(D["r15"].median()), _f(D["es_r15_med"].median()))}
    if "r60" in D and D["r60"].notna().any():
        m["r60_ort"] = (_f(D["r60"].mean()), _f(D.get("es_r60_ort", pd.Series(dtype=float)).mean()))
        m["r60_med"] = (_f(D["r60"].median()), _f(D.get("es_r60_med", pd.Series(dtype=float)).median()))
    for k in GK_PAY:
        ok = D[k].notna()
        m[k] = (_f(D.loc[ok, k].mean()), _f(D.loc[ok, f"es_{k}"].mean()), int(ok.sum()))
    r = D["r15"].dropna().to_numpy()
    if r.size > 10:
        top = np.sort(r)[::-1][:10]
        m["r15_en_buyuk10_toplam_payi"] = _f(top.sum() / r.sum()) if r.sum() > 0 else None   # toplam <= 0 ise pay tanımsız
        m["r15_ort_en_buyuk10_haric"] = _f(np.sort(r)[::-1][10:].mean())
    return m


def gk_cmd_olc() -> Dict[str, Any]:
    t0 = time.time()
    for f in ("test.json", "olay.json", "plasebo.json", "kalibrasyon.json"):
        _oku(f)
    G, O, veri = _yukle_gun()
    Hes = pd.read_pickle(os.path.join(GK_DIR, "es_havuz.pkl"))
    # olay ve yakın-olay satırlarının getirisi (ilk kez burada)
    sat_ol = O.index.to_numpy()
    Ro = gk_m2(G.loc[sat_ol].join(gk_getiri(G, veri, sat_ol)))
    H = pd.concat([Hes, Ro[~Ro.index.isin(Hes.index)]])
    W: Dict[int, np.ndarray] = {}
    P = gk_es_olc(H, sat_ol, "ana")
    P2 = gk_es_olc(H, sat_ol, "ikinci")[["M2r", "SRT", "n_es"]].rename(columns={"M2r": "M2r_es2", "SRT": "SRT_es2", "n_es": "n_es2"})
    X = O.join(Ro[["lr15", "lr60", "r15", "r60", "once_p10", "once_m10", "ayni_mum10", "k2_250", "y_250", "M2", "M2_60"]]).join(P).join(P2)
    X["absM2"] = X["M2"].abs()
    X["essiz"] = ((X["n_es"].fillna(0) < GK_E["es_min"]) & X["M2"].notna()).astype(int)
    X["olculemez15"] = X["M2"].isna().astype(int)
    X["yil"] = pd.to_datetime(X["son"]).dt.year
    # yakın-olay ('neredeyse çöl')
    near_ix = G.index[G["neredeyse"] == 1].to_numpy()
    Pn = gk_es_olc(H, near_ix, "ana").join(H[["pazar", "periyot", "ay", "donem", "puan_max", "r15", "r60", "M2"] + GK_PAY])
    Y: Dict[str, Any] = {"karar": {}, "bilgi": {}, "sayim": {}}
    pvals: Dict[str, Optional[float]] = {}
    for pp in ("BIST 1D", "BIST 1W", "ABD 1D", "ABD 1W"):
        pz, per = pp.split()
        bist = pz == "BIST"
        A_ = X[(X["pazar"] == pz) & (X["periyot"] == per)]
        D = A_[(A_["ana"] == 1) & A_["M2r"].notna()]
        Y["sayim"][pp] = {"olay": int(len(A_)), "alinamaz": int(A_["alinamaz"].sum()), "giris_yok_kesim": int(A_["giris_yok"].sum()),
                          "egitimde_gorulmus": int(A_["egitimde_gorulmus"].sum()),
                          "ana_olculemez_ufuk": int(((A_["ana"] == 1) & (A_["olculemez15"] == 1)).sum()),
                          "ana_essiz": int(((A_["ana"] == 1) & (A_["essiz"] == 1)).sum()), "ana_karar_n": int(len(D)),
                          "es_sayisi_ortanca": _f(D["n_es"].median()) if len(D) else None}
        for olc, kol in (("yon", "M2r"), ("sertlik", "SRT")):
            k = gk_karar(D[kol].to_numpy(float), D["ay"].to_numpy(), D["donem"].to_numpy(), bist, W)
            Y["karar"][f"{pp} {olc}"] = k
            pvals[f"{pp} {olc}"] = k["birlesik"]["p"]
        b: Dict[str, Any] = {}
        b["mutlak"] = _mutlak(D) if len(D) else {}
        if per == "1D":
            D60 = A_[(A_["ana"] == 1) & A_["M2r60"].notna()]
            b["ufuk60"] = {"yon": gk_karar(D60["M2r60"].to_numpy(float), D60["ay"].to_numpy(), D60["donem"].to_numpy(), bist, W)["birlesik"],
                           "sertlik": gk_karar(D60["SRT60"].to_numpy(float), D60["ay"].to_numpy(), D60["donem"].to_numpy(), bist, W)["birlesik"]}
        D2 = A_[(A_["ana"] == 1) & A_["M2r_es2"].notna()]
        b["ikinci_es"] = {"yon": gk_boot(D2["M2r_es2"].to_numpy(float), D2["ay"].to_numpy(), W),
                          "sertlik": gk_boot(D2["SRT_es2"].to_numpy(float), D2["ay"].to_numpy(), W)}
        b["egitimde_gorulmus"] = _alt_satir(A_[(A_["egitimde_gorulmus"] == 1) & A_["M2r"].notna()], W, bist)
        b["alinamaz"] = {"n": int(A_["alinamaz"].sum())}
        # TÜR
        tur = pd.cut(D["c_yer_best"], [-np.inf, 1 / 3, 2 / 3, np.inf], labels=["dip", "orta", "ust"])
        b["tur"] = {t: _alt_satir(D[tur == t], W, bist) for t in ("dip", "orta", "ust")}
        # DOZ
        if len(D):
            med = float(D["puan_max"].median())
            b["doz"] = {"puan_ortanca": med, "alt_yari": _alt_satir(D[D["puan_max"] <= med], W, bist),
                        "ust_yari": _alt_satir(D[D["puan_max"] > med], W, bist)}
        Pn_ = Pn[(Pn["pazar"] == pz) & (Pn["periyot"] == per) & Pn["M2r"].notna()]
        b.setdefault("doz", {})["neredeyse_col"] = _alt_satir(Pn_, W, bist)
        if len(Pn_):
            b["doz"]["neredeyse_puan_aralik"] = [float(Pn_["puan_max"].min()), float(Pn_["puan_max"].max())]
        # düşen / düşmeyen
        b["dusen"] = {"dusen": _alt_satir(D[D["mom60"] <= GK_E["dus60"]], W, bist),
                      "dusmeyen": _alt_satir(D[D["mom60"] > GK_E["dus60"]], W, bist)}
        # en güçlü iki yıl / en çok katkı veren 20 hisse çıkınca
        if len(D):
            yy = D.groupby("yil")["M2r"].mean().sort_values(ascending=False)
            iki = list(yy.index[:2])
            b["guclu_iki_yil_haric"] = {"yillar": [int(x) for x in iki], **_alt_satir(D[~D["yil"].isin(iki)], W, bist)}
            hk = D.groupby("sembol")["M2r"].sum().sort_values(ascending=False)
            b["katki20_haric"] = {"hisse_sayisi": int(hk.size), **_alt_satir(D[~D["sembol"].isin(hk.index[:20])], W, bist)}
            b["yil_dagilim"] = {int(k): int(v) for k, v in D.groupby("yil").size().items()}
        if bist:
            b["fon29"] = {"haric": _alt_satir(D[D["fon29"] == 0], W, bist), "yalniz": _alt_satir(D[D["fon29"] == 1], W, bist)}
            fp = D["fon_pay"]
            b["fon_pay"] = {"yuksek_%5+": _alt_satir(D[fp >= GK_E["fon_esik"]], W, bist),
                            "dusuk_<%5": _alt_satir(D[fp < GK_E["fon_esik"]], W, bist),
                            "veri_yok": _alt_satir(D[fp.isna()], W, bist)}
        else:
            b["kacinma"] = "UYGULANAMADI: kaçınma işaretleri (ters bölünme, geç bildirim, piyasa değeri) için hazır tablo diskte yok"
        Y["bilgi"][pp] = b
    Y["holm"] = gk_holm(pvals)
    Y["p_tek_yonlu"] = pvals
    # satır dosyası
    kol = ["pazar", "sembol", "periyot", "son", "giris_gun", "bar", "ay", "donem", "puan_max", "L_best", "s_best", "e", "c_yer_best",
           "M2", "M2r", "SRT", "M2_60", "M2r60", "SRT60", "M2r_es2", "SRT_es2", "r15", "r60", "once_p10", "once_m10", "ayni_mum10",
           "k2_250", "y_250", "n_es", "n_es60", "n_es2", "es_M2", "es_r15_ort", "es_r15_med", "es_r60_ort", "es_r60_med"] + \
          [f"es_{k}" for k in GK_PAY] + ["dus250", "sig60", "mom60", "q_dus", "q_sig", "q_mom", "ana", "alinamaz", "giris_yok",
                                         "egitimde_gorulmus", "egitim_ortak_mum", "egitim_herhangi", "essiz", "olculemez15", "fon29", "fon_pay"]
    S = X[[c for c in kol if c in X.columns]].copy()
    S.insert(0, "tur", "olay")
    S = S.rename(columns={"son": "olay_gunu", "giris_gun": "giris_gunu", "puan_max": "puan"})
    S["absM2_sira"] = S["SRT"]
    S["yer_turu"] = pd.cut(S["c_yer_best"], [-np.inf, 1 / 3, 2 / 3, np.inf], labels=["dip", "orta", "ust"]).astype(str)
    Nn = G.loc[near_ix].join(Pn[["M2r", "SRT", "n_es"]]).join(H[["r15", "r60", "M2"]])
    Nn = Nn[["pazar", "sembol", "periyot", "son", "giris_gun", "bar", "ay", "donem", "puan_max", "M2", "M2r", "SRT", "r15", "r60", "n_es"]]
    Nn = Nn.rename(columns={"son": "olay_gunu", "giris_gun": "giris_gunu", "puan_max": "puan"})
    Nn.insert(0, "tur", "neredeyse_col")
    pd.concat([S, Nn], ignore_index=True).to_csv(GK_SATIR, index=False)
    Y["satir_dosyasi"] = {"yol": GK_SATIR, "olay": int(len(S)), "neredeyse": int(len(Nn))}
    Y["sure_sn"] = round(time.time() - t0, 1)
    _yaz("sonuc_olc.json", Y)
    return {k: (v["etiket"], v["birlesik"]["n"], v["birlesik"]["ort"], v["birlesik"]["alt"], v["birlesik"]["ust"]) for k, v in Y["karar"].items()}


# ============================================================ 6) RAPOR
def _s(x: Any, n: int = 3) -> str:
    if x is None:
        return "-"
    if isinstance(x, float):
        if not np.isfinite(x):
            return "-"
        return f"{x:.{n}f}"
    return str(x)


def _ar(b: Dict[str, Any]) -> str:
    if not b or b.get("n", 0) == 0:
        return "n 0"
    return f"n {b['n']}, {_s(b.get('ort'))} [{_s(b.get('alt'))}; {_s(b.get('ust'))}]"


def _pay(t: Any) -> str:
    if not t:
        return "-"
    a, b = t[0], t[1]
    return f"{_s(a)} / {_s(b)}" + (f" (n {t[2]})" if len(t) > 2 else "")


def _mutlak_md(m: Dict[str, Any]) -> str:
    if not m:
        return "-"
    p = [f"r15 ort {_pay(m.get('r15_ort'))}", f"r15 ortanca {_pay(m.get('r15_med'))}"]
    if "r60_ort" in m:
        p += [f"r60 ort {_pay(m.get('r60_ort'))}", f"r60 ortanca {_pay(m.get('r60_med'))}"]
    p += [f"önce +%10 {_pay(m.get('once_p10'))}", f"önce -%10 {_pay(m.get('once_m10'))}",
          f"250 günde +%100 {_pay(m.get('k2_250'))}", f"250 günde -%50 {_pay(m.get('y_250'))}"]
    if "r15_en_buyuk10_toplam_payi" in m:
        p.append(f"en büyük 10 olayın r15 toplamındaki payı {_s(m['r15_en_buyuk10_toplam_payi'])}; onlar hariç r15 ort {_s(m['r15_ort_en_buyuk10_haric'])}")
    return "; ".join(p)


def _alt_md(ad: str, a: Dict[str, Any]) -> str:
    if not a or a.get("n", 0) == 0:
        return f"| {ad} | 0 | - | - | - |"
    return f"| {ad} | {a['n']} | {_ar(a.get('yon', {}))} ({a.get('yon_etiket', '-')}) | {_ar(a.get('srt', {}))} ({a.get('srt_etiket', '-')}) | {_mutlak_md(a.get('mutlak', {}))} |"


def gk_cmd_rapor() -> Dict[str, Any]:
    T, Oj, Pj, Kj, Y = (_oku(f) for f in ("test.json", "olay.json", "plasebo.json", "kalibrasyon.json", "sonuc_olc.json"))
    L: List[str] = []
    a = L.append
    a(f"# GÖZ ÖĞREN — KOL B (SONRASI) RAPORU ({GK_SURUM})\n")
    a("İş tanımı: arastirma_cikti/goz_ogren/GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md (commit 65e69ec, ölçümden önce). "
      "Kod: arastirma_cikti/goz_ogren/goz_ogren_kolb.py (test -> olay -> plasebo -> kalibrasyon -> olc -> rapor). "
      "Satır dosyası /tmp/goz_ogren/kolb/kolb_satir.csv.gz; özet arastirma_cikti/goz_ogren/kolb_ozet.json. Yalnız sayı ve ön kayıtlı etiket.\n")
    a("## 0. Eşik, veri, olay sayıları\n")
    Ei = Oj["E"]
    a(f"- E (sınav EVET kolundaki 24 sayfanın en düşük puanı) = **{Ei['E']:.10f}** (sayfa: {Ei['sayfa']['pazar']} {Ei['sayfa']['periyot']} "
      f"{Ei['sayfa']['sembol']} {Ei['sayfa']['son']}; anahtarda 6 basamak {Ei['anahtar_min_6basamak']}); karşılaştırmada E - 1e-12 kullanıldı "
      f"(kayan nokta toleransı; HATA bölümü). Sınavın 24 EVET sayfasının olay sayılanı: {Oj.get('sinav_evet_olay')} / 24; "
      f"puanı >= E olan bütün hisse-günler veri kesilerek yeniden puanlandı: {Oj.get('olay_kesme')}.")
    a(f"- Veri: BIST {Oj['veri_ilk']['BIST']} .. {Oj['veri_son']['BIST']}; ABD {Oj['veri_ilk']['ABD']} .. {Oj['veri_son']['ABD']}; "
      f"karar günleri (sınavla aynı ay sonları) {Oj['aday_aralik'][0]} .. {Oj['aday_aralik'][1]}; ölçüm fiyatı {GK_E['kesim']}'de kesik.")
    a("- Dönem hücreleri: 'bas-2019' = 2016-01 .. 2019-12 (verinin başı 2015-06, ilk karar günü 2016-01; iki pazarda aynı), "
      "'2020-2022', '2023-2026.08'. Veride olmayan dönem yok; olayda olmayan dönem tablolarda 'n 0'.")
    a(f"- Puanlanan pencere {Oj['pencere']} (bütün hisseler, eğitimde görülenler dahil); sınavın aday tablosuyla eşitlik: "
      f"{Oj['sinav_esitlik']}.")
    a(f"- Hisse-gün (puanlanmış): {Oj['hisse_gun']}; puan >= E olan hisse-gün (ham): {Oj['ham_olay']}.\n")
    a("| pazar periyot | olay (tekil) | alınamaz (kilitli giriş) | giriş kesim sonrası | eğitimde görülmüş (> 20 mum) | eğitimle herhangi örtüşme | ana | ufku ölçülemeyen ana | eşsiz ana | karar n | eş sayısı ortanca |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    for pp in ("BIST 1D", "BIST 1W", "ABD 1D", "ABD 1W"):
        o = Oj["olay_sayilari"].get(pp, {})
        y = Y["sayim"][pp]
        a(f"| {pp} | {y['olay']} | {y['alinamaz']} | {y['giris_yok_kesim']} | {y['egitimde_gorulmus']} | {o.get('egitim_herhangi_ortusme', 0)} | "
          f"{o.get('ana', 0)} | {y['ana_olculemez_ufuk']} | {y['ana_essiz']} | {y['ana_karar_n']} | {_s(y['es_sayisi_ortanca'], 0)} |")
    a(f"\n- Ana olayların dönem dağılımı: {Oj['olay_donem']}\n")
    a("## 1. Ön koşulan sınamalar\n")
    a(f"- Test: {sum(s['gecti'] for s in T['sinama'])} / {len(T['sinama'])} geçti. Kesme testi: {T['kesme']['karar']} karar "
      f"(veri karar gününde fiziksel kesildi; pencere puanları + olay bayrağı), fark **{T['kesme']['fark']}** "
      f"(örnekte olay bayrağı 1 olan karar: {T['kesme']['olay_bayragi_1']}).")
    a(f"\n### Plasebo ({Pj['tekrar']} tekrar; her ana olay yerine aynı gün aynı hücreden olaysız rastgele hisse)\n")
    a("| pazar periyot | n ortanca | yön: alt uç > 0 payı | yön: ortalama yanlılık | sertlik: alt uç > 0 payı | sertlik: ortalama yanlılık | cetvel |")
    a("|---|---|---|---|---|---|---|")
    for pp in ("BIST 1D", "BIST 1W", "ABD 1D", "ABD 1W"):
        v = Pj["ozet"].get(pp)
        if not v:
            a(f"| {pp} | 0 | - | - | - | - | olay yok |")
            continue
        a(f"| {pp} | {_s(v['n_ortanca'], 0)} | {_s(v['yon_alt_uc_pozitif_pay'])} | {_s(v['yon_ortalama_yanlilik'], 4)} | "
          f"{_s(v['srt_alt_uc_pozitif_pay'])} | {_s(v['srt_ortalama_yanlilik'], 4)} | {'KUSURLU: ' + '; '.join(v['cetvel_kusurlu']) if v['cetvel_kusurlu'] else 'temiz'} |")
    a(f"\n### Kalibrasyon ({Kj['tekrar']} tekrar; plasebo çekimlerine 15 mumda sahte üstünlük gömülü; eşler kaydırılmadı)\n")
    a("Yön: olayın 15 mum getirisine +%3 / +%5. Sertlik (ek; ön kayıtta yalnız '+%3 / +%5' yazılı): getirinin kendi yönünde %3 / %5. "
      "'aralık şartı' = birleşik alt uç > 0 ve anlamlı ters hücre yok; 'karar' = n >= 100 şartı dahil tam kural.\n")
    a("| gömülen | pazar periyot | n ortanca | yön: aralık şartı payı | yön: tam karar (ADAY) payı | sertlik: aralık şartı payı | sertlik: tam karar payı | yön gücü |")
    a("|---|---|---|---|---|---|---|---|")
    for k, oz in Kj["kaydir"].items():
        for pp in ("BIST 1D", "BIST 1W", "ABD 1D", "ABD 1W"):
            v = oz.get(pp)
            if not v:
                continue
            a(f"| {k} | {pp} | {_s(v['n_ortanca'], 0)} | {_s(v['yon_alt_uc_pozitif_pay'])} | {_s(v['yon_karar_aday_pay'])} | "
              f"{_s(v['srt_alt_uc_pozitif_pay'])} | {_s(v['srt_karar_aday_pay'])} | {'GÜÇSÜZ (< %80)' if v['yon_guc_yetersiz'] else 'yeterli'} |")
    a("\n## 2. Karar satırları (8 birincil sınama; ana olaylar; eş = düşüş beşliği x oynaklık üçlüsü)\n")
    a("| sınama | n | ortalama | %95 aralık (ay kümeli) | bas-2019 | 2020-2022 | 2023-2026.08 | anlamlı ters hücre | p (tek yönlü) | Holm p | etiket |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    for k, v in Y["karar"].items():
        B = v["birlesik"]
        hc = [(_ar(v["hucre"][d]) if v["hucre"][d].get("n", 0) else "n 0") for d, _, _ in GK_E["donem"]]
        a(f"| {k} | {B['n']} | {_s(B['ort'])} | [{_s(B['alt'])}; {_s(B['ust'])}] | {hc[0]} | {hc[1]} | {hc[2]} | "
          f"{', '.join(v['ters_hucre']) or '-'} | {_s(B['p'], 4)} | {_s(Y['holm'].get(k), 4)} | **{v['etiket']}** ({v['neden']}) |")
    a("\nDönemsel ayrılık (bilgi; n >= 30 hücreler, en yüksek - en düşük, z): " +
      "; ".join(f"{k}: {v['donemsel']}" for k, v in Y["karar"].items() if v.get("donemsel")) + "\n")
    a("## 3. Zorunlu ayrı satırlar (bilgi; ön kayıt §6)\n")
    a("Her satır: n; yön M2r ortalama [%95 aralık] (kuralın etiketi); sertlik [aralık] (etiket); mutlak paylar olay / eş "
      "(eş = her olayın kendi eşlerinin ortalaması, olaylar üzerinden ortalama).\n")
    for pp in ("BIST 1D", "BIST 1W", "ABD 1D", "ABD 1W"):
        b = Y["bilgi"][pp]
        a(f"### {pp}\n")
        a(f"- Mutlak (ana olaylar): {_mutlak_md(b.get('mutlak', {}))}")
        if "ufuk60" in b:
            a(f"- 60 mum ufku: yön {_ar(b['ufuk60']['yon'])}; sertlik {_ar(b['ufuk60']['sertlik'])}")
        a(f"- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön {_ar(b['ikinci_es']['yon'])}; sertlik {_ar(b['ikinci_es']['sertlik'])}")
        if "yil_dagilim" in b:
            a(f"- Yıl dağılımı (ana): {b['yil_dagilim']}")
        a("\n| alt küme | n | yön | sertlik | mutlak (olay / eş) |")
        a("|---|---|---|---|---|")
        a(_alt_md("eğitimde görülmüş (ana sonuçtan çıkarıldı)", b.get("egitimde_gorulmus", {})))
        for t in ("dip", "orta", "ust"):
            a(_alt_md(f"TÜR {t}", b["tur"].get(t, {})))
        dz = b.get("doz", {})
        if "alt_yari" in dz:
            a(_alt_md(f"DOZ alt yarı (puan <= {dz['puan_ortanca']:.6f})", dz["alt_yari"]))
            a(_alt_md("DOZ üst yarı", dz["ust_yari"]))
        a(_alt_md(f"DOZ neredeyse çöl (E'nin hemen altı; puan {dz.get('neredeyse_puan_aralik', '-')})", dz.get("neredeyse_col", {})))
        a(_alt_md("düşen (son 60 mumda -%20 ve altı)", b["dusen"]["dusen"]))
        a(_alt_md("düşmeyen", b["dusen"]["dusmeyen"]))
        if "guclu_iki_yil_haric" in b:
            a(_alt_md(f"en güçlü iki yıl ({b['guclu_iki_yil_haric']['yillar']}) çıkınca", b["guclu_iki_yil_haric"]))
            a(_alt_md(f"en çok katkı veren 20 hisse çıkınca (hisse {b['katki20_haric']['hisse_sayisi']})", b["katki20_haric"]))
        if "fon29" in b:
            a(_alt_md("BIST fon hisseleri (29 ad) çıkarılınca", b["fon29"]["haric"]))
            a(_alt_md("yalnız 29 fon hissesi", b["fon29"]["yalniz"]))
            for kk, vv in b["fon_pay"].items():
                a(_alt_md(f"K25 fon payı {kk} (olay gününde bilinen son rapor)", vv))
        if "kacinma" in b:
            a(f"| kaçınma kapısı | - | {b['kacinma']} | - | - |")
        a("")
    a("## 4. Sınırlar (ön kayıt §7)\n")
    a("- Yalnız bugün yaşayan hisseler (batanlar yok; sonuç yukarı yanlı okunur); ABD 1.411, BIST 581 hisse.")
    a("- Sınav tek set (n 24). Bölge olgun halinde (pencere sonu, ay sonu karar günü) ölçülüyor.")
    a("- Makinenin eğitim etiketleri bu dönemlerden; etiket Cemal'in gözü, sonrası hiç kullanılmadı; 'eğitimde görülmüş' olaylar ayrı.")
    a("- Kesik: 31.08.2026; 250 gün ve 60 gün ufku bu tarihi aşan olay o ufukta ölçülmez.\n")
    a("## KONTROL LİSTESİ\n")
    for s in KONTROL_MD:
        a(f"- {s}")
    a("\n## HATA\n")
    for s in HATA_MD:
        a(f"- {s}")
    a("\n## SAPMA\n")
    for s in SAPMA_MD:
        a(f"- {s}")
    with open(GK_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    oz = {"surum": GK_SURUM, "E": Ei, "olay": Oj["olay_sayilari"], "sinav_esitlik": Oj["sinav_esitlik"], "veri_ilk": Oj["veri_ilk"],
          "test": {"gecti": T["gecti"], "kesme": T["kesme"]}, "plasebo": Pj["ozet"], "kalibrasyon": Kj["kaydir"],
          "sayim": Y["sayim"], "karar": {k: {"etiket": v["etiket"], "neden": v["neden"], "birlesik": v["birlesik"], "hucre": v["hucre"],
                                              "ters_hucre": v["ters_hucre"], "donemsel": v["donemsel"]} for k, v in Y["karar"].items()},
          "holm": Y["holm"], "p": Y["p_tek_yonlu"], "bilgi": Y["bilgi"]}
    with open(GK_OZET, "w", encoding="utf-8") as f:
        json.dump(oz, f, ensure_ascii=False, indent=1, default=str)
    return {"rapor": GK_RAPOR, "ozet": GK_OZET}


# Rapor metinleri (koşudan sonra ana bulgular dışında yalnız süreç gerçekleri; olc sonucuna göre güncellenmez)
KONTROL_MD: List[str] = []
HATA_MD: List[str] = []
SAPMA_MD: List[str] = []
_md_yol = os.path.join(GK_DIR, "rapor_ek.json")
if os.path.exists(_md_yol):
    with open(_md_yol, encoding="utf-8") as _f_:
        _md = json.load(_f_)
    KONTROL_MD, HATA_MD, SAPMA_MD = _md.get("kontrol", []), _md.get("hata", []), _md.get("sapma", [])


# ============================================================ 7) 2. YÖNTEM (EK2 ön kayıt: GOZ_OGREN_KOL_B_EK2_ON_KAYIT_2026-12-17.md)
# D1: her işlem günü / her hafta karar; D2: eşik Cemal'in kör etiketlerinin OOF puanlarından; D3: iki aşama (önce sayım + adsız levha).
GK2_DIR = os.path.join(GO.GO_TMP, "kolb2")
GK2_E: Dict[str, Any] = {"pay_E2": 0.85, "pay_E3": 0.80, "en_az_satir": 40, "bist_1d_ana_min": 300,
                         "levha": {"BIST 1D": 24, "BIST 1W": 12, "ABD": 12, "rastgele": 12}, "kesme_bayrakli_min": 200,
                         "kesme_rastgele": 800, "dogrulama_hisse": 60, "ozellik_ornek": 3000}
GK2_LEVHA_ANAHTAR = os.path.join(GK_KOK, "kolb2_levha_anahtar.json")
os.makedirs(GK2_DIR, exist_ok=True)


def _yaz2(ad: str, obj: Any) -> None:
    with open(os.path.join(GK2_DIR, ad), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)


def _oku2(ad: str) -> Any:
    yol = os.path.join(GK2_DIR, ad)
    if not os.path.exists(yol):
        raise GKHata(f"dosya yok: {yol} (sıra: y2_test -> y2_olay -> y2_levha -> y2_plasebo -> y2_kalibrasyon -> y2_olc -> y2_rapor)")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def gk2_esik() -> Dict[str, Any]:
    """D2: sınav modelinin eğitim kümesindeki KÖR satırların OOF puanı. Eşik adayı = her kör satırın OOF puanı; eşiğin üstündeki
    (>=) kör satırlarda ✓ payı >= hedef VE satır >= 40 olan EN DÜŞÜK eşik. Getiri kullanılmaz."""
    F = pd.read_csv(os.path.join(GK_SDIR, "egitim_oof.csv"))
    if len(F) != 413:
        raise GKHata(f"OOF tablosu 413 satır değil ({len(F)})")
    K = F[F["kor"] == 1].copy()
    out: Dict[str, Any] = {"kor_satir": int(len(K)), "kor_tik": int(K["etiket"].sum())}
    o = K["oof"].to_numpy(float)
    y = K["etiket"].to_numpy(int)
    for ad, hedef in (("E2", GK2_E["pay_E2"]), ("E3", GK2_E["pay_E3"])):
        en = None
        for t in np.sort(np.unique(o)):
            m = o >= t
            if m.sum() >= GK2_E["en_az_satir"] and y[m].mean() >= hedef:
                en = (float(t), int(m.sum()), int(y[m].sum()), float(y[m].mean()))
                break
        if en is None:
            raise GKHata(f"{ad} bulunamadı")
        out[ad] = {"esik": en[0], "kor_satir": en[1], "tik": en[2], "tik_pay": en[3], "hedef_pay": hedef}
    return out


# ---------------------------------------------------------------- vektörel özellik (go_ozellik'in aynısı; bire bir doğrulanır)
def _swv(x: np.ndarray, w: int) -> np.ndarray:
    return np.lib.stride_tricks.sliding_window_view(x, w)


def gk2_ozellik_vek(A: Dict[str, Any], L: int, ee: np.ndarray) -> Dict[str, np.ndarray]:
    """Uzunluğu L, son mumu ee olan pencereler için go_ozellik'in bütün özellikleri (dizi). Şart: ee - L + 1 - çerçeve >= 19.
    Her değer yalnız [.. e] mumlarından (pencereler e'de biter; çerçeve ve 250 mum geriye bakar)."""
    per = A["per"]
    cer = GO.GO_E["cerceve"][per]
    ee = np.asarray(ee, dtype=np.int64)
    ss = ee - L + 1
    aa = ss - cer
    if ee.size == 0:
        return {}
    if aa.min() < GO.GO_E["bb_n"] - 1:
        raise GKHata("vektörel özellik: çerçeve yetersiz")
    O, H, Lw, C, V = A["O"], A["H"], A["L"], A["C"], A["V"]
    boy, gov, altf, ustf, w = A["boy"], A["gov"], A["altf"], A["ustf"], A["bbw"]
    n = L
    f: Dict[str, np.ndarray] = {}
    R = lambda x: _swv(x, L)[ss]                # noqa: E731
    P = lambda x: _swv(x, cer)[aa]              # noqa: E731
    r, b = R(boy), R(gov)
    mr = np.median(r, axis=1)
    f["a_boy_med"], f["a_boy_ort"], f["a_boy_p90"], f["a_boy_max"] = mr, np.mean(r, axis=1), np.quantile(r, 0.9, axis=1), np.max(r, axis=1)
    mrn = np.mean(r, axis=1)
    sdr = np.std(r, axis=1)
    f["a_boy_cv"] = np.where(mrn > 0, sdr / np.where(mrn > 0, mrn, 1), np.nan)
    f["a_gov_med"], f["a_gov_ort"], f["a_gov_p90"], f["a_gov_max"] = np.median(b, axis=1), np.mean(b, axis=1), np.quantile(b, 0.9, axis=1), np.max(b, axis=1)
    HL, OC = H - Lw, np.abs(C - O)
    rp, bp = R(HL), R(OC)
    with np.errstate(divide="ignore", invalid="ignore", all="ignore"):
        gbr = np.where(rp > 0, bp / np.where(rp > 0, rp, 1), np.nan)
    f["a_gov_boy_med"] = _nanmed_satir(gbr)
    f["a_alt_med"], f["a_ust_med"] = np.median(R(altf), axis=1), np.median(R(ustf), axis=1)
    sa, su = np.sum(R(altf), axis=1), np.sum(R(ustf), axis=1)
    f["a_alt_ust_log"] = np.log((sa + 1e-6) / (su + 1e-6))
    pre_rp, pre_bp = P(HL), P(OC)
    mrp = np.median(rp, axis=1)
    q90 = np.quantile(pre_rp, 0.9, axis=1)
    mpre = np.median(pre_rp, axis=1)
    xpre = np.max(pre_rp, axis=1)
    qb90 = np.quantile(pre_bp, 0.9, axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        f["a_ekran_p90"] = np.where(q90 > 0, mrp / q90, np.nan)
        f["a_ekran_med"] = np.where(mpre > 0, mrp / mpre, np.nan)
        f["a_ekran_max"] = np.where(xpre > 0, mrp / xpre, np.nan)
        f["a_ekran_gov_p90"] = np.where(qb90 > 0, np.median(bp, axis=1) / qb90, np.nan)
    # q250 / y250'ye bağlı olanlar: tam satırlar vektörel, kısmi satırlar özgün skaler ifadelerle
    N = len(C)
    m250 = np.full(ee.size, np.nan)
    tepe_i = np.zeros(ee.size, np.int64)
    minLq = np.full(ee.size, np.nan)
    q_r = np.full(ee.size, np.nan)
    q_b = np.full(ee.size, np.nan)
    sira = np.full(ee.size, np.nan)
    sira_min = np.full(ee.size, np.nan)
    lo = np.full(ee.size, np.nan)
    hi = np.full(ee.size, np.nan)
    wr = R(w)
    f["b_bb_son"] = w[ee].astype(float)
    f["b_bb_ort"] = np.nanmean(wr, axis=1)
    wp = np.nanmean(P(w), axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        f["b_bb_once_oran"] = np.where(wp > 0, f["b_bb_ort"] / np.where(wp > 0, wp, 1), np.nan)
    wmin = np.nanmin(wr, axis=1)
    tam_q = ss - GO.GO_E["sira_n"] >= 0
    tam_y = ee - GO.GO_E["sira_n"] + 1 >= GO.GO_E["bb_n"] - 1
    if tam_q.any():
        ix = ss[tam_q] - GO.GO_E["sira_n"]
        qb = _swv(boy, GO.GO_E["sira_n"])[ix]
        qg = _swv(gov, GO.GO_E["sira_n"])[ix]
        m250[tam_q] = np.median(qb, axis=1)
        tepe_i[tam_q] = np.argmax(_swv(H, GO.GO_E["sira_n"])[ix], axis=1) + ix
        minLq[tam_q] = np.min(_swv(Lw, GO.GO_E["sira_n"])[ix], axis=1)
        q_r[tam_q] = np.quantile(qb, 0.25, axis=1)
        q_b[tam_q] = np.quantile(qg, 0.25, axis=1)
    if tam_y.any():
        iy = ee[tam_y] - GO.GO_E["sira_n"] + 1
        hv = _swv(w, GO.GO_E["sira_n"])[iy]
        d0 = w[ee[tam_y]][:, None]
        dm = wmin[tam_y][:, None]
        sira[tam_y] = (np.sum(hv < d0, axis=1) + 0.5 * np.sum(hv == d0, axis=1)) / hv.shape[1]
        sira_min[tam_y] = (np.sum(hv < dm, axis=1) + 0.5 * np.sum(hv == dm, axis=1)) / hv.shape[1]
        lo[tam_y] = np.min(_swv(Lw, GO.GO_E["sira_n"])[iy], axis=1)
        hi[tam_y] = np.max(_swv(H, GO.GO_E["sira_n"])[iy], axis=1)
    for j in np.nonzero(~tam_q)[0]:
        s, e = int(ss[j]), int(ee[j])
        q = slice(max(0, s - GO.GO_E["sira_n"]), s)
        m250[j] = GO._med(boy[:e + 1][q])
        tepe_i[j] = int(np.argmax(H[:e + 1][q])) + q.start
        minLq[j] = float(np.min(Lw[:e + 1][q]))
        q_r[j] = GO._q(boy[:e + 1][q], 0.25)
        q_b[j] = GO._q(gov[:e + 1][q], 0.25)
    for j in np.nonzero(~tam_y)[0]:
        e = int(ee[j])
        hv1 = w[max(0, e - GO.GO_E["sira_n"] + 1):e + 1]
        sira[j] = GO._sira(float(w[e]), hv1)
        sira_min[j] = GO._sira(float(wmin[j]), hv1)
        y2 = slice(max(0, e - GO.GO_E["sira_n"] + 1), e + 1)
        lo[j], hi[j] = float(np.min(Lw[y2])), float(np.max(H[y2]))
    with np.errstate(divide="ignore", invalid="ignore"):
        f["a_boy_250"] = np.where(m250 > 0, mr / np.where(m250 > 0, m250, 1), np.nan)
    f["b_bb_sira"], f["b_bb_min_sira"] = sira, sira_min
    tepe = H[tepe_i]
    mc = np.median(R(C), axis=1)
    f["c_derinlik"] = 1.0 - mc / tepe
    f["c_tepe_uzak"] = (ss - tepe_i).astype(float)
    f["c_hiz"] = f["c_derinlik"] / np.maximum(1.0, f["c_tepe_uzak"])
    f["c_cer_getiri"] = C[ss - 1] / C[aa] - 1.0
    f["c_cer_tepeden"] = C[ss - 1] / np.max(P(H), axis=1) - 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        f["c_yer"] = np.where(hi > lo, (mc - lo) / np.where(hi > lo, hi - lo, 1), np.nan)
    f["c_dipten"] = mc / minLq - 1.0
    lc = np.log(R(C))
    if n >= 3:
        xn = np.arange(n)   # satır satır np.polyfit (çok sütunlu çağrı 1e-16 düzeyinde farklı sonuç veriyor; bire bir eşitlik için)
        f["d_egim"] = np.array([np.polyfit(xn, lc[i], 1)[0] for i in range(lc.shape[0])], dtype=float)
    else:
        f["d_egim"] = np.full(ee.size, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        f["d_egim_boy"] = np.where(mr > 0, f["d_egim"] / np.where(mr > 0, mr, 1), np.nan)
        f["d_kayma"] = C[ee] / C[ss] - 1.0
        f["d_kayma_boy"] = np.where(mr > 0, np.log(C[ee] / C[ss]) / np.where(mr > 0, mr, 1), np.nan)
    h2 = n // 2
    Lr, Hr, Cr = R(Lw), R(H), R(C)
    f["d_dip2_dip1"] = np.min(Lr[:, h2:], axis=1) / np.min(Lr[:, :h2], axis=1)
    f["d_tepe2_tepe1"] = np.max(Hr[:, h2:], axis=1) / np.max(Hr[:, :h2], axis=1)
    dd1 = _maxdd_satir(Cr[:, :h2])
    dd2 = _maxdd_satir(Cr[:, h2:])
    f["d_salinim_2_1"] = np.log((dd2 + 1e-4) / (dd1 + 1e-4))
    gm = np.max(R(np.maximum(O, C)), axis=1) - np.min(R(np.minimum(O, C)), axis=1)
    f["d_yuks_govde"] = gm / mc
    with np.errstate(divide="ignore", invalid="ignore"):
        f["d_yuks_govde_boy"] = np.where(mr > 0, (gm / mc) / np.where(mr > 0, mr, 1), np.nan)
    f["d_yuks_fitil"] = (np.max(Hr, axis=1) - np.min(Lr, axis=1)) / mc
    with np.errstate(divide="ignore", invalid="ignore"):
        ky = np.where(rp > 0, (Cr - Lr) / np.where(rp > 0, rp, 1), np.nan)
    f["d_kapanis_yeri"] = _nanmed_satir(ky)
    f["e_uzunluk"] = np.full(ee.size, float(n))
    kr = np.where(np.isfinite(q_r)[:, None], r < q_r[:, None], False)
    f["e_kucuk_say"] = np.sum(kr, axis=1).astype(float)
    f["e_kucuk_pay"] = np.mean(kr, axis=1)
    f["e_kucuk_gov_pay"] = np.where(np.isfinite(q_b), np.mean(b < q_b[:, None], axis=1), np.nan)
    Vr = R(V)
    vp = np.median(P(V), axis=1)
    mvr = np.median(Vr, axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        f["f_hacim_once"] = np.where((vp > 0) & (mvr > 0), np.log(mvr / np.where(vp > 0, vp, 1)), np.nan)
        m1, m2 = np.median(Vr[:, :h2], axis=1), np.median(Vr[:, h2:], axis=1)
        f["f_hacim_2_1"] = np.where((m1 > 0) & (m2 > 0), np.log(m2 / np.where(m1 > 0, m1, 1)), np.nan)
    k = min(n, GO.GO_E["sekil_n"])
    xs = np.linspace(0, 1, k)
    xt = np.linspace(0, 1, GO.GO_E["sekil_n"])
    for ad, arr in (("c", C), ("h", H), ("l", Lw)):
        y = _swv(arr, k)[ee - k + 1] / mc[:, None]
        yy = _interp_satir(xt, xs, y)
        for i in range(GO.GO_E["sekil_n"]):
            f[f"g_{ad}{i:02d}"] = yy[:, i]
    return f


def _nanmed_satir(x: np.ndarray) -> np.ndarray:
    """Satır başına sonlu değerlerin ortancası (GO._med ile aynı): satırları sıralar, sonlu sayısına göre ortadaki iki değer."""
    out = np.full(x.shape[0], np.nan)
    srt = np.sort(x, axis=1)                       # NaN sona
    k = np.sum(np.isfinite(x), axis=1)
    for kk in np.unique(k):
        if kk == 0:
            continue
        m = k == kk
        out[m] = np.median(srt[m, :kk], axis=1)
    return out


def _maxdd_satir(c: np.ndarray) -> np.ndarray:
    if c.shape[1] < 2:
        return np.zeros(c.shape[0])
    return np.max(1.0 - c / np.maximum.accumulate(c, axis=1), axis=1)


def _interp_satir(xt: np.ndarray, xs: np.ndarray, Y: np.ndarray) -> np.ndarray:
    if xs.size == xt.size and np.array_equal(xs, xt):
        return Y.copy()
    out = np.empty((Y.shape[0], xt.size))
    for i in range(Y.shape[0]):
        out[i] = np.interp(xt, xs, Y[i])
    return out


# ---------------------------------------------------------------- her gün puanlama (süzgeçler go_cmd_aday ile aynı, vektörel)
def gk2_karar_indeksleri(d: pd.DataFrame, A: Dict[str, Any], per: str, takvim_pos: np.ndarray,
                         bas: pd.Timestamp, son: pd.Timestamp) -> Tuple[np.ndarray, Dict[str, int]]:
    """Karar mumları e (günlük: her işlem günü; haftalık: her hafta, karar = haftanın son işlem günü) aralıkta ve işlem şartını
    (son 20 takvim gününün >= 15'inde işlem) sağlayan. takvim_pos: hissenin günlük mumlarının pazar takvimindeki sırası."""
    say: Dict[str, int] = {}
    sg = pd.DatetimeIndex(A["son_gun"])
    e_all = np.nonzero((sg >= bas) & (sg <= son))[0]
    if e_all.size == 0:
        return e_all, say
    gidx = d.index
    i_k = gidx.searchsorted(sg[e_all])               # karar gününün günlük indeksi (karar günü hissenin işlem günü)
    kp = takvim_pos[i_k]
    say20 = i_k + 1 - np.searchsorted(takvim_pos, kp - GO.GO_E["islem_pencere"] + 1, side="left")
    ok = say20 >= GO.GO_E["islem_min"]
    say[f"{per}: işlem şartı (son 20 günün 15'i)"] = int((~ok).sum())
    return e_all[ok], say


def gk2_puanla_hisse(pazar: str, sym: str, d: pd.DataFrame, takvim: pd.DatetimeIndex, M: Any, ad: List[str],
                     UZ: Dict[str, List[int]], pers: Tuple[str, ...] = ("1D", "1W"), e_sec: Optional[Dict[str, np.ndarray]] = None,
                     pencere_dok: bool = False) -> Tuple[Dict[str, Any], Dict[str, int]]:
    """Bir hisse: her karar mumunda bütün pencere uzunlukları; süzgeçler (çerçeve, açılış boşluğu, kilitli mum) sınavla aynı.
    Çıktı: periyot -> hisse-gün dizileri (e, puan_max, ham_max, L_best, c_yer_best) [+ pencere dökümü]."""
    bas, son = pd.Timestamp(GO.GO_E["aday_bas"]), pd.Timestamp(GO.GO_E["aday_son"])
    say: Dict[str, int] = {}
    gidx = d.index
    tpos = takvim.searchsorted(gidx)
    gb = np.cumsum(GO.go_bosluk_bayrak(d))
    duz = ((d["Open"] == d["High"]) & (d["High"] == d["Low"]) & (d["Low"] == d["Close"])).to_numpy(np.int64)
    duz_c = np.r_[0, np.cumsum(duz)]
    out: Dict[str, Any] = {}
    for per in pers:
        A = GO.go_hazirla(d, per)
        if e_sec is not None:
            ee0 = np.asarray(e_sec.get(per, []), dtype=np.int64)
        else:
            ee0, s_ = gk2_karar_indeksleri(d, A, per, tpos, bas, son)
            for k_, v_ in s_.items():
                say[k_] = say.get(k_, 0) + v_
        sg = pd.DatetimeIndex(A["son_gun"])
        ig = pd.DatetimeIndex(A["ilk_gun"])
        best = {"puan": np.full(ee0.size, -np.inf), "ham": np.full(ee0.size, np.nan), "L": np.zeros(ee0.size, np.int64),
                "c_yer": np.full(ee0.size, np.nan), "boy_med": np.full(ee0.size, np.nan), "gov_med": np.full(ee0.size, np.nan)}
        dok = []
        for L in UZ[per]:
            ss = ee0 - L + 1
            aa = ss - GO.GO_E["cerceve"][per]
            ok = aa >= GO.GO_E["bb_n"] - 1
            say[f"{per}: çerçeve için veri yetersiz"] = say.get(f"{per}: çerçeve için veri yetersiz", 0) + int((~ok).sum())
            if ok.any():
                i0 = gidx.searchsorted(ig[aa[ok]], side="left")
                i1 = gidx.searchsorted(sg[ee0[ok]], side="right") - 1
                bos = (gb[i1] - gb[i0]) > 0
                j0 = gidx.searchsorted(ig[ss[ok]], side="left")
                j1 = gidx.searchsorted(sg[ee0[ok]], side="right")
                kil = (j1 > j0) & ((duz_c[j1] - duz_c[j0]) / np.maximum(j1 - j0, 1) > GK_E["kilitli_esik"])
                ok2 = ~bos & ~kil
                say[f"{per}: çerçevede açılış boşluğu > 0,25"] = say.get(f"{per}: çerçevede açılış boşluğu > 0,25", 0) + int(bos.sum())
                say[f"{per}: kilitli / tek fiyatlı mum > %20 (hariç)"] = say.get(f"{per}: kilitli / tek fiyatlı mum > %20 (hariç)", 0) + int((~bos & kil).sum())
                idx = np.nonzero(ok)[0][ok2]
            else:
                idx = np.zeros(0, np.int64)
            say[f"{per}: pencere"] = say.get(f"{per}: pencere", 0) + int(idx.size)
            if idx.size == 0:
                continue
            for c0 in range(0, idx.size, 4000):
                ii = idx[c0:c0 + 4000]
                f = gk2_ozellik_vek(A, L, ee0[ii])
                X = np.column_stack([f[c] for c in ad])
                p = M.predict_proba(X)[:, 1]
                hm = M.decision_function(X)
                b_ = p > best["puan"][ii]
                for k_, v_ in (("puan", p), ("ham", hm), ("c_yer", f["c_yer"]), ("boy_med", f["a_boy_med"]), ("gov_med", f["a_gov_med"])):
                    best[k_][ii[b_]] = v_[b_]
                best["L"][ii[b_]] = L
                if pencere_dok:
                    dok.append(pd.DataFrame({"e": ee0[ii], "s": ee0[ii] - L + 1, "L": L, "puan": p, "ham": hm}))
        m = best["L"] > 0
        o = {k_: v_[m] for k_, v_ in best.items()}
        o["e"] = ee0[m]
        o["son"] = sg[ee0[m]].to_numpy()
        o["bar"] = pd.DatetimeIndex(A["idx"])[ee0[m]].to_numpy()
        if pencere_dok:
            o["dok"] = pd.concat(dok, ignore_index=True) if dok else pd.DataFrame(columns=["e", "s", "L", "puan", "ham"])
        o.update(_on_bilgi_vek(A, o["e"]))
        out[per] = o
    return out, say


def _on_bilgi_vek(A: Dict[str, Any], ee: np.ndarray) -> Dict[str, np.ndarray]:
    """Karar anı bilgisi (yalnız e'ye kadar): düşüş (250), oynaklık (60; ddof 1), momentum (60). Ayrıca getirisiz ölçülebilirlik:
    giriş mumu kilitli mi (-1: giriş kesimden sonra), 15 mum ufkunun son mumu kesimden önce mi."""
    kes = np.datetime64(pd.Timestamp(GK_E["kesim"]))
    H, L_, C, sg = A["H"], A["L"], A["C"], A["son_gun"]
    N = len(C)
    ee = np.asarray(ee, dtype=np.int64)
    Hp = np.r_[np.full(GK_E["dusus_n"] - 1, -np.inf), H]
    tmax = np.max(_swv(Hp, GK_E["dusus_n"])[ee], axis=1) if ee.size else np.zeros(0)
    dus = 1.0 - C[ee] / tmax
    lr = np.diff(np.log(C))
    sig = np.full(ee.size, np.nan)
    okv = ee >= GK_E["oyn_n"]
    if okv.any():
        sig[okv] = np.std(_swv(lr, GK_E["oyn_n"])[ee[okv] - GK_E["oyn_n"]], axis=1, ddof=1)
    mom = np.full(ee.size, np.nan)
    okm = ee >= GK_E["mom_n"]
    mom[okm] = C[ee[okm]] / C[ee[okm] - GK_E["mom_n"]] - 1.0
    gk = np.full(ee.size, -1, np.int64)
    okg = (ee + 1 < N)
    okg[okg] = sg[ee[okg] + 1] <= kes
    gk[okg] = (H[ee[okg] + 1] == L_[ee[okg] + 1]).astype(np.int64)
    ok15 = np.zeros(ee.size, np.int64)
    o15 = ee + GK_E["ufuk"] < N
    o15[o15] = sg[ee[o15] + GK_E["ufuk"]] <= kes
    ok15[o15] = 1
    return {"dus250": dus, "sig60": sig, "mom60": mom, "giris_kilitli": gk, "ok15": ok15}


def _isci2(is_: List[Tuple[str, str]]) -> Tuple[List[pd.DataFrame], Dict[str, int]]:
    sat, say = [], {}
    for pazar, sym in is_:
        o, s_ = gk2_puanla_hisse(pazar, sym, _G["veri"][pazar][sym], _G["tk2"][pazar], _G["M"], _G["ad"], _G["UZ"])
        for k_, v_ in s_.items():
            say[f"{pazar} {k_}"] = say.get(f"{pazar} {k_}", 0) + v_
        for per, d_ in o.items():
            if d_["e"].size == 0:
                continue
            sat.append(pd.DataFrame({"pazar": pazar, "sembol": sym, "periyot": per, **{k: v for k, v in d_.items()}}))
    return sat, say


def gk2_puanla_hepsi() -> Tuple[pd.DataFrame, Dict[str, int]]:
    import multiprocessing as mp
    M, ad = _model()
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    _G.update({"veri": veri, "M": M, "ad": ad, "UZ": _uzunluklar(), "tk2": {p: _takvim(v)[0] for p, v in veri.items()}})
    isler = [(p, s) for p in veri for s in veri[p]]
    parca = [isler[i:i + 10] for i in range(0, len(isler), 10)]
    sat, say = [], {}
    t0 = time.time()
    with mp.get_context("fork").Pool(GK_E["is_parcasi"]) as pool:
        for i, (o, s_) in enumerate(pool.imap(_isci2, parca)):
            sat.extend(o)
            for k, v in s_.items():
                say[k] = say.get(k, 0) + v
            if i % 20 == 0:
                _LOG.info("y2 puanlama %d / %d parça (%.0f sn)", i + 1, len(parca), time.time() - t0)
    G = pd.concat(sat, ignore_index=True)
    for c in ("pazar", "sembol", "periyot"):
        G[c] = G[c].astype("category")
    return G, say


# ---------------------------------------------------------------- y2_test
def gk2_cmd_test() -> Dict[str, Any]:
    R: Dict[str, Any] = {"surum": GK_SURUM + " y2", "sinama": []}

    def kayit(ad_: str, ok: bool, bilgi: Any = "") -> None:
        R["sinama"].append({"ad": ad_, "gecti": bool(ok), "bilgi": bilgi})
        _LOG.info("Y2 TEST %s: %s %s", ad_, "GEÇTİ" if ok else "KALDI", bilgi)

    Ei = gk2_esik()
    R["esik"] = Ei
    kayit("E2 / E3 hesaplandı (kör OOF)", True, {k: Ei[k] for k in ("E2", "E3")})
    M, ad = _model()
    UZ = _uzunluklar()
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    rng = np.random.default_rng(GK_E["tohum"])
    # (1) vektörel özellik == go_ozellik (rastgele pencereler; kısmi 250 mumlu baş dahil)
    kombi = [(p, s) for p in veri for s in veri[p]]
    fmax, n_f, kotu = 0.0, 0, []
    puan_fark = 0.0
    while n_f < GK2_E["ozellik_ornek"]:
        p, sym = kombi[int(rng.integers(len(kombi)))]
        per = "1W" if rng.random() < 0.4 else "1D"
        A = GO.go_hazirla(veri[p][sym], per)
        L = int(rng.choice(UZ[per]))
        e_min = GO.GO_E["cerceve"][per] + GO.GO_E["bb_n"] - 1 + L - 1
        N = len(A["C"])
        if N - 1 <= e_min:
            continue
        ee = rng.integers(e_min, N, size=5)
        fv = gk2_ozellik_vek(A, L, ee)
        Xv = np.column_stack([fv[c] for c in ad])
        for j, e in enumerate(ee):
            fs = GO.go_ozellik(A, int(e) - L + 1, int(e))
            xs_ = np.array([fs[c] for c in ad])
            both_nan = np.isnan(xs_) & np.isnan(Xv[j])
            dif = np.where(both_nan, 0.0, np.abs(xs_ - Xv[j]) / np.maximum(1.0, np.abs(xs_)))
            if np.any(np.isnan(dif)):
                kotu.append(f"{p}/{sym}/{per}/{e}/{L}: NaN uyuşmazlığı {[ad[i] for i in np.nonzero(np.isnan(dif))[0]][:5]}")
                dif = np.nan_to_num(dif, nan=1.0)
            if dif.max() > fmax:
                fmax = float(dif.max())
            if dif.max() > 1e-12:
                kotu.append(f"{p}/{sym}/{per}/{e}/{L}: {[ad[i] for i in np.nonzero(dif > 1e-12)[0]][:5]} {dif.max():.2e}")
            ps = M.predict_proba(xs_[None, :])[0, 1]
            pv = M.predict_proba(Xv[j][None, :])[0, 1]
            puan_fark = max(puan_fark, abs(ps - pv))
            n_f += 1
    kayit("vektörel özellik == go_ozellik (göreli fark <= 1e-12)", fmax <= 1e-12 and not kotu,
          {"pencere": n_f, "en_buyuk_goreli_fark": fmax, "puan_fark": puan_fark, "ornek": kotu[:5]})
    # (2) 1. yöntemin ay sonu pencereleri (go_cmd_aday yolu) ile her gün puanlama: aynı pencere aynı puan, aynı süzgeç
    P1 = pd.read_pickle(os.path.join(GK_DIR, "pencere.pkl"))
    semb = sorted({(p, s) for p in veri for s in veri[p]})
    secim = [semb[int(i)] for i in rng.choice(len(semb), GK2_E["dogrulama_hisse"], replace=False)]
    tk = {p: _takvim(v)[0] for p, v in veri.items()}
    n_k, n_eks, n_fazla, pf = 0, 0, 0, 0.0
    for p, sym in secim:
        o, _ = gk2_puanla_hisse(p, sym, veri[p][sym], tk[p], M, ad, UZ, pencere_dok=True)
        q = P1[(P1["pazar"] == p) & (P1["sembol"] == sym)]
        for per in ("1D", "1W"):
            qq = q[q["periyot"] == per]
            if per not in o:
                n_eks += len(qq)
                continue
            dk = o[per]["dok"]
            J = qq.merge(dk, on=["e", "s", "L"], how="left", suffixes=("_1", "_2"))
            n_k += int(J["puan_2"].notna().sum())
            n_eks += int(J["puan_2"].isna().sum())
            if J["puan_2"].notna().any():
                pf = max(pf, float(np.nanmax(np.abs(J["puan_1"] - J["puan_2"]))))
            # aynı ay sonu günlerinde 2. yöntemin fazladan geçirdiği pencere (süzgeç farkı) olmamalı
            ay_e = set(qq["e"])
            fz = dk[dk["e"].isin(ay_e)].merge(qq[["e", "s", "L"]], on=["e", "s", "L"], how="left", indicator=True)
            n_fazla += int((fz["_merge"] == "left_only").sum())
    kayit("ay sonu pencereleri 1. yöntemle aynı (eksik 0, fazla 0, puan farkı <= 1e-12)", n_eks == 0 and n_fazla == 0 and pf <= 1e-12,
          {"hisse": len(secim), "karsilastirilan": n_k, "eksik": n_eks, "fazla_ay_sonu": n_fazla, "puan_max_fark": pf})
    # (3) kesme testi (gerçek veri): bayraklı (puan >= E3) en az 200 karar + 800 rastgele karar; veri karar gününde fiziksel kesilir
    E3 = Ei["E3"]["esik"] - GK_E["tolerans"]
    E2 = Ei["E2"]["esik"] - GK_E["tolerans"]
    bay2, bay3, ras = [], [], []
    hedef = GK2_E["kesme_bayrakli_min"] + 20
    sira = list(rng.permutation(len(semb)))
    for i_ in sira:
        if len(bay2) >= hedef and len(bay3) >= hedef and len(ras) >= GK2_E["kesme_rastgele"]:
            break
        p, sym = semb[int(i_)]
        o, _ = gk2_puanla_hisse(p, sym, veri[p][sym], tk[p], M, ad, UZ)
        for per, d_ in o.items():
            if d_["e"].size == 0:
                continue
            pu_ = d_["puan"]
            if len(bay2) < hedef:
                for j in rng.permutation(np.nonzero(pu_ >= E2)[0])[:5]:
                    bay2.append((p, sym, per, int(d_["e"][j]), float(pu_[j]), d_["son"][j]))
            if len(bay3) < hedef:
                for j in rng.permutation(np.nonzero((pu_ >= E3) & (pu_ < E2))[0])[:5]:
                    bay3.append((p, sym, per, int(d_["e"][j]), float(pu_[j]), d_["son"][j]))
            if len(ras) < GK2_E["kesme_rastgele"]:
                for j in rng.choice(d_["e"].size, min(20, d_["e"].size), replace=False):
                    ras.append((p, sym, per, int(d_["e"][j]), float(pu_[j]), d_["son"][j]))
    bay = bay2 + bay3
    fark, ornek, n_b2 = 0, [], 0
    for p, sym, per, e, pu, sn in bay + ras:
        d = veri[p][sym]
        dk_ = d[d.index <= pd.Timestamp(sn)]
        A2 = GO.go_hazirla(dk_, per)
        if len(A2["C"]) != e + 1:
            fark += 1
            ornek.append(f"{p}/{sym}/{per}/{sn}: kesik seri boyu")
            continue
        o2, _ = gk2_puanla_hisse(p, sym, dk_, tk[p], M, ad, UZ, pers=(per,), e_sec={per: np.array([e])})
        pu2 = float(o2[per]["puan"][0]) if o2[per]["e"].size else None
        if pu2 is None or pu2 != pu or (pu >= E3) != (pu2 >= E3) or (pu >= E2) != (pu2 >= E2):
            fark += 1
            ornek.append(f"{p}/{sym}/{per}/{sn}: {pu} / {pu2}")
        n_b2 += int(pu >= E2)
    R["kesme"] = {"karar": len(bay) + len(ras), "bayrakli_E3": len(bay), "bayrakli_E2": n_b2, "fark": fark, "ornek": ornek[:10],
                  "olcut": "kesik veriyle aynı karar mumunda en yüksek pencere puanı birebir aynı; E2 ve E3 bayrağı aynı"}
    kayit("kesme testi (gerçek veri, E2'de ve E3'te >= 200 bayraklı karar) fark 0",
          fark == 0 and n_b2 >= GK2_E["kesme_bayrakli_min"] and len(bay) >= GK2_E["kesme_bayrakli_min"], R["kesme"])
    R["gecti"] = all(s_["gecti"] for s_ in R["sinama"])
    _yaz2("y2_test.json", R)
    if not R["gecti"]:
        raise GKHata("y2 test kaldı")
    return {"gecti": True, "esik": {k: Ei[k] for k in ("E2", "E3")}, "kesme": {k: R["kesme"][k] for k in ("karar", "bayrakli_E3", "bayrakli_E2", "fark")}}


# ---------------------------------------------------------------- y2_olay (GETİRİ YOK)
def _y2_olaylar(G: pd.DataFrame, E: float, veri: Dict[str, Dict[str, pd.DataFrame]]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    G = G.copy()
    G["olay_ham"] = (G["puan"] >= E).astype(np.int8)
    G = G.sort_values(["pazar", "sembol", "periyot", "e"], kind="mergesort").reset_index(drop=True)
    olay = np.zeros(len(G), np.int8)
    yakin = np.zeros(len(G), np.int8)
    oh = G["olay_ham"].to_numpy()
    ev = G["e"].to_numpy()
    key = (G["pazar"].astype(str) + "|" + G["sembol"].astype(str) + "|" + G["periyot"].astype(str)).to_numpy()
    per = G["periyot"].astype(str).to_numpy()
    # yalnız ham olay taşıyan grupları dolaş (ham olay yoksa her şey 0)
    gruplar = pd.unique(key[oh == 1])
    gi = pd.Series(np.arange(len(G))).groupby(key).agg(["min", "max"])
    for k in gruplar:
        a, b = int(gi.loc[k, "min"]), int(gi.loc[k, "max"])
        tk = GK_E["tekil"][per[a]]
        son_kabul, son_ham = -10 ** 9, -10 ** 9
        for i in range(a, b + 1):
            if 0 < ev[i] - son_ham <= GK_E["es_olaysiz_mum"]:
                yakin[i] = 1
            if oh[i]:
                if ev[i] - son_kabul > tk:
                    olay[i] = 1
                    son_kabul = ev[i]
                son_ham = ev[i]
    G["olay"] = olay
    G["son20_olay"] = yakin
    O = G[G["olay"] == 1].copy()
    O["s_best"] = O["e"] - O["L"] + 1
    O["ilk_best"] = ""
    O = O.rename(columns={"puan": "puan_max", "L": "L_best", "c_yer": "c_yer_best"})
    O = gk_egitim_ortusme(O, veri)
    O["alinamaz"] = (O["giris_kilitli"] == 1).astype(int)
    O["giris_yok"] = (O["giris_kilitli"] == -1).astype(int)
    O["ana"] = ((O["alinamaz"] == 0) & (O["giris_yok"] == 0) & (O["egitimde_gorulmus"] == 0)).astype(int)
    return G, O


def _y2_hucre_essiz(G: pd.DataFrame, O: pd.DataFrame, E: float) -> pd.DataFrame:
    """Getirisiz eşsiz sayımı: aynı pazar / periyot / mum havuzunda düşüş beşliği x oynaklık üçlüsü; geçerli eş = puan < E, son 20
    mumda olay yok, giriş kilitli değil, 15 mum ufku kesimden önce, oynaklık > 0. Olayın hücresinde < 5 geçerli eş -> eşsiz."""
    def _qb(x: pd.Series, q: int) -> pd.Series:
        r = x.rank(method="first", pct=True)
        return np.minimum(np.ceil(r * q), q).where(x.notna())

    gb = G.groupby(["pazar", "periyot", "bar"], sort=False, observed=True)
    G["q_dus"] = gb["dus250"].transform(lambda x: _qb(x, 5))
    G["q_sig"] = gb["sig60"].transform(lambda x: _qb(x, 3))
    G["q_mom"] = gb["mom60"].transform(lambda x: _qb(x, 5))
    gecerli = (G["puan"] < E) & (G["son20_olay"] == 0) & (G["giris_kilitli"] == 0) & (G["ok15"] == 1) & (G["sig60"] > 0)
    say = G[gecerli].groupby(["pazar", "periyot", "bar", "q_dus", "q_sig"], observed=True).size()
    kk = G.loc[O.index, ["pazar", "periyot", "bar", "q_dus", "q_sig"]]
    O = O.copy()
    for c in ("q_dus", "q_sig", "q_mom"):
        O[c] = G.loc[O.index, c].to_numpy()
    O["n_es_getirisiz"] = [int(say.get(tuple(r), 0)) if not pd.isna(r[3]) and not pd.isna(r[4]) else 0
                           for r in kk.itertuples(index=False, name=None)]
    O["essiz"] = (O["n_es_getirisiz"] < GK_E["es_min"]).astype(int)
    O["olculemez15"] = (O["ok15"] == 0).astype(int)
    return O


def gk2_cmd_olay() -> Dict[str, Any]:
    t0 = time.time()
    T = _oku2("y2_test.json")
    if not T.get("gecti"):
        raise GKHata("y2 test geçmedi")
    Ei = T["esik"]
    G, say = gk2_puanla_hepsi()
    G.to_pickle(os.path.join(GK2_DIR, "gun_ham.pkl"))
    _LOG.info("y2 puanlama bitti: %d hisse-gün (%.0f sn)", len(G), time.time() - t0)
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    secim = []
    kullanilan = None
    for ad_ in ("E2", "E3"):
        E = Ei[ad_]["esik"] - GK_E["tolerans"]
        G2, O = _y2_olaylar(G, E, veri)
        n_bist = int(((O["pazar"] == "BIST") & (O["periyot"] == "1D") & (O["ana"] == 1)).sum())
        secim.append({"esik": ad_, "deger": Ei[ad_]["esik"], "bist_1d_ana": n_bist})
        _LOG.info("y2 eşik %s: BIST 1D ana olay %d", ad_, n_bist)
        if n_bist >= GK2_E["bist_1d_ana_min"]:
            kullanilan = ad_
            break
    R: Dict[str, Any] = {"surum": GK_SURUM + " y2", "esik": Ei, "esik_secim": secim, "sayac": say, "hisse_gun": int(len(G))}
    if kullanilan is None:
        R["sonuc"] = "UYGULANAMADI: E3'te de BIST 1D ana olay < 300"
        _yaz2("y2_olay.json", R)
        return R
    E = Ei[kullanilan]["esik"] - GK_E["tolerans"]
    R["kullanilan"] = {"ad": kullanilan, "esik": Ei[kullanilan]["esik"], "karsilastirma": E, **Ei[kullanilan]}
    O = _y2_hucre_essiz(G2, O, E)
    O["fon29"] = (O["sembol"].astype(str).isin(set(pd.read_csv(GK_FON29)["sembol"]) - {"XU100"}) & (O["pazar"] == "BIST")).astype(int)
    O["donem"] = _donem(O["son"].astype(str))
    O["ana_karar"] = ((O["ana"] == 1) & (O["essiz"] == 0) & (O["olculemez15"] == 0)).astype(int)
    G2.to_pickle(os.path.join(GK2_DIR, "gun.pkl"))
    O.to_pickle(os.path.join(GK2_DIR, "olay.pkl"))
    tab = {}
    for (pz, per), g in O.groupby(["pazar", "periyot"], observed=True):
        tab[f"{pz} {per}"] = {"ham_olay": int(G2[(G2["pazar"] == pz) & (G2["periyot"] == per)]["olay_ham"].sum()),
                              "olay_tekil": int(len(g)), "alinamaz": int(g["alinamaz"].sum()), "giris_kesim_sonrasi": int(g["giris_yok"].sum()),
                              "egitimde_gorulmus": int(g["egitimde_gorulmus"].sum()), "egitim_herhangi_ortusme": int(g["egitim_herhangi"].sum()),
                              "ana": int(g["ana"].sum()), "ana_essiz": int(((g["ana"] == 1) & (g["essiz"] == 1)).sum()),
                              "ana_ufku_olculemez": int(((g["ana"] == 1) & (g["olculemez15"] == 1)).sum()),
                              "ana_karar_n_getirisiz": int(g["ana_karar"].sum()),
                              "donem_ana": {d_: int(((g["ana"] == 1) & (g["donem"] == d_)).sum()) for d_, _, _ in GK_E["donem"]},
                              "donem_ana_karar": {d_: int(((g["ana_karar"] == 1) & (g["donem"] == d_)).sum()) for d_, _, _ in GK_E["donem"]}}
    R["olay"] = tab
    R["hisse_gun_pazar_periyot"] = {f"{a} {b}": int(v) for (a, b), v in G2.groupby(["pazar", "periyot"], observed=True).size().items()}
    R["fon29_ana_bist"] = {per: int(((O["pazar"] == "BIST") & (O["periyot"] == per) & (O["ana"] == 1) & (O["fon29"] == 1)).sum()) for per in ("1D", "1W")}
    R["sure_sn"] = round(time.time() - t0, 1)
    _yaz2("y2_olay.json", R)
    return {"kullanilan": R["kullanilan"], "olay": tab, "secim": secim}


# ---------------------------------------------------------------- y2_levha (adsız; olay gününde kesik)
def gk2_cmd_levha() -> Dict[str, Any]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    Oj = _oku2("y2_olay.json")
    if "kullanilan" not in Oj:
        raise GKHata("y2_olay UYGULANAMADI; levha yok")
    E = Oj["kullanilan"]["karsilastirma"]
    G = pd.read_pickle(os.path.join(GK2_DIR, "gun.pkl"))
    O = pd.read_pickle(os.path.join(GK2_DIR, "olay.pkl"))
    rng = np.random.default_rng(GK_E["tohum"])
    A_ = O[O["ana"] == 1]
    n_abd = {per: int(((A_["pazar"] == "ABD") & (A_["periyot"] == per)).sum()) for per in ("1D", "1W")}
    tot = max(1, sum(n_abd.values()))
    abd_1d = int(round(GK2_E["levha"]["ABD"] * n_abd["1D"] / tot))
    kota = {("BIST", "1D"): GK2_E["levha"]["BIST 1D"], ("BIST", "1W"): GK2_E["levha"]["BIST 1W"],
            ("ABD", "1D"): abd_1d, ("ABD", "1W"): GK2_E["levha"]["ABD"] - abd_1d}
    sec = []
    for (pz, per), k in kota.items():
        g = A_[(A_["pazar"] == pz) & (A_["periyot"] == per)]
        k = min(k, len(g))
        for i in rng.choice(g.index.to_numpy(), k, replace=False):
            r = O.loc[i]
            sec.append({"kol": "olay", "pazar": pz, "periyot": per, "sembol": str(r["sembol"]), "e": int(r["e"]), "L": int(r["L_best"]),
                        "son": str(pd.Timestamp(r["son"]).date()), "puan": float(r["puan_max"])})
    n_olay = len(sec)
    # olaysız rastgele pencereler: olayların pazar / periyot dağılımıyla (orantılı, toplam 12)
    pay = pd.Series([(s_["pazar"], s_["periyot"]) for s_ in sec]).value_counts()
    rk = (pay / pay.sum() * GK2_E["levha"]["rastgele"]).round().astype(int)
    while rk.sum() > GK2_E["levha"]["rastgele"]:
        rk[rk.idxmax()] -= 1
    while rk.sum() < GK2_E["levha"]["rastgele"]:
        rk[rk.idxmax()] += 1
    for (pz, per), k in rk.items():
        g = G[(G["pazar"] == pz) & (G["periyot"] == per) & (G["puan"] < E) & (G["son20_olay"] == 0)]
        for i in rng.choice(g.index.to_numpy(), int(k), replace=False):
            r = G.loc[i]
            sec.append({"kol": "rastgele", "pazar": pz, "periyot": per, "sembol": str(r["sembol"]), "e": int(r["e"]), "L": int(r["L"]),
                        "son": str(pd.Timestamp(r["son"]).date()), "puan": float(r["puan"])})
    sira = rng.permutation(len(sec))
    S = [dict(sec[i], hucre=j + 1) for j, i in enumerate(sira)]
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    hucre = os.path.join(GK2_DIR, "_hucre.png")
    W, Hh = 2000, 2500
    cw, ch = W // 4, Hh // 5
    levha = []
    for li in range(int(np.ceil(len(S) / 20))):
        lv = Image.new("RGB", (W, Hh), "white")
        for j in range(20):
            if li * 20 + j >= len(S):
                break
            r = S[li * 20 + j]
            A = GO.go_hazirla(veri[r["pazar"]][r["sembol"]], r["periyot"])
            if str(pd.Timestamp(A["son_gun"][r["e"]]).date()) != r["son"]:
                raise GKHata(f"levha hücre {r['hucre']}: uç tarihi tutmuyor")
            fig = GO.go_ciz(plt, A, r["e"] - r["L"] + 1, r["e"], r["periyot"], f"{r['hucre']} · {GO.GO_ADLAR[r['periyot']]}", "",
                            (5.0, 5.0), onay=False)
            fig.savefig(hucre, dpi=100)
            plt.close(fig)
            lv.paste(Image.open(hucre).convert("RGB").resize((cw - 6, ch - 6)), ((j % 4) * cw + 3, (j // 4) * ch + 3))
        yol = os.path.join(GK_KOK, f"kolb2_levha_{li + 1}.png")
        lv.save(yol)
        levha.append(os.path.relpath(yol, GK_REPO))
    with open(GK2_LEVHA_ANAHTAR, "w", encoding="utf-8") as f:
        json.dump({"surum": GK_SURUM + " y2", "not": "anahtar: ana modelin levha yargısı commit edilmeden açılmaz",
                   "esik": Oj["kullanilan"], "hucre": {str(r["hucre"]): r for r in S}}, f, ensure_ascii=False, indent=1)
    _yaz2("y2_levha.json", {"levha": levha, "hucre": len(S), "olay_hucre": n_olay, "kota": {f"{a} {b}": v for (a, b), v in kota.items()},
                            "rastgele_kota": {f"{a} {b}": int(v) for (a, b), v in rk.items()}})
    return {"levha": levha, "hucre": len(S)}


# ---------------------------------------------------------------- AŞAMA 2: getiri, eş sıraları (vektörel), plasebo, kalibrasyon, olc, rapor
GK2_RAPOR = os.path.join(GK_KOK, "GOZ_OGREN_KOL_B2_RAPOR.md")
GK2_OZET = os.path.join(GK_KOK, "kolb2_ozet.json")
GK2_SATIR = os.path.join(GK2_DIR, "kolb2_satir.csv.gz")
GK2_YARGI = os.path.join(GK_KOK, "kolb2_goz_yargi.json")
GK2_PP = ("BIST 1D", "BIST 1W", "ABD 1D", "ABD 1W")


def _getiri_vek(d: pd.DataFrame, A: Dict[str, Any], ee: np.ndarray, per: str) -> Dict[str, np.ndarray]:
    """gk_getiri'nin vektörel aynısı. Giriş = e+1 açılışı; 15 / 60 mum kapanışı; önce ±%10 (60 günlük mum) ve 250 gün (+%100 / -%50)
    günlük mumla, giriş gününden. Ufkun son mumu 31.08.2026'yı aşarsa ölçülmez. Ham fiyatlar (giriş, 15. ve 60. kapanış) da döner."""
    kes = np.datetime64(pd.Timestamp(GK_E["kesim"]))
    O_, C, sg, ig = A["O"], A["C"], A["son_gun"], A["ilk_gun"]
    N = len(C)
    m = ee.size
    out = {k: np.full(m, np.nan) for k in ("giris_fiyat", "kapanis15", "kapanis60", "lr15", "lr60", "r15", "r60",
                                           "once_p10", "once_m10", "ayni_mum10", "k2_250", "y_250")}
    okg = ee + 1 < N
    okg[okg] = sg[ee[okg] + 1] <= kes
    if not okg.any():
        return out
    g0 = np.full(m, np.nan)
    g0[okg] = O_[ee[okg] + 1]
    out["giris_fiyat"] = g0.copy()
    for h, kl, kr, kk in ((GK_E["ufuk"], "lr15", "r15", "kapanis15"), (GK_E["ufuk_uzun"], "lr60", "r60", "kapanis60")):
        if h == GK_E["ufuk_uzun"] and per != "1D":
            continue
        okh = okg & (ee + h < N)
        okh[okh] = sg[ee[okh] + h] <= kes
        out[kk][okh] = C[ee[okh] + h]
        out[kl][okh] = np.log(C[ee[okh] + h] / g0[okh])
        out[kr][okh] = C[ee[okh] + h] / g0[okh] - 1.0
    dg = d.index.to_numpy()
    dH, dL = d["High"].to_numpy(float), d["Low"].to_numpy(float)
    nD = len(dg)
    jj = np.full(m, -1, np.int64)
    jj[okg] = np.searchsorted(dg, ig[ee[okg] + 1])
    for n_, ad_ in ((GK_E["gun_once"], "once"), (GK_E["gun_uzun"], "uzun")):
        ok = okg & (jj + n_ <= nD)
        ok[ok] = dg[jj[ok] + n_ - 1] <= kes
        if not ok.any():
            continue
        ix = np.nonzero(ok)[0]
        hh = _swv(dH, n_)[jj[ix]] / g0[ix, None] - 1.0
        ll = _swv(dL, n_)[jj[ix]] / g0[ix, None] - 1.0
        if ad_ == "once":
            up = hh >= GK_E["esik10"]
            dn = ll <= -GK_E["esik10"]
            iu = np.where(up.any(axis=1), np.argmax(up, axis=1), 10 ** 9)
            idn = np.where(dn.any(axis=1), np.argmax(dn, axis=1), 10 ** 9)
            out["once_p10"][ix] = (iu < idn).astype(float)
            out["once_m10"][ix] = (idn < iu).astype(float)
            out["ayni_mum10"][ix] = ((iu == idn) & (iu < 10 ** 9)).astype(float)
        else:
            out["k2_250"][ix] = (np.max(hh, axis=1) >= GK_E["kat2"]).astype(float)
            out["y_250"][ix] = (np.min(ll, axis=1) <= GK_E["yari"]).astype(float)
    return out


def gk2_getiri_hepsi(G: pd.DataFrame, veri: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    parts = []
    t0 = time.time()
    for i, ((pz, sy, per), g) in enumerate(G.groupby(["pazar", "sembol", "periyot"], sort=False, observed=True)):
        d = veri[pz][str(sy)]
        A = GO.go_hazirla(d, per)
        o = _getiri_vek(d, A, g["e"].to_numpy(np.int64), per)
        parts.append(pd.DataFrame(o, index=g.index))
        if i % 1000 == 0:
            _LOG.info("y2 getiri %d grup (%.0f sn)", i, time.time() - t0)
    R = pd.concat(parts).reindex(G.index)
    R["M2"] = R["lr15"] / (G["sig60"] * np.sqrt(GK_E["ufuk"]))
    R["M2_60"] = R["lr60"] / (G["sig60"] * np.sqrt(GK_E["ufuk_uzun"]))
    R.loc[~(G["sig60"] > 0), ["M2", "M2_60"]] = np.nan
    return R


def _sira_hucre(srt: np.ndarray, x: np.ndarray, own: Optional[np.ndarray]) -> np.ndarray:
    """srt: hücre havuzu (sıralı). x: sorgu değerleri. own: sorgunun kendi havuz değeri (havuzdaysa; değilse None).
    Döner: (#küçük + 0,5 #eşit) / n, kendisi hariç."""
    lo = np.searchsorted(srt, x, side="left").astype(float)
    hi = np.searchsorted(srt, x, side="right").astype(float)
    n = srt.size
    if own is None:
        return (lo + 0.5 * (hi - lo)) / n
    less = lo - (own < x)
    eq = (hi - lo) - (own == x)
    return (less + 0.5 * eq) / (n - 1)


def gk2_hazirla_olc() -> Dict[str, Any]:
    """Getiri + eş havuzu + hücre sıraları (gerçek olaylar ve plasebo / kalibrasyon için havuz üyeleri). Sonuç diskte önbellek."""
    yol = os.path.join(GK2_DIR, "olc_hazir.pkl")
    if os.path.exists(yol):
        with open(yol, "rb") as f:
            return pickle.load(f)
    Oj = _oku2("y2_olay.json")
    E = Oj["kullanilan"]["karsilastirma"]
    G = pd.read_pickle(os.path.join(GK2_DIR, "gun.pkl"))
    O = pd.read_pickle(os.path.join(GK2_DIR, "olay.pkl"))
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    R = gk2_getiri_hepsi(G, veri)
    del veri
    import gc
    G = G.join(R)
    del R
    gc.collect()
    G["ay"] = pd.to_datetime(G["son"]).dt.strftime("%Y-%m").astype("category")
    G["donem"] = pd.Series(pd.NA, index=G.index, dtype="object")
    _ts = pd.to_datetime(G["son"])
    for ad_, a_, b_ in GK_E["donem"]:
        m_ = _ts <= pd.Timestamp(b_)
        if a_:
            m_ &= _ts >= pd.Timestamp(a_)
        G.loc[m_, "donem"] = ad_
    G["donem"] = G["donem"].astype("category")
    del _ts
    havuz = (G["puan"] < E) & (G["son20_olay"] == 0) & (G["giris_kilitli"] == 0) & G["M2"].notna()
    G["havuz"] = havuz.astype(np.int8)
    # neredeyse çöl (DOZ): her pazar-periyotta ana olay sayısı kadar, E'nin hemen altındaki havuz üyesi (20 / 10 mum tekil)
    G["neredeyse"] = 0
    for (pz, per), g in O[O["ana"] == 1].groupby(["pazar", "periyot"], observed=True):
        n_ana = int(len(g))
        c = G.loc[(G["pazar"] == str(pz)) & (G["periyot"] == str(per)) & (G["havuz"] == 1), ["sembol", "e", "puan"]]
        c = c.sort_values("puan", ascending=False, kind="mergesort")
        kab: Dict[str, List[int]] = {}
        sec = []
        for i, sy, e in zip(c.index.to_numpy(), c["sembol"].astype(str).to_numpy(), c["e"].to_numpy()):
            if len(sec) >= n_ana:
                break
            lst = kab.setdefault(sy, [])
            if all(abs(e - x) > GK_E["tekil"][str(per)] for x in lst):
                lst.append(e)
                sec.append(i)
        G.loc[sec, "neredeyse"] = 1
    H = {"E": E}
    for es, qa in (("ana", "q_dus"), ("ikinci", "q_mom")):
        G[f"hucre_{es}"] = G.groupby(["pazar", "periyot", "bar", qa, "q_sig"], observed=True, dropna=True, sort=False).ngroup()
        G.loc[G[qa].isna() | G["q_sig"].isna(), f"hucre_{es}"] = -1
    G["absM2"] = G["M2"].abs()
    # D4: 1. yöntemin ana olayları (ay sonu, E) bu nüfusun hisse-günleri olarak (puanları >= E2: ham olay; eşleri bu nüfusun havuzu)
    O1 = pd.read_pickle(os.path.join(GK_DIR, "olay.pkl"))
    O1 = O1[O1["ana"] == 1][["pazar", "sembol", "periyot", "e"]].astype({"pazar": str, "sembol": str, "periyot": str, "e": np.int64})
    kk_ = G[["pazar", "sembol", "periyot", "e"]].astype({"pazar": str, "sembol": str, "periyot": str, "e": np.int64}).reset_index()
    y1_ix = kk_.merge(O1, on=["pazar", "sembol", "periyot", "e"], how="inner")["index"].to_numpy()
    H["yontem1_ix"] = y1_ix
    H["yontem1_bulunamayan"] = int(len(O1) - y1_ix.size)
    olay_ix = np.unique(np.r_[O.index.to_numpy(), y1_ix])
    sorgu = {"olay": olay_ix, "neredeyse": G.index[G["neredeyse"] == 1].to_numpy()}
    # gerçek olay sıraları (olay havuzda değil); 60 mum ve ikinci eş
    res = pd.DataFrame(index=olay_ix)
    Gp = G.loc[G["havuz"] == 1, ["hucre_ana", "hucre_ikinci", "M2", "M2_60", "absM2", "lr15", "sig60", "r15", "r60"] + GK_PAY]
    for es in ("ana", "ikinci"):
        hc = G.loc[olay_ix, f"hucre_{es}"].to_numpy()
        pg = {k: g for k, g in Gp[Gp[f"hucre_{es}"].isin(set(hc))].groupby(f"hucre_{es}", sort=False)}
        cols = {k: np.full(olay_ix.size, np.nan) for k in ("M2r", "SRT", "n_es", "M2r60", "SRT60", "n_es60", "es_M2")}
        for j, (i, h_) in enumerate(zip(olay_ix, hc)):
            g = pg.get(h_)
            m2 = G.at[i, "M2"]
            if g is None or not np.isfinite(m2):
                cols["n_es"][j] = 0 if g is None else len(g)
                continue
            cols["n_es"][j] = len(g)
            if len(g) < GK_E["es_min"]:
                continue
            a = np.sort(g["M2"].to_numpy())
            cols["M2r"][j] = _sira_hucre(a, np.array([m2]), None)[0] - 0.5
            cols["SRT"][j] = _sira_hucre(np.sort(np.abs(a)), np.array([abs(m2)]), None)[0] - 0.5
            cols["es_M2"][j] = float(np.mean(a))
            m60 = G.at[i, "M2_60"]
            g60 = g["M2_60"].dropna().to_numpy()
            if es == "ana" and np.isfinite(m60) and g60.size >= GK_E["es_min"]:
                cols["M2r60"][j] = _sira_hucre(np.sort(g60), np.array([m60]), None)[0] - 0.5
                cols["SRT60"][j] = _sira_hucre(np.sort(np.abs(g60)), np.array([abs(m60)]), None)[0] - 0.5
                cols["n_es60"][j] = g60.size
        suf = "" if es == "ana" else "_es2"
        for k, v in cols.items():
            if es == "ikinci" and k not in ("M2r", "SRT", "n_es"):
                continue
            res[k + suf] = v
    # eş ortalamaları (ana eş = olayın hücresindeki havuzun tamamı)
    agg = Gp.groupby("hucre_ana").agg(es_r15_ort=("r15", "mean"), es_r15_med=("r15", "median"), es_r60_ort=("r60", "mean"),
                                      es_r60_med=("r60", "median"), **{f"es_{k}": (k, "mean") for k in GK_PAY})
    res = res.join(G.loc[olay_ix, ["hucre_ana"]]).join(agg, on="hucre_ana").drop(columns="hucre_ana")
    # havuz üyelerinin (olay / yakın-olay hücrelerinde) plasebo ve kalibrasyon değerleri: kendisi hariç hücre sırası
    hedef_h = set(G.loc[olay_ix, "hucre_ana"]) | set(G.loc[sorgu["neredeyse"], "hucre_ana"])
    U = Gp[Gp["hucre_ana"].isin(hedef_h)]
    uyeler = {}
    kay = [0.0] + [float(np.log1p(k)) for k in GK_E["kalib"]]
    t0 = time.time()
    for h_, g in U.groupby("hucre_ana", sort=False):
        a = np.sort(g["M2"].to_numpy())
        aa = np.sort(g["absM2"].to_numpy())
        own = g["M2"].to_numpy()
        lr = g["lr15"].to_numpy()
        den = g["sig60"].to_numpy() * np.sqrt(GK_E["ufuk"])
        n = a.size
        v: Dict[str, np.ndarray] = {"ix": g.index.to_numpy()}
        for kk, k in zip(("0", "3", "5"), kay):
            x = (lr + k) / den
            v[f"y{kk}"] = (_sira_hucre(a, x, own) - 0.5) if n >= 2 else np.full(n, np.nan)
            xs = (lr + np.sign(lr) * k) / den
            v[f"s{kk}"] = (_sira_hucre(aa, np.abs(xs), np.abs(own)) - 0.5) if n >= 2 else np.full(n, np.nan)
        uyeler[h_] = v
    _LOG.info("y2 havuz sıraları: %d hücre (%.0f sn)", len(uyeler), time.time() - t0)
    H.update({"G_kol": None})
    agg_tum = agg
    sakla = (G["olay"] == 1) | (G["neredeyse"] == 1) | G.index.isin(y1_ix)
    paket = {"E": E, "res": res, "uyeler": uyeler, "agg": agg_tum, "yontem1_ix": y1_ix, "yontem1_bulunamayan": H["yontem1_bulunamayan"],
             "G": G.loc[sakla, ["pazar", "sembol", "periyot", "e", "son", "bar", "ay", "donem", "puan", "L", "c_yer", "dus250", "sig60", "mom60",
                     "giris_kilitli", "ok15", "olay", "son20_olay", "havuz", "neredeyse", "hucre_ana", "hucre_ikinci", "M2", "M2_60",
                     "giris_fiyat", "kapanis15", "kapanis60", "lr15", "lr60", "r15", "r60"] + GK_PAY + ["ayni_mum10"]].copy()}
    for c in ("pazar", "sembol", "periyot", "ay", "donem"):
        paket["G"][c] = paket["G"][c].astype(str)
    with open(yol + ".tmp", "wb") as f:   # atomik yazım (yarım dosya kalmasın)
        pickle.dump(paket, f)
    os.replace(yol + ".tmp", yol)
    return paket


def _y2_ana_olaylar(P: Dict[str, Any]) -> pd.DataFrame:
    O = pd.read_pickle(os.path.join(GK2_DIR, "olay.pkl"))
    for c in ("pazar", "sembol", "periyot"):
        O[c] = O[c].astype(str)
    G = P["G"]
    X = O[["pazar", "sembol", "periyot", "e", "son", "bar", "puan_max", "L_best", "s_best", "c_yer_best", "dus250", "sig60", "mom60",
           "q_dus", "q_sig", "q_mom", "alinamaz", "giris_yok", "egitimde_gorulmus", "egitim_ortak_mum", "egitim_herhangi", "ana",
           "essiz", "n_es_getirisiz", "fon29", "donem"]].copy()
    X = X.join(P["G"].loc[X.index, ["ay", "hucre_ana", "giris_fiyat", "kapanis15", "kapanis60", "lr15", "lr60", "r15", "r60", "M2", "M2_60",
                               "ayni_mum10"] + GK_PAY]).join(P["res"])
    X["pp"] = X["pazar"] + " " + X["periyot"]
    X["yil"] = pd.to_datetime(X["son"]).dt.year
    X["karar"] = ((X["ana"] == 1) & X["M2r"].notna()).astype(int)
    return X


def _plasebo_cek_vek(X: pd.DataFrame, P: Dict[str, Any], rng: np.random.Generator, alan: str) -> Tuple[np.ndarray, np.ndarray]:
    """Her karar olayı için hücresinden (>= 6 üye) rastgele havuz üyesi; üyenin 'alan' değeri. Döner (değer, geçerli)."""
    out = np.full(len(X), np.nan)
    ok = np.zeros(len(X), bool)
    for j, h_ in enumerate(X["hucre_ana"].to_numpy()):
        v = P["uyeler"].get(h_)
        if v is None or v["ix"].size < GK_E["es_min"] + 1:
            continue
        out[j] = v[alan][int(rng.integers(v["ix"].size))]
        ok[j] = True
    return out, ok


def _y2_plasebo_dongu(P: Dict[str, Any], X: pd.DataFrame, alan_y: str, alan_s: str) -> Dict[str, Any]:
    rng = np.random.default_rng(GK_E["tohum"])
    W: Dict[int, np.ndarray] = {}
    K = X[X["karar"] == 1]
    oz: Dict[str, Any] = {}
    sonuc = {pp: {k: [] for k in ("n", "yo", "ya", "yk", "so", "sa", "sk")} for pp in GK2_PP}
    pp_arr = K["pp"].to_numpy()
    ay = K["ay"].to_numpy()
    dn = K["donem"].to_numpy()
    for t in range(GK_E["plasebo_n"]):
        # aynı çekim hem yön hem sertlik için (tek rng akışı: önce üye indeksi)
        idx = np.full(len(K), -1, np.int64)
        for j, h_ in enumerate(K["hucre_ana"].to_numpy()):
            v = P["uyeler"].get(h_)
            if v is None or v["ix"].size < GK_E["es_min"] + 1:
                continue
            idx[j] = int(rng.integers(v["ix"].size))
        vy = np.array([P["uyeler"][h_][alan_y][i] if i >= 0 else np.nan for h_, i in zip(K["hucre_ana"].to_numpy(), idx)])
        vs = np.array([P["uyeler"][h_][alan_s][i] if i >= 0 else np.nan for h_, i in zip(K["hucre_ana"].to_numpy(), idx)])
        for pp in GK2_PP:
            m = pp_arr == pp
            bist = pp.startswith("BIST")
            ky = gk_karar(vy[m], ay[m], dn[m], bist, W)
            ks = gk_karar(vs[m], ay[m], dn[m], bist, W)
            s_ = sonuc[pp]
            s_["n"].append(ky["birlesik"]["n"])
            s_["yo"].append(ky["birlesik"]["ort"])
            s_["ya"].append(bool(ky["birlesik"]["alt"] is not None and ky["birlesik"]["alt"] > 0 and not ky["ters_hucre"]))
            s_["yk"].append(str(ky["etiket"]).endswith("ADAY"))
            s_["so"].append(ks["birlesik"]["ort"])
            s_["sa"].append(bool(ks["birlesik"]["alt"] is not None and ks["birlesik"]["alt"] > 0 and not ks["ters_hucre"]))
            s_["sk"].append(str(ks["etiket"]).endswith("ADAY"))
        if t % 100 == 0:
            _LOG.info("y2 plasebo / kalibrasyon (%s) tekrar %d", alan_y, t)
    for pp, s_ in sonuc.items():
        yo = [x for x in s_["yo"] if x is not None]
        so = [x for x in s_["so"] if x is not None]
        oz[pp] = {"tekrar": len(s_["n"]), "n_ortanca": float(np.median(s_["n"])) if s_["n"] else 0,
                  "yon_alt_uc_pozitif_pay": float(np.mean(s_["ya"])), "yon_ortalama_yanlilik": float(np.mean(yo)) if yo else None,
                  "yon_karar_aday_pay": float(np.mean(s_["yk"])),
                  "srt_alt_uc_pozitif_pay": float(np.mean(s_["sa"])), "srt_ortalama_yanlilik": float(np.mean(so)) if so else None,
                  "srt_karar_aday_pay": float(np.mean(s_["sk"]))}
    return oz


def gk2_cmd_plasebo() -> Dict[str, Any]:
    t0 = time.time()
    _oku2("y2_levha.json")
    if not os.path.exists(GK2_YARGI):
        raise GKHata("göz yargısı dosyası yok (D3: aşama 2 yargıdan sonra)")
    P = gk2_hazirla_olc()
    X = _y2_ana_olaylar(P)
    _G["E"] = P["E"]
    oz = _y2_plasebo_dongu(P, X, "y0", "s0")
    for pp, v in oz.items():
        kus = []
        if v["yon_alt_uc_pozitif_pay"] > GK_E["plasebo_alt_pay"]:
            kus.append("yön: alt uç > 0 payı > %10")
        if v["yon_ortalama_yanlilik"] is not None and abs(v["yon_ortalama_yanlilik"]) > GK_E["plasebo_yanlilik"]:
            kus.append("yön: ortalama yanlılık > 0,01")
        if v["srt_alt_uc_pozitif_pay"] > GK_E["plasebo_alt_pay"]:
            kus.append("sertlik: alt uç > 0 payı > %10")
        if v["srt_ortalama_yanlilik"] is not None and abs(v["srt_ortalama_yanlilik"]) > GK_E["plasebo_yanlilik"]:
            kus.append("sertlik: ortalama yanlılık > 0,01")
        v["cetvel_kusurlu"] = kus
    R = {"tekrar": GK_E["plasebo_n"], "ozet": oz, "sure_sn": round(time.time() - t0, 1)}
    _yaz2("y2_plasebo.json", R)
    return {pp: (v["n_ortanca"], v["yon_alt_uc_pozitif_pay"], round(v["yon_ortalama_yanlilik"] or 0, 4), v["srt_alt_uc_pozitif_pay"],
                 round(v["srt_ortalama_yanlilik"] or 0, 4), v["cetvel_kusurlu"]) for pp, v in oz.items()}


def gk2_cmd_kalibrasyon() -> Dict[str, Any]:
    t0 = time.time()
    _oku2("y2_plasebo.json")
    P = gk2_hazirla_olc()
    X = _y2_ana_olaylar(P)
    R: Dict[str, Any] = {"tekrar": GK_E["plasebo_n"], "kaydir": {}}
    for kk, k in (("3", 0.03), ("5", 0.05)):
        oz = _y2_plasebo_dongu(P, X, f"y{kk}", f"s{kk}")
        for pp, v in oz.items():
            v["yon_guc_yetersiz"] = bool(v["yon_alt_uc_pozitif_pay"] < GK_E["kalib_guc"])
        R["kaydir"][f"+{kk}%"] = oz
    R["sure_sn"] = round(time.time() - t0, 1)
    _yaz2("y2_kalibrasyon.json", R)
    return {k: {pp: (v["yon_alt_uc_pozitif_pay"], v["yon_karar_aday_pay"], v["srt_alt_uc_pozitif_pay"]) for pp, v in oz.items()}
            for k, oz in R["kaydir"].items()}


def _y2_cemal_geriye(P: Dict[str, Any]) -> Dict[str, Any]:
    """BIST hisse-yılları (2017 - 2025): yılın ilk işlem günü açılışından sonraki 250 günlük mumda en yüksek >= 2 x açılış ise
    '+%100 yapmış'. Öncesindeki 60 günlük mumda (ilk günden önce) tekil olay (1D / 1W ayrı ve birlikte) var mı."""
    kes = pd.Timestamp(GK_E["kesim"])
    G = P["G"]
    Ob = G[(G["pazar"] == "BIST") & (G["olay"] == 1)]
    ev = {k: pd.DatetimeIndex(sorted(pd.to_datetime(g["son"]))) for k, g in Ob.groupby(["sembol", "periyot"])}
    veri = GO.go_veri_yukle("BIST")
    sat = []
    for sy, d in veri.items():
        dg = d.index
        for y in range(2017, 2026):
            j = int(dg.searchsorted(pd.Timestamp(f"{y}-01-01")))
            if j >= len(dg) or dg[j].year != y or j < 60 or j + 250 > len(dg) or dg[j + 249] > kes:
                continue
            g0 = float(d["Open"].iloc[j])
            k2 = float(d["High"].iloc[j:j + 250].max()) >= 2 * g0
            a, b = dg[j - 60], dg[j - 1]
            v = {}
            for per in ("1D", "1W"):
                t = ev.get((sy, per))
                v[per] = bool(t is not None and ((t >= a) & (t <= b)).any())
            sat.append((sy, y, k2, v["1D"], v["1W"], v["1D"] or v["1W"]))
    D = pd.DataFrame(sat, columns=["sembol", "yil", "k2", "o1d", "o1w", "oher"])
    out = {"hisse_yil": int(len(D)), "k2_hisse_yil": int(D["k2"].sum())}
    for c in ("o1d", "o1w", "oher"):
        out[c] = {"k2_icinde_olay_onceden": int((D["k2"] & D[c]).sum()), "k2_pay": _f(D.loc[D["k2"], c].mean()),
                  "k2_olmayan_icinde": int((~D["k2"] & D[c]).sum()), "k2_olmayan_pay": _f(D.loc[~D["k2"], c].mean())}
    return out


def gk2_cmd_olc() -> Dict[str, Any]:
    t0 = time.time()
    for f in ("y2_test.json", "y2_olay.json", "y2_levha.json", "y2_plasebo.json", "y2_kalibrasyon.json"):
        _oku2(f)
    P = gk2_hazirla_olc()
    X = _y2_ana_olaylar(P)
    G = P["G"]
    W: Dict[int, np.ndarray] = {}
    Y: Dict[str, Any] = {"karar": {}, "bilgi": {}, "sayim": {}}
    pvals: Dict[str, Optional[float]] = {}
    # yakın-olay ('neredeyse çöl'): havuz üyesi; değeri kendisi hariç hücre sırası
    nr = G[G["neredeyse"] == 1].copy()
    vmap_y, vmap_s = {}, {}
    for h_, v in P["uyeler"].items():
        for i, a, b in zip(v["ix"], v["y0"], v["s0"]):
            vmap_y[i], vmap_s[i] = a, b
    nr["M2r"] = [vmap_y.get(i, np.nan) for i in nr.index]
    nr["SRT"] = [vmap_s.get(i, np.nan) for i in nr.index]
    nr = nr.join(P["agg"], on="hucre_ana")   # eş ortalaması (kendisi dahil; bilgi)
    nr["pp"] = nr["pazar"] + " " + nr["periyot"]
    # 1. yöntem olayları
    O1 = pd.read_pickle(os.path.join(GK_DIR, "olay.pkl"))
    O1 = O1[O1["ana"] == 1]
    k1 = set(zip(O1["pazar"].astype(str), O1["sembol"].astype(str), O1["periyot"].astype(str), O1["e"].astype(int)))
    X["yontem1"] = [int(k in k1) for k in zip(X["pazar"], X["sembol"], X["periyot"], X["e"].astype(int))]
    # göz yargısı (levhadaki 48 olay hücresi)
    Yg = GO._oku_json(GK2_YARGI)["yargi"]
    An = GO._oku_json(GK2_LEVHA_ANAHTAR)["hucre"]
    goz = {}
    for hno, v in An.items():
        if v["kol"] != "olay":
            continue
        m = (X["pazar"] == v["pazar"]) & (X["sembol"] == v["sembol"]) & (X["periyot"] == v["periyot"]) & (X["e"] == v["e"])
        if m.sum() != 1:
            raise GKHata(f"levha hücresi {hno} olay tablosunda tek satır değil")
        goz.setdefault(Yg[hno], []).append(X.index[m][0])
    Y["goz"] = {k: {"n": len(ix), "M2r_ort": _f(X.loc[ix, "M2r"].mean()), "SRT_ort": _f(X.loc[ix, "SRT"].mean()),
                    "r15_ort": _f(X.loc[ix, "r15"].mean()), "r15_med": _f(X.loc[ix, "r15"].median())} for k, ix in goz.items()}
    for pp in GK2_PP:
        pz, per = pp.split()
        bist = pz == "BIST"
        A_ = X[X["pp"] == pp]
        D = A_[A_["karar"] == 1]
        Y["sayim"][pp] = {"olay": int(len(A_)), "alinamaz": int(A_["alinamaz"].sum()), "giris_yok_kesim": int(A_["giris_yok"].sum()),
                          "egitimde_gorulmus": int(A_["egitimde_gorulmus"].sum()),
                          "ana": int(A_["ana"].sum()), "ana_olculemez_ufuk": int(((A_["ana"] == 1) & A_["M2"].isna()).sum()),
                          "ana_essiz": int(((A_["ana"] == 1) & A_["M2"].notna() & A_["M2r"].isna()).sum()),
                          "ana_karar_n": int(len(D)), "es_sayisi_ortanca": _f(D["n_es"].median()) if len(D) else None,
                          "essiz_getirisiz_ile_ayni": bool(((A_["ana"] == 1) & A_["M2"].notna() & (A_["essiz"] == 1)).sum() ==
                                                           ((A_["ana"] == 1) & A_["M2"].notna() & A_["M2r"].isna()).sum())}
        for olc, kol in (("yon", "M2r"), ("sertlik", "SRT")):
            k = gk_karar(D[kol].to_numpy(float), D["ay"].to_numpy(), D["donem"].to_numpy(), bist, W)
            Y["karar"][f"{pp} {olc}"] = k
            pvals[f"{pp} {olc}"] = k["birlesik"]["p"]
        b: Dict[str, Any] = {"mutlak": _mutlak(D) if len(D) else {}}
        if per == "1D":
            D60 = A_[(A_["ana"] == 1) & A_["M2r60"].notna()]
            b["ufuk60"] = {"yon": gk_boot(D60["M2r60"].to_numpy(float), D60["ay"].to_numpy(), W),
                           "sertlik": gk_boot(D60["SRT60"].to_numpy(float), D60["ay"].to_numpy(), W)}
        D2 = A_[(A_["ana"] == 1) & A_["M2r_es2"].notna()]
        b["ikinci_es"] = {"yon": gk_boot(D2["M2r_es2"].to_numpy(float), D2["ay"].to_numpy(), W),
                          "sertlik": gk_boot(D2["SRT_es2"].to_numpy(float), D2["ay"].to_numpy(), W)}
        b["egitimde_gorulmus"] = _alt_satir(A_[(A_["egitimde_gorulmus"] == 1) & A_["M2r"].notna()], W, bist)
        tur = pd.cut(D["c_yer_best"], [-np.inf, 1 / 3, 2 / 3, np.inf], labels=["dip", "orta", "ust"])
        b["tur"] = {t: _alt_satir(D[tur == t], W, bist) for t in ("dip", "orta", "ust")}
        b["doz"] = {}
        if len(D):
            med = float(D["puan_max"].median())
            b["doz"] = {"puan_ortanca": med, "alt_yari": _alt_satir(D[D["puan_max"] <= med], W, bist),
                        "ust_yari": _alt_satir(D[D["puan_max"] > med], W, bist)}
        N_ = nr[(nr["pp"] == pp) & nr["M2r"].notna()]
        b["doz"]["neredeyse_col"] = _alt_satir(N_, W, bist)
        if len(N_):
            b["doz"]["neredeyse_puan_aralik"] = [float(N_["puan"].min()), float(N_["puan"].max())]
        b["dusen"] = {"dusen": _alt_satir(D[D["mom60"] <= GK_E["dus60"]], W, bist),
                      "dusmeyen": _alt_satir(D[D["mom60"] > GK_E["dus60"]], W, bist)}
        if len(D):
            yy = D.groupby("yil")["M2r"].mean().sort_values(ascending=False)
            iki = list(yy.index[:2])
            b["guclu_iki_yil_haric"] = {"yillar": [int(x) for x in iki], **_alt_satir(D[~D["yil"].isin(iki)], W, bist)}
            hk = D.groupby("sembol")["M2r"].sum().sort_values(ascending=False)
            b["katki20_haric"] = {"hisse_sayisi": int(hk.size), **_alt_satir(D[~D["sembol"].isin(hk.index[:20])], W, bist)}
            b["yil_dagilim"] = {int(k): int(v) for k, v in D.groupby("yil").size().items()}
        Y1 = P["G"].loc[P["yontem1_ix"]].join(P["res"])
        Y1 = Y1[(Y1["pazar"] == pz) & (Y1["periyot"] == per) & Y1["M2r"].notna()]
        b["yontem1_alt_kume"] = _alt_satir(Y1, W, bist)
        b["yontem1_eslesme"] = {"yontem1_ana": int(((O1["pazar"].astype(str) == pz) & (O1["periyot"].astype(str) == per)).sum()),
                                "y2_tekil_olayda_bulunan": int((A_["yontem1"] == 1).sum()),
                                "y2_ham_olay_olarak_olculen": int(len(Y1)), "bulunamayan_toplam": P["yontem1_bulunamayan"]}
        if bist:
            b["fon29"] = {"haric": _alt_satir(D[D["fon29"] == 0], W, bist), "yalniz": _alt_satir(D[D["fon29"] == 1], W, bist)}
            fp = gk_fon_pay(D.assign(son=pd.to_datetime(D["son"]).dt.strftime("%Y-%m-%d")))
            b["fon_pay"] = {"yuksek_%5+": _alt_satir(D[fp >= GK_E["fon_esik"]], W, bist),
                            "dusuk_<%5": _alt_satir(D[fp < GK_E["fon_esik"]], W, bist), "veri_yok": _alt_satir(D[fp.isna()], W, bist)}
            X.loc[D.index, "fon_pay"] = fp
        else:
            b["kacinma"] = "UYGULANAMADI: kaçınma işaretleri (ters bölünme, geç bildirim, piyasa değeri) için hazır tablo diskte yok"
        Y["bilgi"][pp] = b
    Y["holm"] = gk_holm(pvals)
    Y["p_tek_yonlu"] = pvals
    Y["cemal"] = {"olay_es_250_k2": {pp: _pay(None) for pp in ()}}
    Y["cemal"] = {"ileri": {pp: Y["bilgi"][pp]["mutlak"].get("k2_250") for pp in GK2_PP},
                  "ileri_y": {pp: Y["bilgi"][pp]["mutlak"].get("y_250") for pp in GK2_PP},
                  "geriye_bist": _y2_cemal_geriye(P)}
    kol = ["pazar", "sembol", "periyot", "son", "bar", "ay", "donem", "puan_max", "L_best", "s_best", "e", "c_yer_best", "giris_fiyat",
           "kapanis15", "kapanis60", "M2", "M2r", "SRT", "M2_60", "M2r60", "SRT60", "M2r_es2", "SRT_es2", "r15", "r60", "once_p10",
           "once_m10", "ayni_mum10", "k2_250", "y_250", "n_es", "n_es60", "n_es_es2", "es_M2", "es_r15_ort", "es_r15_med", "es_r60_ort",
           "es_r60_med"] + [f"es_{k}" for k in GK_PAY] + ["dus250", "sig60", "mom60", "q_dus", "q_sig", "q_mom", "ana", "karar", "alinamaz",
                                                          "giris_yok", "egitimde_gorulmus", "egitim_ortak_mum", "egitim_herhangi", "essiz",
                                                          "fon29", "fon_pay", "yontem1"]
    S = X[[c for c in kol if c in X.columns]].copy()
    S.insert(0, "tur", "olay")
    S = S.rename(columns={"son": "olay_gunu", "puan_max": "puan"})
    S["absM2_sira"] = S["SRT"]
    S["yer_turu"] = pd.cut(S["c_yer_best"], [-np.inf, 1 / 3, 2 / 3, np.inf], labels=["dip", "orta", "ust"]).astype(str)
    N2 = nr[["pazar", "sembol", "periyot", "son", "bar", "ay", "donem", "puan", "e", "giris_fiyat", "kapanis15", "kapanis60", "M2",
             "M2r", "SRT", "r15", "r60"]].rename(columns={"son": "olay_gunu"})
    N2.insert(0, "tur", "neredeyse_col")
    pd.concat([S, N2], ignore_index=True).to_csv(GK2_SATIR, index=False)
    Y["satir_dosyasi"] = {"yol": GK2_SATIR, "olay": int(len(S)), "neredeyse": int(len(N2))}
    Y["sure_sn"] = round(time.time() - t0, 1)
    _yaz2("y2_sonuc_olc.json", Y)
    return {k: (v["etiket"], v["birlesik"]["n"], round(v["birlesik"]["ort"], 4) if v["birlesik"]["ort"] is not None else None,
                v["birlesik"]["alt"], v["birlesik"]["ust"]) for k, v in Y["karar"].items()}


def gk2_cmd_rapor() -> Dict[str, Any]:
    T, Oj, Lj, Pj, Kj, Y = (_oku2(f) for f in ("y2_test.json", "y2_olay.json", "y2_levha.json", "y2_plasebo.json",
                                               "y2_kalibrasyon.json", "y2_sonuc_olc.json"))
    ek = {}
    if os.path.exists(os.path.join(GK2_DIR, "rapor_ek2.json")):
        ek = _oku2("rapor_ek2.json")
    L: List[str] = []
    a = L.append
    a(f"# GÖZ ÖĞREN — KOL B, 2. YÖNTEM RAPORU ({GK_SURUM} y2)\n")
    a("İş tanımı: GOZ_OGREN_KOL_B_EK_ON_KAYIT_2026-12-17.md (bütün maddeler) + GOZ_OGREN_KOL_B_EK2_ON_KAYIT_2026-12-17.md (D1 - D4; "
      "commit 9bb440c, ölçümden önce). Kod: arastirma_cikti/goz_ogren/goz_ogren_kolb.py (y2_test -> y2_olay -> y2_levha -> [ana modelin "
      "göz yargısı, commit 766c6e2] -> y2_plasebo -> y2_kalibrasyon -> y2_olc -> y2_rapor). Satır dosyası /tmp/goz_ogren/kolb2/kolb2_satir.csv.gz; "
      "özet arastirma_cikti/goz_ogren/kolb2_ozet.json. Yalnız sayı ve ön kayıtlı etiket.\n")
    a("## 0. Eşik, olay sayıları, kesme testi\n")
    ku = Oj["kullanilan"]
    a(f"- Kullanılan eşik **{ku['ad']} = {ku['esik']:.10f}** (karşılaştırmada - 1e-12): eşiğin üstündeki kör satır {ku['kor_satir']}, "
      f"Cemal'in ✓'si {ku['tik']} ({100 * ku['tik_pay']:.1f}%; hedef %85). E3 (bilgi; kullanılmadı): {T['esik']['E3']['esik']:.10f}, "
      f"{T['esik']['E3']['kor_satir']} kör satır, ✓ %{100 * T['esik']['E3']['tik_pay']:.1f}. Eşik seçimi: {Oj['esik_secim']}.")
    a(f"- Kesme testi (gerçek veri): {T['kesme']['karar']} karar, E2'de bayraklı {T['kesme']['bayrakli_E2']}, E3'te bayraklı "
      f"{T['kesme']['bayrakli_E3']}; fark **{T['kesme']['fark']}**. Diğer sınamalar: " +
      "; ".join(f"{x['ad']}: {'GEÇTİ' if x['gecti'] else 'KALDI'}" for x in T["sinama"]))
    a(f"- Puanlanan hisse-gün: {Oj['hisse_gun_pazar_periyot']} (her işlem günü / her hafta, 2016-01 .. 2026-08).\n")
    a("| pazar periyot | ham olay | tekil olay | alınamaz | giriş kesim sonrası | eğitimde görülmüş (> 20 mum) | eğitimle herhangi örtüşme | ana | ufku ölçülemeyen ana | eşsiz ana | karar n | eş ortanca |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for pp in GK2_PP:
        o = Oj["olay"][pp]
        y = Y["sayim"][pp]
        a(f"| {pp} | {o['ham_olay']} | {o['olay_tekil']} | {o['alinamaz']} | {o['giris_kesim_sonrasi']} | {o['egitimde_gorulmus']} | "
          f"{o['egitim_herhangi_ortusme']} | {o['ana']} | {y['ana_olculemez_ufuk']} | {y['ana_essiz']} | {y['ana_karar_n']} | {_s(y['es_sayisi_ortanca'], 0)} |")
    a("\n| pazar periyot | bas-2019 (ana / karar) | 2020-2022 | 2023-2026.08 |")
    a("|---|---|---|---|")
    for pp in GK2_PP:
        o = Oj["olay"][pp]
        a(f"| {pp} | " + " | ".join(f"{o['donem_ana'][d]} / {o['donem_ana_karar'][d]}" for d, _, _ in GK_E["donem"]) + " |")
    a("\n(Karar n = ana olaylardan getiri ölçülebilen ve hücresinde >= 5 eş olanlar; aşama 1'deki getirisiz sayımla aynı: " +
      ", ".join(f"{pp} {Y['sayim'][pp]['essiz_getirisiz_ile_ayni']}" for pp in GK2_PP) + ")\n")
    a("## 1. Göz yargısı (D3; ana modelin kör levha yargısı, commit 766c6e2)\n")
    a("- BIST olay hücrelerinde EVET + KISMEN 29 / 36 (EVET 14); ABD olay hücrelerinde 3 / 12 (EVET 1); rastgele hücrelerde EVET 1 / 12 "
      "(ana modelin sayımı). ABD %50'nin altında: ABD sonuçları aşağıda **'TANIMIN BULDUĞU BÖLGELERDE'** başlığıyla okunur.")
    a("- Levhadaki 48 olay hücresi, göz grubuna göre (n küçük; bilgi):\n")
    a("| göz | n | M2r ort | sertlik ort | r15 ort | r15 ortanca |")
    a("|---|---|---|---|---|---|")
    for k in ("EVET", "KISMEN", "HAYIR"):
        v = Y["goz"].get(k, {"n": 0})
        a(f"| {k} | {v['n']} | {_s(v.get('M2r_ort'))} | {_s(v.get('SRT_ort'))} | {_s(v.get('r15_ort'))} | {_s(v.get('r15_med'))} |")
    a(f"\n## 2. Plasebo ({Pj['tekrar']} tekrar; her karar olayı yerine aynı gün aynı hücreden olaysız rastgele hisse)\n")
    a("| pazar periyot | n ortanca | yön: alt uç > 0 payı | yön: yanlılık | sertlik: alt uç > 0 payı | sertlik: yanlılık | cetvel |")
    a("|---|---|---|---|---|---|---|")
    for pp in GK2_PP:
        v = Pj["ozet"][pp]
        a(f"| {pp} | {_s(v['n_ortanca'], 0)} | {_s(v['yon_alt_uc_pozitif_pay'])} | {_s(v['yon_ortalama_yanlilik'], 4)} | "
          f"{_s(v['srt_alt_uc_pozitif_pay'])} | {_s(v['srt_ortalama_yanlilik'], 4)} | {'KUSURLU: ' + '; '.join(v['cetvel_kusurlu']) if v['cetvel_kusurlu'] else 'temiz'} |")
    a(f"\n## 3. Kalibrasyon ({Kj['tekrar']} tekrar; plasebo çekimlerine 15 mumda +%3 / +%5 gömülü; sertlik kolu ek: getirinin kendi yönünde)\n")
    a("| gömülen | pazar periyot | yön: aralık şartı payı | yön: tam karar (ADAY) payı | sertlik: aralık şartı | sertlik: tam karar | yön gücü |")
    a("|---|---|---|---|---|---|---|")
    for k, oz in Kj["kaydir"].items():
        for pp in GK2_PP:
            v = oz[pp]
            a(f"| {k} | {pp} | {_s(v['yon_alt_uc_pozitif_pay'])} | {_s(v['yon_karar_aday_pay'])} | {_s(v['srt_alt_uc_pozitif_pay'])} | "
              f"{_s(v['srt_karar_aday_pay'])} | {'GÜÇSÜZ (< %80)' if v['yon_guc_yetersiz'] else 'yeterli'} |")
    a("\n## 4. Karar satırları (8 birincil sınama; ana eş = düşüş beşliği x oynaklık üçlüsü; ölçü = eş içi sıra - 0,50)\n")
    for baslik, pps in (("### BIST", ("BIST 1D", "BIST 1W")), ("### ABD — TANIMIN BULDUĞU BÖLGELERDE (göz: olay hücrelerinin 3 / 12'si EVET + KISMEN)", ("ABD 1D", "ABD 1W"))):
        a(baslik + "\n")
        a("| sınama | n | ortalama | %95 aralık (ay kümeli) | bas-2019 | 2020-2022 | 2023-2026.08 | anlamlı ters hücre | p (tek yönlü) | Holm p | etiket |")
        a("|---|---|---|---|---|---|---|---|---|---|---|")
        for pp in pps:
            for olc in ("yon", "sertlik"):
                k = f"{pp} {olc}"
                v = Y["karar"][k]
                B = v["birlesik"]
                hc = [(_ar(v["hucre"][d]) if v["hucre"][d].get("n", 0) else "n 0") for d, _, _ in GK_E["donem"]]
                a(f"| {k} | {B['n']} | {_s(B['ort'], 4)} | [{_s(B['alt'], 4)}; {_s(B['ust'], 4)}] | {hc[0]} | {hc[1]} | {hc[2]} | "
                  f"{', '.join(v['ters_hucre']) or '-'} | {_s(B['p'], 4)} | {_s(Y['holm'].get(k), 4)} | **{v['etiket']}** ({v['neden']}) |")
        a("")
    a("Dönemsel ayrılık (bilgi; n >= 30 hücreler, en yüksek - en düşük, z): " +
      "; ".join(f"{k}: {v['donemsel']['yuksek']} - {v['donemsel']['dusuk']}, z {v['donemsel']['z']:.2f}" for k, v in Y["karar"].items() if v.get("donemsel")) + "\n")
    a("## 5. Zorunlu ayrı satırlar (bilgi)\n")
    a("Her satır: n; yön [%95 aralık] (kuralın etiketi); sertlik [aralık] (etiket); mutlak paylar olay / eş.\n")
    for pp in GK2_PP:
        b = Y["bilgi"][pp]
        a(f"### {pp}{' — TANIMIN BULDUĞU BÖLGELERDE' if pp.startswith('ABD') else ''}\n")
        a(f"- Mutlak (karar olayları): {_mutlak_md(b.get('mutlak', {}))}")
        if "ufuk60" in b:
            a(f"- 60 mum ufku (bilgi): yön {_ar(b['ufuk60']['yon'])}; sertlik {_ar(b['ufuk60']['sertlik'])}")
        a(f"- İkinci eş (60 mum momentum beşliği x oynaklık üçlüsü): yön {_ar(b['ikinci_es']['yon'])}; sertlik {_ar(b['ikinci_es']['sertlik'])}")
        a(f"- 1. yöntem olaylarıyla eşleşme: {b['yontem1_eslesme']}")
        if "yil_dagilim" in b:
            a(f"- Yıl dağılımı (karar): {b['yil_dagilim']}")
        a("\n| alt küme | n | yön | sertlik | mutlak (olay / eş) |")
        a("|---|---|---|---|---|")
        a(_alt_md("eğitimde görülmüş (ana sonuçtan çıkarıldı)", b.get("egitimde_gorulmus", {})))
        a(_alt_md("1. yöntemin olayları (alt küme; D4)", b.get("yontem1_alt_kume", {})))
        for t in ("dip", "orta", "ust"):
            a(_alt_md(f"TÜR {t}", b["tur"].get(t, {})))
        dz = b.get("doz", {})
        if "alt_yari" in dz:
            a(_alt_md(f"DOZ alt yarı (puan <= {dz['puan_ortanca']:.6f})", dz["alt_yari"]))
            a(_alt_md("DOZ üst yarı", dz["ust_yari"]))
        a(_alt_md(f"DOZ neredeyse çöl (E'nin hemen altı; puan {[round(x, 6) for x in dz.get('neredeyse_puan_aralik', [])]})", dz.get("neredeyse_col", {})))
        a(_alt_md("düşen (son 60 mumda -%20 ve altı)", b["dusen"]["dusen"]))
        a(_alt_md("düşmeyen", b["dusen"]["dusmeyen"]))
        if "guclu_iki_yil_haric" in b:
            a(_alt_md(f"en güçlü iki yıl ({b['guclu_iki_yil_haric']['yillar']}) çıkınca", b["guclu_iki_yil_haric"]))
            a(_alt_md(f"en çok katkı veren 20 hisse çıkınca (hisse {b['katki20_haric']['hisse_sayisi']})", b["katki20_haric"]))
        if "fon29" in b:
            a(_alt_md("BIST fon hisseleri (29 ad) çıkarılınca", b["fon29"]["haric"]))
            a(_alt_md("yalnız 29 fon hissesi", b["fon29"]["yalniz"]))
            for kk, vv in b["fon_pay"].items():
                a(_alt_md(f"K25 fon payı {kk} (olay gününde bilinen son rapor)", vv))
        if "kacinma" in b:
            a(f"| kaçınma kapısı | - | {b['kacinma']} | - | - |")
        a("")
    a("## 6. Cemal'in sorusu (D4)\n")
    c = Y["cemal"]
    a("İleriye: karar olaylarında 250 günde +%100 gören pay (olay / eş; n) ve -%50 gören pay:\n")
    a("| pazar periyot | +%100 olay / eş (n) | -%50 olay / eş (n) |")
    a("|---|---|---|")
    for pp in GK2_PP:
        a(f"| {pp} | {_pay(c['ileri'].get(pp))} | {_pay(c['ileri_y'].get(pp))} |")
    g = c["geriye_bist"]
    a(f"\nGeriye (BIST hisse-yılı, 2017 - 2025; yılın ilk işlem günü açılışından sonraki 250 günlük mumda en yüksek >= 2 x açılış = "
      f"'+%100 yapmış'; olay = tekil olay, karar günü o ilk günden önceki 60 günlük mumda): hisse-yıl {g['hisse_yil']}, +%100 yapmış {g['k2_hisse_yil']}.\n")
    a("| olay türü | +%100 yapmışların öncesinde olay (sayı / pay) | yapmamışların öncesinde olay (sayı / pay) |")
    a("|---|---|---|")
    for k, ad_ in (("o1d", "günlük olay"), ("o1w", "haftalık olay"), ("oher", "günlük ya da haftalık")):
        v = g[k]
        a(f"| {ad_} | {v['k2_icinde_olay_onceden']} / {_s(v['k2_pay'])} | {v['k2_olmayan_icinde']} / {_s(v['k2_olmayan_pay'])} |")
    a("\n## 7. Sınırlar\n")
    a("- Yalnız bugün yaşayan hisseler (batanlar yok; sonuç yukarı yanlı okunur); ABD 1.411, BIST 581 hisse.")
    a("- Eşik Cemal'in kör etiketlerinin OOF puanından (E2: 87 kör satır); makinenin eğitim etiketleri bu dönemlerden.")
    a("- Kesik: 31.08.2026; ufku bu tarihi aşan olay o ufukta ölçülmez.")
    a("- Fiyatlar düzeltilmiş seri (V_BIST / V_ABD); satır dosyasındaki 'giris_fiyat', 'kapanis15', 'kapanis60' bu serinin ham değerleridir.\n")
    for bas_, key in (("KONTROL LİSTESİ", "kontrol"), ("HATA", "hata"), ("SAPMA", "sapma")):
        a(f"## {bas_}\n")
        for x in ek.get(key, []):
            a(f"- {x}")
        a("")
    with open(GK2_RAPOR, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    oz = {"surum": GK_SURUM + " y2", "esik": Oj["kullanilan"], "esik_E3": T["esik"]["E3"], "esik_secim": Oj["esik_secim"],
          "olay": Oj["olay"], "test": {k: T[k] for k in ("gecti", "kesme", "sinama")}, "levha": Lj, "goz": Y["goz"],
          "plasebo": Pj["ozet"], "kalibrasyon": Kj["kaydir"], "sayim": Y["sayim"],
          "karar": {k: {"etiket": v["etiket"], "neden": v["neden"], "birlesik": v["birlesik"], "hucre": v["hucre"],
                        "ters_hucre": v["ters_hucre"], "donemsel": v["donemsel"]} for k, v in Y["karar"].items()},
          "holm": Y["holm"], "p": Y["p_tek_yonlu"], "bilgi": Y["bilgi"], "cemal": Y["cemal"]}
    with open(GK2_OZET, "w", encoding="utf-8") as f:
        json.dump(oz, f, ensure_ascii=False, indent=1, default=str)
    return {"rapor": GK2_RAPOR, "ozet": GK2_OZET}


def _cakisma_kapisi() -> None:
    g = globals()
    if g.get("__name__") == "__main__":
        return
    onceki = g.get("_GK_MODUL_ISARETI")
    if onceki not in (None, GK_SURUM):
        raise GKHata(f"çakışma kapısı: bellekte başka sürüm ({onceki}); çalışma zamanını yeniden başlatın")


_cakisma_kapisi()
_GK_MODUL_ISARETI = GK_SURUM

GK_KOMUT = {"test": gk_cmd_test, "olay": gk_cmd_olay, "plasebo": gk_cmd_plasebo, "kalibrasyon": gk_cmd_kalibrasyon,
            "olc": gk_cmd_olc, "rapor": gk_cmd_rapor,
            "y2_test": gk2_cmd_test, "y2_olay": gk2_cmd_olay, "y2_levha": gk2_cmd_levha,
            "y2_plasebo": gk2_cmd_plasebo, "y2_kalibrasyon": gk2_cmd_kalibrasyon, "y2_olc": gk2_cmd_olc,
            "y2_rapor": gk2_cmd_rapor}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in GK_KOMUT:
        print("kullanım: python goz_ogren_kolb.py " + " | ".join(GK_KOMUT))
        sys.exit(2)
    try:
        t0 = time.time()
        r = GK_KOMUT[sys.argv[1]]()
        _LOG.info("%s bitti (%.0f sn): %s", sys.argv[1], time.time() - t0, json.dumps(r, ensure_ascii=False, default=str)[:4000] if r else "")
    except GKHata as h:
        _LOG.error("DURDU: %s", h)
        sys.exit(1)
    except Exception:
        _LOG.exception("beklenmeyen hata")
        sys.exit(1)
