# -*- coding: utf-8 -*-
"""
İZ ARAMA DEVRİ 5 / KOL F3 — İLERİ TEST 2 LİSTESİ (getiri HESAPLANMADAN dondurulur)
Ön kayıt: IZ_ARA_EK13_A4_DENETIM_BATAN_ILERI2_ON_KAYIT_2026-12-08.md 'KOL F3'. Tanımlar iz_ara_a4.py'den
DEĞİŞTİRİLMEDEN içe aktarılır (a4_tanimlar, a4_kol); fiyat = panel + IA_SCR/kacinma/ileri (iz_ara_a3t.a3_ileri_veri);
ağ isteği yok. Yalnız T kapanışına kadar bilinen alanlar + giriş günü yazılır: r60, eş, FARK, sıra YOK.
Önek `f3_`. Komut:  python -I iz_ara_a4_ileri2.py liste
"""
from __future__ import annotations

_CK_ONCE_F3 = {k: id(v) for k, v in globals().items()}

import os
import sys
import json
import argparse
import logging
from typing import Any, Dict

import numpy as np
import pandas as pd

f3_DIZIN = os.path.dirname(os.path.abspath(__file__))
if f3_DIZIN not in sys.path:
    sys.path.insert(0, f3_DIZIN)
import iz_ara_a4 as A4          # noqa: E402
import iz_ara_cetvel as C       # noqa: E402
import iz_ara_8k as K8          # noqa: E402
import iz_ara_kacinma as KC     # noqa: E402
import iz_ara_a3t as A3         # noqa: E402

f3_T = (pd.Timestamp("2026-09-09"), pd.Timestamp("2026-12-03"))
f3_KODLAR = ("A4_U1", "A4T_U1", "A4_U2", "A3_U2", "A5_U2")
f3_LISTE = os.path.join(f3_DIZIN, "iz_ara_a4_ileri2_liste.csv")
f3_OZET = os.path.join(A4.a4_SCR, "ileri2_ozet.json")

_log = logging.getLogger("iz_ara_a4_ileri2")
if not _log.handlers:
    _hf3 = logging.StreamHandler(sys.stderr)
    _hf3.setFormatter(logging.Formatter("%(asctime)s f3 %(levelname)s %(message)s", "%H:%M:%S"))
    _log.addHandler(_hf3)
    _log.setLevel(logging.INFO)


class F3Hata(RuntimeError):
    """Kol F3 liste hatası."""


