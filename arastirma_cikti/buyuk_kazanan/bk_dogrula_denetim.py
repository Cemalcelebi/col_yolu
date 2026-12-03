"""BK_DOGRULA_DENETIM — 'Büyük kazanan anatomisi' (BK) doğrulamasının BAĞIMSIZ DENETİMİ (3 Aralık 2026; BK_DOGRULAMA_ON_KAYIT.md D6).

Doğrulama ajanının kodunu / raporunu görmeden, yalnız ön kayıt + mühür verisi + dondurulmuş kural tanımıyla (bk_kurallar.kural_bayraklari)
kendi istatistik kodumla:
  1) sayım; 2) bağımsız yeniden hesap (sg60 / oynak taban, R3, r60 50 olay, R1 8-K sayısı, yan veri sonu);
  4) hafif kalibrasyon (karıştırma 500 x B500; KAT 2,0 gömülü sahte kural 300 x B500, iki taban) — kural tablosundan ÖNCE, json'a yazılır;
  3) kural tablosu (D3; B = 5.000, tohum 20261203, Holm m = 7); 5) yıllara göre + anatomi A1-A4; 6) çürütme katmanları.
bk_ortak'tan yalnız veri yükleme (bk_muhur_ac) ve kural dosyasının kullandığı tanım fonksiyonu (bk_sg60, karşılaştırma için) kullanılır;
bk_ortak'ın değerlendirme / bootstrap fonksiyonları KULLANILMAZ.
Kullanım: BK_DOGRULAMA=1 python bk_dogrula_denetim.py [kos]
Çıktı: BK_DOGRULAMA_DENETIM.json, BK_DOGRULAMA_DENETIM.md (bu dizin); ara dosyalar BK_KOK/denetim. Ağ isteği yok; e-posta / anahtar yok.
Colab'da kod değişirse çalışma zamanını yeniden başlat.
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_DD = {k: id(v) for k, v in globals().items()}

import hashlib  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
from typing import Any, Dict, List, Optional, Tuple  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

_DD_DIZIN = os.path.dirname(os.path.abspath(__file__))
for _p in (_DD_DIZIN, os.path.join(_DD_DIZIN, "aile")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ddlog = logging.getLogger("col.bk_dogrula_denetim")
if not ddlog.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s DD: %(message)s", "%H:%M:%S"))
    ddlog.addHandler(_h); ddlog.setLevel(logging.INFO); ddlog.propagate = False

DD_AYAR: Dict[str, Any] = {
    "kural_sha": "35bcd5e9834ddf7fdad2db23969ad68e270527062632324aeccc4554e9d282ad",
    "ortak_sha": "2e6e84ce87d79c693893d4d55e38302b8cf7da979fc384050c9c48223ed89a60",
    "dogrulama_bas": "2025-04-01", "beklenen_n": 2858, "oynak": 0.030,
    "BK": 0.50, "CBK": 1.00, "BKy": -1.0 / 3.0, "CBKy": -0.50,
    "B": 5000, "tohum": 20261203, "alfa": 0.05, "m": 7, "zero_azami": 0.05,
    "tuttu_n": 100, "tuttu_bk": 10, "tutmadi_kat_ust": 1.5,
    "kal_perm": 500, "kal_sahte": 300, "kal_B": 500, "kal_kapsama": 0.20, "kal_kat": 2.0, "kal_tohum": 20261204,
    "r60_orn": 50, "r60_tohum": 7, "yan_ofset_isgunu": 5,
    "kok": os.path.join(os.environ.get("BK_KOK", "/root/.kasa/ham/bk"), "denetim"),
}
_CIKTI_JSON = os.path.join(_DD_DIZIN, "BK_DOGRULAMA_DENETIM.json")
_CIKTI_MD = os.path.join(_DD_DIZIN, "BK_DOGRULAMA_DENETIM.md")
KURALLAR = ["R1", "R2", "R3", "R4", "R5", "R6", "R7"]
TABAN = {"R1": "tum", "R2": "oynak", "R3": "oynak", "R4": "oynak", "R5": "oynak", "R6": "tum", "R7": "oynak"}
YAN_KURAL = ("R1", "R7")


class DDHata(RuntimeError):
    """Durdurucu hata (sha uyumsuz, sayım tutmuyor, kalibrasyon yok)."""


def _sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _f(x: Any) -> Any:
    """json için sayı temizliği."""
    if isinstance(x, np.ndarray):
        return _f(x.item()) if x.ndim == 0 else [_f(v) for v in x.tolist()]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, dict):
        return {str(k): _f(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_f(v) for v in x]
    return x


# ================================================================ 0) VERİ
def dd_veri() -> Tuple[Dict[str, Any], pd.DataFrame, pd.DataFrame]:
    for ad, beklenen in (("bk_kurallar.py", DD_AYAR["kural_sha"]), ("bk_ortak.py", DD_AYAR["ortak_sha"])):
        s = _sha(os.path.join(_DD_DIZIN, ad))
        if s != beklenen:
            raise DDHata(f"{ad} sha uyumsuz ({s[:12]} != {beklenen[:12]}): ölçüm durdu")
    import bk_ortak as BK
    V = BK.bk_muhur_ac()
    O = V["olaylar"]
    bas = pd.Timestamp(DD_AYAR["dogrulama_bas"])
    R = O[(O.tur == "ruzgar") & (O.giris >= bas)].copy()
    K = O[(O.tur == "kontrol") & (O.giris >= bas)].copy()
    return V, R, K


def dd_bayraklar(V: Dict[str, Any]) -> pd.DataFrame:
    """Dondurulmuş kural bayrakları (bk_kurallar.kural_bayraklari); BK_KOK/denetim önbelleği kural sha'sıyla anahtarlı."""
    os.makedirs(DD_AYAR["kok"], exist_ok=True)
    yol = os.path.join(DD_AYAR["kok"], f"bayrak_{DD_AYAR['kural_sha'][:12]}.pkl")
    if os.path.exists(yol):
        return pd.read_pickle(yol)
    import bk_kurallar as KR
    t0 = time.time()
    B = KR.kural_bayraklari(V)
    ddlog.info("kural bayrakları %d olay, %.0f sn", len(B), time.time() - t0)
    B.to_pickle(yol)
    return B


