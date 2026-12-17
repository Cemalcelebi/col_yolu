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
            "olc": gk_cmd_olc, "rapor": gk_cmd_rapor}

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
