"""DİP KURULUMU + SAĞLAM TEMEL — yalnız AÇIK VERİ (<= 2022-12-31), tek dosya (Cemal 2 Aralık 2026: 'sağlam vücudu olmayan nasıl spor yapsın').

Soru: Ç173'teki -%80 dip KURULUMU (BOFA_IZI dp_kurulum_tum, tanım aynen) YALNIZ temeli sağlam ABD şirketlerinde eşlerinden iyi getiriyor mu;
temeli zayıf olanlardan ayrışıyor mu? Ölçüt FI_OLCUT (FON_IZI fi_olcut_panel / fi_olcut_olay / fi_olcut_hucre), karar CLAUDE.md
'KARAR KURALI DEĞİŞTİ' (2 Aralık 2026, birleşik hücre).

KASA KAPALI: 2023-01-01 ve sonrasına ait hiçbir fiyat / sonuç okunmaz. Fiyat serisi yüklenir yüklenmez 2022-12-31'de kesilir (assert);
SEC özütlerinden yalnız fs_2021q*, fs_2022q* dosyaları okunur (assert: filed <= 2022-12-31); olay için yalnız filed < kurulum günü.

Komut:  python arastirma_cikti/dip_temel/dip_temel.py say    sayım (getiri okunmaz) -> dt_sayim.json
        python arastirma_cikti/dip_temel/dip_temel.py kos    ölçüm (kontrol kapısı + işaret dosyası varyantı) -> dip_temel.json + DIP_TEMEL_RAPOR.md
Veri:   /tmp/veri/V_ABD.pkl, /tmp/iv/secfs (islenmis-veri dalı; `python FON_IZI.py vpac /tmp/iv/veri /tmp/veri`). Yeni veri indirmez.
Satır verisi /root/.kasa/ham/dip_temel/dt_satir.pkl (repoya girmez).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_DT = {k: id(v) for k, v in globals().items()}

import glob  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import pickle  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DT_KLASOR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
KOK_DT = os.path.abspath(os.path.join(DT_KLASOR, "..", ".."))
if KOK_DT not in sys.path:
    sys.path.insert(0, KOK_DT)

dtlog = logging.getLogger("col.dip_temel")

DT_SURUM = "DIP_TEMEL v1.0 (2026-12-02): -%80 dip kurulumu x SEC temel sınıfı (SAĞLAM / ZAYIF), ABD, giriş 2021-2022, kasa <= 2022-12-31"
DT_KASA = pd.Timestamp("2022-12-31")
DT_YOL: Dict[str, str] = {
    "v_abd": os.environ.get("DT_V_ABD", "/tmp/veri/V_ABD.pkl"),
    "secfs": os.environ.get("DT_SECFS", "/tmp/iv/secfs"),
    "is": os.environ.get("DT_IS", "/tmp/dip_temel"),
    "kasa": os.environ.get("DT_KASA_HAM", "/root/.kasa/ham/dip_temel"),
    "isaret": os.environ.get("DT_ISARET", "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/dt"),
    "onkayit": os.path.join(DT_KLASOR, "DIP_TEMEL_ON_KAYIT.md"),
    "sayim": os.path.join(DT_KLASOR, "dt_sayim.json"),
    "sonuc": os.path.join(DT_KLASOR, "dip_temel.json"),
    "rapor": os.path.join(DT_KLASOR, "DIP_TEMEL_RAPOR.md"),
}

# ---------------------------------------------------------------- ÖN KAYITLI TANIM VE EŞİKLER (sha256 ön kayıtta; sonuçtan sonra değişmez)
DT_ESIK: Dict[str, Any] = {
    "kasa": "2022-12-31",
    "dip": "BOFA_IZI.DP_ESIK['kurulum'] AYNEN (dp_kurulum_tum, pazar 'ABD', kırık [-0,6667, +2,0]); fiyat V_ABD eksi evren dışı 7 fon (dp_pkl_fiyat)",
    "giris_yil": ["2021", "2022"],
    "panel_bas": "2020-06-01",   # FI_OLCUT paneli bu tarihten (mom 61 bar + likidite 20 bar 2021 başından önce dolar)
    "T1": "GELİR ARTIYOR: son yıllık gelir > 0 ve önceki yıldan büyük. SEC özütlerinde (secfs) gelir etiketi YOK -> T1 her olayda VERİ YOK",
    "T2": "NAKİT YETER: FON_IZI.fi_k31_finansal 'ocf_ceyrek' >= 0 YA DA 'pist' (nakit / çeyreklik faaliyet nakit açığı) >= 4 çeyrek",
    "T3": "SEYRELME YOK: FON_IZI.fi_k31_finansal 'pay_yil' (yıllık pay değişimi) <= +%10 YA DA bölünme (K57.k57_f4 kuralı: 1+değişim bir tamsayıya >= 2 "
          "±%3 yakın)",
    "pist_min": 4.0, "pay_yil_max": 0.10, "bolunme_tol": 0.03,
    "bilgi": "her bileşen için o bileşeni taşıyan, filed < kurulum günü olan EN SON bildirim; bildirim kurulum gününden en çok 450 gün önce",
    "bilgi_max_gun": 450,
    "sinif": {"A": "SAĞLAM = T1 ve T2 ve T3 hepsi hesaplı ve sağlanıyor; ZAYIF = hesaplanan en az biri sağlanmıyor; VERİ YOK = üçü de "
                   "hesaplanamıyor; EKSİK = hiçbiri sağlanmıyor değil ama en az biri hesaplanamıyor (ölçüye girmez)",
              "B": "T1'siz (gelir verisi yok): SAĞLAM = T2 ve T3 hesaplı ve sağlanıyor; ZAYIF = T2 ya da T3 hesaplı ve sağlanmıyor; VERİ YOK = "
                   "T2 ve T3 hesaplanamıyor; EKSİK = biri hesaplı ve sağlanıyor, öteki hesaplanamıyor"},
    "varyant_kural": "kos, işaret dosyası dt_kos'un ilk satırı 'VARYANT=B' ise B, değilse A tanımıyla koşar (ana model ön kayıt commit'iyle seçer)",
    "es_saglam_min": 5,
    "n_min": 30, "anlamli": 0.05, "bootstrap": 2000, "tohum": 27,
    "karar": "ANA: iki hücre (giriş 2021, 2022) birleşik SAĞLAM-eşli fark; ay kümeli bootstrap (fi_olcut_hucre, 2000, tohum 27) %95 alt uç > 0 VE "
             "n >= 30 olan hiçbir hücrenin %95 üst ucu < 0 değil -> 'AÇIK VERİDE ADAY'; değilse birleşik üst uç < 0,05 -> TUTMADI; öteki -> "
             "ÖLÇÜLEMEDİ. Hücre farkı z >= 1,96 ise 'dönemsel' notu",
    "dur": "SAĞLAM ölçülebilir olay (iki yıl toplam) < 30 -> ölçüm KOŞULMAZ, 'ölçülemez; şu veri gerekir'",
}


class DtHata(RuntimeError):
    """DIP_TEMEL durdurucu hata."""


def dt_esik_sha() -> str:
    return hashlib.sha256(json.dumps(DT_ESIK, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _dt_log_kur() -> None:
    if dtlog.handlers:
        return
    os.makedirs(DT_YOL["kasa"], exist_ok=True)
    fm = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%H:%M:%S")
    for h in (logging.StreamHandler(), logging.FileHandler(os.path.join(DT_YOL["kasa"], "dip_temel.log"), encoding="utf-8")):
        h.setFormatter(fm); dtlog.addHandler(h)
    dtlog.setLevel(logging.INFO); dtlog.propagate = False


# ---------------------------------------------------------------- 1) VERİ (kasa kesiği)
def dt_fiyat() -> Dict[str, pd.DataFrame]:
    """V_ABD (BOFA_IZI.dp_pkl_fiyat, evren dışı fonlar çıkarılmış) -> HEMEN 2022-12-31'de kesilir; en az 20 bar."""
    import BOFA_IZI as BI  # noqa: WPS433 (okuyucu; değiştirilmez)
    V0, _ = BI.dp_pkl_fiyat(DT_YOL["v_abd"], "ABD")
    V = {}
    for s, d in V0.items():
        d = d[d.index <= DT_KASA]
        if len(d) >= 20:
            V[s] = d
    del V0
    en_gec = max(d.index.max() for d in V.values())
    assert en_gec <= DT_KASA, f"KASA İHLALİ: okunan en geç fiyat {en_gec}"
    dtlog.info("V_ABD kesildi: %d hisse, en geç fiyat %s", len(V), en_gec.date())
    return V


def dt_secfs_klasor() -> str:
    """Yalnız fs_2021q*, fs_2022q* + company_tickers.json içeren geçici klasör (sembolik bağlantı); 2023+ özütleri okunmaz."""
    k = os.path.join(DT_YOL["is"], "secfs_acik")
    if os.path.isdir(k):
        shutil.rmtree(k)
    os.makedirs(k)
    adlar = sorted(glob.glob(os.path.join(DT_YOL["secfs"], "fs_2021q*.csv.gz")) + glob.glob(os.path.join(DT_YOL["secfs"], "fs_2022q*.csv.gz")))
    if len(adlar) != 8:
        raise DtHata(f"secfs 2021-2022 özütleri eksik ({len(adlar)}/8): {DT_YOL['secfs']}")
    for f in adlar + [os.path.join(DT_YOL["secfs"], "company_tickers.json")]:
        os.symlink(os.path.abspath(f), os.path.join(k, os.path.basename(f)))
    return k


def dt_temel() -> pd.DataFrame:
    """FON_IZI.fi_k31_finansal (2021-2022 özütleri) + T2 / T3 bileşenleri (NaN = hesaplanamıyor)."""
    import FON_IZI as FI  # noqa: WPS433
    F = FI.fi_k31_finansal(dict(FI.FI_K31, klasor=dt_secfs_klasor()))
    assert F.filed.max() <= DT_KASA, f"KASA İHLALİ: bildirim {F.filed.max()}"
    E = DT_ESIK
    ocf, pist, py = F.ocf_ceyrek.astype(float), F.pist.astype(float), F.pay_yil.astype(float)
    t2 = np.where(ocf.notna() & (ocf >= 0), 1.0, np.where(ocf.notna() & pist.notna() & np.isfinite(pist), (pist >= E["pist_min"]).astype(float), np.nan))
    r = 1 + py; k = r.round(); bol = (k >= 2) & ((r / k - 1).abs() <= E["bolunme_tol"])
    t3 = np.where(py.notna(), ((py <= E["pay_yil_max"]) | bol).astype(float), np.nan)
    F = F.assign(T2=t2, T3=t3).sort_values(["sembol", "filed"]).reset_index(drop=True)
    dtlog.info("SEC temel: %d bildirim, %d sembol, en geç filed %s", len(F), F.sembol.nunique(), F.filed.max().date())
    return F


def dt_temel_dizin(F: pd.DataFrame) -> Dict[str, Dict[str, Tuple[np.ndarray, np.ndarray]]]:
    """sembol -> bileşen -> (filed dizisi, değer dizisi) yalnız hesaplı (NaN olmayan) satırlar."""
    D: Dict[str, Dict[str, Tuple[np.ndarray, np.ndarray]]] = {}
    for s, g in F.groupby("sembol"):
        D[s] = {}
        for b in ("T2", "T3"):
            h = g[g[b].notna()]
            D[s][b] = (h.filed.to_numpy("datetime64[ns]"), h[b].to_numpy(float))
    return D