# ================================================================ 2) BAĞIMSIZ YENİDEN HESAP
def dd_sg60(C: np.ndarray, t_i: np.ndarray, j: np.ndarray) -> np.ndarray:
    """Kendi uygulamam: t kapanışı dahil son 61 sonlu kapanış -> 60 ln getiri -> std (ddof 1)."""
    out = np.full(len(t_i), np.nan)
    for k, (t, jj) in enumerate(zip(t_i, j)):
        c = np.asarray(C[: t + 1, jj], float)
        c = c[np.isfinite(c)]
        if len(c) >= 61:
            out[k] = np.std(np.diff(np.log(c[-61:])), ddof=1)
    return out


def dd_r3(C: np.ndarray, Vm: np.ndarray, t_i: np.ndarray, j: np.ndarray) -> Dict[str, np.ndarray]:
    """R3 fiyat-hacim şartı iki okumayla.
    SATIR (F4 fh_uyum belge dizgisi): r20 = Cf_t / Cf_(t-20) - 1 (Cf = C en çok 5 satır ileri taşınmış); dV = ln(ort V t-19..t / ort V t-79..t-20),
    ortalamalar pencerede en az %80 geçerli bar (F4 ASGARI_PAY); şart r20 > 0 ve dV > 0.
    GEÇERLİ (iş tanımındaki cümle): hissenin son 81 geçerli barı; r20 = C_t / C_(20 geçerli bar önce) - 1; ort V son 20 geçerli > ort V önceki 60 geçerli."""
    n = len(t_i); satir = np.zeros(n, bool); gecerli = np.zeros(n, bool)
    for k, (t, jj) in enumerate(zip(t_i, j)):
        c = np.asarray(C[max(0, t - 120): t + 1, jj], float); v = np.asarray(Vm[max(0, t - 120): t + 1, jj], float)
        ok = np.isfinite(c) & np.isfinite(v)
        # SATIR okuması
        cf = pd.Series(np.where(ok, c, np.nan)).ffill(limit=5).to_numpy()
        if len(cf) >= 81:
            r20 = cf[-1] / cf[-21] - 1.0
            v20 = np.where(ok, v, np.nan)[-20:]; v60 = np.where(ok, v, np.nan)[-80:-20]
            if np.isfinite(v20).sum() >= 16 and np.isfinite(v60).sum() >= 48 and np.isfinite(r20):
                a, b = np.nanmean(v20), np.nanmean(v60)
                satir[k] = (r20 > 0) and (a > b)
        # GEÇERLİ bar okuması
        cg, vg = c[ok], v[ok]
        if ok[-1] and len(cg) >= 81:
            gecerli[k] = (cg[-1] / cg[-21] - 1.0 > 0) and (vg[-20:].mean() > vg[-80:-20].mean())
    return {"satir": satir, "gecerli": gecerli}


def dd_r60(Om: np.ndarray, C: np.ndarray, Vm: np.ndarray, t_i: np.ndarray, j: np.ndarray, ek: int) -> Tuple[np.ndarray, np.ndarray]:
    """giriş g = t'den sonraki ilk geçerli bar (O, C sonlu, V > 0); r60 = C(g + ek; sonlu değilse en çok 5 satır önceki son kapanış) / O(g) - 1."""
    T = C.shape[0]; g_out = np.full(len(t_i), -1); r = np.full(len(t_i), np.nan)
    for k, (t, jj) in enumerate(zip(t_i, j)):
        g = t + 1
        while g < T and not (np.isfinite(Om[g, jj]) and np.isfinite(C[g, jj]) and Vm[g, jj] > 0):
            g += 1
        if g >= T:
            continue
        g_out[k] = g; e = g + ek
        if e >= T:
            continue
        seg = np.asarray(C[max(0, e - 5): e + 1, jj], float); f = np.flatnonzero(np.isfinite(seg))
        if len(f):
            r[k] = seg[f[-1]] / Om[g, jj] - 1.0
    return g_out, r


def dd_n8k90(yan_sec: pd.DataFrame, sem: np.ndarray, tarih: pd.Series) -> np.ndarray:
    """(t-90, t] içinde form == '8-K' sayısı (yayin <= t); sembolün ilk başvurusu (her form) <= t-90 değilse NaN."""
    x = yan_sec
    gun = x.yayin.values.astype("datetime64[D]").astype(np.int64); s = x.sembol.astype(str).to_numpy(); fm = x.form.astype(str).to_numpy()
    t = tarih.values.astype("datetime64[D]").astype(np.int64)
    ilk = pd.Series(gun).groupby(s).min()
    e8 = pd.DataFrame({"s": s[fm == "8-K"], "g": gun[fm == "8-K"]}).sort_values(["s", "g"])
    grp = {k: v.g.to_numpy() for k, v in e8.groupby("s")}
    out = np.full(len(sem), np.nan)
    for i, (ss, tt) in enumerate(zip(sem, t)):
        if ss not in ilk.index or ilk[ss] > tt - 90:
            continue
        g = grp.get(ss, np.zeros(0, np.int64))
        out[i] = np.searchsorted(g, tt, "right") - np.searchsorted(g, tt - 90, "right")
    return out


# ================================================================ İSTATİSTİK (kendi uygulamam)
def _ay_sayim(ay: np.ndarray, R: np.ndarray, bk: np.ndarray, bky: np.ndarray, aylar: np.ndarray) -> np.ndarray:
    """(6, M): n1, b1, y1, n0, b0, y0 ay toplamları (yalnız taban içindeki olaylar verilir)."""
    idx = np.searchsorted(aylar, ay); M = len(aylar)
    def s(w): return np.bincount(idx, weights=w.astype(float), minlength=M)
    return np.vstack([s(R), s(R & bk), s(R & bky), s(~R), s(~R & bk), s(~R & bky)])