def f3_liste_komut() -> Dict[str, Any]:
    A4.a4_kapi()
    import iz_ara_veri as V
    birl, yeni, rap = A3.a3_ileri_veri()
    P = C.ia_panel_kur(birl, ad="ABD_ILERI2_F3", kesik=A4.a4_ILERI_KESIK)
    K1 = C.ia_kova(P, A4.a4_ESIK)
    Hm = A3.a3_ham_matris(P, birl)
    del birl
    O = K8.k8_olcu_hesapla(P, Hm, K1["ev"])
    tak = pd.DatetimeIndex(P["tarih"][P["gec"].sum(1) >= KC.kc_TAKVIM_MIN])
    S = A3.a3_sec_oku()
    son_kabul = str(pd.Timestamp(S["kabul_ny"].max()))
    S["karar_gunu"] = V.iv_karar_gunu(S["kabul_ny"], tak).astype("datetime64[ns]").to_numpy()
    ham8, tek8, _ = K8.k8_olay_kur(S, P["tarih"], P["j"], O)
    E = A3.a3_ileri_eylem(yeni)
    M = A3.a3_temiz(P, A3.a3_isaret_olaylari(P, E, S))
    ham, tek, say = A4.a4_tanimlar(P, ham8, tek8, M)
    K8._K8_P2.clear()
    T, N = P["ACf"].shape
    mx = pd.DataFrame(P["ACf"]).rolling(250, min_periods=120).max().shift(1).to_numpy()
    son_gun = P["tarih"][-1]
    satir, oz = [], {"tanim": {}, "veri_eksigi": {}}
    for kod in f3_KODLAR:
        d = A4.a4_TANIM[kod]
        Pk, Kk = A4.a4_kol(P, d["kol"])
        D = tek[d["t"]]
        t = pd.to_datetime(D["t"])
        D = D[((t >= f3_T[0]) & (t <= f3_T[1])).to_numpy()]
        r = D["satir"].to_numpy(np.int64); jj = D["sembol"].map(P["j"]).to_numpy(np.int64)
        ev = Kk["ev"][r, jj]
        gir_var = r + 1 < T
        gir_gec = np.zeros(len(D), bool); gir_gec[gir_var] = P["gec"][r[gir_var] + 1, jj[gir_var]]
        say_t = {"aday_tekil": int(len(D)), "evren_disi": int((~ev).sum()),
                 "giris_gunu_yok": int((ev & ~gir_var).sum()), "giris_gecersiz_bar": int((ev & gir_var & ~gir_gec).sum())}
        D = D[ev]; r = r[ev]; jj = jj[ev]; gv = gir_var[ev]; gg = gir_gec[ev]
        for k in range(len(D)):
            x = D.iloc[k]; i, j = int(r[k]), int(jj[k])
            with np.errstate(invalid="ignore", divide="ignore"):
                dr = P["ACf"][i - 1, j] / mx[i, j]
            satir.append({"tanim": kod, "sembol": x["sembol"], "T": str(P["tarih"][i].date()),
                          "giris_gunu": str(P["tarih"][i + 1].date()) if gv[k] and gg[k] else "",
                          "TG": round(float(O["TG"][i, j]) * 100, 4), "dusus_orani": round(float(dr), 4),
                          "DV20": round(float(P["dv20"][i, j]) / 1e6, 4), "TEMIZ": int(bool(x["TEMIZ"])),
                          "TB": int(bool(x["TB"])), "GB": int(bool(x["GB"])), "PS": int(bool(x["PS"])),
                          "fiyat": round(float(Hm["Cr"][i, j]), 4)})
        say_t["liste"] = int(len(D))
        oz["tanim"][kod] = say_t
    L = pd.DataFrame(satir)
    if not len(L):
        raise F3Hata("liste boş")
    # mekanik kapılar: dönem, DÜŞMÜŞ (A4 tanımları), TG >= %10 (A4)
    a4 = L["tanim"].isin(["A4_U1", "A4T_U1", "A4_U2"])
    if (L.loc[a4, "TG"] < 10).any() or (L.loc[a4, "dusus_orani"] > 0.60 + 1e-9).any():
        raise F3Hata("A4 tanımı kapı ihlali")
    L.to_csv(f3_LISTE, index=False)
    oz.update({"panel_son_gun": str(son_gun.date()), "sec_son_kabul": son_kabul, "birlestirme": rap,
               "ay": L.assign(ay=L["T"].str[:7]).pivot_table(index="ay", columns="tanim", values="sembol",
                                                             aggfunc="count", fill_value=0).to_dict(),
               "giris_olusmamis": int((L["giris_gunu"] == "").sum()), "ari_haric_ham": say["ari_haric_ham"]})
    A4._jyaz(oz, f3_OZET)
    return oz


def _cakisma_kontrol_f3(_once=_CK_ONCE_F3, _dosya="iz_ara_a4_ileri2.py"):
    """Çakışma kapısı: bu dosya bellekteki mevcut bir adı (başka dosyanın) ezdiyse durur."""
    g = globals(); kayit = g.setdefault("_CK_KAYIT_F3", {})
    atla = ("_CK_ONCE_F3", "_CK_KAYIT_F3", "_cakisma_kontrol_f3", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "argparse", "logging", "annotations", "Any", "Dict",
           "A4", "C", "K8", "KC", "A3", "_log")
    degisen = [k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla]
    ezilen = sorted(k for k in degisen if kayit.get(k) != _dosya and k not in std)
    for k in [k for k in g if k not in _once and not k.startswith("__") and k not in atla] + degisen:
        kayit[k] = _dosya
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen}")


_cakisma_kontrol_f3()

if __name__ == "__main__" and "get_ipython" not in globals():
    ap = argparse.ArgumentParser(description="Kol F3: ileri test 2 olay listesi (getirisiz)")
    ap.add_argument("komut", choices=["liste"])
    ap.parse_args()
    try:
        print(json.dumps(C.ia_json_temiz(f3_liste_komut()), ensure_ascii=False, indent=1, default=str)[:6000])
    except (F3Hata, A4.A4Hata, C.IAHata, K8.K8Hata, KC.KCHata, A3.A3Hata) as e:
        _log.error("%s", e)
        sys.exit(2)
