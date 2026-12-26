# -*- coding: utf-8 -*-
"""GÖZ ÖĞREN sınav modelini KISA YOLDAN yeniden kurar (aday taraması koşulmadan; saatler yerine dakikalar).
goz_ogren.py'nin kendi eğitim işlevleri aynen çağrılır. Aday tablosu yalnız işaretli sayfaların mum indekslerini ve puanını
vermek için kullanılıyordu; ikisi de depodaki anahtarlarda (tarih, uzunluk, puan) var, tablo oradan yazılır.
Her aşamada BİLİNEN CEVAP: modelin sayfalara verdiği puan anahtardaki (6 basamak) puanla karşılaştırılır; sınav anahtarının
40 sayfası son modelin sınamasıdır. Önce goz_ogren.py ozellik + egit koşulmuş olmalı (GO_TMP/tohum_ozellik.csv, model.pkl).
Kullanım: GO_TMP=... GO_VERI=... python -I c24_model_kur.py <goz_ogren klasör kopyası>"""
import json
import os
import pickle
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, sys.argv[1])
import goz_ogren as GO  # noqa: E402


def konum(veri, k):
    A = GO.go_hazirla(veri[k["pazar"]][k["sembol"]], k["periyot"])
    e = np.nonzero(pd.DatetimeIndex(A["son_gun"]) == pd.Timestamp(k["son"]))[0]
    if len(e) != 1:
        raise GO.GOHata(f"son mum bulunamadı: {k['sembol']} {k['son']}")
    s = int(e[0]) - int(k["uzunluk"]) + 1
    if str(pd.Timestamp(A["ilk_gun"][s]).date()) != k["ilk"]:
        raise GO.GOHata(f"ilk mum tutmuyor: {k['sembol']}")
    return A, s, int(e[0])


def sina(veri, anahtar, model_yolu, ad, tekil_yolu=None):
    K = GO._oku_json(anahtar)["sayfa"]
    M = pickle.load(open(model_yolu, "rb"))["model"]
    ozl, fark, sat = GO.go_ozellik_adlari(), [], []
    for k in K.values():
        A, s, e = konum(veri, k)
        f = GO.go_ozellik(A, s, e)
        p = float(M.predict_proba(np.array([[f[c] for c in ozl]]))[0, 1])
        fark.append(abs(p - float(k["puan"])))
        sat.append({**{c: k[c] for c in ("pazar", "sembol", "periyot", "ilk", "son")}, "s": s, "e": e, "L": k["uzunluk"], "puan": p})
    if tekil_yolu:
        pd.DataFrame(sat).to_csv(tekil_yolu, index=False)
    o = {"sayfa": len(fark), "puan_fark_max": max(fark), "fark_1e6_ustu": int(sum(x > 1e-6 for x in fark))}
    print(ad, json.dumps(o), flush=True)
    return o


def main():
    veri = {p: GO.go_veri_yukle(p) for p in GO.GO_PAZAR_DOSYA}
    for d in (GO.GO_T2_DIR, GO.GO_S_DIR):
        os.makedirs(d, exist_ok=True)
    R = {"tur1_model": sina(veri, GO.GO_ANAHTAR, os.path.join(GO.GO_TMP, "model.pkl"), "tur 1 modeli", os.path.join(GO.GO_TMP, "aday_tekil.csv.gz"))}
    F, _ = GO.go_t2_egitim_seti(veri)
    F.to_csv(os.path.join(GO.GO_T2_DIR, "egitim_ozellik.csv"), index=False)
    GO.go_t2_egit(F)
    R["tur2_model"] = sina(veri, GO.GO_T2_ANAHTAR, os.path.join(GO.GO_T2_DIR, "model.pkl"), "tur 2 modeli", os.path.join(GO.GO_T2_DIR, "aday_tekil.csv.gz"))
    F, il = GO.go_s_egitim_seti(veri)
    R["ileri"] = {k: il[k] for k in ("auc_80", "auc_emin", "ana_model_ile_tuttu")}
    F.to_csv(os.path.join(GO.GO_S_DIR, "egitim_ozellik.csv"), index=False)
    e = GO.go_s_egit(F)
    R["sinav_egitim"] = {k: e[k] for k in ("n", "n_olumlu", "n_grup", "auc_hepsi", "auc_kor", "plasebo")}
    R["sinav_model"] = sina(veri, GO.GO_S_ANAHTAR, os.path.join(GO.GO_S_DIR, "model.pkl"), "sınav modeli")
    UZ, _ = GO.go_t2_uzunluk(F)
    R["uzunluklar"] = UZ
    GO._yaz_json(os.path.join(GO.GO_S_DIR, "sonuc_aday.json"), {"uzunluklar": UZ, "not": "c24_model_kur.py; aday taraması koşulmadı"})
    GO._yaz_json(os.path.join(GO.GO_TMP, "c24_model_kur.json"), R)
    print(json.dumps(R, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
