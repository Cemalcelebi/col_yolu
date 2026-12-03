"""BK aile ŞABLONU (bk_aile_sablon.py) — bir özellik ailesi dosyasının iskeleti. Kopyala: aile/F<k>_<ad>.py (ör. aile/F1_fiyat.py), AILE'yi değiştir.

Sıra (değişmez): (1) ön liste (bir kez; değiştirilemez) -> (2) ozellik(veri) -> (3) gelecek testi (3 kesik) -> (4) değerlendirme (her özellik,
ön listedeki yön(ler)le) -> (5) sonuç json + rapor md (arastirma_cikti/buyuk_kazanan/aile/F<k>_*.{json,md}) + özellik pkl
(/root/.kasa/ham/bk/ozellik/F<k>.pkl; repo DIŞI).

ŞABLONDAKİ ÖRNEK ÖZELLİKLER RASTGELE SAYIDIR (gerçek özellik değil): şablonu çalıştırmak gerçek bir sonuç göstermez. Gerçek aile dosyasında
ozellik() yalnız `veri` sözlüğünden okur:
  veri['olaylar']   index olay_id; sütunlar: tur ('ruzgar' | 'kontrol'), sembol, j (matris sütunu), tarih (t), t_i (matris satırı), hucre (K1 / K2),
                    sektor, endustri, sg60, ... (sonuç sütunları r60 / fark / BK ... ÖZELLİKTE KULLANILMAZ; kesikli veride NaN'dır)
  veri['O'|'H'|'L'|'C'|'V']   tarih x sembol float32 (mmap; geçersiz bar NaN); veri['tarih'], veri['sembol'], veri['kol']
  veri['ruz'|'sepet'|'ruzgar'|'piy']   rüzgâr paneli (t kapanışına kadarki veriyle)
  veri['sektor'], veri['evren'], veri['yan'][ad]  (yan tablolar 'yayin' sütunlu; yalnız yayin <= t satırlar kullanılır — ailenin sorumluluğu,
                    gelecek testi denetler)
Özellik t_i satırından SONRAKİ hiçbir matris satırını okumaz (t_i dahil serbest: t kapanışı bilinir).
Yasak: IZ_DEFTERI.md, IZ_KARNE.py, CLAUDE.md, COL_OZET.md, ONERI_DEFTERI.md, KASA*; muhur dizini; git commit.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bk_ortak as BK  # noqa: E402

AILE = "F0"   # gerçek dosyada F1..F10
log = logging.getLogger(f"col.bk_{AILE}")

ONLISTE = [
    {"ad": "rastgele_a", "formul": "olay_id sha256'sından [0,1) sayı (RASTGELE; şablon örneği)", "yon": "yuksek", "duzey": "hisse",
     "tur": "surekli", "hipotez": "yok (şablon; sonuç anlamsızdır)"},
    {"ad": "rastgele_b", "formul": "olay_id sha256'sından 0/1 (RASTGELE)", "yon": "iki", "duzey": "hisse", "tur": "ikili",
     "hipotez": "yok (şablon)"},
]


def _u(oid: str, tuz: str) -> float:
    return int(hashlib.sha256(f"{tuz}|{oid}".encode()).hexdigest()[:12], 16) / float(16 ** 12)


def ozellik(veri: dict) -> pd.DataFrame:
    """Yalnız veri sözlüğü. Burada: olay kimliğinden türeyen rastgele sayılar (kesikten bağımsız -> gelecek testinden geçer)."""
    O = veri["olaylar"]
    return pd.DataFrame({"rastgele_a": [_u(i, "a") for i in O.index],
                         "rastgele_b": [float(_u(i, "b") < 0.2) for i in O.index]}, index=O.index)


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
        R = BK.bk_degerlendir(AILE, o["ad"], F[o["ad"]], veri=V)
        sonuc["ozellik"][o["ad"]] = [BK._bk_ozet(t) | {"yon": t["yon"], "sinif": t["sinif"]} for t in R["testler"]]
    os.makedirs(BK.BK_AYAR["yol"]["aile"], exist_ok=True)
    with open(os.path.join(BK.BK_AYAR["yol"]["aile"], f"{AILE}_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=1, default=str)
    # rapor: aile/F<k>_rapor.md (KONTROL LİSTESİ ve HATA başlıkları zorunlu; kapılar bk_kapilar() ile bütün aileler bitince)
    return sonuc


if __name__ == "__main__":
    print(json.dumps(calistir(), ensure_ascii=False, indent=1, default=str)[:4000])
