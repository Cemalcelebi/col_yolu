"""DİP KURULUMU + SAĞLAM TEMEL — İLERİ TEST (KASA_HIPOTEZ: DIP_TEMEL_ILERI; ana ön kayıt arastirma_cikti/kasa/KASA_ACILIS_20261202_ON_KAYIT.md).

Tanım DIP_TEMEL2 (arastirma_cikti/dip_temel/DIP_TEMEL2_ON_KAYIT.md) ile AYNEN: dip kurulumu, T1 / T2 / T3, sınıf, eşleme, r60, bootstrap ve eşikler
dip_temel.py'nin dt2_* / dt_* işlevleri İÇE AKTARILARAK kullanılır (dip_temel.py değiştirilmez; sha256 başta denetlenir). Tek fark dönem ve veri
kesiği: giriş 2023-01-01 .. ; r60 penceresi 2026-08-31'i aşan olay ölçülmez (fon krizi kesiği; fiyat serisi 2026-08-31'de kesilir);
hücreler 2023-24 / 2025-26 (giriş günü).

Süreç içi ayar (dosya değişmez): dip_temel modülünün DT_KASA sabiti bu süreçte 2026-08-31'e çekilir (dt2_t23 / dt2_panel içindeki kasa
denetimleri yeni kesikle çalışsın diye) ve DT2_YOL['is'] bu işin geçici klasörüne yönlendirilir. dt_olc'deki sabit '2022-12-30' çıkış
denetimi yüzünden ölçüm dti_olc ile yapılır: dt_olc'nin satır satır aynısı, yalnız çıkış denetimi 2026-08-31.

Komutlar:
  python arastirma_cikti/kasa_acilis/dip_temel_ileri.py indir      SEC companyfacts (2022 kesiği OLMADAN) -> /root/.kasa/ham/sec_temel/sec_temel_tam.pkl
  python arastirma_cikti/kasa_acilis/dip_temel_ileri.py say        fiyat kopyası + sayım + tutarlılık (getiri OKUNMAZ) -> dti_sayim.json
  python arastirma_cikti/kasa_acilis/dip_temel_ileri.py kos_sahte  r60 matrisi rastgele; bütün kod yolu; çıktı scratchpad (sonuç basılmaz)
  python arastirma_cikti/kasa_acilis/dip_temel_ileri.py kos_sahte_tam  sahte koşu, DUR şartı atlanır (yalnız kod yolu sınaması; çıktı scratchpad)
  python arastirma_cikti/kasa_acilis/dip_temel_ileri.py kos        TEK KOŞU (kontrol kapısı + ön kayıt git + mühür + dt_kos işareti; json varsa durur)
  python arastirma_cikti/kasa_acilis/dip_temel_ileri.py sha        DTI_AYAR mührü
Satır verisi /root/.kasa/ham/kasa_acilis/dti_satir.pkl (repoya girmez). SEC isteklerinde istemci adı yalnız 'col-yolu-arastirma/1.0' (e-posta yok).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_DTI = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import pickle  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

DTI_DIZIN = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
DTI_KOK = os.path.abspath(os.path.join(DTI_DIZIN, "..", ".."))
if DTI_KOK not in sys.path:
    sys.path.insert(0, DTI_KOK)

dtilog = logging.getLogger("col.dip_temel_ileri")

DTI_SURUM = "DIP_TEMEL_ILERI v1.0 (2026-12-02): DIP_TEMEL2 tanımı aynen; giriş 2023-01-01+, r60 penceresi <= 2026-08-31; hücreler 2023-24 / 2025-26"
DTI_DT_SHA = "de96253e44e4118e727095d27ac12f1f537837f9f32d216d7232078f4913323f"   # dip_temel.py (ana ön kayıt KASA_KOD)

# ================================================================ ÖN KAYITLI AYAR (sha256 ön kayıtta; sonuçtan sonra değişmez)
DTI_AYAR: Dict[str, Any] = {
    "tanim": "DIP_TEMEL2 AYNEN (dip_temel.py dt2_t23, dt2_t1_dizin, dt2_dizin, dt2_bilesen, dt2_sinifla, dt2_panel, dt_sinif, _dt_hucre, "
             "dt_karar, dt2_temel_tek, _dt2_tek_boot, BOFA_IZI.dp_kurulum_tum, dp_fark_boot, FON_IZI.fi_olcut_*); DT2_ESIK mührü "
             "afebc12525f26e245272d20123648b42b8dbafb5ca46687d9d68ecac39f6f83b",
    "dt2_esik_sha": "afebc12525f26e245272d20123648b42b8dbafb5ca46687d9d68ecac39f6f83b",
    "giris_bas": "2023-01-01", "kesik": "2026-08-31",
    "hucre": {"2023-24": ["2023-01-01", "2024-12-31"], "2025-26": ["2025-01-01", "2026-08-31"]},
    "fiyat": "V_ABD2.pkl (/root/.kasa/ham/veri3) yalnız DT2 evreninin (/tmp/veri/V_ABD.pkl) sembolleri, her sembolde V_ABD'nin ilk tarihinden "
             "2026-08-31'e; BOFA_IZI.dp_pkl_fiyat süzgeci (evren dışı 7 fon, H >= L, C > 0, O > 0) aynen",
    "sec": "data.sec.gov/api/xbrl/companyfacts; DT2_ETIKET aynen; 2022 kesiği yok; tabloda filed <= 2026-08-31 kullanılır; olayda filed < kurulum "
           "günü ve <= 450 gün (dt2_bilesen)",
    "panel_bas": "2015-03-01",
    "ana": "SAĞLAM dip r60 − aynı gün aynı momentum x likidite hücresindeki SAĞLAM eşlerin ortalama r60'ı (SAĞLAM eşi < 5 ise bütün eşler)",
    "karar": "iki hücre birleşik fark (olay ağırlıklı; ay kümeli bootstrap %95, fi_olcut_hucre 2000 tohum 27) alt uç > 0 VE n >= 30 olan hiçbir "
             "hücrenin %95 üst ucu < 0 değil -> ADAY (z >= 1,96 ise DÖNEMSEL); değilse birleşik üst uç < 0,05 -> TUTMADI; öteki -> ÖLÇÜLEMEDİ",
    "ikinci": "SAĞLAM dip − ZAYIF dip (standart eşli fark farkı; dp_fark_boot 2000 tohum 27), hücre ve birleşik; ZAYIF dip − ZAYIF eşler (bilgi)",
    "dur": "SAĞLAM ölçülebilir (iki hücre toplam) < 30 -> ÖLÇÜLMEZ",
    "n_min": 30, "anlamli": 0.05, "bootstrap": 2000, "tohum": 27, "es_min": 5, "sahte_tohum": 99, "oz_tohum": 5,
}

SCR = "/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad/ka"
DTI_YOL: Dict[str, str] = {
    "dt": os.path.join(DTI_KOK, "arastirma_cikti", "dip_temel", "dip_temel.py"),
    "dt2_json": os.path.join(DTI_KOK, "arastirma_cikti", "dip_temel", "dip_temel2.json"),
    "dt2_sayim": os.path.join(DTI_KOK, "arastirma_cikti", "dip_temel", "dt2_sayim.json"),
    "ana_onkayit": os.path.join(DTI_KOK, "arastirma_cikti", "kasa", "KASA_ACILIS_20261202_ON_KAYIT.md"),
    "onkayit": os.path.join(DTI_DIZIN, "DIP_TEMEL_ILERI_ON_KAYIT.md"),
    "sayim": os.path.join(DTI_DIZIN, "dti_sayim.json"),
    "sonuc": os.path.join(DTI_DIZIN, "dip_temel_ileri.json"),
    "rapor": os.path.join(DTI_DIZIN, "DIP_TEMEL_ILERI_RAPOR.md"),
    "v_acik": "/tmp/veri/V_ABD.pkl",
    "v2": "/root/.kasa/ham/veri3/V_ABD2.pkl",
    "ham": "/root/.kasa/ham/kasa_acilis",
    "tam": "/root/.kasa/ham/kasa_acilis/dti_tam/V_ABD.pkl",
    "tam_bilgi": "/root/.kasa/ham/kasa_acilis/dti_tam_bilgi.json",
    "satir": "/root/.kasa/ham/kasa_acilis/dti_satir.pkl",
    "dt2_satir": "/root/.kasa/ham/dip_temel/dt2_satir.pkl",
    "sec_kok": "/root/.kasa/ham/sec_temel",
    "sec_parca": "/root/.kasa/ham/sec_temel/tam/parca",
    "sec_tam": "/root/.kasa/ham/sec_temel/sec_temel_tam.pkl",
    "sec_gunluk": "/root/.kasa/ham/sec_temel/tam/indir_gunluk_tam.json",
    "is": "/tmp/dip_temel_ileri",
    "isaret": SCR,
    "sahte": os.path.join(SCR, "sahte_dti"),
}
UA = "col-yolu-arastirma/1.0"


class DtiHata(RuntimeError):
    """DIP_TEMEL_ILERI durdurucu hata."""


def dti_ayar_sha() -> str:
    return hashlib.sha256(json.dumps(DTI_AYAR, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def dti_sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _jyaz(yol: str, X: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "w", encoding="utf-8") as f:
        json.dump(X, f, ensure_ascii=False, indent=1, default=str)
    os.replace(yol + ".tmp", yol)


def _pkl_yaz(yol: str, X: Any) -> None:
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol + ".tmp", "wb") as f:
        pickle.dump(X, f)
    os.replace(yol + ".tmp", yol)


def dti_log_kur() -> None:
    if dtilog.handlers:
        return
    os.makedirs(DTI_YOL["ham"], exist_ok=True)
    fm = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%H:%M:%S")
    for h in (logging.StreamHandler(), logging.FileHandler(os.path.join(DTI_YOL["ham"], "dti.log"), encoding="utf-8")):
        h.setFormatter(fm); dtilog.addHandler(h)
    dtilog.setLevel(logging.INFO); dtilog.propagate = False


# ================================================================ 0) dip_temel modülü (değiştirilmez; sha denetimi; süreç içi kesik)
_DT_MOD: Dict[str, Any] = {}


def dti_dt() -> Any:
    """dip_temel.py'yi sha denetimiyle yükler; süreç içinde DT_KASA = kesik, DT2_YOL['is'] = iş klasörü (dosya değişmez)."""
    if "m" in _DT_MOD:
        return _DT_MOD["m"]
    s = dti_sha(DTI_YOL["dt"])
    if s != DTI_DT_SHA:
        raise DtiHata(f"dip_temel.py sha256 beklenenden farklı: {s} (beklenen {DTI_DT_SHA}) -> DUR")
    sp = importlib.util.spec_from_file_location("dip_temel", DTI_YOL["dt"])
    m = importlib.util.module_from_spec(sp); sys.modules["dip_temel"] = m
    sp.loader.exec_module(m)  # type: ignore[union-attr]
    if m.dt2_esik_sha() != DTI_AYAR["dt2_esik_sha"]:
        raise DtiHata(f"DT2_ESIK mührü farklı: {m.dt2_esik_sha()}")
    m.DT_KASA = pd.Timestamp(DTI_AYAR["kesik"])
    m.DT2_YOL["is"] = os.path.join(DTI_YOL["is"], "y2")
    os.makedirs(m.DT2_YOL["is"], exist_ok=True)
    _DT_MOD["m"] = m
    return m