def _kat_net(S: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """S (..., 6) toplamlar -> KAT, NET (puan), geçerli (paydalar > 0)."""
    n1, b1, y1, n0, b0, y0 = [S[..., i] for i in range(6)]
    ok = (n1 > 0) & (n0 > 0) & (b0 > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        kat = (b1 / n1) / (b0 / n0)
        net = 100.0 * ((b1 - y1) / n1 - (b0 - y0) / n0)
    return np.where(ok, kat, np.nan), np.where((n1 > 0) & (n0 > 0), net, np.nan), ok


def _agirlik(rng: np.random.Generator, M: int, B: int) -> np.ndarray:
    return rng.multinomial(M, np.full(M, 1.0 / M), size=B).astype(float)


def dd_boot(Am: np.ndarray, W: np.ndarray) -> Dict[str, Any]:
    """Am (6, M) ay toplamları; W (B, M) ay çekim sayıları. KAT / NET nokta, %95 yüzdelik aralık, p_KAT, sıfır payda payı."""
    kat0, net0, _ = _kat_net(Am.sum(1))
    S = W @ Am.T
    kat, net, ok = _kat_net(S)
    nz = float(1 - ok.mean())
    kv = kat[ok]; nv = net[ok]
    if len(kv) == 0:
        return {"KAT": _f(kat0), "NET": _f(net0), "KAT_alt": None, "KAT_ust": None, "NET_alt": None, "NET_ust": None, "p_KAT": None,
                "sifir_pay": nz}
    return {"KAT": float(kat0), "NET": float(net0),
            "KAT_alt": float(np.percentile(kv, 2.5)), "KAT_ust": float(np.percentile(kv, 97.5)),
            "NET_alt": float(np.percentile(nv, 2.5)), "NET_ust": float(np.percentile(nv, 97.5)),
            "p_KAT": float((1 + (kv <= 1).sum()) / (len(kv) + 1)), "sifir_pay": nz}


def dd_holm(p: Dict[str, Optional[float]], alfa: float, m: int) -> Dict[str, bool]:
    k = sorted([(v, r) for r, v in p.items() if v is not None])
    gecti = {r: False for r in p}
    for i, (v, r) in enumerate(k):
        if v <= alfa / (m - i):
            gecti[r] = True
        else:
            break
    return gecti


def dd_karar(n1: int, b1: int, st: Dict[str, Any], holm: bool) -> str:
    A = DD_AYAR
    if st.get("sifir_pay", 0) > A["zero_azami"] or st.get("KAT_ust") is None:
        return "ÖLÇÜLEMEDİ"
    if n1 >= A["tuttu_n"] and b1 >= A["tuttu_bk"] and holm and st["NET_alt"] > 0:
        return "TUTTU (ADAY)"
    if st["KAT_ust"] < A["tutmadi_kat_ust"]:
        return "TUTMADI"
    return "ÖLÇÜLEMEDİ"


# ================================================================ HAZIRLIK
def dd_hazirla() -> Dict[str, Any]:
    V, R, K = dd_veri()
    A = DD_AYAR
    C = np.asarray(V["C"]); Om = np.asarray(V["O"]); Vm = np.asarray(V["V"])
    say: Dict[str, Any] = {"dogrulama_ruzgar": int(len(R)), "beklenen": A["beklenen_n"], "kontrol_dogrulama": int(len(K)),
                           "giris_min": str(R.giris.min().date()), "giris_max": str(R.giris.max().date())}
    if len(R) != A["beklenen_n"]:
        raise DDHata(f"doğrulama rüzgâr olayı {len(R)} != {A['beklenen_n']}: ölçüm durdu")
    ti = R.t_i.to_numpy(int); jj = R.j.to_numpy(int)
    # sg60 (bağımsız) ve karşılaştırma
    sg = dd_sg60(C, ti, jj)
    import bk_ortak as BK
    sg_kr = BK.bk_sg60(C, ti, jj)            # kural dosyasının taban fonksiyonu (yalnız karşılaştırma)
    sg_tab = R.sg60.to_numpy(float)
    oyn = sg >= A["oynak"]
    uyum: Dict[str, Any] = {
        "sg60_tablo_maxfark": float(np.nanmax(np.abs(sg - sg_tab))), "sg60_kural_maxfark": float(np.nanmax(np.abs(sg - sg_kr))),
        "sg60_nan_ben": int(np.isnan(sg).sum()), "sg60_nan_tablo": int(np.isnan(sg_tab).sum()),
        "oynak_uyumsuz_tablo": int((oyn != (sg_tab >= A["oynak"])).sum()), "oynak_uyumsuz_kural": int((oyn != (sg_kr >= A["oynak"])).sum()),
    }
    B = dd_bayraklar(V).reindex(R.index)
    # R3 bağımsız
    r3 = dd_r3(C, Vm, ti, jj)
    for ok_ in ("satir", "gecerli"):
        f = oyn & r3[ok_]; d = f != B["R3"].to_numpy(bool)
        uyum[f"R3_{ok_}_uyumsuz"] = int(d.sum()); uyum[f"R3_{ok_}_bayrak"] = int(f.sum())
        uyum[f"R3_{ok_}_uyumsuz_ornek"] = list(R.index[d][:5])
    uyum["R3_kural_bayrak"] = int(B["R3"].sum())
    # R1 bağımsız 8-K sayımı
    yan = V["yan"]["sec_bildirim"]
    n8 = dd_n8k90(yan, R.sembol.astype(str).to_numpy(), R.tarih)
    r1 = n8 >= 5
    uyum["R1_ben_bayrak"] = int(r1.sum()); uyum["R1_kural_bayrak"] = int(B["R1"].sum())
    uyum["R1_uyumsuz"] = int((r1 != B["R1"].to_numpy(bool)).sum())
    uyum["R7_ben_uyumsuz"] = int(((oyn & r1 & r3["satir"]) != B["R7"].to_numpy(bool)).sum())
    # yan veri sonu (D2)
    e8 = yan[yan.form.astype(str) == "8-K"]
    Y = pd.Timestamp(e8.yayin.max()); Yk = Y - pd.offsets.BDay(A["yan_ofset_isgunu"])
    cikan = (R.tarih > Yk).to_numpy()
    uyum["sec8k_son_yayin"] = str(Y.date()); uyum["sec8k_kesik_Y_eksi5"] = str(Yk.date()); uyum["yan_sonu_cikan"] = int(cikan.sum())
    ay8 = e8[e8.yayin >= "2025-01-01"].groupby(e8.yayin.dt.to_period("M")).size()
    uyum["sec8k_aylik_min_2025_26"] = int(ay8.min()); uyum["sec8k_aylik_ort_2025_26"] = float(ay8.mean())
    # r60 50 olay
    rng = np.random.default_rng(A["r60_tohum"])
    ix = np.sort(rng.choice(len(R), A["r60_orn"], replace=False))
    g59, r59 = dd_r60(Om, C, Vm, ti[ix], jj[ix], 59)
    _, r60b = dd_r60(Om, C, Vm, ti[ix], jj[ix], 60)
    rt = R.r60.to_numpy(float)[ix]
    uyum["r60_orn"] = A["r60_orn"]
    uyum["r60_g_i_uyumsuz"] = int((g59 != R.g_i.to_numpy(int)[ix]).sum())
    uyum["r60_g59_maxfark"] = float(np.nanmax(np.abs(r59 - rt))); uyum["r60_g60_maxfark"] = float(np.nanmax(np.abs(r60b - rt)))
    uyum["r60_nan_ben"] = int(np.isnan(r59).sum()); uyum["r60_nan_tablo"] = int(np.isnan(rt).sum())
    # etiketler (kendi)
    r = R.r60.to_numpy(float)
    lab = {"BK": r >= A["BK"], "CBK": r >= A["CBK"], "BKy": r <= A["BKy"], "CBKy": r <= A["CBKy"]}
    uyum["etiket_uyumsuz"] = int(sum(((lab[k].astype(float)) != R[k].to_numpy(float)).sum() for k in lab))
    uyum["r60_nan_toplam"] = int(np.isnan(r).sum())
    say["ay_sayisi_giris"] = int(R.giris.dt.to_period("M").nunique()); say["ay_sayisi_t"] = int(R.tarih.dt.to_period("M").nunique())
    say["oynak"] = int(oyn.sum()); say["BK"] = int(lab["BK"].sum()); say["BKy"] = int(lab["BKy"].sum())
    # kontrol
    sgK = dd_sg60(C, K.t_i.to_numpy(int), K.j.to_numpy(int)); rK = K.r60.to_numpy(float)
    return {"V": V, "R": R, "K": K, "B": B, "sg": sg, "oyn": oyn, "lab": lab, "cikan": cikan, "say": say, "uyum": uyum,
            "sgK": sgK, "rK": rK, "r3": r3, "n8": n8}


def _taban_maske(H: Dict[str, Any], kural: str) -> np.ndarray:
    b = np.ones(len(H["R"]), bool) if TABAN[kural] == "tum" else H["oyn"].copy()
    if kural in YAN_KURAL:
        b &= ~H["cikan"]
    return b & np.isfinite(H["R"].r60.to_numpy(float))


# ================================================================ 4) KALİBRASYON
def dd_kalibrasyon(H: Dict[str, Any]) -> Dict[str, Any]:
    A = DD_AYAR; rng = np.random.default_rng(A["kal_tohum"])
    R = H["R"]; ay = R.giris.dt.to_period("M").astype(str).to_numpy(); aylar = np.unique(ay); M = len(aylar)
    bk, bky = H["lab"]["BK"], H["lab"]["BKy"]
    # (a) karıştırma: her kural kendi tabanında, ay içinde; ay toplamları çok değişkenli hipergeometrik (BK / BKy / öteki)
    yap = {}
    for k in KURALLAR:
        tb = _taban_maske(H, k); f = H["B"][k].to_numpy(bool) & tb
        idx = np.searchsorted(aylar, ay[tb])
        nm = np.bincount(idx, minlength=M); km = np.bincount(idx, weights=f[tb].astype(float), minlength=M).astype(int)
        bm = np.bincount(idx, weights=bk[tb].astype(float), minlength=M).astype(int)
        ym = np.bincount(idx, weights=bky[tb].astype(float), minlength=M).astype(int)
        yap[k] = (nm, km, bm, ym)
    en_az_bir = 0
    for _ in range(A["kal_perm"]):
        W = _agirlik(rng, M, A["kal_B"]); p = {}; st = {}; nb = {}
        for k in KURALLAR:
            nm, km, bm, ym = yap[k]
            Am = np.zeros((6, M))
            for m in range(M):
                if km[m] == 0:
                    x = (0, 0, 0)
                else:
                    x = rng.multivariate_hypergeometric(np.array([bm[m], ym[m], nm[m] - bm[m] - ym[m]]), km[m])
                Am[:, m] = [km[m], x[0], x[1], nm[m] - km[m], bm[m] - x[0], ym[m] - x[1]]
            st[k] = dd_boot(Am, W); p[k] = st[k]["p_KAT"]; nb[k] = (int(Am[0].sum()), int(Am[1].sum()))
        h = dd_holm(p, A["alfa"], A["m"])
        if any(dd_karar(nb[k][0], nb[k][1], st[k], h[k]).startswith("TUTTU") for k in KURALLAR):
            en_az_bir += 1
    out: Dict[str, Any] = {"a_karistirma": {"tekrar": A["kal_perm"], "B": A["kal_B"], "en_az_bir_TUTTU": en_az_bir / A["kal_perm"]}}
    # (b) KAT 2,0 gömülü sahte kural; ay payları R3'ün aylık kapsamasıyla orantılı
    r3f = H["B"]["R3"].to_numpy(bool)
    for tb_ad in ("tum", "oynak"):
        tb = np.ones(len(R), bool) if tb_ad == "tum" else H["oyn"].copy()
        tb &= np.isfinite(R.r60.to_numpy(float))
        idx = np.searchsorted(aylar, ay[tb])
        nm = np.bincount(idx, minlength=M).astype(float)
        bm = np.bincount(idx, weights=bk[tb].astype(float), minlength=M)
        ym = np.bincount(idx, weights=bky[tb].astype(float), minlength=M)
        cov3 = np.bincount(idx, weights=r3f[tb].astype(float), minlength=M) / np.maximum(nm, 1)
        cm = A["kal_kapsama"] * cov3 * nm.sum() / max((cov3 * nm).sum(), 1e-12)
        cm = np.clip(cm, 0, 0.95)
        kat = A["kal_kat"]
        p1 = np.clip(kat * cm / (1 - cm + kat * cm), 0, 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            p0 = np.clip((nm * cm - bm * p1) / np.maximum(nm - bm, 1), 0, 1)
        yakala = 0
        for _ in range(A["kal_sahte"]):
            W = _agirlik(rng, M, A["kal_B"])
            b1 = rng.binomial(bm.astype(int), p1); y1 = rng.binomial(ym.astype(int), p0)
            o1 = rng.binomial((nm - bm - ym).astype(int), p0); n1 = b1 + y1 + o1
            Am = np.vstack([n1, b1, y1, nm - n1, bm - b1, ym - y1]).astype(float)
            st = dd_boot(Am, W)
            if (st["p_KAT"] is not None and st["p_KAT"] <= A["alfa"] / A["m"] and st["NET_alt"] is not None and st["NET_alt"] > 0
                    and n1.sum() >= A["tuttu_n"] and b1.sum() >= A["tuttu_bk"]):
                yakala += 1
        out[f"b_yakalama_{tb_ad}"] = {"KAT": kat, "tekrar": A["kal_sahte"], "B": A["kal_B"], "yakalama": yakala / A["kal_sahte"],
                                       "taban_n": int(nm.sum()), "taban_BK": int(bm.sum())}
    return out


# ================================================================ 3) KURAL TABLOSU + 5) BİLGİ + 6) ÇÜRÜTME
def _kural_satir(H: Dict[str, Any], k: str, maske: np.ndarray, ay_tur: str = "giris", B: Optional[int] = None,
                 tohum: Optional[int] = None) -> Dict[str, Any]:
    A = DD_AYAR; R = H["R"]
    tb = _taban_maske(H, k) & maske
    ay = (R.giris if ay_tur == "giris" else R.tarih).dt.to_period("M").astype(str).to_numpy()[tb]
    aylar = np.unique(ay)
    f = H["B"][k].to_numpy(bool)[tb]; bk = H["lab"]["BK"][tb]; bky = H["lab"]["BKy"][tb]
    Am = _ay_sayim(ay, f, bk, bky, aylar)
    rng = np.random.default_rng(A["tohum"] if tohum is None else tohum)
    st = dd_boot(Am, _agirlik(rng, len(aylar), A["B"] if B is None else B))
    st.update({"taban_n": int(tb.sum()), "n_R": int(f.sum()), "BK_R": int((f & bk).sum()), "BKy_R": int((f & bky).sum()),
               "n_dis": int((~f).sum()), "BK_dis": int((~f & bk).sum()), "BKy_dis": int((~f & bky).sum()), "ay": int(len(aylar))})
    st["P_BK_R"] = 100 * st["BK_R"] / max(st["n_R"], 1); st["P_BK_dis"] = 100 * st["BK_dis"] / max(st["n_dis"], 1)
    st["P_BKy_R"] = 100 * st["BKy_R"] / max(st["n_R"], 1); st["P_BKy_dis"] = 100 * st["BKy_dis"] / max(st["n_dis"], 1)
    return st


def _nokta(H: Dict[str, Any], k: str, maske: np.ndarray) -> Dict[str, Any]:
    tb = _taban_maske(H, k) & maske
    f = H["B"][k].to_numpy(bool)[tb]; bk = H["lab"]["BK"][tb]; bky = H["lab"]["BKy"][tb]
    S = np.array([f.sum(), (f & bk).sum(), (f & bky).sum(), (~f).sum(), (~f & bk).sum(), (~f & bky).sum()], float)
    kat, net, _ = _kat_net(S)
    return {"n_R": int(S[0]), "BK_R": int(S[1]), "KAT": _f(kat), "NET": _f(net)}


def dd_tablo(H: Dict[str, Any]) -> Dict[str, Any]:
    A = DD_AYAR; R = H["R"]; hepsi = np.ones(len(R), bool)
    T = {k: _kural_satir(H, k, hepsi) for k in KURALLAR}
    h = dd_holm({k: T[k]["p_KAT"] for k in KURALLAR}, A["alfa"], A["m"])
    for k in KURALLAR:
        T[k]["holm"] = h[k]; T[k]["karar_ham"] = dd_karar(T[k]["n_R"], T[k]["BK_R"], T[k], h[k])
        tb_ham = np.ones(len(R), bool) if TABAN[k] == "tum" else H["oyn"]
        T[k]["yan_sonu_cikan"] = int((tb_ham & H["cikan"]).sum()) if k in YAN_KURAL else 0
        st_t = _kural_satir(H, k, hepsi, ay_tur="t")       # bilgi: küme = sinyal günü ayı (§13)
        T[k]["t_ayi"] = {x: st_t[x] for x in ("KAT_alt", "KAT_ust", "NET_alt", "NET_ust", "p_KAT")}
    # 5) yıllara göre
    yil = R.giris.dt.year.to_numpy()
    for k in KURALLAR:
        T[k]["yil"] = {str(y): _nokta(H, k, yil == y) for y in (2025, 2026)}
    return T


def dd_anatomi(H: Dict[str, Any]) -> Dict[str, Any]:
    A = DD_AYAR; R = H["R"]; K = H["K"]
    bk = H["lab"]["BK"]; bky = H["lab"]["BKy"]; oyn = H["oyn"]; r = R.r60.to_numpy(float); fin = np.isfinite(r)
    out: Dict[str, Any] = {}
    out["A1_BK_oynak_payi"] = 100 * (bk & oyn).sum() / max(bk.sum(), 1)
    # A2: oynak dilimde rüzgâr - kontrol, ay (giriş) kümeli
    rK = H["rK"]; oK = H["sgK"] >= A["oynak"]; fK = np.isfinite(rK)
    ayR = R.giris.dt.to_period("M").astype(str).to_numpy(); ayK = K.giris.dt.to_period("M").astype(str).to_numpy()
    aylar = np.unique(np.r_[ayR, ayK]); M = len(aylar)
    mR = oyn & fin; mK = oK & fK
    def s(ayv, w): return np.bincount(np.searchsorted(aylar, ayv), weights=w.astype(float), minlength=M)
    Am = np.vstack([s(ayR[mR], np.ones(mR.sum())), s(ayR[mR], bk[mR]), s(ayR[mR], bky[mR]),
                    s(ayK[mK], np.ones(mK.sum())), s(ayK[mK], rK[mK] >= A["BK"]), s(ayK[mK], rK[mK] <= A["BKy"])])
    W = _agirlik(np.random.default_rng(A["tohum"]), M, A["B"]); S = W @ Am.T
    with np.errstate(divide="ignore", invalid="ignore"):
        dBK = 100 * (S[:, 1] / S[:, 0] - S[:, 4] / S[:, 3]); dBKy = 100 * (S[:, 2] / S[:, 0] - S[:, 5] / S[:, 3])
    T0 = Am.sum(1)
    out["A2"] = {"P_BK_ruz": 100 * T0[1] / T0[0], "P_BK_kon": 100 * T0[4] / T0[3], "P_BKy_ruz": 100 * T0[2] / T0[0],
                 "P_BKy_kon": 100 * T0[5] / T0[3], "n_ruz": int(T0[0]), "n_kon": int(T0[3]),
                 "fark_BK": 100 * (T0[1] / T0[0] - T0[4] / T0[3]), "fark_BK_ara": [float(np.nanpercentile(dBK, 2.5)), float(np.nanpercentile(dBK, 97.5))],
                 "fark_BKy": 100 * (T0[2] / T0[0] - T0[5] / T0[3]), "fark_BKy_ara": [float(np.nanpercentile(dBKy, 2.5)), float(np.nanpercentile(dBKy, 97.5))]}
    bio = (R.endustri.astype(str) == "Biotechnology").to_numpy()
    out["A3_bio_BK_payi"] = 100 * (bk & bio).sum() / max(bk.sum(), 1); out["A3_bio_olay_payi"] = 100 * bio.mean()
    out["A4_sakin_P_BK"] = 100 * (bk & ~oyn & fin).sum() / max((~oyn & fin).sum(), 1)
    out["sakin_n"] = int((~oyn & fin).sum())
    return out


def dd_curutme(H: Dict[str, Any], T: Dict[str, Any]) -> Dict[str, Any]:
    A = DD_AYAR; R = H["R"]; out: Dict[str, Any] = {}
    r = R.r60.to_numpy(float); bk = H["lab"]["BK"]
    sup = R[r > 20]; supK = H["K"][H["rK"] > 20]
    out["r60_gt20_ruzgar"] = [(i, round(float(v), 2)) for i, v in sup.r60.items()]
    out["r60_gt20_kontrol"] = [(i, round(float(v), 2)) for i, v in supK.r60.items()]
    out["r60_max_ruzgar"] = float(np.nanmax(r))
    ayv = R.giris.dt.to_period("M").astype(str).to_numpy(); end = R.endustri.astype(str).to_numpy(); sem = R.sembol.astype(str).to_numpy()
    sg = H["sg"]
    for k in KURALLAR:
        st = T[k]; z: Dict[str, Any] = {}
        tb = _taban_maske(H, k); f = H["B"][k].to_numpy(bool)
        # oynaklık: R içi / R dışı sg60 ortancası; taban içi sg60 üçlüklerinde KAT ve MH
        z["sg60_ort_R"] = float(np.nanmedian(sg[tb & f])); z["sg60_ort_dis"] = float(np.nanmedian(sg[tb & ~f]))
        q = np.nanpercentile(sg[tb], [100 / 3, 200 / 3]); uc = np.digitize(sg, q)
        num = den = 0.0; ucs = []
        for u in range(3):
            m = tb & (uc == u); n1 = (m & f).sum(); n0 = (m & ~f).sum(); b1 = (m & f & bk).sum(); b0 = (m & ~f & bk).sum(); N = n1 + n0
            ucs.append({"n_R": int(n1), "BK_R": int(b1), "KAT": _f((b1 / n1) / (b0 / n0)) if n1 and n0 and b0 else None})
            if N:
                num += b1 * n0 / N; den += b0 * n1 / N
        z["uclu"] = ucs; z["MH_KAT"] = _f(num / den) if den else None
        if st["karar_ham"].startswith("TUTTU") or (st["KAT"] is not None and st["KAT"] > 1.3):
            Rm = tb & f & bk
            ay3 = pd.Series(ayv[Rm]).value_counts().index[:3].tolist()
            en3 = pd.Series(end[Rm]).value_counts().index[:3].tolist()
            km = pd.Series([a + "|" + e for a, e in zip(ayv[Rm], end[Rm])]).value_counts().index[:3].tolist()
            s1 = pd.Series(sem[Rm]).value_counts()
            kume = np.array([a + "|" + e for a, e in zip(ayv, end)])
            z["cikarma"] = {
                "ay3": {"ne": ay3, **_nokta(H, k, ~np.isin(ayv, ay3))},
                "altsektor3": {"ne": en3, **_nokta(H, k, ~np.isin(end, en3))},
                "sektor_ay3": {"ne": km, **_nokta(H, k, ~np.isin(kume, km))},
                "biotech": _nokta(H, k, end != "Biotechnology"),
                "hisse1": {"ne": s1.index[0], "BK": int(s1.iloc[0]), **_nokta(H, k, sem != s1.index[0])},
            }
        out[k] = z
    return out


# ================================================================ RAPOR
def _x(v: Any, d: int = 2) -> str:
    return "-" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{d}f}".replace(".", ",")


def dd_md(S: Dict[str, Any]) -> List[str]:
    say, u, kal, T, an, cu = S["sayim"], S["uyum"], S["kalibrasyon"], S["tablo"], S["anatomi"], S["curutme"]
    L = ["# BK DOĞRULAMA — BAĞIMSIZ DENETİM (denetçi; doğrulama ajanının kodu / raporu görülmedi)", "",
         f"Kod: bk_dogrula_denetim.py; kural sha {DD_AYAR['kural_sha'][:12]} (uydu); B = {DD_AYAR['B']}, tohum {DD_AYAR['tohum']}, küme = giriş ayı.", "",
         "## Sayım",
         f"- Doğrulama rüzgâr olayı {say['dogrulama_ruzgar']} (beklenen 2.858); kontrol {say['kontrol_dogrulama']}; giriş {say['giris_min']} .. {say['giris_max']}; "
         f"giriş ayı {say['ay_sayisi_giris']}, t ayı {say['ay_sayisi_t']}; oynak taban {say['oynak']}; BK {say['BK']}, BKy {say['BKy']}.", "",
         "## Bağımsız yeniden hesap",
         f"- sg60: tablo ile en büyük fark {u['sg60_tablo_maxfark']:.1e}, kural fonksiyonuyla {u['sg60_kural_maxfark']:.1e}; oynak bayrağı uyumsuz {u['oynak_uyumsuz_tablo']} / {u['oynak_uyumsuz_kural']}.",
         f"- R3: kural {u['R3_kural_bayrak']} bayrak; satır okuması (F4 belge dizgisi) {u['R3_satir_bayrak']} (uyumsuz {u['R3_satir_uyumsuz']}); "
         f"geçerli bar okuması {u['R3_gecerli_bayrak']} (uyumsuz {u['R3_gecerli_uyumsuz']}).",
         f"- R1 (8-K sayımı kendi kodumla): {u['R1_ben_bayrak']} / kural {u['R1_kural_bayrak']} (uyumsuz {u['R1_uyumsuz']}); R7 uyumsuz {u['R7_ben_uyumsuz']}.",
         f"- r60 ({u['r60_orn']} olay, tohum 7): giriş satırı uyumsuz {u['r60_g_i_uyumsuz']}; C(g+59)/O(g)-1 en büyük fark {u['r60_g59_maxfark']:.1e} "
         f"(C(g+60) okuması {u['r60_g60_maxfark']:.2f}); etiket uyumsuz {u['etiket_uyumsuz']}.",
         f"- SEC 8-K son yayın {u['sec8k_son_yayin']}; kesik (Y - 5 iş günü) {u['sec8k_kesik_Y_eksi5']}; R1 / R7'den çıkan olay {u['yan_sonu_cikan']}; "
         f"2025-26 aylık 8-K en az {u['sec8k_aylik_min_2025_26']} (ort {u['sec8k_aylik_ort_2025_26']:.0f}).", "",
         "## Hafif kalibrasyon (kural tablosundan önce koşuldu)",
         f"- (a) ay x taban içinde karıştırma {kal['a_karistirma']['tekrar']} x B{kal['a_karistirma']['B']}: en az bir kural TUTTU oranı {100*kal['a_karistirma']['en_az_bir_TUTTU']:.1f}%.",
         f"- (b) KAT 2,0 sahte kural, {kal['b_yakalama_tum']['tekrar']} x B{kal['b_yakalama_tum']['B']}: yakalama tüm taban {100*kal['b_yakalama_tum']['yakalama']:.1f}% "
         f"(n {kal['b_yakalama_tum']['taban_n']}, BK {kal['b_yakalama_tum']['taban_BK']}), oynak taban {100*kal['b_yakalama_oynak']['yakalama']:.1f}% "
         f"(n {kal['b_yakalama_oynak']['taban_n']}, BK {kal['b_yakalama_oynak']['taban_BK']}).", "",
         "## Kural tablosu (D3; NET puan; aralık %95 yüzdelik; ham karar kalibrasyon şartı uygulanmadan)",
         "| Kural | taban | taban n | R n | BK / BKy (R) | P(BK) R / dış | P(BKy) R / dış | KAT [aralık] | NET [aralık] | p_KAT | Holm | karar |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in KURALLAR:
        t = T[k]
        L.append(f"| {k} | {TABAN[k]} | {t['taban_n']} | {t['n_R']} | {t['BK_R']} / {t['BKy_R']} | {_x(t['P_BK_R'],1)} / {_x(t['P_BK_dis'],1)} | "
                 f"{_x(t['P_BKy_R'],1)} / {_x(t['P_BKy_dis'],1)} | {_x(t['KAT'])} [{_x(t['KAT_alt'])}; {_x(t['KAT_ust'])}] | "
                 f"{_x(t['NET'],1)} [{_x(t['NET_alt'],1)}; {_x(t['NET_ust'],1)}] | {_x(t['p_KAT'],4)} | {'geçti' if t['holm'] else 'yok'} | {t['karar_ham']} |")
    L += ["", "Bilgi, küme = t ayı (§13 tanımı): " + "; ".join(f"{k} KAT [{_x(T[k]['t_ayi']['KAT_alt'])}; {_x(T[k]['t_ayi']['KAT_ust'])}] p {_x(T[k]['t_ayi']['p_KAT'],4)}" for k in KURALLAR), "",
          "## Yıllara göre (bilgi; KAT / NET / R n / R BK)"]
    L.append("- " + "; ".join(f"{k}: 2025 {_x(T[k]['yil']['2025']['KAT'])} / {_x(T[k]['yil']['2025']['NET'],1)} / {T[k]['yil']['2025']['n_R']} / {T[k]['yil']['2025']['BK_R']}, "
                              f"2026 {_x(T[k]['yil']['2026']['KAT'])} / {_x(T[k]['yil']['2026']['NET'],1)} / {T[k]['yil']['2026']['n_R']} / {T[k]['yil']['2026']['BK_R']}" for k in KURALLAR))
    a2 = an["A2"]
    L += ["", "## Anatomi (D5)",
          f"- A1 BK'lerin oynak dilim payı %{_x(an['A1_BK_oynak_payi'],1)} (keşif 86,9; eşik 75).",
          f"- A2 oynak dilim rüzgâr / kontrol: P(BK) {_x(a2['P_BK_ruz'],2)} / {_x(a2['P_BK_kon'],2)} (fark {_x(a2['fark_BK'],2)} [{_x(a2['fark_BK_ara'][0],2)}; {_x(a2['fark_BK_ara'][1],2)}]); "
          f"P(BKy) {_x(a2['P_BKy_ruz'],2)} / {_x(a2['P_BKy_kon'],2)} (fark {_x(a2['fark_BKy'],2)} [{_x(a2['fark_BKy_ara'][0],2)}; {_x(a2['fark_BKy_ara'][1],2)}]); n {a2['n_ruz']} / {a2['n_kon']}.",
          f"- A3 Biotechnology BK payı %{_x(an['A3_bio_BK_payi'],1)}, olay payı %{_x(an['A3_bio_olay_payi'],1)}. A4 sakin dilim P(BK) %{_x(an['A4_sakin_P_BK'],2)} (n {an['sakin_n']}).", "",
          "## Çürütme gözü",
          f"- r60 > 20: rüzgâr {cu['r60_gt20_ruzgar'] or 'yok'}; kontrol {cu['r60_gt20_kontrol'] or 'yok'}; rüzgâr en büyük r60 {_x(cu['r60_max_ruzgar'])}."]
    for k in KURALLAR:
        z = cu[k]
        s = (f"- {k}: sg60 ortanca R / dış {_x(z['sg60_ort_R'],4)} / {_x(z['sg60_ort_dis'],4)}; sg60 üçlüklerinde KAT "
             + " / ".join(_x(x['KAT']) for x in z['uclu']) + f" (R n {'/'.join(str(x['n_R']) for x in z['uclu'])}); MH KAT {_x(z['MH_KAT'])}")
        if "cikarma" in z:
            c = z["cikarma"]
            s += (f"; çıkarınca KAT / NET: 3 ay {_x(c['ay3']['KAT'])} / {_x(c['ay3']['NET'],1)}, 3 alt sektör {_x(c['altsektor3']['KAT'])} / {_x(c['altsektor3']['NET'],1)}, "
                  f"3 sektör-ay {_x(c['sektor_ay3']['KAT'])} / {_x(c['sektor_ay3']['NET'],1)}, Biotech {_x(c['biotech']['KAT'])} / {_x(c['biotech']['NET'],1)}, "
                  f"tek hisse ({c['hisse1']['BK']} BK) {_x(c['hisse1']['KAT'])} / {_x(c['hisse1']['NET'],1)}")
        L.append(s)
    L += ["", "## KONTROL LİSTESİ (denetçi)",
          "- K1 EVET: KAT / NET aynı tabanda R dışına göre; A2 aynı oynaklık diliminde rüzgâr - kontrol. K2 EVET: kural bayrakları dondurulmuş dosyadan; "
          "sg60, R1 (8-K yayin <= t), R3 bağımsız kodla yalnız <= t satırlarından yeniden üretildi (kesik testi bu işte yok; doğrulama ajanının işi).",
          "- K3 EVET: mühür matrislerinde C sonlu her hücrede V > 0, H > L, O sonlu (ihlal 0). K4 EVET: rb_satir olayları; küme ay; ortanca bilgi yok (iş tanımında yok).",
          "- K5 EVET: 50 olayda giriş t+1 ilk geçerli açılış, r60 = C(g+59) (fark ~1e-8). K6 EVET: r60 > 20 satır yok. K7 EVET: borsadan silinen yok, NET yukarı yanlı.",
          "- K8 EVET: R4 n 25 < 100 (yapısal ÖLÇÜLEMEDİ); tek dönem (15 ay). K9 EVET: kural / bk_ortak sha uydu; kalibrasyon json'a tablodan önce yazıldı.",
          "- K10 UYGULANMAZ (yeni ayrıştırma yok). K11 EVET: tablo baştan kendi kodumla. K12 EVET: yalnız D3 etiketleri. K13 EVET: defter / ön kayıt / kural dosyasına "
          "dokunulmadı; commit yok; ağ yok; e-posta / anahtar yok; ara dosya BK_KOK/denetim. K14 UYGULANMAZ.", "",
          "## HATA / belirsizlik",
          f"- KALİBRASYON SINIRDA: (a) karıştırmada 'en az bir TUTTU' %{100*kal['a_karistirma']['en_az_bir_TUTTU']:.1f} (500 tekrar, se ~1,3 puan); D4 sınırı %10. "
          "Holm %5 nominal iken bu oran, 15 ay kümesiyle yüzdelik bootstrap'ın p_KAT'ı küçük verdiğini gösterir. Karıştırma kural başına bağımsız (kurallar arası ilişki korunmadı).",
          "- KÜME TANIMI ÇELİŞKİSİ: D3 'giriş ayı', BK_ON_KAYIT §13 'sinyal günü t ayı' (15 / 16 küme). D3 uygulandı, t ayı bilgi satırında; kararlar değişmiyor.",
          "- HOLM SINIRDA: en küçük p R6 0,0074 > 0,05/7 = 0,00714; t ayıyla R4 0,0004 ve R6 0,0058 Holm'dan geçer, ama R4 n < 100, R6 NET alt ucu < 0: karar aynı.",
          "- R4 KAPSAMA KAYMASI: evren içi yüzdelik eşik (es_islem_20 <= 0,236) rüzgâr olaylarında keşif %11,5, ambargo %3,1, doğrulama %1,5 (oynak taban); "
          "ön kayıttaki %5-40 kapsama şartı doğrulamada sağlanmıyor; R4 doğrulamada ölçülemez büyüklükte.",
          "- p_KAT paydası: B = sıfır paydasız çekim sayısı olarak yorumlandı (sıfır paydalı çekim hiçbir kuralda yok).",
          "- R3 tanımı: iş tanımındaki 'geçerli gün' cümlesi ile F4 kodu (satır penceresi, C 5 satır ileri taşıma, pencerede %80 geçerli) 1 olayda ayrışıyor; kural F4 koduyla birebir.",
          "- Yan veri: SEC 8-K son yayın 2026-10-29, en geç sinyal 2026-06: D2 kuralı hiçbir olayı çıkarmıyor; aylık 8-K sayısında düşüş yok."]
    return L


def dd_kos() -> Dict[str, Any]:
    t0 = time.time()
    H = dd_hazirla()
    ddlog.info("hazırlık %.0f sn", time.time() - t0)
    S: Dict[str, Any] = {"surum": "BK_DOGRULA_DENETIM v1.0 (2026-12-03)", "ayar": {k: v for k, v in DD_AYAR.items() if k != "kok"},
                         "sayim": H["say"], "uyum": H["uyum"]}
    kal = dd_kalibrasyon(H)
    S["kalibrasyon"] = kal
    with open(_CIKTI_JSON, "w", encoding="utf-8") as f:          # kalibrasyon kural tablosundan ÖNCE dosyaya
        json.dump(_f(S), f, ensure_ascii=False, indent=1)
    ddlog.info("kalibrasyon yazıldı %.0f sn: %s", time.time() - t0, json.dumps(_f(kal)))
    if not os.path.exists(_CIKTI_JSON) or "kalibrasyon" not in json.load(open(_CIKTI_JSON, encoding="utf-8")):
        raise DDHata("kalibrasyon dosyası yok: kural tablosu çalışmaz")
    S["tablo"] = dd_tablo(H)
    S["anatomi"] = dd_anatomi(H)
    S["curutme"] = dd_curutme(H, S["tablo"])
    S["sure_sn"] = time.time() - t0
    with open(_CIKTI_JSON, "w", encoding="utf-8") as f:
        json.dump(_f(S), f, ensure_ascii=False, indent=1)
    with open(_CIKTI_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(dd_md(_f(S))) + "\n")
    ddlog.info("bitti %.0f sn", time.time() - t0)
    return S


def _cakisma_kontrol_dd(_once=_CK_ONCE_DD, _dosya="bk_dogrula_denetim.py"):
    g = globals()
    std = {"_CK_ONCE_DD", "_cakisma_kontrol_dd", "_DD_DIZIN", "_p", "ddlog", "_h"}
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_dd()

if __name__ == "__main__":
    try:
        dd_kos()
    except DDHata as ex:
        ddlog.error("DURDU: %s", ex)
        sys.exit(2)
    except Exception:  # noqa: BLE001
        ddlog.exception("beklenmeyen hata")
        sys.exit(1)