def dt_bilesen(D: Dict[str, Any], s: str, t: pd.Timestamp) -> Tuple[float, float, float]:
    """(T1, T2, T3) kurulum günü t için: filed < t, en çok bilgi_max_gun önce. T1 her zaman NaN (gelir verisi yok)."""
    g = D.get(s); out = [np.nan, np.nan, np.nan]
    if g is None:
        return tuple(out)  # type: ignore[return-value]
    t64 = np.datetime64(pd.Timestamp(t)); alt = t64 - np.timedelta64(int(DT_ESIK["bilgi_max_gun"]), "D")
    for k, b in ((1, "T2"), (2, "T3")):
        f, v = g[b]; i = int(np.searchsorted(f, t64, side="left")) - 1   # filed < t (aynı gün hariç)
        if i >= 0 and f[i] >= alt:
            out[k] = float(v[i])
    return tuple(out)  # type: ignore[return-value]


def dt_sinif(t1: float, t2: float, t3: float, varyant: str) -> str:
    b = [t1, t2, t3] if varyant == "A" else [t2, t3]
    hes = [x for x in b if np.isfinite(x)]
    if not hes:
        return "VERI_YOK"
    if any(x == 0 for x in hes):
        return "ZAYIF"
    if len(hes) == len(b):
        return "SAGLAM"
    return "EKSIK"