# ================================================================ 1) FİYAT: V_ABD2 -> DT2 evreni, 2026-08-31 kesik; <= 2022 açık kopyayla denetim
def _norm(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy(); ix = pd.DatetimeIndex(d.index)
    d.index = (ix.tz_convert(None) if ix.tz is not None else ix).normalize().astype("datetime64[ns]")
    return d[~d.index.duplicated(keep="last")].sort_index()


def dti_fiyat_hazirla() -> Dict[str, Any]:
    """Kopya: DT2 evreninin sembolleri, V_ABD2'den, V_ABD'nin ilk tarihinden 2026-08-31'e (V_ABD sütunları). <= 2022 kısmı açık kopyayla:
    birebir / sabit ölçek (temettü düzeltme tabanı; OHLC oranı sabit, hacim aynı) / farklı diye sayılır."""
    if os.path.exists(DTI_YOL["tam"]) and os.path.exists(DTI_YOL["tam_bilgi"]):
        return json.load(open(DTI_YOL["tam_bilgi"], encoding="utf-8"))
    t0 = time.time()
    with open(DTI_YOL["v_acik"], "rb") as f:
        A = pickle.load(f)
    A = A["veri"] if isinstance(A, dict) and "veri" in A and isinstance(A["veri"], dict) else A
    with open(DTI_YOL["v2"], "rb") as f:
        V2 = pickle.load(f)
    V2 = V2["veri"] if isinstance(V2, dict) and "veri" in V2 and isinstance(V2["veri"], dict) else V2
    kes, a22 = pd.Timestamp(DTI_AYAR["kesik"]), pd.Timestamp("2022-12-31")
    out: Dict[str, pd.DataFrame] = {}; birebir: List[str] = []; olcek: List[str] = []; farkli: List[str] = []; yok: List[str] = []
    olcek_max = 0.0; acik_son = []
    for s, a in A.items():
        if s not in V2:
            yok.append(s); continue
        a = _norm(a); v = _norm(V2.pop(s)); kol = [c for c in ("Open", "High", "Low", "Close", "Volume", "Kur") if c in a.columns]
        v = v[(v.index >= a.index.min()) & (v.index <= kes)][kol]
        out[s] = v; acik_son.append(a.index.max())
        x = a[a.index <= a22][kol]; y = v[v.index <= a22]
        if not len(x) and not len(y):
            birebir.append(s); continue
        if not x.index.equals(y.index):
            farkli.append(s); continue
        if np.array_equal(x.to_numpy(float), y.to_numpy(float), equal_nan=True):
            birebir.append(s); continue
        with np.errstate(all="ignore"):
            r = (y[["Open", "High", "Low", "Close"]].to_numpy(float) / x[["Open", "High", "Low", "Close"]].to_numpy(float)).ravel()
        r = r[np.isfinite(r)]
        hacim_ayni = np.allclose(x.Volume.to_numpy(float), y.Volume.to_numpy(float), equal_nan=True, rtol=1e-9)
        if len(r) and r.max() / r.min() - 1 <= 1e-5 and hacim_ayni:
            olcek.append(s); olcek_max = max(olcek_max, float(abs(np.median(r) - 1)))
        else:
            farkli.append(s)
    del A, V2
    en_gec = max(d.index.max() for d in out.values())
    if en_gec > kes:
        raise DtiHata(f"KESİK AŞIMI {en_gec}")
    _pkl_yaz(DTI_YOL["tam"], out)
    J = {"kaynak": DTI_YOL["v2"], "kaynak_sha": dti_sha(DTI_YOL["v2"]), "acik": DTI_YOL["v_acik"], "acik_sha": dti_sha(DTI_YOL["v_acik"]),
         "acik_evren": len(out) + len(yok), "kopya_hisse": len(out), "v2de_yok": yok,
         "le2022_birebir": len(birebir), "le2022_sabit_olcek": len(olcek), "le2022_sabit_olcek_max_sapma": olcek_max,
         "le2022_farkli": farkli, "acik_kopya_en_gec": str(max(acik_son).date()) if acik_son else None,
         "en_gec": str(en_gec.date()), "kopya_sha": dti_sha(DTI_YOL["tam"]), "sure_sn": round(time.time() - t0, 1)}
    _jyaz(DTI_YOL["tam_bilgi"], J)
    dtilog.info("fiyat kopyası: %d hisse; <= 2022 birebir %d, sabit ölçek %d, farklı %d; V2'de yok %d", len(out), len(birebir), len(olcek),
                len(farkli), len(yok))
    return J


def dti_fiyat() -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    import BOFA_IZI as BI  # noqa: WPS433 (okuyucu)
    J = dti_fiyat_hazirla()
    V0, bilgi = BI.dp_pkl_fiyat(DTI_YOL["tam"], "ABD")
    kes = pd.Timestamp(DTI_AYAR["kesik"]); V = {}
    for s, d in V0.items():
        d = d[d.index <= kes]
        if len(d) >= 20:
            V[s] = d
    del V0
    en_gec = max(d.index.max() for d in V.values())
    assert en_gec <= kes, f"KESİK İHLALİ: {en_gec}"
    J = dict(J, dp_pkl_fiyat={k: v for k, v in bilgi.items() if k != "dosya"}, yuklenen_hisse=len(V), yuklenen_en_gec=str(en_gec.date()))
    dtilog.info("fiyat: %d hisse, en geç %s", len(V), en_gec.date())
    return V, J


# ================================================================ 2) SEC companyfacts (2022 kesiği YOK)
def _dti_ayristir(J: Dict[str, Any], cik: int, etiket: Dict[str, List[str]]) -> List[Dict[str, Any]]:
    sat: List[Dict[str, Any]] = []
    fa = J.get("facts", {}) or {}
    for tax, etiketler in etiket.items():
        T = fa.get(tax, {}) or {}
        for e in etiketler:
            for birim, liste in ((T.get(e) or {}).get("units") or {}).items():
                for f in liste:
                    if not f.get("filed"):
                        continue
                    sat.append({"cik": cik, "tax": tax, "etiket": e, "birim": birim, "start": f.get("start"), "end": f.get("end"),
                                "val": f.get("val"), "fy": f.get("fy"), "fp": f.get("fp"), "form": f.get("form"), "filed": f.get("filed"),
                                "accn": f.get("accn")})
    return sat


def dti_indir(is_parcacigi: int = 4, hiz: float = 8.0) -> Dict[str, Any]:
    """dt2_indir ile aynı akış (CIK eşleme, etiketler, hız sınırı, üstel bekleme, art arda 20 hata DUR), yalnız filed süzgeci yok ve çıktı
    ayrı dosya (sec_temel.pkl EZİLMEZ)."""
    import threading
    import requests
    from concurrent.futures import ThreadPoolExecutor
    dti_log_kur(); DT = dti_dt()
    parca = DTI_YOL["sec_parca"]; os.makedirs(parca, exist_ok=True)
    es, evren, eslesmeyen = DT.dt2_cik_esle()
    cikler = sorted(set(es.values()))
    H = {"User-Agent": UA, "Accept-Encoding": "gzip, deflate"}
    kilit = threading.Lock(); durum = {"sonraki": 0.0, "ardisik_hata": 0, "dur": False, "ok": 0, "yok": 0, "hata": 0}
    ilerleme = os.path.join(os.path.dirname(parca), "indir_ilerleme_tam.txt"); t0 = time.time()

    def bekle() -> None:
        with kilit:
            simdi = time.time(); t = max(simdi, durum["sonraki"]); durum["sonraki"] = t + 1.0 / hiz
        if t > simdi:
            time.sleep(t - simdi)

    def is_(cik: int) -> None:
        yol = os.path.join(parca, f"{cik}.pkl")
        if os.path.exists(yol) or durum["dur"]:
            return
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"; son: Any = None
        for den in range(6):
            if durum["dur"]:
                return
            bekle()
            try:
                r = requests.get(url, headers=H, timeout=90); son = r.status_code
            except requests.RequestException as ex:
                son = f"istisna {type(ex).__name__}"; r = None
            if r is not None and r.status_code == 200:
                try:
                    sat = _dti_ayristir(r.json(), cik, DT.DT2_ETIKET)
                except ValueError as ex:
                    son = f"json {ex}"; time.sleep(2.0); continue
                pd.DataFrame(sat).to_pickle(yol + ".tmp"); os.replace(yol + ".tmp", yol)
                with kilit:
                    durum["ok"] += 1; durum["ardisik_hata"] = 0
                return
            if r is not None and r.status_code == 404:
                pd.DataFrame([]).to_pickle(yol + ".tmp"); os.replace(yol + ".tmp", yol)
                with kilit:
                    durum["yok"] += 1; durum["ardisik_hata"] = 0
                return
            if r is not None and r.status_code == 403 and den >= 2:
                break                                                           # 403: dolanma yok
            time.sleep(min(60.0, 2.0 * 2 ** den))
        with kilit:
            durum["hata"] += 1; durum["ardisik_hata"] += 1
            dtilog.warning("indirme başarısız: CIK %d (%s)", cik, son)
            if durum["ardisik_hata"] >= 20:
                durum["dur"] = True

    kalan = [c for c in cikler if not os.path.exists(os.path.join(parca, f"{c}.pkl"))]
    dtilog.info("indir (tam): evren %d, eşleşen sembol %d, CIK %d, kalan %d", len(evren), len(es), len(cikler), len(kalan))
    with ThreadPoolExecutor(is_parcacigi) as ex:
        for i, _ in enumerate(ex.map(is_, kalan), 1):
            if i % 100 == 0 or i == len(kalan):
                with open(ilerleme, "a", encoding="utf-8") as f:
                    f.write(f"{pd.Timestamp.now():%H:%M:%S} {i}/{len(kalan)} ok {durum['ok']} yok {durum['yok']} hata {durum['hata']} "
                            f"{time.time() - t0:.0f} sn\n")
    if durum["dur"]:
        raise DtiHata("art arda 20 indirme hatası: DUR (" + ilerleme + ")")
    P = [pd.read_pickle(os.path.join(parca, f"{c}.pkl")) for c in cikler if os.path.exists(os.path.join(parca, f"{c}.pkl"))]
    A = pd.concat([p for p in P if len(p)], ignore_index=True)
    for c in ("start", "end", "filed"):
        A[c] = pd.to_datetime(A[c], errors="coerce")
    A["val"] = pd.to_numeric(A.val, errors="coerce")
    ters: Dict[int, List[str]] = {}
    for s, c in es.items():
        ters.setdefault(c, []).append(s)
    A["sembol"] = A.cik.map(lambda c: ",".join(ters.get(int(c), [])))
    _pkl_yaz(DTI_YOL["sec_tam"], A)
    eksik = [c for c in cikler if not os.path.exists(os.path.join(parca, f"{c}.pkl"))]
    bos = sum(1 for c in cikler if os.path.exists(os.path.join(parca, f"{c}.pkl")) and not len(pd.read_pickle(os.path.join(parca, f"{c}.pkl"))))
    G = {"surum": DTI_SURUM, "zaman": str(pd.Timestamp.now()), "evren_sembol": len(evren), "eslesen_sembol": len(es),
         "eslesmeyen_sembol": eslesmeyen, "cik": len(cikler), "indirilemeyen_cik": eksik, "veri_bos_cik": bos, "olgu_satir": int(len(A)),
         "en_gec_filed": str(A.filed.max().date()), "en_erken_filed": str(A.filed.min().date()),
         "filed_gt_kesik_satir": int((A.filed > pd.Timestamp(DTI_AYAR["kesik"])).sum()),
         "filed_gt_2022_satir": int((A.filed > pd.Timestamp("2022-12-31")).sum()),
         "etiket_kapsama_cik": {e: int(A[A.etiket == e].cik.nunique()) for e in sorted(set(A.etiket))},
         "bu_kosu_sure_sn": round(time.time() - t0, 1), "bu_kosu": {k: durum[k] for k in ("ok", "yok", "hata")}, "sha": dti_sha(DTI_YOL["sec_tam"])}
    _jyaz(DTI_YOL["sec_gunluk"], G)
    dtilog.info("indir bitti: %d olgu, en geç filed %s", len(A), G["en_gec_filed"])
    return G


def dti_sec() -> pd.DataFrame:
    A = pd.read_pickle(DTI_YOL["sec_tam"])
    A = A[A.filed <= pd.Timestamp(DTI_AYAR["kesik"])].reset_index(drop=True)
    return A


# ================================================================ 3) HAZIRLIK: olaylar, panel, sınıf (getiri okunmaz)
def dti_olaylar(V: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """dt2_olaylar'ın aynısı, dönem giriş 2023-01-01 .. kesik; hücre giriş yılına göre."""
    import BOFA_IZI as BI  # noqa: WPS433
    X, _ = BI.dp_kurulum_tum(V, "ABD")
    g = pd.to_datetime(X.giris)
    X = X[(g >= DTI_AYAR["giris_bas"]) & (g <= DTI_AYAR["kesik"])].reset_index(drop=True)
    g = pd.to_datetime(X.giris)
    X["yil"] = np.where(g <= DTI_AYAR["hucre"]["2023-24"][1], "2023-24", "2025-26")
    gec = []
    for r in X.itertuples():
        d = V[r.sembol]; b1, b2 = d.loc[pd.Timestamp(r.kurulum_gunu)], d.loc[pd.Timestamp(r.giris)]
        gec.append(bool(b1.Volume <= 0 or b1.High <= b1.Low or b2.Volume <= 0 or b2.High <= b2.Low))
    X["bar_gecersiz"] = gec
    dtilog.info("dip olayı (giriş 2023+): %d, hisse %d", len(X), X.sembol.nunique())
    return X


def dti_hazirla(tutarlilik: bool = False) -> Dict[str, Any]:
    DT = dti_dt()
    V, J = dti_fiyat(); A = dti_sec()
    F = DT.dt2_t23(A); T1 = DT.dt2_t1_dizin(A); D, es = DT.dt2_dizin(F, T1)
    P = DT.dt2_panel(V)
    assert P["tarih"].max() <= pd.Timestamp(DTI_AYAR["kesik"]), "KESİK İHLALİ: panel"
    X = dti_olaylar(V); Y = DT.dt2_sinifla(X, P, D)
    out = {"V": V, "J": J, "A": A, "P": P, "D": D, "es": es, "Y": Y}
    if tutarlilik:
        X22 = DT.dt2_olaylar(V); out["Y22"] = DT.dt2_sinifla(X22, P, D)
    return out


# ================================================================ 4) SAYIM + TUTARLILIK (getiri okunmaz)
def _ay_ozet(Z: pd.DataFrame) -> Dict[str, Any]:
    if not len(Z):
        return {"n": 0}
    ay = pd.to_datetime(Z.giris).dt.to_period("M").astype(str)
    vc = ay.value_counts()
    return {"n": int(len(Z)), "hisse": int(Z.sembol.nunique()), "ay": int(vc.size), "en_kalabalik_ay": str(vc.index[0]),
            "en_kalabalik_ay_pay": float(vc.iloc[0] / len(Z)), "es_n_ortanca": float(Z.es_n.median()),
            "es_saglam_ortanca": float(Z.es_saglam.median())}


def dti_tutarlilik(Y22: pd.DataFrame) -> Dict[str, Any]:
    """Tam kod yolunun giriş <= 2022 olayları vs dt2_satir.pkl (yalnız olay / sınıf / T sütunları; getiri sütunları hemen atılır)."""
    O = pd.read_pickle(DTI_YOL["dt2_satir"])
    O = O[["sembol", "kurulum_gunu", "giris", "yil", "T1", "T2", "T3", "sinif", "es_n", "es_saglam"]].copy()
    S2 = json.load(open(DTI_YOL["dt2_sayim"], encoding="utf-8"))
    for c in ("kurulum_gunu", "giris"):
        O[c] = pd.to_datetime(O[c]); Y22 = Y22.assign(**{c: pd.to_datetime(Y22[c])})
    N = Y22[["sembol", "kurulum_gunu", "giris", "yil", "T1", "T2", "T3", "sinif", "olculur", "es_n", "es_saglam"]]
    M = O.merge(N, on=["sembol", "giris"], how="left", suffixes=("_eski", "_yeni"), indicator=True)
    bul = M._merge == "both"
    esit = lambda a, b: (a == b) | (a.isna() & b.isna())  # noqa: E731
    out: Dict[str, Any] = {
        "eski_sayim_olay": S2["olay"], "yeni_olay_2016_2022": int(len(N)),
        "eski_hucre_olay": {h: S2["hucre"][h]["olay"] for h in ("2016-2019", "2020-2022")},
        "yeni_hucre_olay": {h: int((N.yil == h).sum()) for h in ("2016-2019", "2020-2022")},
        "eski_sinif_butun": S2["hucre"]["toplam"]["sinif"], "yeni_sinif_butun": {k: int(v) for k, v in N.sinif.value_counts().items()},
        "eski_olculebilir": int(len(O)), "eski_olculebilir_yenide_bulunan": int(bul.sum()),
        "kurulum_gunu_esit": int(esit(M.kurulum_gunu_eski, M.kurulum_gunu_yeni)[bul].sum()),
        "sinif_esit": int((M.sinif_eski == M.sinif_yeni)[bul].sum()),
        "T_esit": {b: int(esit(M[f"{b}_eski"], M[f"{b}_yeni"])[bul].sum()) for b in ("T1", "T2", "T3")},
        "yenide_olculebilir": int(M.olculur[bul].sum()),
        "es_n_esit": int((M.es_n_eski == M.es_n_yeni)[bul].sum()), "es_saglam_esit": int((M.es_saglam_eski == M.es_saglam_yeni)[bul].sum()),
    }
    out["sinif_farkli_ornek"] = M[bul & (M.sinif_eski != M.sinif_yeni)][["sembol", "giris", "sinif_eski", "sinif_yeni", "T1_eski", "T1_yeni",
                                                                          "T2_eski", "T2_yeni", "T3_eski", "T3_yeni"]].astype(str).values.tolist()[:30]
    out["bulunamayan"] = M[~bul][["sembol", "giris"]].astype(str).values.tolist()[:30]
    ek = N.merge(O[["sembol", "giris"]], on=["sembol", "giris"], how="left", indicator=True)
    ek = ek[ek._merge == "left_only"]
    out["yalniz_yenide_olculebilir"] = int(ek.olculur.sum())
    out["yalniz_yenide_olculebilir_giris_min"] = str(pd.to_datetime(ek[ek.olculur].giris).min().date()) if ek.olculur.any() else None
    esd = M[bul & (M.es_n_eski != M.es_n_yeni)]
    out["es_n_farkli_ornek"] = esd[["sembol", "giris", "es_n_eski", "es_n_yeni", "es_saglam_eski", "es_saglam_yeni"]].astype(str).values.tolist()[:15]
    return out


def dti_say() -> Dict[str, Any]:
    dti_log_kur()
    H = dti_hazirla(tutarlilik=True); Y, J, A = H["Y"], H["J"], H["A"]
    G = json.load(open(DTI_YOL["sec_gunluk"], encoding="utf-8"))
    out: Dict[str, Any] = {"surum": DTI_SURUM, "ayar_sha256": dti_ayar_sha(), "dip_temel_sha256": dti_sha(DTI_YOL["dt"]),
                           "fiyat": J, "sec": {k: v for k, v in G.items() if k != "eslesmeyen_sembol"}, "sec_kullanilan_en_gec_filed": str(A.filed.max().date()),
                           "olay": int(len(Y)), "hisse": int(Y.sembol.nunique()), "bar_gecersiz": int(Y.bar_gecersiz.sum()),
                           "kurulum_2022_giris_2023": int((pd.to_datetime(Y.kurulum_gunu) <= "2022-12-31").sum()), "hucre": {}}
    for h in ("2023-24", "2025-26", "toplam"):
        Z = Y if h == "toplam" else Y[Y.yil == h]; Zo = Z[Z.olculur]
        out["hucre"][h] = {"olay": int(len(Z)), "hisse": int(Z.sembol.nunique()), "olculebilir": int(len(Zo)),
                           "sinif": {k: int(n) for k, n in Z.sinif.value_counts().items()},
                           "sinif_olculebilir": {k: int(n) for k, n in Zo.sinif.value_counts().items()},
                           "sinif_olculebilir_hisse": {k: int(Zo[Zo.sinif == k].sembol.nunique()) for k in Zo.sinif.unique()},
                           "T": {b: {"sag": int((Z[b] == 1).sum()), "sagmaz": int((Z[b] == 0).sum()), "yok": int(Z[b].isna().sum())} for b in ("T1", "T2", "T3")},
                           "T1_etiket_karisik": int(Z.T1_karisik.sum()),
                           "olculebilir_ozet": _ay_ozet(Zo), "saglam_olculebilir_ozet": _ay_ozet(Zo[Zo.sinif == "SAGLAM"]),
                           "zayif_olculebilir_ozet": _ay_ozet(Zo[Zo.sinif == "ZAYIF"]),
                           "saglam_olay_es_saglam_lt5": int(((Zo.sinif == "SAGLAM") & (Zo.es_saglam < DTI_AYAR["es_min"])).sum()),
                           "olculemeyen_neden_pencere": int((~Z.olculur).sum())}
    out["tutarlilik"] = dti_tutarlilik(H["Y22"])
    n_s = int(((Y.sinif == "SAGLAM") & Y.olculur).sum())
    out["dur_sarti"] = {"saglam_olculebilir": n_s, "dur": n_s < DTI_AYAR["n_min"],
                        "hucre_saglam_olculebilir": {h: int(((Y.sinif == "SAGLAM") & Y.olculur & (Y.yil == h)).sum()) for h in ("2023-24", "2025-26")}}
    _jyaz(DTI_YOL["sayim"], out)
    dtilog.info("sayım yazıldı: %s (SAĞLAM ölçülebilir %d)", DTI_YOL["sayim"], n_s)
    return out


# ================================================================ 5) ÖLÇÜM
def dti_olc(Y: pd.DataFrame, P: Dict[str, Any]) -> pd.DataFrame:
    """dip_temel.dt_olc'nin AYNISI (standart fark + SAĞLAM-eşli fark; eşi < 5 ise bütün eşler); ek olarak aynı kuralla ZAYIF-eşli fark (bilgi).
    Tek fark: çıkış denetimi <= kesik (dt_olc'de sabit 2022-12-30)."""
    import FON_IZI as FI  # noqa: WPS433
    Z = Y[Y.olculur].reset_index(drop=True)
    W = FI.fi_olcut_olay(P, Z[["sembol", "giris"]])
    Z["r60"], Z["esli_r60"], Z["sira"], Z["fark"], Z["_esler"] = W.r60, W.esli_r60, W.sira, W.fark, W._esler
    R = P["R"]
    for on, sinif in (("s", "SAGLAM"), ("z", "ZAYIF")):
        a_es, a_r, a_sira, a_tur, a_n = [], [], [], [], []
        for r in Z.itertuples():
            idx = np.array(r.es_idx, int); sn = np.array(r.es_sinif)
            yeter = (sn == sinif).sum() >= DTI_AYAR["es_min"]
            sec = idx[sn == sinif] if yeter else idx
            e = R[r.d, sec] if len(sec) else np.array([])
            x = r.r60
            if len(e) < 3 or not np.isfinite(x):
                a_es.append(None); a_r.append(np.nan); a_sira.append(np.nan)
            else:
                a_es.append(e); a_r.append(float(e.mean())); a_sira.append(float(((e < x).sum() + 0.5 * (e == x).sum()) / len(e)))
            a_tur.append(sinif.lower() if yeter else "butun"); a_n.append(int(len(sec)))
        Z[f"{on}_esli_r60"], Z[f"{on}_sira"], Z[f"{on}_es_tur"], Z[f"{on}_es_n"], Z[f"_{on}_esler"] = a_r, a_sira, a_tur, a_n, a_es
        Z[f"{on}_fark"] = Z.r60 - Z[f"{on}_esli_r60"]
    cik = [P["tarih"][int(d) + 59] for d in Z.d]
    assert max(cik) <= pd.Timestamp(DTI_AYAR["kesik"]), f"KESİK İHLALİ: çıkış {max(cik)}"
    assert pd.to_datetime(Z.giris).min() >= pd.Timestamp(DTI_AYAR["giris_bas"]), "dönem ihlali"
    Z["cikis"] = cik
    return Z


def _dti_onkayit_dogrula() -> str:
    yol = DTI_YOL["onkayit"]
    r = subprocess.run(["git", "-C", DTI_KOK, "log", "-1", "--format=%H %cI", "--", os.path.relpath(yol, DTI_KOK)], capture_output=True, text=True, timeout=30)
    if not r.stdout.strip():
        raise DtiHata("ön kayıt git'e işlenmemiş: ölçüm başlamaz")
    d = subprocess.run(["git", "-C", DTI_KOK, "status", "--porcelain", "--", os.path.relpath(yol, DTI_KOK)], capture_output=True, text=True, timeout=30)
    if d.stdout.strip():
        raise DtiHata("ön kayıt commit'ten sonra değişmiş: ölçüm başlamaz")
    if dti_ayar_sha() not in open(yol, encoding="utf-8").read():
        raise DtiHata("DTI_AYAR mührü ön kayıtta yok: ayar ön kayıttan sonra değişmiş")
    return r.stdout.strip()


def dti_oz_denetim(Z: pd.DataFrame, sahte: bool) -> Dict[str, Any]:
    """(a) 5 rastgele ölçülmüş olayın r60'ı HAM kopyadan (dp_pkl_fiyat / panel kullanılmadan; kendi takvimi; çıkış = 60. takvim günü kapanışı,
    yoksa en çok 5 gün önceki son kapanış); (b) ANA iki hücre farkı satırlardan ayrı kısa kodla."""
    with open(DTI_YOL["tam"], "rb") as f:
        H = pickle.load(f)
    disi = {"DBA", "DBB", "DBO", "UNG", "UNL", "UUP", "BTCW"}
    kes = pd.Timestamp(DTI_AYAR["kesik"])
    gunler = set()
    for s, d in H.items():
        if s in disi:
            continue
        ix = d.index[(d.index >= pd.Timestamp(DTI_AYAR["panel_bas"])) & (d.index <= kes)]
        gunler.update(ix)
    takvim = pd.DatetimeIndex(sorted(gunler))
    W = Z.dropna(subset=["fark"]); sec = W.sample(min(5, len(W)), random_state=DTI_AYAR["oz_tohum"]); sat = []
    for r in sec.itertuples():
        d = H[r.sembol]; g = pd.Timestamp(r.giris); i = takvim.get_loc(g); c_t = takvim[i + 59]
        o = float(d.Open.loc[g]); cc = d.Close[(d.index <= c_t) & (d.index > takvim[max(0, i + 59 - 5)] - pd.Timedelta(days=1))].dropna()
        r60 = float(cc.iloc[-1] / o - 1) if len(cc) else np.nan
        es = bool(np.isfinite(r60) and abs(r60 - float(r.r60)) < 1e-9)
        sat.append({"sembol": r.sembol, "giris": str(g.date()), "cikis_gunu": str(c_t.date()), "esit": es,
                    **({} if sahte else {"r60_panel": float(r.r60), "r60_ham": r60})})
    hucre = {}
    S = Z[(Z.sinif == "SAGLAM")].dropna(subset=["s_fark"])
    for h in ("2023-24", "2025-26"):
        x = S[S.yil == h].s_fark.to_numpy(float)
        hucre[h] = {"n": int(len(x)), "ort": float(np.mean(x)) if len(x) else None}
    x = S.s_fark.to_numpy(float); hucre["birlesik"] = {"n": int(len(x)), "ort": float(np.mean(x)) if len(x) else None}
    return {"r60": sat, "r60_esit": int(sum(o["esit"] for o in sat)), "hucre_ayri_kod": hucre}


def dti_kos(sahte: bool = False, dur_atla: bool = False) -> Dict[str, Any]:
    """dur_atla yalnız sahte koşuda (kod yolunun DUR şartından sonraki kısmını rastgele r60 ile sınamak için); gerçek koşuda yasak."""
    if dur_atla and not sahte:
        raise DtiHata("dur_atla yalnız sahte koşuda")
    import IZ_KARNE  # noqa: WPS433
    import BOFA_IZI as BI  # noqa: WPS433
    dti_log_kur(); DT = dti_dt()
    if not sahte and os.path.exists(DTI_YOL["sonuc"]):
        raise DtiHata(f"sonuç dosyası zaten var ({DTI_YOL['sonuc']}): kos ikinci kez çalışmaz")
    IZ_KARNE.ik_kontrol_kapisi(DTI_YOL["onkayit"])
    if sahte:
        git = "SAHTE KOŞU (ön kayıt git denetimi atlandı)"
    else:
        if not os.path.exists(os.path.join(DTI_YOL["isaret"], "dt_kos")):
            raise DtiHata("işaret dosyası dt_kos yok (ana model ön kaydı commit edince oluşturur)")
        git = _dti_onkayit_dogrula()
    dtilog.info("kontrol kapısı geçti; ön kayıt %s; sahte=%s", git, sahte)
    Hz = dti_hazirla(); Y, P, J, A = Hz["Y"], Hz["P"], Hz["J"], Hz["A"]
    if sahte:
        rng = np.random.default_rng(DTI_AYAR["sahte_tohum"]); R = P["R"]; Sx = np.full_like(R, np.nan); fin = np.isfinite(R)
        Sx[fin] = rng.normal(0.0, 0.3, int(fin.sum())); P = dict(P, R=Sx); del R
    cikti = (DTI_YOL["sahte"] + ("_tam" if dur_atla else "")) if sahte else DTI_DIZIN
    os.makedirs(cikti, exist_ok=True)
    s_yol = os.path.join(cikti, "dip_temel_ileri.json"); r_yol = os.path.join(cikti, "DIP_TEMEL_ILERI_RAPOR.md")
    n_s = int(((Y.sinif == "SAGLAM") & Y.olculur).sum())
    S_: Dict[str, Any] = {"surum": DTI_SURUM, "sahte": sahte, "ayar_sha256": dti_ayar_sha(), "dt2_esik_sha256": DT.dt2_esik_sha(),
                          "onkayit_git": git, "kod_sha256": dti_sha(os.path.join(DTI_DIZIN, "dip_temel_ileri.py")),
                          "dip_temel_sha256": dti_sha(DTI_YOL["dt"]), "onkayit_sha256": dti_sha(DTI_YOL["onkayit"]),
                          "fiyat_kopya_sha256": J.get("kopya_sha"), "fiyat_kaynak_sha256": J.get("kaynak_sha"), "sec_tam_sha256": dti_sha(DTI_YOL["sec_tam"]),
                          "en_gec_fiyat": str(max(d.index.max() for d in Hz["V"].values()).date()), "sec_kullanilan_en_gec_filed": str(A.filed.max().date()),
                          "n_saglam_olculebilir": n_s, "zaman": str(pd.Timestamp.now())}
    if n_s < DTI_AYAR["n_min"] and not dur_atla:
        S_["karar"] = {"karar": "DUR: ÖLÇÜLMEZ", "neden": f"SAĞLAM ölçülebilir dip olayı {n_s} < {DTI_AYAR['n_min']}"}
        _jyaz(s_yol, S_); dti_rapor(S_, r_yol); return S_
    Z = dti_olc(Y, P); Z = DT.dt2_temel_tek(Z, P)
    S_["en_gec_cikis"] = str(max(Z.cikis).date())
    hucreler = list(DTI_AYAR["hucre"])
    C = {h: DT._dt_hucre(Z[(Z.sinif == "SAGLAM") & (Z.yil == h)], "s_fark", "s_esli_r60", "s_sira", "_s_esler") for h in hucreler}
    Bl = DT._dt_hucre(Z[Z.sinif == "SAGLAM"], "s_fark", "s_esli_r60", "s_sira", "_s_esler")
    S_["ana"] = {"hucre": C, "birlesik": Bl, "es_tur": {k: int(n) for k, n in Z[Z.sinif == "SAGLAM"].s_es_tur.value_counts().items()}}
    k = DT.dt_karar(C, Bl)
    etiket = {"AÇIK VERİDE ADAY": "ADAY"}.get(k["karar"], k["karar"])
    if etiket == "ADAY" and k["donemsel"]:
        etiket = "ADAY (DÖNEMSEL)"
    S_["karar"] = dict(k, karar=etiket, dt_karar_ham=k["karar"])
    S_["zayif_zayif"] = {"hucre": {h: DT._dt_hucre(Z[(Z.sinif == "ZAYIF") & (Z.yil == h)], "z_fark", "z_esli_r60", "z_sira", "_z_esler") for h in hucreler},
                         "birlesik": DT._dt_hucre(Z[Z.sinif == "ZAYIF"], "z_fark", "z_esli_r60", "z_sira", "_z_esler"),
                         "es_tur": {kk: int(n) for kk, n in Z[Z.sinif == "ZAYIF"].z_es_tur.value_counts().items()}}
    S_["ikinci"] = {}
    for h in hucreler + ["birlesik"]:
        W = Z if h == "birlesik" else Z[Z.yil == h]
        Zs, Zz = W[W.sinif == "SAGLAM"].dropna(subset=["fark"]), W[W.sinif == "ZAYIF"].dropna(subset=["fark"])
        S_["ikinci"][h] = BI.dp_fark_boot(Zs.fark.to_numpy(float), DT._dt2_ay(Zs), Zz.fark.to_numpy(float), DT._dt2_ay(Zz),
                                          DTI_AYAR["bootstrap"], DTI_AYAR["tohum"])
    S_["bilgi"] = {}
    for kk in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK"):
        S_["bilgi"][kk] = {"toplam": DT._dt_bilgi(Z[Z.sinif == kk]), **{h: DT._dt_bilgi(Z[(Z.sinif == kk) & (Z.yil == h)]) for h in hucreler}}
        S_["bilgi"][kk]["hucre_std"] = DT._dt_hucre(Z[Z.sinif == kk], "fark", "esli_r60", "sira", "_esler") if (Z.sinif == kk).sum() else {"n": 0}
    S_["bilgi"]["T"] = {}
    for b in ("T1", "T2", "T3"):
        S_["bilgi"]["T"][b] = {str(v): DT._dt_bilgi(Z[Z[b] == v]) for v in (1.0, 0.0)}
        S_["bilgi"]["T"][b]["yok"] = DT._dt_bilgi(Z[Z[b].isna()])
        for v in (1.0, 0.0):
            W = Z[(Z[b] == v)].dropna(subset=["fark"])
            S_["bilgi"]["T"][b][str(v)]["boot"] = DT._dt2_tek_boot(W.fark.to_numpy(float), DT._dt2_ay(W), DTI_AYAR["bootstrap"], DTI_AYAR["tohum"])
    S_["bilgi"]["temel_tek"] = {}
    for h in hucreler + ["birlesik"]:
        W = (Z if h == "birlesik" else Z[Z.yil == h]).dropna(subset=["temel_tek"])
        S_["bilgi"]["temel_tek"][h] = DT._dt2_tek_boot(W.temel_tek.to_numpy(float), DT._dt2_ay(W), DTI_AYAR["bootstrap"], DTI_AYAR["tohum"])
    oz = dti_oz_denetim(Z, sahte)
    hata: List[str] = []
    if oz["r60_esit"] != len(oz["r60"]) and not sahte:
        hata.append(f"öz denetim r60: {oz['r60_esit']} / {len(oz['r60'])} eşit")
    for h, o in oz["hucre_ayri_kod"].items():
        ref = S_["ana"]["birlesik"] if h == "birlesik" else S_["ana"]["hucre"][h]
        if o["n"] != ref.get("n", 0) or (o["ort"] is not None and abs(o["ort"] - ref.get("ort_fark", np.nan)) > 1e-12):
            hata.append(f"öz denetim hücre {h}: ayrı kod n {o['n']} ort {o['ort']} / json n {ref.get('n')} ort {ref.get('ort_fark')}")
    S_["oz_denetim"] = oz; S_["oz_denetim_hata"] = hata
    if not sahte:
        try:
            S_["dt2_onceki"] = json.load(open(DTI_YOL["dt2_json"], encoding="utf-8"))
            S_["dt2_onceki"] = {kk: S_["dt2_onceki"].get(kk) for kk in ("karar", "ana", "ikinci")}
        except (OSError, ValueError) as ex:
            S_["dt2_onceki"] = {"hata": str(ex)}
        Z.drop(columns=["es_idx", "es_sinif"]).to_pickle(DTI_YOL["satir"])
        S_["satir_sha256"] = dti_sha(DTI_YOL["satir"])
    _jyaz(s_yol, S_)
    dtilog.info("sonuç: %s | %s", s_yol, S_["karar"]["karar"] if not sahte else "(sahte; basılmaz)")
    dti_rapor(S_, r_yol)
    return S_


# ================================================================ 6) RAPOR
def _p(x: Any, n: int = 1) -> str:
    try:
        return "—" if x is None or not np.isfinite(float(x)) else f"{100 * float(x):+.{n}f}".replace(".", ",")
    except (TypeError, ValueError):
        return "—"


def _satir(ad: str, o: Dict[str, Any]) -> str:
    if not o.get("n"):
        return f"| {ad} | 0 | | | | | | | | |"
    return (f"| {ad} | {o['n']} | {o.get('hisse', '')} | {_p(o['ort_r60'])} | {_p(o['ort_esli'])} | {_p(o['ort_fark'])} | {_p(o['medyan_fark'])} | "
            f"[{_p(o['alt95'])}, {_p(o['ust95'])}] | {o['sira']:.3f} | {_p(o.get('kazanan'), 0)} |")


def dti_rapor(S: Dict[str, Any], yol: str) -> str:
    bas = ["| hücre | n | hisse | r60 ort | eş ort | fark | ortanca fark | %95 GA | sıra | eşten iyi |", "|---|---|---|---|---|---|---|---|---|---|"]
    sat = ["# DİP KURULUMU + SAĞLAM TEMEL — İLERİ TEST RAPORU (giriş 2023-01-01+, r60 penceresi <= 2026-08-31)", "",
           f"{S['surum']}." + (" **SAHTE KOŞU (r60 rastgele; sonuç değildir)**" if S.get("sahte") else ""),
           f"Ön kayıt {S.get('onkayit_git')}. Ayar mührü {S['ayar_sha256']}; DT2_ESIK {S['dt2_esik_sha256']}.", "",
           "Kaçıncı yöntem: DIP_TEMEL2 (bu sorunun 2. yöntemi) AYNEN, yeni veride ileri test (yöntem değişikliği yok, tek koşu).", "",
           f"## KARAR: {S['karar']['karar']}", ""]
    if "ana" not in S:
        sat += [f"- {S['karar'].get('neden')}", ""]
    else:
        k = S["karar"]
        sat += ["## ANA: SAĞLAM dip − SAĞLAM eşler (r60, puan)", ""] + bas
        for h, o in list(S["ana"]["hucre"].items()) + [("BİRLEŞİK", S["ana"]["birlesik"])]:
            sat.append(_satir(h, o))
        sat += ["", f"- eş türü: {S['ana']['es_tur']} (saglam = >= 5 SAĞLAM eş; butun = bütün hücre eşleri)",
                f"- anlamlı ters hücre (n >= 30, üst uç < 0): {k['anlamli_ters_hucre'] or 'yok'}; hücre farkı z = "
                f"{'—' if k['z_hucre_farki'] is None else round(k['z_hucre_farki'], 2)}; dönemsel: {k['donemsel']}",
                "- Kural: birleşik alt uç > 0 ve anlamlı ters hücre yok -> ADAY; birleşik üst uç < 5 puan -> TUTMADI; öteki -> ÖLÇÜLEMEDİ.", ""]
        if S.get("dt2_onceki") and S["dt2_onceki"].get("ana"):
            d2 = S["dt2_onceki"]
            sat += ["### Yan yana: açık veri 2016-22 (DIP_TEMEL2, aynı tanım)", ""] + bas
            for h, o in list(d2["ana"]["hucre"].items()) + [("BİRLEŞİK 2016-22", d2["ana"]["birlesik"])]:
                sat.append(_satir(h, o))
            sat += ["", f"- 2016-22 kararı: {d2['karar'].get('karar')}", ""]
        sat += ["## İKİNCİ: SAĞLAM dip − ZAYIF dip (standart eşli fark farkı, puan)", "", "| hücre | n SAĞLAM / ZAYIF | fark | %95 GA |", "|---|---|---|---|"]
        for h, i in S["ikinci"].items():
            sat.append(f"| {h} | {i.get('n1')} / {i.get('n2')} | {_p(i.get('fark'))} | [{_p(i.get('alt95'))}, {_p(i.get('ust95'))}] |")
        sat += ["", "## BİLGİ: ZAYIF dip − ZAYIF eşler (aynı kural; eşi < 5 ise bütün eşler)", ""] + bas
        for h, o in list(S["zayif_zayif"]["hucre"].items()) + [("BİRLEŞİK", S["zayif_zayif"]["birlesik"])]:
            sat.append(_satir(h, o))
        sat += ["", f"- eş türü: {S['zayif_zayif']['es_tur']}", "", "## BİLGİ (standart eşli fark, bütün eşler)", "",
                "| sınıf | dönem | n | ort fark | ortanca fark | r60 ort | r60 ortanca | eşten iyi | r60>=+%50 | r60<=-%30 |", "|---|---|---|---|---|---|---|---|---|---|"]
        for c in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK"):
            for y in ["toplam"] + list(DTI_AYAR["hucre"]):
                o = S["bilgi"][c][y]
                if o.get("n"):
                    sat.append(f"| {c} | {y} | {o['n']} | {_p(o['ort_fark'])} | {_p(o['medyan_fark'])} | {_p(o['r60_ort'])} | {_p(o['r60_medyan'])} | "
                               f"{_p(o['es_ust_pay'], 0)} | {_p(o['p_r60_50'], 0)} | {_p(o['p_r60_m30'], 0)} |")
        sat += ["", "Sınıf standart hücreleri (%95 GA, ay kümeli): " + "; ".join(
            f"{c} n {S['bilgi'][c]['hucre_std'].get('n')} fark {_p(S['bilgi'][c]['hucre_std'].get('ort_fark'))} "
            f"[{_p(S['bilgi'][c]['hucre_std'].get('alt95'))}, {_p(S['bilgi'][c]['hucre_std'].get('ust95'))}]" for c in ("SAGLAM", "ZAYIF", "EKSIK", "VERI_YOK")), "",
                "### T bileşenleri tek tek (standart eşli fark)", "", "| bileşen | değer | n | ort fark | %95 GA | ortanca fark |", "|---|---|---|---|---|---|"]
        for b in ("T1", "T2", "T3"):
            for e, ad in (("1.0", "sağlıyor"), ("0.0", "sağlamıyor"), ("yok", "yok")):
                o = S["bilgi"]["T"][b][e]; bt = o.get("boot", {})
                sat.append(f"| {b} | {ad} | {o.get('n', 0)} | {_p(o.get('ort_fark'))} | "
                           f"{'[' + _p(bt.get('alt95')) + ', ' + _p(bt.get('ust95')) + ']' if bt.get('alt95') is not None else '—'} | {_p(o.get('medyan_fark'))} |")
        sat += ["", "### 'Sağlam temel tek başına' (dip hücrelerinde SAĞLAM eşler − bütün eşler)", "", "| hücre | n | fark | %95 GA |", "|---|---|---|---|"]
        for h, o in S["bilgi"]["temel_tek"].items():
            sat.append(f"| {h} | {o.get('n')} | {_p(o.get('ort'))} | [{_p(o.get('alt95'))}, {_p(o.get('ust95'))}] |")
        oz = S["oz_denetim"]
        sat += ["", "## ÖZ DENETİM", "", f"- r60 ham kopyadan ayrı kodla: {oz['r60_esit']} / {len(oz['r60'])} eşit", "",
                "| sembol | giriş | çıkış günü | r60 panel | r60 ham | eşit |", "|---|---|---|---|---|---|"]
        for o in oz["r60"]:
            sat.append(f"| {o['sembol']} | {o['giris']} | {o['cikis_gunu']} | {_p(o.get('r60_panel'), 2)} | {_p(o.get('r60_ham'), 2)} | {o['esit']} |")
        sat += ["", "- ANA hücre ortalamaları satırlardan ayrı kodla: " + "; ".join(
            f"{h} n {o['n']} {_p(o['ort'])}" for h, o in oz["hucre_ayri_kod"].items()), ""]
    sat += ["## KESİK DENETİMİ", "", f"- okunan en geç fiyat: {S['en_gec_fiyat']}; kullanılan en geç SEC bildirimi: {S['sec_kullanilan_en_gec_filed']}; "
            f"en geç ölçüm çıkışı: {S.get('en_gec_cikis', '—')} (assert <= 2026-08-31); olayda yalnız filed < kurulum günü", "",
            "## SINIRLAR", "",
            "- Yaşayan evren (DT2 evreni = islenmis-veri V_ABD, bugün işlem görenler): batan dip hisseleri yok; mutlak getiriler yukarı yanlı, ZAYIF daha çok.",
            "- V_ABD2'de bulunmayan 10 DT2 sembolü evrende yok (dti_sayim.json fiyat.v2de_yok).",
            "- Yalnız ABD; 60 gün; XBRL kapsaması küçük / yabancı (IFRS) şirketlerde eksik (VERİ YOK / EKSİK).",
            "- Geçen sonuç ADAY'dır (iz değil); İZ için kasa kuralı (iki-üç iz birlikte) geçerli.", "",
            "## KONTROL LİSTESİ", "", "Ön kayıttaki K1-K14 tablosu (DIP_TEMEL_ILERI_ON_KAYIT.md) geçerli; kapı kos başında geçti.", "",
            "## HATA", ""]
    sat += [f"- {h}" for h in S.get("oz_denetim_hata", [])] or ["- Koşu içinde otomatik denetimde hata bulunmadı (ayrıntı alt ajan raporunda)."]
    sat.append("")
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    open(yol, "w", encoding="utf-8").write("\n".join(sat))
    return yol


# ================================================================ ÇAKIŞMA KAPISI
def _cakisma_kontrol_dti(_once=_CK_ONCE_DTI, _dosya="dip_temel_ileri.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT", {})
    atla = ("_CK_ONCE_DTI", "_CK_KAYIT", "_cakisma_kontrol_dti", "In", "Out", "_", "_i", "_ii", "_iii", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "hashlib", "importlib", "json", "logging", "pickle", "subprocess", "time", "annotations", "Any", "Dict",
           "List", "Optional", "Tuple", "_p", "_jyaz", "_pkl_yaz", "_norm", "_satir", "SCR", "UA")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla
               and not (k.startswith("_i") and k[2:].isdigit()) and not (k.startswith("_") and k[1:].isdigit())]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_dti()

if __name__ == "__main__" and "get_ipython" not in globals():
    import argparse
    ap = argparse.ArgumentParser(description=DTI_SURUM)
    ap.add_argument("komut", choices=["indir", "say", "kos_sahte", "kos_sahte_tam", "kos", "sha"])
    a_ = ap.parse_args()
    try:
        if a_.komut == "sha":
            print(dti_ayar_sha())
        elif a_.komut == "indir":
            o = dti_indir(); print(json.dumps({k: v for k, v in o.items() if k != "eslesmeyen_sembol"}, ensure_ascii=False, indent=1))
        elif a_.komut == "say":
            o = dti_say(); print(json.dumps({k: o[k] for k in ("olay", "hisse", "dur_sarti")}, ensure_ascii=False, indent=1))
        elif a_.komut == "kos_sahte_tam":
            o = dti_kos(sahte=True, dur_atla=True); print("sahte (DUR atlanmış) koşu tamam (sonuç basılmaz):", DTI_YOL["sahte"] + "_tam", "| öz denetim hata:", len(o.get("oz_denetim_hata", [])))
        elif a_.komut == "kos_sahte":
            o = dti_kos(sahte=True); print("sahte koşu tamam (sonuç basılmaz):", DTI_YOL["sahte"], "| öz denetim hata:", len(o.get("oz_denetim_hata", [])))
        else:
            o = dti_kos(); print(o["karar"]["karar"])
    except (DtiHata, RuntimeError, AssertionError, OSError, KeyError, ValueError) as ex:
        dti_log_kur(); dtilog.error("DURDU: %s: %s", type(ex).__name__, ex); sys.exit(1)