# ---------------------------------------------------------------- 2) OLAYLAR + PANEL
def dt_olaylar(V: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    import BOFA_IZI as BI  # noqa: WPS433
    X, _ = BI.dp_kurulum_tum(V, "ABD")
    g = pd.to_datetime(X.giris)
    X = X[(g >= "2021-01-01") & (g <= "2022-12-31")].reset_index(drop=True)
    X["yil"] = pd.to_datetime(X.giris).dt.year.astype(str)
    # K3 bilgi: kurulum günü ya da giriş günü barı geçersiz (V <= 0 ya da H <= L) mi (tanım Ç173 ile aynı kalır; yalnız sayılır)
    gec = []
    for r in X.itertuples():
        d = V[r.sembol]; b1, b2 = d.loc[pd.Timestamp(r.kurulum_gunu)], d.loc[pd.Timestamp(r.giris)]
        gec.append(bool(b1.Volume <= 0 or b1.High <= b1.Low or b2.Volume <= 0 or b2.High <= b2.Low))
    X["bar_gecersiz"] = gec
    dtlog.info("dip olayı (giriş 2021-2022): %d, hisse %d", len(X), X.sembol.nunique())
    return X


def dt_panel(V: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    import FON_IZI as FI  # noqa: WPS433
    Vp = {s: d[d.index >= DT_ESIK["panel_bas"]] for s, d in V.items()}
    Vp = {s: d for s, d in Vp.items() if len(d) >= 20}
    P = FI.fi_olcut_panel(Vp)
    assert P["tarih"].max() <= DT_KASA, "KASA İHLALİ: panel takvimi"
    return P


def dt_sinifla(X: pd.DataFrame, P: Dict[str, Any], D: Dict[str, Any], varyant: str) -> pd.DataFrame:
    """Olay sınıfı + eş hücresindeki eşlerin sınıfı (aynı kesim: filed < kurulum günü). r60 OKUNMAZ (yalnız ok maskesi)."""
    ti = {t: i for i, t in enumerate(P["tarih"])}; S = P["sembol"]
    sat = []
    for r in X.itertuples():
        t1, t2, t3 = dt_bilesen(D, r.sembol, r.kurulum_gunu)
        d = ti.get(pd.Timestamp(r.giris)); j = P["kol"].get(r.sembol)
        olc = bool(d is not None and j is not None and P["ok"][d, j] and P["H"][d, j] >= 0)
        es_n = es_s = 0; es_idx: List[int] = []; es_sinif: List[str] = []
        if olc:
            m = (P["H"][d] == P["H"][d, j]) & P["ok"][d]; m[j] = False
            es_idx = list(np.flatnonzero(m)); es_n = len(es_idx)
            es_sinif = [dt_sinif(*dt_bilesen(D, S[k], r.kurulum_gunu), varyant) for k in es_idx]
            es_s = sum(x == "SAGLAM" for x in es_sinif)
        sat.append({"T1": t1, "T2": t2, "T3": t3, "sinif": dt_sinif(t1, t2, t3, varyant), "olculur": olc, "d": d, "j": j,
                    "es_n": es_n, "es_saglam": es_s, "es_idx": es_idx, "es_sinif": es_sinif})
    return pd.concat([X.reset_index(drop=True), pd.DataFrame(sat)], axis=1)


# ---------------------------------------------------------------- 3) SAYIM (getiri okunmaz)
def dt_say(varyantlar: Tuple[str, ...] = ("A", "B")) -> Dict[str, Any]:
    _dt_log_kur()
    V = dt_fiyat(); F = dt_temel(); D = dt_temel_dizin(F); X = dt_olaylar(V); P = dt_panel(V)
    out: Dict[str, Any] = {"surum": DT_SURUM, "esik_sha256": dt_esik_sha(), "kasa_en_gec_fiyat": str(max(d.index.max() for d in V.values()).date()),
                           "sec_en_gec_filed": str(F.filed.max().date()), "olay": int(len(X)), "hisse": int(X.sembol.nunique()),
                           "bar_gecersiz": int(X.bar_gecersiz.sum()), "varyant": {}}
    for v in varyantlar:
        Y = dt_sinifla(X, P, D, v); tab = {}
        for y in ("2021", "2022", "toplam"):
            Z = Y if y == "toplam" else Y[Y.yil == y]
            Zo = Z[Z.olculur]
            tab[y] = {"olay": int(len(Z)), "hisse": int(Z.sembol.nunique()), "olculebilir": int(len(Zo)),
                      "sinif": {k: int(n) for k, n in Z.sinif.value_counts().items()},
                      "sinif_olculebilir": {k: int(n) for k, n in Zo.sinif.value_counts().items()},
                      "T": {b: {"sag": int((Z[b] == 1).sum()), "sagmaz": int((Z[b] == 0).sum()), "yok": int(Z[b].isna().sum())} for b in ("T1", "T2", "T3")},
                      "es_n_ortanca": float(Zo.es_n.median()) if len(Zo) else None,
                      "es_saglam_ortanca": float(Zo.es_saglam.median()) if len(Zo) else None,
                      "saglam_olay_es_saglam_ortanca": float(Zo[Zo.sinif == "SAGLAM"].es_saglam.median()) if (Zo.sinif == "SAGLAM").any() else None,
                      "saglam_olay_es_saglam_lt5": int(((Zo.sinif == "SAGLAM") & (Zo.es_saglam < DT_ESIK["es_saglam_min"])).sum())}
        out["varyant"][v] = tab
    os.makedirs(os.path.dirname(DT_YOL["sayim"]), exist_ok=True)
    json.dump(out, open(DT_YOL["sayim"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dtlog.info("sayım yazıldı: %s", DT_YOL["sayim"])
    return out


# ---------------------------------------------------------------- 4) ÖLÇÜM
def _dt_varyant() -> str:
    y = os.path.join(DT_YOL["isaret"], "dt_kos")
    if not os.path.exists(y):
        raise DtHata(f"işaret dosyası yok: {y} (ana model ön kaydı commit edince oluşturur)")
    ilk = (open(y, encoding="utf-8").read().strip().splitlines() or [""])[0].strip().upper()
    return "B" if ilk == "VARYANT=B" else "A"


def _dt_onkayit_dogrula() -> str:
    """Ön kayıt git'te (commit'li) ve içindeki eşik mührü DT_ESIK ile aynı olmalı."""
    yol = DT_YOL["onkayit"]
    r = subprocess.run(["git", "-C", KOK_DT, "log", "-1", "--format=%H %cI", "--", os.path.relpath(yol, KOK_DT)], capture_output=True, text=True)
    if not r.stdout.strip():
        raise DtHata("ön kayıt git'e işlenmemiş: ölçüm başlamaz")
    metin = open(yol, encoding="utf-8").read()
    if dt_esik_sha() not in metin:
        raise DtHata("DT_ESIK mührü ön kayıttakiyle aynı değil: eşik ön kayıttan sonra değişmiş")
    return r.stdout.strip()


def dt_olc(Y: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """Ölçülebilir olaylar: r60, standart eşli fark (fi_olcut_olay) + SAĞLAM-eşli fark (eşi < 5 ise bütün eşler)."""
    import FON_IZI as FI  # noqa: WPS433
    Z = Y[Y.olculur].reset_index(drop=True)
    W = FI.fi_olcut_olay(P, Z[["sembol", "giris"]])
    Z["r60"], Z["esli_r60"], Z["sira"], Z["fark"], Z["_esler"] = W.r60, W.esli_r60, W.sira, W.fark, W._esler
    R = P["R"]; a_es, a_r, a_sira, a_tur, a_n = [], [], [], [], []
    for r in Z.itertuples():
        idx = np.array(r.es_idx, int); sn = np.array(r.es_sinif)
        sec = idx[sn == "SAGLAM"] if (sn == "SAGLAM").sum() >= DT_ESIK["es_saglam_min"] else idx
        tur = "saglam" if (sn == "SAGLAM").sum() >= DT_ESIK["es_saglam_min"] else "butun"
        e = R[r.d, sec] if len(sec) else np.array([])
        x = r.r60
        if len(e) < 3 or not np.isfinite(x):
            a_es.append(None); a_r.append(np.nan); a_sira.append(np.nan)
        else:
            a_es.append(e); a_r.append(float(e.mean())); a_sira.append(float(((e < x).sum() + 0.5 * (e == x).sum()) / len(e)))
        a_tur.append(tur); a_n.append(int(len(sec)))
    Z["s_esli_r60"], Z["s_sira"], Z["s_es_tur"], Z["s_es_n"], Z["_s_esler"] = a_r, a_sira, a_tur, a_n, a_es
    Z["s_fark"] = Z.r60 - Z.s_esli_r60
    # kasa: her ölçülen olayın çıkış günü (d+59) <= 2022-12-30
    cik = [P["tarih"][int(d) + 59] for d in Z.d]
    assert max(cik) <= pd.Timestamp("2022-12-30"), f"KASA İHLALİ: çıkış {max(cik)}"
    Z["cikis"] = cik
    return Z


def _dt_hucre(Z: pd.DataFrame, fark: str, r_es: str, sira: str, esler: str) -> Dict[str, Any]:
    import FON_IZI as FI  # noqa: WPS433
    W = Z.dropna(subset=[fark])
    if not len(W):
        return {"n": 0}
    X = pd.DataFrame({"giris": W.giris, "r60": W.r60, "esli_r60": W[r_es], "sira": W[sira], "fark": W[fark], "_esler": W[esler]})
    H = dict(FI.fi_olcut_hucre(X, dict(FI.FI_OLCUT, bootstrap=DT_ESIK["bootstrap"], tohum=DT_ESIK["tohum"])))
    H["medyan_r60"] = float(W.r60.median()); H["hisse"] = int(W.sembol.nunique())
    return H


def _dt_bilgi(Z: pd.DataFrame) -> Dict[str, Any]:
    W = Z.dropna(subset=["fark"])
    if not len(W):
        return {"n": 0}
    return {"n": int(len(W)), "ort_fark": float(W.fark.mean()), "medyan_fark": float(W.fark.median()), "r60_ort": float(W.r60.mean()),
            "r60_medyan": float(W.r60.median()), "es_ust_pay": float((W.r60 > W.esli_r60).mean()), "p_r60_50": float((W.r60 >= 0.5).mean()),
            "p_r60_m30": float((W.r60 <= -0.3).mean())}


def dt_karar(C: Dict[str, Dict[str, Any]], B: Dict[str, Any]) -> Dict[str, Any]:
    E = DT_ESIK; ters = [h for h, o in C.items() if o.get("n", 0) >= E["n_min"] and o.get("ust95", 0) < 0]
    if B.get("n", 0) and B["alt95"] > 0 and not ters:
        k = "AÇIK VERİDE ADAY"
    elif B.get("n", 0) and B["ust95"] < E["anlamli"]:
        k = "TUTMADI"
    else:
        k = "ÖLÇÜLEMEDİ"
    # dönemsel not: en yüksek / en düşük hücre farkı z (se = (üst - alt) / 3,92)
    h = [(a, o) for a, o in C.items() if o.get("n", 0) >= 2]
    z = None
    if len(h) == 2:
        (a1, o1), (a2, o2) = h
        se = np.hypot((o1["ust95"] - o1["alt95"]) / 3.92, (o2["ust95"] - o2["alt95"]) / 3.92)
        z = float(abs(o1["ort_fark"] - o2["ort_fark"]) / se) if se > 0 else None
    return {"karar": k, "anlamli_ters_hucre": ters, "z_hucre_farki": z, "donemsel": bool(z is not None and z >= 1.96)}


def dt_oz_denetim(Z: pd.DataFrame, V: Dict[str, pd.DataFrame], tohum: int = 5) -> List[Dict[str, Any]]:
    """5 rastgele olay: r60 ham seriden (birleşik takvim, açılış -> 60. gün kapanışı, 5 gün ileri taşıma) ve T2 / T3 k31_fin.pkl'den (ayrı kaynak)."""
    takvim = pd.DatetimeIndex(sorted(set().union(*[d.index for d in V.values()])))
    takvim = takvim[takvim >= DT_ESIK["panel_bas"]]
    try:
        K = pickle.load(open("/tmp/veri2/k31_fin.pkl", "rb")); K = K[K.filed <= DT_KASA]
    except (OSError, EOFError, pickle.UnpicklingError) as ex:
        dtlog.warning("öz denetim: k31_fin.pkl yok (%s)", ex); K = None
    W = Z.dropna(subset=["fark"]); sec = W.sample(min(5, len(W)), random_state=tohum); out = []
    for r in sec.itertuples():
        d = V[r.sembol]; g = pd.Timestamp(r.giris); i = takvim.get_loc(g); c_t = takvim[i + 59]
        o = float(d.Open.loc[g]); cc = d.Close[(d.index <= c_t) & (d.index > c_t - pd.Timedelta(days=8))]
        r60 = float(cc.iloc[-1] / o - 1) if len(cc) else np.nan
        t2 = t3 = np.nan
        if K is not None:
            k = K[(K.sembol == r.sembol) & (K.filed < pd.Timestamp(r.kurulum_gunu)) & (K.filed >= pd.Timestamp(r.kurulum_gunu) - pd.Timedelta(days=450))]
            k2 = k[k.ocf_ceyrek.notna()]; k3 = k[k.pay_yil.notna()]
            if len(k2):
                q = k2.iloc[-1]; t2 = 1.0 if q.ocf_ceyrek >= 0 else (float(q.pist >= 4) if np.isfinite(q.pist) else np.nan)
            if len(k3):
                p = float(k3.iloc[-1].pay_yil); rr = 1 + p; kk = round(rr)
                t3 = float(p <= 0.10 or (kk >= 2 and abs(rr / kk - 1) <= 0.03))
        out.append({"sembol": r.sembol, "giris": str(g.date()), "sinif": r.sinif, "r60_panel": float(r.r60), "r60_ham": r60,
                    "r60_esit": bool(abs(r60 - r.r60) < 1e-9), "T2": r.T2, "T2_k31": t2, "T3": r.T3, "T3_k31": t3,
                    "T_esit": bool((np.isnan(t2) and np.isnan(r.T2) or t2 == r.T2) and (np.isnan(t3) and np.isnan(r.T3) or t3 == r.T3))})
    return out


def dt_kos() -> Dict[str, Any]:
    import IZ_KARNE  # noqa: WPS433
    import BOFA_IZI as BI  # noqa: WPS433
    _dt_log_kur()
    IZ_KARNE.ik_kontrol_kapisi(DT_YOL["onkayit"])
    git = _dt_onkayit_dogrula(); varyant = _dt_varyant()
    dtlog.info("kontrol kapısı geçti; ön kayıt %s; varyant %s", git, varyant)
    V = dt_fiyat(); F = dt_temel(); D = dt_temel_dizin(F); X = dt_olaylar(V); P = dt_panel(V)
    Y = dt_sinifla(X, P, D, varyant)
    n_s = int(((Y.sinif == "SAGLAM") & Y.olculur).sum())
    S: Dict[str, Any] = {"surum": DT_SURUM, "esik_sha256": dt_esik_sha(), "onkayit_git": git, "varyant": varyant,
                         "kasa_en_gec_fiyat": str(max(d.index.max() for d in V.values()).date()), "sec_en_gec_filed": str(F.filed.max().date()),
                         "n_saglam_olculebilir": n_s}
    if n_s < DT_ESIK["n_min"]:
        S["karar"] = {"karar": "ÖLÇÜLEMEZ (DUR ŞARTI)", "neden": f"SAĞLAM ölçülebilir dip olayı {n_s} < {DT_ESIK['n_min']}"}
        json.dump(S, open(DT_YOL["sonuc"], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
        dt_rapor(S); return S
    Z = dt_olc(Y, P)
    S["kasa_en_gec_cikis"] = str(max(Z.cikis).date())
    C = {}
    for y in DT_ESIK["giris_yil"]:
        C[y] = _dt_hucre(Z[(Z.sinif == "SAGLAM") & (Z.yil == y)], "s_fark", "s_esli_r60", "s_sira", "_s_esler")
    Bl = _dt_hucre(Z[Z.sinif == "SAGLAM"], "s_fark", "s_esli_r60", "s_sira", "_s_esler")
    S["ana"] = {"hucre": C, "birlesik": Bl, "es_tur": {k: int(n) for k, n in Z[Z.sinif == "SAGLAM"].s_es_tur.value_counts().items()}}
    S["karar"] = dt_karar(C, Bl)
    Zs, Zz = Z[(Z.sinif == "SAGLAM")].dropna(subset=["fark"]), Z[(Z.sinif == "ZAYIF")].dropna(subset=["fark"])
    ay = lambda q: pd.to_datetime(q.giris).dt.to_period("M").astype(str).to_numpy()  # noqa: E731
    S["ikinci"] = BI.dp_fark_boot(Zs.fark.to_numpy(float), ay(Zs), Zz.fark.to_numpy(float), ay(Zz), DT_ESIK["bootstrap"], DT_ESIK["tohum"])
    S["bilgi"] = {}
    for k in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK"):
        S["bilgi"][k] = {"toplam": _dt_bilgi(Z[Z.sinif == k]), **{y: _dt_bilgi(Z[(Z.sinif == k) & (Z.yil == y)]) for y in DT_ESIK["giris_yil"]}}
        S["bilgi"][k]["hucre_std"] = _dt_hucre(Z[Z.sinif == k], "fark", "esli_r60", "sira", "_esler") if (Z.sinif == k).sum() else {"n": 0}
    S["bilgi"]["T"] = {}
    for b in ("T1", "T2", "T3"):
        S["bilgi"]["T"][b] = {str(v): _dt_bilgi(Z[Z[b] == v]) for v in (1.0, 0.0)}
        S["bilgi"]["T"][b]["yok"] = _dt_bilgi(Z[Z[b].isna()])
    S["oz_denetim"] = dt_oz_denetim(Z, V)
    os.makedirs(DT_YOL["kasa"], exist_ok=True)
    Z.drop(columns=["es_idx", "es_sinif"]).to_pickle(os.path.join(DT_YOL["kasa"], "dt_satir.pkl"))
    json.dump(S, open(DT_YOL["sonuc"], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    dtlog.info("sonuç: %s | KARAR %s", DT_YOL["sonuc"], S["karar"]["karar"])
    dt_rapor(S)
    return S


# ---------------------------------------------------------------- 5) RAPOR
def _p(x: Any, n: int = 1) -> str:
    try:
        return "—" if x is None or not np.isfinite(float(x)) else f"{100 * float(x):+.{n}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def dt_rapor(S: Dict[str, Any]) -> str:
    sat = [f"# DİP KURULUMU + SAĞLAM TEMEL — RAPOR (açık veri <= 2022-12-31)", "", f"{S['surum']}. Varyant {S['varyant']}. Ön kayıt {S.get('onkayit_git')}.",
           f"Eşik mührü {S['esik_sha256']}.", "", f"## KARAR: {S['karar']['karar']}", ""]
    if "ana" not in S:
        sat += [f"- {S['karar'].get('neden')}", ""]
    else:
        sat += ["## ANA: SAĞLAM dip − SAĞLAM eşler (puan, %)", "", "| hücre | n | hisse | r60 ort | r60 ortanca | eş ort | fark | %95 GA | sıra |",
                "|---|---|---|---|---|---|---|---|---|"]
        for ad, o in list(S["ana"]["hucre"].items()) + [("BİRLEŞİK", S["ana"]["birlesik"])]:
            if not o.get("n"):
                sat.append(f"| {ad} | 0 | | | | | | | |"); continue
            sat.append(f"| {ad} | {o['n']} | {o['hisse']} | {_p(o['ort_r60'])} | {_p(o['medyan_r60'])} | {_p(o['ort_esli'])} | {_p(o['ort_fark'])} | "
                       f"[{_p(o['alt95'])}, {_p(o['ust95'])}] | {o['sira']:.3f} |")
        k = S["karar"]
        sat += ["", f"- eş türü: {S['ana']['es_tur']} (saglam = >= 5 SAĞLAM eş; butun = bütün hücre eşleri)",
                f"- anlamlı ters hücre: {k['anlamli_ters_hucre'] or 'yok'}; hücre farkı z = {k['z_hucre_farki']}; dönemsel: {k['donemsel']}", ""]
        i = S["ikinci"]
        sat += ["## İKİNCİ: SAĞLAM dip − ZAYIF dip (standart eşli fark farkı)", "",
                f"- fark {_p(i.get('fark'))} puan, %95 GA [{_p(i.get('alt95'))}, {_p(i.get('ust95'))}] (n {i.get('n1')} / {i.get('n2')})", "",
                "## BİLGİ (standart eşli fark, bütün eşler)", "", "| sınıf | dönem | n | ort fark | ortanca fark | r60 ort | r60 ortanca | eşten iyi | r60>=+%50 | r60<=-%30 |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for c in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK"):
            for y in ("toplam", "2021", "2022"):
                o = S["bilgi"][c][y]
                if o.get("n"):
                    sat.append(f"| {c} | {y} | {o['n']} | {_p(o['ort_fark'])} | {_p(o['medyan_fark'])} | {_p(o['r60_ort'])} | {_p(o['r60_medyan'])} | "
                               f"{_p(o['es_ust_pay'], 0)} | {_p(o['p_r60_50'], 0)} | {_p(o['p_r60_m30'], 0)} |")
        sat += ["", "Sınıf standart hücreleri (%95 GA): " + "; ".join(
            f"{c} n {S['bilgi'][c]['hucre_std'].get('n')} fark {_p(S['bilgi'][c]['hucre_std'].get('ort_fark'))} "
            f"[{_p(S['bilgi'][c]['hucre_std'].get('alt95'))}, {_p(S['bilgi'][c]['hucre_std'].get('ust95'))}]" for c in ("SAGLAM", "ZAYIF")), "",
                "T bileşenleri (sağlıyor / sağlamıyor / yok: n, ortalama eşli fark): " + "; ".join(
            f"{b}: " + ", ".join(f"{e} n {S['bilgi']['T'][b][e].get('n', 0)} {_p(S['bilgi']['T'][b][e].get('ort_fark'))}" for e in ("1.0", "0.0", "yok"))
            for b in ("T1", "T2", "T3")), "", "## ÖZ DENETİM (5 rastgele olay; r60 ham seriden, T2 / T3 k31_fin.pkl'den)", "",
                "| sembol | giriş | sınıf | r60 panel | r60 ham | eşit | T2 / k31 | T3 / k31 | T eşit |", "|---|---|---|---|---|---|---|---|---|"]
        for o in S["oz_denetim"]:
            sat.append(f"| {o['sembol']} | {o['giris']} | {o['sinif']} | {_p(o['r60_panel'], 2)} | {_p(o['r60_ham'], 2)} | {o['r60_esit']} | "
                       f"{o['T2']} / {o['T2_k31']} | {o['T3']} / {o['T3_k31']} | {o['T_esit']} |")
    sat += ["", "## KASA DENETİMİ", "", f"- okunan en geç fiyat: {S['kasa_en_gec_fiyat']}; en geç SEC bildirimi: {S['sec_en_gec_filed']}; "
            f"en geç ölçüm çıkışı: {S.get('kasa_en_gec_cikis', '—')} (assert <= 2022-12-30)", "",
            "## SINIRLAR", "", "- Yaşayan evren (V_ABD, bugün işlem görenler): batan dip hisseleri yok; iki sınıf yukarı yanlı, ZAYIF daha çok.",
            "- T1 (gelir) SEC özütlerinde yok: varyant A'da SAĞLAM sınıfı boş; varyant B gelir şartsızdır.",
            "- Yalnız ABD, giriş 2021-2022, 60 gün; 2023+ kapalı.", "",
            "## KONTROL LİSTESİ", "", "Ön kayıttaki K1-K14 tablosu (DIP_TEMEL_ON_KAYIT.md) geçerli; kapı kos başında geçti.", ""]
    open(DT_YOL["rapor"], "w", encoding="utf-8").write("\n".join(sat))
    return DT_YOL["rapor"]


# ================================================================ YÖNTEM 2 (Ç304'ün 2. yöntemi; 2 Aralık 2026)
# Kusur (sonuç değil): 1. yöntemde gelir verisi yoktu (T1 hesaplanamadı) ve SEC özütleri yalnız 2021-2022'yi kapsıyordu (tek yıl ölçüldü).
# Yöntem 2: SEC XBRL companyfacts API'sinden (data.sec.gov; e-posta YOK, genel istemci adı) gelir + nakit + faaliyet nakit akışı + pay sayısı,
# bütün yıllar, YALNIZ filed <= 2022-12-31; giriş 2016-2022, hücreler 2016-2019 / 2020-2022. Komutlar: indir, say2, kos2 (sha2).
DT2_SURUM = "DIP_TEMEL v2.0 (2026-12-02): yöntem 2 — gelir dahil (SEC XBRL companyfacts), giriş 2016-2022, kasa <= 2022-12-31"
DT2_YOL: Dict[str, str] = {
    "kasa": os.environ.get("DT2_KASA_HAM", "/root/.kasa/ham/sec_temel"),
    "satir_kasa": DT_YOL["kasa"],
    "is": os.path.join(DT_YOL["is"], "y2"),
    "tickers": os.environ.get("DT2_TICKERS", "/tmp/iv/secfs/company_tickers.json"),
    "onkayit": os.path.join(DT_KLASOR, "DIP_TEMEL2_ON_KAYIT.md"),
    "sayim": os.path.join(DT_KLASOR, "dt2_sayim.json"),
    "sonuc": os.path.join(DT_KLASOR, "dip_temel2.json"),
    "rapor": os.path.join(DT_KLASOR, "DIP_TEMEL2_RAPOR.md"),
    "isaret": DT_YOL["isaret"],
}

DT2_GELIR = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax",
             "SalesRevenueNet", "SalesRevenueGoodsNet"]
DT2_ETIKET: Dict[str, List[str]] = {
    "us-gaap": DT2_GELIR + ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
                            "CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
                            "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"],
    "dei": ["EntityCommonStockSharesOutstanding"],
}

# ---------------------------------------------------------------- ÖN KAYITLI TANIM VE EŞİKLER (yöntem 2; sha256 ön kayıtta; sonuçtan sonra değişmez)
DT2_ESIK: Dict[str, Any] = {
    "kasa": "2022-12-31",
    "yontem": "2 (1. yöntem Ç304: yalnız 2022, gelirsiz). Gerekçe: veri eksikliği (gelir yok, tek yıl); sonuç değil",
    "kaynak": "data.sec.gov/api/xbrl/companyfacts/CIK##########.json; User-Agent 'col-yolu-arastirma/1.0'; e-posta / kişisel bilgi yok; "
              "<= 8 istek/sn; her olgu filed <= 2022-12-31 süzgecinden geçer, sonrası diske yazılmaz",
    "etiket": DT2_ETIKET,
    "dip": "BOFA_IZI.DP_ESIK['kurulum'] AYNEN (dp_kurulum_tum, pazar 'ABD'); fiyat V_ABD eksi evren dışı 7 fon (dp_pkl_fiyat), 2022-12-31'de kesik",
    "giris": ["2016-01-01", "2022-12-31"], "hucre": {"2016-2019": ["2016-01-01", "2019-12-31"], "2020-2022": ["2020-01-01", "2022-12-31"]},
    "panel_bas": "2015-03-01",
    "T1": "GELİR ARTIYOR: yıllık gelir olguları (form 10-K, 10-K/A, 20-F, 40-F; süre 350-380 gün), filed < kurulum günü. Son yıl = bu olgular "
          "içinde en geç dönem sonu (end); o dönem sonunu taşıyan en geç bildirim kurulumdan en çok 450 gün önce olmalı (yoksa 'yok'). Önceki yıl = "
          "end'i son yılın end'inden 330-400 gün önce olan olgu. Her yıl için öncelik sırasındaki ilk dolu etiket (aynı etiket+dönemde en geç "
          "filed değer). Şirket başına tek para birimi (USD varsa USD, yoksa en sık birim). T1 = 1: son > 0 ve önceki var ve son > önceki; "
          "T1 = 0: son <= 0 YA DA (önceki var ve son <= önceki); öteki 'yok'. İki yılda farklı etiket kabul, sayısı yazılır",
    "T1_form": ["10-K", "10-K/A", "20-F", "40-F"], "T1_sure": [350, 380], "T1_onceki": [330, 400],
    "T2": "NAKİT YETER: Ç304 ile AYNI (FON_IZI.fi_k31_finansal 'ocf_ceyrek' >= 0 YA DA 'pist' >= 4), yeni indirilen tablodan bütün yıllar "
          "(companyfacts -> fs biçimi: adsh = accn, ddate = end, qtrs = round(süre gün / 91,25), anlık olgu qtrs 0). Bir bildirimde "
          "NetCashProvidedByUsedInOperatingActivities yoksa ...ContinuingOperations onun yerine",
    "T3": "SEYRELME YOK: Ç304 ile AYNI (fi_k31 'pay_yil' <= +%10 YA DA bölünme ±%3); pay girdisi CommonStockSharesOutstanding + "
          "WeightedAverageNumberOfSharesOutstandingBasic (qtrs 1); dei EntityCommonStockSharesOutstanding indirilir ama T3'e ALINMAZ "
          "(kapak sayfası pay sayısı geç ddate ile bilanço kalemini eziyor; Ç304 özütlerinde yoktu; tutarlılık denetimi dei dahil %82,4, hariç %92,2)",
    "pist_min": 4.0, "pay_yil_max": 0.10, "bolunme_tol": 0.03, "bilgi_max_gun": 450,
    "sinif": "SAĞLAM = T1, T2, T3 üçü hesaplı ve sağlanıyor; ZAYIF = hesaplanan en az biri sağlanmıyor; EKSİK = sağlanmayan yok, en az biri "
             "hesaplanamıyor; VERİ YOK = üçü de yok. Eşlerin sınıfı aynı kesimle (filed < olayın kurulum günü)",
    "es_saglam_min": 5,
    "n_min": 30, "anlamli": 0.05, "bootstrap": 2000, "tohum": 27,
    "karar": "ANA: iki hücre (2016-2019, 2020-2022) birleşik SAĞLAM-eşli fark; ay kümeli bootstrap (fi_olcut_hucre, 2000, tohum 27) %95 alt uç "
             "> 0 VE n >= 30 olan hiçbir hücrenin %95 üst ucu < 0 değil -> 'AÇIK VERİDE ADAY' (z >= 1,96 ise 'DÖNEMSEL'); değilse birleşik üst uç "
             "< 0,05 -> TUTMADI; öteki -> ÖLÇÜLEMEDİ",
    "ikinci": "SAĞLAM dip - ZAYIF dip, standart eşli fark farkı (BOFA_IZI.dp_fark_boot, 2000, tohum 27), hücre hücre ve birleşik",
    "dur": "SAĞLAM ölçülebilir dip olayı toplam < 30 -> ölçüm KOŞULMAZ",
}


def dt2_esik_sha() -> str:
    return hashlib.sha256(json.dumps(DT2_ESIK, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- Y2-1) İNDİRME (ön planda; kaldığı yerden sürer)
def dt2_cik_esle() -> Tuple[Dict[str, int], List[str], List[str]]:
    """V_ABD sembolleri -> CIK (company_tickers.json, ticker '.' -> '-'). Döner: eşleme, evren, eşleşmeyenler."""
    tk = json.load(open(DT2_YOL["tickers"], encoding="utf-8"))
    m: Dict[str, int] = {}
    for v in tk.values():
        m.setdefault(str(v["ticker"]).upper().replace(".", "-"), int(v["cik_str"]))
    V = pickle.load(open(DT_YOL["v_abd"], "rb"))
    evren = sorted(V); del V
    es = {s: m[s] for s in evren if s in m}
    return es, evren, [s for s in evren if s not in m]


def _dt2_ayristir(J: Dict[str, Any], cik: int) -> List[Dict[str, Any]]:
    """companyfacts yanıtı -> satırlar; KASA: yalnız filed <= 2022-12-31."""
    sat: List[Dict[str, Any]] = []
    fa = J.get("facts", {}) or {}
    for tax, etiketler in DT2_ETIKET.items():
        T = fa.get(tax, {}) or {}
        for e in etiketler:
            for birim, liste in ((T.get(e) or {}).get("units") or {}).items():
                for f in liste:
                    fl = f.get("filed")
                    if not fl or fl > DT2_ESIK["kasa"]:
                        continue
                    sat.append({"cik": cik, "tax": tax, "etiket": e, "birim": birim, "start": f.get("start"), "end": f.get("end"),
                                "val": f.get("val"), "fy": f.get("fy"), "fp": f.get("fp"), "form": f.get("form"), "filed": fl, "accn": f.get("accn")})
    return sat


def dt2_indir(is_parcacigi: int = 4, hiz: float = 8.0) -> Dict[str, Any]:
    """Şirket başına companyfacts; ilerleme dosyası + parça dosyaları (kesilirse kaldığı yerden). Art arda 20 hata -> DUR."""
    import threading
    import time
    import requests
    from concurrent.futures import ThreadPoolExecutor
    _dt_log_kur()
    parca = os.path.join(DT2_YOL["kasa"], "parca"); os.makedirs(parca, exist_ok=True)
    es, evren, eslesmeyen = dt2_cik_esle()
    cikler = sorted(set(es.values()))
    H = {"User-Agent": "col-yolu-arastirma/1.0", "Accept-Encoding": "gzip, deflate"}
    kilit = threading.Lock(); durum = {"sonraki": 0.0, "ardisik_hata": 0, "dur": False, "ok": 0, "yok": 0, "hata": 0, "bitti": 0}
    ilerleme = os.path.join(DT2_YOL["kasa"], "indir_ilerleme.txt"); t0 = time.time()

    def bekle() -> None:
        with kilit:
            simdi = time.time(); t = max(simdi, durum["sonraki"]); durum["sonraki"] = t + 1.0 / hiz
        if t > simdi:
            time.sleep(t - simdi)

    def is_(cik: int) -> None:
        yol = os.path.join(parca, f"{cik}.pkl")
        if os.path.exists(yol) or durum["dur"]:
            return
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"; son = None
        for den in range(6):
            if durum["dur"]:
                return
            bekle()
            try:
                r = requests.get(url, headers=H, timeout=90); son = r.status_code
            except requests.RequestException as ex:
                son = f"istisna {type(ex).__name__}"; r = None
            if r is not None and r.status_code == 200:
                sat = _dt2_ayristir(r.json(), cik)
                pd.DataFrame(sat).to_pickle(yol + ".tmp"); os.replace(yol + ".tmp", yol)
                with kilit:
                    durum["ok"] += 1; durum["ardisik_hata"] = 0
                return
            if r is not None and r.status_code == 404:
                pd.DataFrame([]).to_pickle(yol + ".tmp"); os.replace(yol + ".tmp", yol)
                with kilit:
                    durum["yok"] += 1; durum["ardisik_hata"] = 0
                return
            time.sleep(min(60.0, 2.0 * 2 ** den))
        with kilit:
            durum["hata"] += 1; durum["ardisik_hata"] += 1
            dtlog.warning("indirme başarısız: CIK %d (%s)", cik, son)
            if durum["ardisik_hata"] >= 20:
                durum["dur"] = True

    kalan = [c for c in cikler if not os.path.exists(os.path.join(parca, f"{c}.pkl"))]
    dtlog.info("indir: evren %d, eşleşen sembol %d, CIK %d, kalan %d", len(evren), len(es), len(cikler), len(kalan))
    with ThreadPoolExecutor(is_parcacigi) as ex:
        for i, _ in enumerate(ex.map(is_, kalan), 1):
            if i % 50 == 0 or i == len(kalan):
                with open(ilerleme, "a", encoding="utf-8") as f:
                    f.write(f"{pd.Timestamp.now():%H:%M:%S} {i}/{len(kalan)} ok {durum['ok']} yok {durum['yok']} hata {durum['hata']} "
                            f"{time.time() - t0:.0f} sn\n")
    if durum["dur"]:
        raise DtHata("art arda 20 indirme hatası: DUR (ilerleme dosyası: " + ilerleme + ")")
    # birleştir
    P = [pd.read_pickle(os.path.join(parca, f"{c}.pkl")) for c in cikler if os.path.exists(os.path.join(parca, f"{c}.pkl"))]
    A = pd.concat([p for p in P if len(p)], ignore_index=True)
    for c in ("start", "end", "filed"):
        A[c] = pd.to_datetime(A[c], errors="coerce")
    A["val"] = pd.to_numeric(A.val, errors="coerce")
    assert A.filed.max() <= DT_KASA, f"KASA İHLALİ: filed {A.filed.max()}"
    ters: Dict[int, List[str]] = {}
    for s, c in es.items():
        ters.setdefault(c, []).append(s)
    A["sembol"] = A.cik.map(lambda c: ",".join(ters.get(int(c), [])))
    A.to_pickle(os.path.join(DT2_YOL["kasa"], "sec_temel.pkl"))
    kap = {}
    for e in sorted(set(A.etiket)):
        kap[e] = int(A[A.etiket == e].cik.nunique())
    eksik = [c for c in cikler if not os.path.exists(os.path.join(parca, f"{c}.pkl"))]
    yok404 = sum(1 for c in cikler if os.path.exists(os.path.join(parca, f"{c}.pkl")) and not len(pd.read_pickle(os.path.join(parca, f"{c}.pkl"))))
    G = {"surum": DT2_SURUM, "zaman": str(pd.Timestamp.now()), "evren_sembol": len(evren), "eslesen_sembol": len(es), "eslesmeyen_sembol": eslesmeyen,
         "cik": len(cikler), "indirilemeyen_cik": eksik, "veri_bos_cik_404_ya_da_2022_oncesi_olgu_yok": yok404,
         "olgu_satir": int(len(A)), "en_gec_filed": str(A.filed.max().date()), "en_erken_filed": str(A.filed.min().date()),
         "etiket_kapsama_cik": kap, "bu_kosu_sure_sn": round(time.time() - t0, 1), "bu_kosu": {k: durum[k] for k in ("ok", "yok", "hata")}}
    json.dump(G, open(os.path.join(DT2_YOL["kasa"], "indir_gunluk.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dtlog.info("indir bitti: %d olgu, en geç filed %s", len(A), G["en_gec_filed"])
    return G


# ---------------------------------------------------------------- Y2-2) TEMEL (T1 gelir; T2 / T3 fi_k31 aynen)
def dt2_sec() -> pd.DataFrame:
    A = pd.read_pickle(os.path.join(DT2_YOL["kasa"], "sec_temel.pkl"))
    assert A.filed.max() <= DT_KASA, f"KASA İHLALİ: filed {A.filed.max()}"
    return A


def dt2_t23(A: pd.DataFrame) -> pd.DataFrame:
    """companyfacts -> fs biçimi -> FON_IZI.fi_k31_finansal (Ç304 ile aynı fonksiyon) -> T2 / T3. Sembol = 'C<cik>' (sonra evrene açılır)."""
    import FON_IZI as FI  # noqa: WPS433
    B = A[A.etiket.isin(["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
                         "CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
                         "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"])].copy()
    # dei:EntityCommonStockSharesOutstanding (kapak sayfası) T3 girdisine ALINMAZ: companyfacts'te her bildirimde var ve dönem sonundan geç
    # tarihli olduğu için fi_k31'in 'en geç ddate' seçiminde bilanço pay sayısını eziyor (kaynak karışması); Ç304'ün SEC özütlerinde bu kalem
    # neredeyse yoktu. Tutarlılık denetimi (sayım, getiri okunmadan): dei dahil T3 uyumu %82,4, hariç %92,2.
    B = B.dropna(subset=["end", "filed", "val", "accn"])
    # ContinuingOperations yalnız ana etiket o bildirimde yoksa
    ana = set(B[B.etiket == "NetCashProvidedByUsedInOperatingActivities"].accn)
    co = B.etiket == "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"
    B = B[~co | ~B.accn.isin(ana)].copy()
    B.loc[B.etiket == "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", "etiket"] = "NetCashProvidedByUsedInOperatingActivities"
    sure = (B.end - B.start).dt.days
    B["qtrs"] = np.where(B.start.isna(), 0, np.round(sure / 91.25)).astype(int)
    N = pd.DataFrame({"adsh": B.accn, "tag": B.etiket, "ddate": B.end.dt.strftime("%Y%m%d"), "qtrs": B.qtrs, "uom": B.birim, "value": B.val,
                      "cik": B.cik.astype(int), "form": B.form, "period": B.end.dt.strftime("%Y%m%d"), "filed": B.filed.dt.strftime("%Y%m%d")})
    k = os.path.join(DT2_YOL["is"], "secxbrl")
    if os.path.isdir(k):
        shutil.rmtree(k)
    os.makedirs(k)
    N.to_csv(os.path.join(k, "fs_xbrl.csv.gz"), index=False)
    json.dump({str(i): {"cik_str": int(c), "ticker": f"C{int(c)}", "title": ""} for i, c in enumerate(sorted(set(N.cik)))},
              open(os.path.join(k, "company_tickers.json"), "w"))
    F = FI.fi_k31_finansal(dict(FI.FI_K31, klasor=k))
    assert F.filed.max() <= DT_KASA, f"KASA İHLALİ: bildirim {F.filed.max()}"
    E = DT2_ESIK
    ocf, pist, py = F.ocf_ceyrek.astype(float), F.pist.astype(float), F.pay_yil.astype(float)
    t2 = np.where(ocf.notna() & (ocf >= 0), 1.0, np.where(ocf.notna() & pist.notna() & np.isfinite(pist), (pist >= E["pist_min"]).astype(float), np.nan))
    r = 1 + py; kk = r.round(); bol = (kk >= 2) & ((r / kk - 1).abs() <= E["bolunme_tol"])
    t3 = np.where(py.notna(), ((py <= E["pay_yil_max"]) | bol).astype(float), np.nan)
    F = F.assign(T2=t2, T3=t3, cik=F.sembol.str[1:].astype(int)).sort_values(["cik", "filed"]).reset_index(drop=True)
    return F


def dt2_t1_dizin(A: pd.DataFrame) -> Dict[int, Dict[str, np.ndarray]]:
    """CIK başına T1 basamak fonksiyonu: her yıllık-gelir bildirim gününde (filed <= o gün olgularıyla) T1, taze_filed (son yıl end'ini taşıyan
    en geç filed), son / önceki değer, etiket karışık mı. Arama: filed < t olan son basamak; taze_filed >= t - 450 gün değilse 'yok'."""
    E = DT2_ESIK; oncelik = {e: i for i, e in enumerate(DT2_GELIR)}
    R = A[A.etiket.isin(DT2_GELIR) & A.form.isin(E["T1_form"])].dropna(subset=["start", "end", "filed", "val"]).copy()
    s = (R.end - R.start).dt.days
    R = R[(s >= E["T1_sure"][0]) & (s <= E["T1_sure"][1])]
    R["_o"] = R.etiket.map(oncelik)
    out: Dict[int, Dict[str, np.ndarray]] = {}
    for cik, g in R.groupby("cik"):
        birimler = g.birim.value_counts()
        b = "USD" if "USD" in birimler.index else birimler.index[0]
        g = g[g.birim == b].sort_values(["filed", "accn"])
        gunler = np.array(sorted(g.filed.unique()), dtype="datetime64[ns]")
        fv, tv, sv, ov, kv = [], [], [], [], []
        for f in gunler:
            h = g[g.filed <= f]
            Eend = h.end.max()
            son_h = h[h.end == Eend]; taze = son_h.filed.max()

            def deger(q: pd.DataFrame) -> Tuple[float, Optional[str]]:
                if not len(q):
                    return np.nan, None
                o = q._o.min(); q = q[q._o == o].sort_values(["filed", "accn"])
                return float(q.val.iloc[-1]), str(q.etiket.iloc[-1])
            sd, se = deger(son_h)
            on_h = h[(h.end <= Eend - pd.Timedelta(days=E["T1_onceki"][0])) & (h.end >= Eend - pd.Timedelta(days=E["T1_onceki"][1]))]
            od, oe = deger(on_h)
            if not np.isfinite(sd):
                t1 = np.nan
            elif sd <= 0:
                t1 = 0.0
            elif np.isfinite(od):
                t1 = float(sd > od)
            else:
                t1 = np.nan
            fv.append(taze); tv.append(t1); sv.append(sd); ov.append(od); kv.append(bool(oe is not None and se != oe))
        out[int(cik)] = {"gun": gunler, "taze": np.array(fv, dtype="datetime64[ns]"), "T1": np.array(tv, float), "son": np.array(sv, float),
                         "onceki": np.array(ov, float), "karisik": np.array(kv, bool)}
    return out


def dt2_dizin(F: pd.DataFrame, T1: Dict[int, Dict[str, np.ndarray]]) -> Tuple[Dict[str, Any], Dict[str, int]]:
    """sembol -> {'T2': (filed, değer), 'T3': (filed, değer), 'T1': CIK dizini}; eşleme sembol -> CIK."""
    es, _, _ = dt2_cik_esle()
    D23: Dict[int, Dict[str, Tuple[np.ndarray, np.ndarray]]] = {}
    for c, g in F.groupby("cik"):
        D23[int(c)] = {}
        for b in ("T2", "T3"):
            h = g[g[b].notna()]
            D23[int(c)][b] = (h.filed.to_numpy("datetime64[ns]"), h[b].to_numpy(float))
    D: Dict[str, Any] = {}
    for s, c in es.items():
        D[s] = {**D23.get(c, {}), "T1": T1.get(c)}
    return D, es


def dt2_bilesen(D: Dict[str, Any], s: str, t: pd.Timestamp, ayrinti: bool = False) -> Any:
    """(T1, T2, T3) kurulum günü t için: filed < t, en çok 450 gün önce."""
    g = D.get(s); out = [np.nan, np.nan, np.nan]; kar = False
    if g is None:
        return (tuple(out), kar) if ayrinti else tuple(out)
    t64 = np.datetime64(pd.Timestamp(t)); alt = t64 - np.timedelta64(int(DT2_ESIK["bilgi_max_gun"]), "D")
    for k, b in ((1, "T2"), (2, "T3")):
        if b in g:
            f, v = g[b]; i = int(np.searchsorted(f, t64, side="left")) - 1
            if i >= 0 and f[i] >= alt:
                out[k] = float(v[i])
    h = g.get("T1")
    if h is not None:
        i = int(np.searchsorted(h["gun"], t64, side="left")) - 1
        if i >= 0 and h["taze"][i] >= alt:
            out[0] = float(h["T1"][i]); kar = bool(h["karisik"][i]) and np.isfinite(out[0])
    return (tuple(out), kar) if ayrinti else tuple(out)


# ---------------------------------------------------------------- Y2-3) OLAYLAR + PANEL + SINIF
def dt2_olaylar(V: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    import BOFA_IZI as BI  # noqa: WPS433
    X, _ = BI.dp_kurulum_tum(V, "ABD")
    g = pd.to_datetime(X.giris); a, b = DT2_ESIK["giris"]
    X = X[(g >= a) & (g <= b)].reset_index(drop=True)
    g = pd.to_datetime(X.giris)
    X["yil"] = np.where(g <= DT2_ESIK["hucre"]["2016-2019"][1], "2016-2019", "2020-2022")
    gec = []
    for r in X.itertuples():
        d = V[r.sembol]; b1, b2 = d.loc[pd.Timestamp(r.kurulum_gunu)], d.loc[pd.Timestamp(r.giris)]
        gec.append(bool(b1.Volume <= 0 or b1.High <= b1.Low or b2.Volume <= 0 or b2.High <= b2.Low))
    X["bar_gecersiz"] = gec
    dtlog.info("dip olayı (giriş 2016-2022): %d, hisse %d", len(X), X.sembol.nunique())
    return X


def dt2_panel(V: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    import FON_IZI as FI  # noqa: WPS433
    Vp = {s: d[d.index >= DT2_ESIK["panel_bas"]] for s, d in V.items()}
    Vp = {s: d for s, d in Vp.items() if len(d) >= 20}
    P = FI.fi_olcut_panel(Vp)
    assert P["tarih"].max() <= DT_KASA, "KASA İHLALİ: panel takvimi"
    return P


def dt2_sinifla(X: pd.DataFrame, P: Dict[str, Any], D: Dict[str, Any]) -> pd.DataFrame:
    """Olay ve eş sınıfı (filed < kurulum günü). r60 OKUNMAZ (yalnız 'ok' maskesi)."""
    ti = {t: i for i, t in enumerate(P["tarih"])}; S = P["sembol"]; sat = []
    for r in X.itertuples():
        (t1, t2, t3), kar = dt2_bilesen(D, r.sembol, r.kurulum_gunu, ayrinti=True)
        d = ti.get(pd.Timestamp(r.giris)); j = P["kol"].get(r.sembol)
        olc = bool(d is not None and j is not None and P["ok"][d, j] and P["H"][d, j] >= 0)
        es_idx: List[int] = []; es_sinif: List[str] = []
        if olc:
            m = (P["H"][d] == P["H"][d, j]) & P["ok"][d]; m[j] = False
            es_idx = list(np.flatnonzero(m))
            es_sinif = [dt_sinif(*dt2_bilesen(D, S[k], r.kurulum_gunu), "A") for k in es_idx]
        sat.append({"T1": t1, "T2": t2, "T3": t3, "T1_karisik": kar, "sinif": dt_sinif(t1, t2, t3, "A"), "olculur": olc, "d": d, "j": j,
                    "es_n": len(es_idx), "es_saglam": int(sum(x == "SAGLAM" for x in es_sinif)), "es_idx": es_idx, "es_sinif": es_sinif})
    return pd.concat([X.reset_index(drop=True), pd.DataFrame(sat)], axis=1)


def dt2_hazirla() -> Tuple[Dict[str, pd.DataFrame], pd.DataFrame, pd.DataFrame, Dict[str, Any], Dict[str, Any], Dict[str, int]]:
    V = dt_fiyat(); A = dt2_sec(); F = dt2_t23(A); T1 = dt2_t1_dizin(A); D, es = dt2_dizin(F, T1)
    X = dt2_olaylar(V); P = dt2_panel(V); Y = dt2_sinifla(X, P, D)
    return V, A, Y, P, D, es


def dt2_tutarlilik(Y: pd.DataFrame) -> Dict[str, Any]:
    """2022 olaylarında yeni T2 / T3 ile Ç304 satır verisindeki T2 / T3 (yalnız bu sütunlar okunur)."""
    yol = os.path.join(DT2_YOL["satir_kasa"], "dt_satir.pkl")
    if not os.path.exists(yol):
        return {"durum": f"Ç304 satır verisi yok: {yol}"}
    O = pd.read_pickle(yol)[["sembol", "giris", "T2", "T3"]]
    O = O[pd.to_datetime(O.giris).dt.year == 2022]
    M = O.merge(Y[["sembol", "giris", "T2", "T3"]], on=["sembol", "giris"], how="left", suffixes=("_c304", "_y2"))
    out: Dict[str, Any] = {"c304_olay_2022": int(len(O)), "y2_T2_ya_da_T3_hesapli": int(M.T2_y2.notna().sum() + (M.T2_y2.isna() & M.T3_y2.notna()).sum())}
    for b in ("T2", "T3"):
        a, c = M[f"{b}_c304"], M[f"{b}_y2"]; ik = a.notna() & c.notna()
        out[b] = {"ikisi_hesapli": int(ik.sum()), "uyum": float((a[ik] == c[ik]).mean()) if ik.any() else None,
                  "yalniz_c304": int((a.notna() & c.isna()).sum()), "yalniz_y2": int((a.isna() & c.notna()).sum()),
                  "ikisi_yok": int((a.isna() & c.isna()).sum()),
                  "tam_uyum_nan_dahil": float(((a == c) | (a.isna() & c.isna())).mean())}
        out[b]["uyumsuz_ornek"] = M[ik & (a != c)][["sembol", "giris", f"{b}_c304", f"{b}_y2"]].head(10).astype(str).values.tolist()
    return out


# ---------------------------------------------------------------- Y2-4) SAYIM (getiri okunmaz)
def dt2_say() -> Dict[str, Any]:
    _dt_log_kur()
    V, A, Y, P, D, es = dt2_hazirla()
    G = json.load(open(os.path.join(DT2_YOL["kasa"], "indir_gunluk.json"), encoding="utf-8"))
    out: Dict[str, Any] = {"surum": DT2_SURUM, "esik_sha256": dt2_esik_sha(), "kasa_en_gec_fiyat": str(max(d.index.max() for d in V.values()).date()),
                           "sec_en_gec_filed": str(A.filed.max().date()), "indirme": {k: G[k] for k in G if k != "eslesmeyen_sembol"},
                           "eslesmeyen_sembol": G["eslesmeyen_sembol"], "olay": int(len(Y)), "hisse": int(Y.sembol.nunique()),
                           "bar_gecersiz": int(Y.bar_gecersiz.sum()), "hucre": {}}
    for h in ("2016-2019", "2020-2022", "toplam"):
        Z = Y if h == "toplam" else Y[Y.yil == h]; Zo = Z[Z.olculur]
        out["hucre"][h] = {"olay": int(len(Z)), "hisse": int(Z.sembol.nunique()), "olculebilir": int(len(Zo)),
                           "sinif": {k: int(n) for k, n in Z.sinif.value_counts().items()},
                           "sinif_olculebilir": {k: int(n) for k, n in Zo.sinif.value_counts().items()},
                           "sinif_olculebilir_hisse": {k: int(Zo[Zo.sinif == k].sembol.nunique()) for k in Zo.sinif.unique()},
                           "T": {b: {"sag": int((Z[b] == 1).sum()), "sagmaz": int((Z[b] == 0).sum()), "yok": int(Z[b].isna().sum())} for b in ("T1", "T2", "T3")},
                           "T1_etiket_karisik": int(Z.T1_karisik.sum()),
                           "es_n_ortanca": float(Zo.es_n.median()) if len(Zo) else None,
                           "es_saglam_ortanca": float(Zo.es_saglam.median()) if len(Zo) else None,
                           "saglam_olay_es_saglam_ortanca": float(Zo[Zo.sinif == "SAGLAM"].es_saglam.median()) if (Zo.sinif == "SAGLAM").any() else None,
                           "saglam_olay_es_saglam_lt5": int(((Zo.sinif == "SAGLAM") & (Zo.es_saglam < DT2_ESIK["es_saglam_min"])).sum())}
    out["tutarlilik_c304"] = dt2_tutarlilik(Y[pd.to_datetime(Y.giris).dt.year == 2022])
    n_s = int(((Y.sinif == "SAGLAM") & Y.olculur).sum())
    out["dur_sarti"] = {"saglam_olculebilir": n_s, "dur": n_s < DT2_ESIK["n_min"]}
    json.dump(out, open(DT2_YOL["sayim"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dtlog.info("sayım (y2) yazıldı: %s", DT2_YOL["sayim"])
    return out


# ---------------------------------------------------------------- Y2-5) ÖLÇÜM
def _dt2_onkayit_dogrula() -> str:
    yol = DT2_YOL["onkayit"]
    r = subprocess.run(["git", "-C", KOK_DT, "log", "-1", "--format=%H %cI", "--", os.path.relpath(yol, KOK_DT)], capture_output=True, text=True)
    if not r.stdout.strip():
        raise DtHata("ön kayıt (y2) git'e işlenmemiş: ölçüm başlamaz")
    if dt2_esik_sha() not in open(yol, encoding="utf-8").read():
        raise DtHata("DT2_ESIK mührü ön kayıttakiyle aynı değil: eşik ön kayıttan sonra değişmiş")
    return r.stdout.strip()


def _dt2_ay(q: pd.DataFrame) -> np.ndarray:
    return pd.to_datetime(q.giris).dt.to_period("M").astype(str).to_numpy()


def _dt2_tek_boot(f: np.ndarray, ay: np.ndarray, B: int, tohum: int) -> Dict[str, Any]:
    f = np.asarray(f, float)
    if len(f) < 2:
        return {"n": int(len(f)), "ort": float(f.mean()) if len(f) else None, "alt95": None, "ust95": None}
    rng = np.random.default_rng(tohum); aa = np.unique(ay); g = {a: f[ay == a] for a in aa}
    o = [np.concatenate([g[a] for a in rng.choice(aa, len(aa), replace=True)]).mean() for _ in range(B)]
    return {"n": int(len(f)), "ort": float(f.mean()), "alt95": float(np.quantile(o, 0.025)), "ust95": float(np.quantile(o, 0.975))}


def dt2_temel_tek(Z: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """Olay başına: eş hücresindeki SAĞLAM eşlerin ortalama r60'ı − bütün eşlerin ortalama r60'ı (SAĞLAM eşi >= 5 olan olaylar)."""
    R = P["R"]; sat = []
    for r in Z.itertuples():
        idx = np.array(r.es_idx, int); sn = np.array(r.es_sinif)
        if (sn == "SAGLAM").sum() < DT2_ESIK["es_saglam_min"] or len(idx) < 3:
            sat.append(np.nan); continue
        e = R[r.d, idx]; s = R[r.d, idx[sn == "SAGLAM"]]
        sat.append(float(np.nanmean(s) - np.nanmean(e)))
    return Z.assign(temel_tek=sat)


def dt2_kos(sahte: bool = False) -> Dict[str, Any]:
    """sahte=True: r60 matrisi rastgele sayılarla değiştirilir (kod yolu sınaması); hiçbir gerçek getiri okunmaz / yazılmaz,
    çıktı yalnız iş klasörüne (DT2_YOL['is']/sahte) gider."""
    import IZ_KARNE  # noqa: WPS433
    import BOFA_IZI as BI  # noqa: WPS433
    _dt_log_kur()
    IZ_KARNE.ik_kontrol_kapisi(DT2_YOL["onkayit"])
    if sahte:
        git = "SAHTE KOŞU (ön kayıt git denetimi atlandı)"
    else:
        git = _dt2_onkayit_dogrula()
        if not os.path.exists(os.path.join(DT2_YOL["isaret"], "dt2_kos")):
            raise DtHata("işaret dosyası dt2_kos yok (ana model ön kaydı commit edince oluşturur)")
    dtlog.info("kontrol kapısı geçti; ön kayıt %s; sahte=%s", git, sahte)
    V, A, Y, P, D, es = dt2_hazirla()
    if sahte:
        rng = np.random.default_rng(99); R = P["R"]; S = np.full_like(R, np.nan); fin = np.isfinite(R)
        S[fin] = rng.normal(0.0, 0.3, int(fin.sum())); P = dict(P, R=S); del R
    n_s = int(((Y.sinif == "SAGLAM") & Y.olculur).sum())
    S_: Dict[str, Any] = {"surum": DT2_SURUM, "sahte": sahte, "esik_sha256": dt2_esik_sha(), "onkayit_git": git,
                          "kasa_en_gec_fiyat": str(max(d.index.max() for d in V.values()).date()), "sec_en_gec_filed": str(A.filed.max().date()),
                          "n_saglam_olculebilir": n_s}
    cikti = os.path.join(DT2_YOL["is"], "sahte") if sahte else DT_KLASOR
    os.makedirs(cikti, exist_ok=True)
    s_yol = os.path.join(cikti, "dip_temel2.json"); r_yol = os.path.join(cikti, "DIP_TEMEL2_RAPOR.md")
    if n_s < DT2_ESIK["n_min"]:
        S_["karar"] = {"karar": "ÖLÇÜLEMEZ (DUR ŞARTI)", "neden": f"SAĞLAM ölçülebilir dip olayı {n_s} < {DT2_ESIK['n_min']}"}
        json.dump(S_, open(s_yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
        dt2_rapor(S_, r_yol); return S_
    Z = dt_olc(Y, P)
    Z = dt2_temel_tek(Z, P)
    S_["kasa_en_gec_cikis"] = str(max(Z.cikis).date())
    hucreler = list(DT2_ESIK["hucre"])
    C = {h: _dt_hucre(Z[(Z.sinif == "SAGLAM") & (Z.yil == h)], "s_fark", "s_esli_r60", "s_sira", "_s_esler") for h in hucreler}
    Bl = _dt_hucre(Z[Z.sinif == "SAGLAM"], "s_fark", "s_esli_r60", "s_sira", "_s_esler")
    S_["ana"] = {"hucre": C, "birlesik": Bl, "es_tur": {k: int(n) for k, n in Z[Z.sinif == "SAGLAM"].s_es_tur.value_counts().items()}}
    S_["karar"] = dt_karar(C, Bl)
    if S_["karar"]["karar"] == "AÇIK VERİDE ADAY" and S_["karar"]["donemsel"]:
        S_["karar"]["karar"] = "AÇIK VERİDE ADAY (DÖNEMSEL)"
    S_["ikinci"] = {}
    for h in hucreler + ["birlesik"]:
        W = Z if h == "birlesik" else Z[Z.yil == h]
        Zs, Zz = W[W.sinif == "SAGLAM"].dropna(subset=["fark"]), W[W.sinif == "ZAYIF"].dropna(subset=["fark"])
        S_["ikinci"][h] = BI.dp_fark_boot(Zs.fark.to_numpy(float), _dt2_ay(Zs), Zz.fark.to_numpy(float), _dt2_ay(Zz), DT2_ESIK["bootstrap"], DT2_ESIK["tohum"])
    S_["bilgi"] = {}
    for k in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK"):
        S_["bilgi"][k] = {"toplam": _dt_bilgi(Z[Z.sinif == k]), **{h: _dt_bilgi(Z[(Z.sinif == k) & (Z.yil == h)]) for h in hucreler}}
        S_["bilgi"][k]["hucre_std"] = _dt_hucre(Z[Z.sinif == k], "fark", "esli_r60", "sira", "_esler") if (Z.sinif == k).sum() else {"n": 0}
    S_["bilgi"]["T"] = {}
    for b in ("T1", "T2", "T3"):
        S_["bilgi"]["T"][b] = {str(v): _dt_bilgi(Z[Z[b] == v]) for v in (1.0, 0.0)}
        S_["bilgi"]["T"][b]["yok"] = _dt_bilgi(Z[Z[b].isna()])
        for v in (1.0, 0.0):
            W = Z[(Z[b] == v)].dropna(subset=["fark"])
            S_["bilgi"]["T"][b][str(v)]["boot"] = _dt2_tek_boot(W.fark.to_numpy(float), _dt2_ay(W), DT2_ESIK["bootstrap"], DT2_ESIK["tohum"])
    S_["bilgi"]["temel_tek"] = {}
    for h in hucreler + ["birlesik"]:
        W = (Z if h == "birlesik" else Z[Z.yil == h]).dropna(subset=["temel_tek"])
        S_["bilgi"]["temel_tek"][h] = _dt2_tek_boot(W.temel_tek.to_numpy(float), _dt2_ay(W), DT2_ESIK["bootstrap"], DT2_ESIK["tohum"])
    if sahte:
        S_["oz_denetim"] = []
    else:
        S_["oz_denetim"] = dt2_oz_denetim(Z, V, es)
        os.makedirs(DT2_YOL["satir_kasa"], exist_ok=True)
        Z.drop(columns=["es_idx", "es_sinif"]).to_pickle(os.path.join(DT2_YOL["satir_kasa"], "dt2_satir.pkl"))
    json.dump(S_, open(s_yol, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    dtlog.info("sonuç (y2): %s | KARAR %s", s_yol, S_["karar"]["karar"] if not sahte else "(sahte; basılmaz)")
    dt2_rapor(S_, r_yol)
    return S_


def dt2_oz_denetim(Z: pd.DataFrame, V: Dict[str, pd.DataFrame], es: Dict[str, int], tohum: int = 5) -> List[Dict[str, Any]]:
    """5 rastgele ölçülmüş olay: r60 ham seriden (birleşik takvim, ayrı kısa kod) ve T1 ham API yanıtından (bellekte; diske yazılmaz,
    yalnız filed < kurulum günü ve <= 2022-12-31 olgular kullanılır; bağımsız kısa kod)."""
    import time
    import requests
    takvim = pd.DatetimeIndex(sorted(set().union(*[d.index for d in V.values()])))
    takvim = takvim[takvim >= DT2_ESIK["panel_bas"]]
    W = Z.dropna(subset=["fark"]); sec = W.sample(min(5, len(W)), random_state=tohum); out = []
    for r in sec.itertuples():
        d = V[r.sembol]; g = pd.Timestamp(r.giris); i = takvim.get_loc(g); c_t = takvim[i + 59]
        o = float(d.Open.loc[g]); cc = d.Close[(d.index <= c_t) & (d.index > c_t - pd.Timedelta(days=8))]
        r60 = float(cc.iloc[-1] / o - 1) if len(cc) else np.nan
        t1 = np.nan; son = onc = None
        try:
            J = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{es[r.sembol]:010d}.json",
                             headers={"User-Agent": "col-yolu-arastirma/1.0"}, timeout=90).json()
            time.sleep(0.2)
            k = pd.Timestamp(r.kurulum_gunu); ol = []
            for e_i, e in enumerate(DT2_GELIR):
                for u, L in ((J["facts"].get("us-gaap", {}).get(e) or {}).get("units") or {}).items():
                    for f in L:
                        if f.get("start") and f["form"] in DT2_ESIK["T1_form"] and f["filed"] <= "2022-12-31" and pd.Timestamp(f["filed"]) < k:
                            sd = (pd.Timestamp(f["end"]) - pd.Timestamp(f["start"])).days
                            if 350 <= sd <= 380:
                                ol.append((e_i, u, pd.Timestamp(f["end"]), pd.Timestamp(f["filed"]), f["accn"], float(f["val"])))
            Q = pd.DataFrame(ol, columns=["o", "u", "end", "filed", "accn", "val"])
            if len(Q):
                u = "USD" if (Q.u == "USD").any() else Q.u.value_counts().index[0]; Q = Q[Q.u == u]
                E_ = Q.end.max(); a = Q[Q.end == E_]
                if a.filed.max() >= k - pd.Timedelta(days=450):
                    a = a[a.o == a.o.min()].sort_values(["filed", "accn"]); son = float(a.val.iloc[-1])
                    b = Q[(Q.end <= E_ - pd.Timedelta(days=330)) & (Q.end >= E_ - pd.Timedelta(days=400))]
                    if len(b):
                        b = b[b.o == b.o.min()].sort_values(["filed", "accn"]); onc = float(b.val.iloc[-1])
                    t1 = 0.0 if son <= 0 else (float(son > onc) if onc is not None else np.nan)
            del J
        except (requests.RequestException, ValueError, KeyError) as ex:
            dtlog.warning("öz denetim API: %s %s", r.sembol, ex)
        out.append({"sembol": r.sembol, "kurulum": str(pd.Timestamp(r.kurulum_gunu).date()), "giris": str(g.date()), "sinif": r.sinif,
                    "r60_panel": float(r.r60), "r60_ham": r60, "r60_esit": bool(abs(r60 - r.r60) < 1e-9),
                    "T1": r.T1, "T1_api": t1, "gelir_son_api": son, "gelir_onceki_api": onc,
                    "T1_esit": bool((np.isnan(t1) and np.isnan(r.T1)) or t1 == r.T1)})
    return out


# ---------------------------------------------------------------- Y2-6) RAPOR
def dt2_rapor(S: Dict[str, Any], yol: str) -> str:
    sat = ["# DİP KURULUMU + SAĞLAM TEMEL, YÖNTEM 2 — RAPOR (açık veri <= 2022-12-31; gelir dahil; giriş 2016-2022)", "",
           f"{S['surum']}. Ön kayıt {S.get('onkayit_git')}. Eşik mührü {S['esik_sha256']}." + (" **SAHTE KOŞU (r60 rastgele)**" if S.get("sahte") else ""),
           "", "Kaçıncı yöntem: bu formasyon + temel sorusunda **2. yöntem** (1. yöntem Ç304: yalnız 2022, gelirsiz). Değişiklik gerekçesi veri "
           "eksikliği (gelir yok, tek yıl), sonuç değil.", "", f"## KARAR: {S['karar']['karar']}", ""]
    if "ana" not in S:
        sat += [f"- {S['karar'].get('neden')}", ""]
    else:
        sat += ["## ANA: SAĞLAM dip − SAĞLAM eşler (puan, %)", "", "| hücre | n | hisse | r60 ort | r60 ortanca | eş ort | fark | ortanca fark | %95 GA | sıra |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for ad, o in list(S["ana"]["hucre"].items()) + [("BİRLEŞİK", S["ana"]["birlesik"])]:
            if not o.get("n"):
                sat.append(f"| {ad} | 0 | | | | | | | | |"); continue
            sat.append(f"| {ad} | {o['n']} | {o['hisse']} | {_p(o['ort_r60'])} | {_p(o['medyan_r60'])} | {_p(o['ort_esli'])} | {_p(o['ort_fark'])} | "
                       f"{_p(o['medyan_fark'])} | [{_p(o['alt95'])}, {_p(o['ust95'])}] | {o['sira']:.3f} |")
        k = S["karar"]
        sat += ["", f"- eş türü: {S['ana']['es_tur']} (saglam = >= 5 SAĞLAM eş; butun = bütün hücre eşleri)",
                f"- anlamlı ters hücre (n >= 30, üst uç < 0): {k['anlamli_ters_hucre'] or 'yok'}; hücre farkı z = "
                f"{'—' if k['z_hucre_farki'] is None else round(k['z_hucre_farki'], 2)}; dönemsel: {k['donemsel']}", "",
                "## İKİNCİ: SAĞLAM dip − ZAYIF dip (standart eşli fark farkı, puan)", "", "| hücre | n SAĞLAM / ZAYIF | fark | %95 GA |", "|---|---|---|---|"]
        for h, i in S["ikinci"].items():
            sat.append(f"| {h} | {i.get('n1')} / {i.get('n2')} | {_p(i.get('fark'))} | [{_p(i.get('alt95'))}, {_p(i.get('ust95'))}] |")
        sat += ["", "## BİLGİ (standart eşli fark, bütün eşler)", "",
                "| sınıf | dönem | n | ort fark | ortanca fark | r60 ort | r60 ortanca | eşten iyi | r60>=+%50 | r60<=-%30 |", "|---|---|---|---|---|---|---|---|---|---|"]
        for c in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK"):
            for y in ["toplam"] + list(DT2_ESIK["hucre"]):
                o = S["bilgi"][c][y]
                if o.get("n"):
                    sat.append(f"| {c} | {y} | {o['n']} | {_p(o['ort_fark'])} | {_p(o['medyan_fark'])} | {_p(o['r60_ort'])} | {_p(o['r60_medyan'])} | "
                               f"{_p(o['es_ust_pay'], 0)} | {_p(o['p_r60_50'], 0)} | {_p(o['p_r60_m30'], 0)} |")
        sat += ["", "Sınıf standart hücreleri (%95 GA, ay kümeli): " + "; ".join(
            f"{c} n {S['bilgi'][c]['hucre_std'].get('n')} fark {_p(S['bilgi'][c]['hucre_std'].get('ort_fark'))} "
            f"[{_p(S['bilgi'][c]['hucre_std'].get('alt95'))}, {_p(S['bilgi'][c]['hucre_std'].get('ust95'))}]" for c in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK")), "",
                "### T bileşenleri tek tek (bütün ölçülmüş dip olayları; standart eşli fark)", "", "| bileşen | değer | n | ort fark | %95 GA | ortanca fark |", "|---|---|---|---|---|---|"]
        for b in ("T1", "T2", "T3"):
            for e, ad in (("1.0", "sağlıyor"), ("0.0", "sağlamıyor"), ("yok", "yok")):
                o = S["bilgi"]["T"][b][e]; bt = o.get("boot", {})
                sat.append(f"| {b} | {ad} | {o.get('n', 0)} | {_p(o.get('ort_fark'))} | "
                           f"{'[' + _p(bt.get('alt95')) + ', ' + _p(bt.get('ust95')) + ']' if bt.get('alt95') is not None else '—'} | {_p(o.get('medyan_fark'))} |")
        sat += ["", "### 'Sağlam temel tek başına' (dip hücrelerinde SAĞLAM eşlerin ortalama r60'ı − bütün eşlerin ortalama r60'ı; SAĞLAM eşi >= 5 olan olaylar)", "",
                "| hücre | n | fark | %95 GA |", "|---|---|---|---|"]
        for h, o in S["bilgi"]["temel_tek"].items():
            sat.append(f"| {h} | {o.get('n')} | {_p(o.get('ort'))} | [{_p(o.get('alt95'))}, {_p(o.get('ust95'))}] |")
        if S.get("oz_denetim"):
            sat += ["", "## ÖZ DENETİM (5 rastgele olay; r60 ham seriden, T1 ham API yanıtından ayrı kısa kodla)", "",
                    "| sembol | kurulum | giriş | sınıf | r60 panel | r60 ham | eşit | T1 / API | gelir son / önceki (API) | T1 eşit |", "|---|---|---|---|---|---|---|---|---|---|"]
            for o in S["oz_denetim"]:
                sat.append(f"| {o['sembol']} | {o['kurulum']} | {o['giris']} | {o['sinif']} | {_p(o['r60_panel'], 2)} | {_p(o['r60_ham'], 2)} | {o['r60_esit']} | "
                           f"{o['T1']} / {o['T1_api']} | {o['gelir_son_api']} / {o['gelir_onceki_api']} | {o['T1_esit']} |")
    sat += ["", "## KASA DENETİMİ", "", f"- okunan en geç fiyat: {S['kasa_en_gec_fiyat']}; en geç SEC bildirimi (filed): {S['sec_en_gec_filed']}; "
            f"en geç ölçüm çıkışı: {S.get('kasa_en_gec_cikis', '—')} (assert <= 2022-12-30)", "",
            "## SINIRLAR", "", "- Yaşayan evren (V_ABD, bugün işlem görenler): batan dip hisseleri yok; sınıflar yukarı yanlı, ZAYIF daha çok.",
            "- Yalnız ABD; giriş 2016-2022; 60 gün; 2023+ kapalı. XBRL kapsaması küçük / yabancı şirketlerde eksik (VERİ YOK / EKSİK payı sayımda).",
            "- Geçen sonuç ADAY'dır (iz değil): İZ için ileri test (2023+ kasa) ve kasa kuralı (iki-üç iz birlikte) geçerli.", "",
            "## KONTROL LİSTESİ", "", "Ön kayıttaki K1-K14 tablosu (DIP_TEMEL2_ON_KAYIT.md) geçerli; kapı kos2 başında geçti.", ""]
    open(yol, "w", encoding="utf-8").write("\n".join(sat))
    return yol


def _cakisma_kontrol_dt(_once=_CK_ONCE_DT, _dosya="dip_temel.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_DT", "_CK_KAYIT", "_cakisma_kontrol_dt", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "glob", "hashlib", "json", "logging", "pickle", "shutil", "subprocess", "annotations", "Any", "Dict", "List",
           "Optional", "Tuple", "_p")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_dt()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=DT_SURUM)
    ap.add_argument("komut", choices=["say", "kos", "sha", "indir", "say2", "kos2", "kos2_sahte", "sha2"])
    a_ = ap.parse_args()
    try:
        if a_.komut == "say":
            o = dt_say(); print(json.dumps(o, ensure_ascii=False, indent=1))
        elif a_.komut == "sha":
            print(dt_esik_sha())
        elif a_.komut == "sha2":
            print(dt2_esik_sha())
        elif a_.komut == "indir":
            o = dt2_indir(); print(json.dumps({k: v for k, v in o.items() if k != "eslesmeyen_sembol"}, ensure_ascii=False, indent=1))
        elif a_.komut == "say2":
            o = dt2_say(); print(json.dumps(o, ensure_ascii=False, indent=1))
        elif a_.komut == "kos2_sahte":
            o = dt2_kos(sahte=True); print("sahte koşu tamam (sonuç basılmaz):", os.path.join(DT2_YOL["is"], "sahte"))
        elif a_.komut == "kos2":
            o = dt2_kos(); print(o["karar"])
        else:
            o = dt_kos(); print(o["karar"])
    except (DtHata, RuntimeError, AssertionError, OSError) as ex:
        _dt_log_kur(); dtlog.error("DURDU: %s: %s", type(ex).__name__, ex); sys.exit(1)
