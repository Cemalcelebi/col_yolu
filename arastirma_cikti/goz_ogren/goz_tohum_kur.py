"""goz_tohum_kur.py — GÖZ ÖĞREN tohum dosyası (Kol A): Cemal'in geçmişte işaretlediği çöl / kutu bölgeleri TEK dosyada.

Ön kayıt: arastirma_cikti/goz_ogren/GOZ_OGREN_ON_KAYIT_2026-12-17.md §1.
YALNIZ VERİ DERLEME: fiyat okunmaz, ölçüm / getiri / yorum yok. Etiket uydurulmaz: hissesi, tarihi ya da etiketi kaynaktan
kesin çıkmayan satır tohuma girmez, 'belirsiz' dosyasına nedeniyle yazılır.

KURAL_MOTORU adımları
  K1 kaynak dosyalarını oku (her biri ayrı; eksik kaynak = DUR)
  K2 kaynak başına ham satır üret (her satır: pazar, sembol, periyot, ilk, son, etiket, derece, kor, sinir, kesinlik, kaynak, not)
  K3 aynı bölgeyi birleştir (aynı sembol + periyot; iki uç da toleransta ya da elle eşleme anahtarı)
  K4 çelişki / düşük kesinlik / etiketsiz -> belirsiz
  K5 yaz: goz_tohum_v1.csv, goz_tohum_belirsiz_v1.csv, GOZ_TOHUM_RAPOR.md
  K6 iç denetim (kimlik benzersiz, etiket 0/1, tarih biçimi, belirsiz ile tohum kesişmez)

Komut:  python arastirma_cikti/goz_ogren/goz_tohum_kur.py      (EXIT 0 = tamam)
Colab:  exec(open('.../goz_tohum_kur.py').read()); gt_kos()   (kod değiştiyse çalışma zamanını yeniden başlat)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import logging
import os
import random
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

GT_SURUM = "goz_tohum_kur v1.0 (2026-12-17)"
log = logging.getLogger("goz_ogren.tohum")
if not log.handlers:
    _h = logging.StreamHandler(sys.stderr)
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s goz_tohum: %(message)s", "%H:%M:%S"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)


class GTHata(RuntimeError):
    """Kritik adım hatası: program durur."""


_BU = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(os.path.dirname(_BU))
CIKTI = _BU
Y = {
    "bolgeler": "arastirma_cikti/col_qwen/CEMAL_BOLGELER.json",
    "ornekler": "arastirma_cikti/oneri/kucuk_mum_ornekler.json",
    "kor1_anahtar": "arastirma_cikti/oneri/kucuk_mum_kor_anahtar_2026-12-06.json",
    "zkor_anahtar": "arastirma_cikti/oneri/kucuk_mum_zemin_kor_anahtar_2026-12-07.json",
    "cemal_kutu_csv": "arastirma_cikti/oneri/kucuk_mum_cemal_kutu_2026-12-06.csv",
    "abd100_isaret": "arastirma_cikti/iz_ara/sert/CEMAL_ISARET_COL_H_2026-12-09.json",
    "abd100_kimlik": "arastirma_cikti/iz_ara/sert/SERT_COL_H_RASTGELE100_kimlik.json",
    "col_skor6": "COL_SKOR6.py",
    "kalibre": "kalibre_etiketler.csv",
    "goz_esle": "goz_esle/etiket_2026-10-20.csv",
}
# GT onay setleri (Cemal'in ✓ çöl / K kısmen / E erken / × değil işaretleri; GT2, GT6-8, GT11 işaretsiz -> yok)
GT_SETLER = [("GT1", "GT_onay_anahtar.json", "cemal_gt_onay.json"), ("GT3", "GT3_onay_anahtar.json", "cemal_gt3_onay.json"),
             ("GT4", "GT4_onay_anahtar.json", "cemal_gt4_onay.json"), ("GT5", "GT5_onay_anahtar.json", "cemal_gt5_onay.json"),
             ("GT9", "GT9_onay_anahtar.json", "cemal_gt9_onay.json"), ("GT10", "GT10_onay_anahtar.json", "cemal_gt10_onay.json"),
             ("GT12", "GT12_onay_anahtar.json", "cemal_gt12_onay.json")]
GT_DIZIN = "arastirma_cikti/goz_tespit"

SUTUN = ["kimlik", "pazar", "sembol", "periyot", "ilk", "son", "etiket", "derece", "kor", "sinir", "kesinlik", "kaynak",
         "etiket_degisti", "not", "pencere_notu"]
SUTUN_B = ["kaynak", "pazar", "sembol", "periyot", "ilk", "son", "isaret", "neden", "not"]
TOL_GUN = {"1D": 7, "1W": 10}          # aynı bölge: iki uç da bu kadar takvim günü içinde (ilk / son)
SINIR_ONCELIK = {"cemal": 0, "ana_model": 1, "kod": 2}
KES_ONCELIK = {"kesin": 0, "yüksek": 0, "teyitli": 1, "orta": 2, "belirtilmemiş": 3, "düşük": 9}

# ---------------------------------------------------------------- elle eşlemeler (kaynakta yazılı; yorumda dayanak)
# ornekler 'TEHOL_B02': tarih alanı yok; 'soz' alanı "Cemal'in haftalık çöl örneği (B02: 2024-10-07 .. 2024-12-13)" -> CEMAL_BOLGELER B02
ELLE_ORNEK_B02 = ("TEHOL", "1W", "2024-10-07", "2024-12-13")
# zemin_v3 cemal_cizim T2: "kendi 2024 kutusu (mavi kesik çerçeve) okla ✓" = T1 sayfasının bölgesi (T1 notu: "aynı bölge ... T2 sayfasında okla ✓")
ELLE_T2_CIZIM_T1 = True


def _yol(k: str) -> str:
    return os.path.join(KOK, k)


def _json(rel: str) -> Any:
    p = _yol(rel)
    if not os.path.exists(p):
        raise GTHata(f"kaynak yok: {rel}")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise GTHata(f"json okunamadı: {rel}: {e}") from e


def _csv(rel: str) -> List[Dict[str, str]]:
    p = _yol(rel)
    if not os.path.exists(p):
        raise GTHata(f"kaynak yok: {rel}")
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _tarih(x: Any) -> Optional[str]:
    if x in (None, "", "None"):
        return None
    s = str(x)[:10]
    try:
        dt.date.fromisoformat(s)
    except ValueError as e:
        raise GTHata(f"tarih biçimi bozuk: {x!r}") from e
    return s


def _per(x: str) -> str:
    m = {"haftalik": "1W", "haftalık": "1W", "1W": "1W", "gunluk": "1D", "günlük": "1D", "1D": "1D"}
    if x not in m:
        raise GTHata(f"tanımsız periyot: {x!r}")
    return m[x]


def _kes(x: Optional[str]) -> str:
    if not x:
        return "belirtilmemiş"
    s = str(x).lower()
    for k in ("kesin", "yüksek", "orta", "düşük", "belirsiz"):
        if s.startswith(k):
            return "düşük" if k == "belirsiz" else k
    if "son sözü" in s or "teyit" in s:
        return "teyitli"
    return "belirtilmemiş"


def _satir(**k: Any) -> Dict[str, Any]:
    r = {"pazar": None, "sembol": None, "periyot": None, "ilk": None, "son": None, "etiket": None, "derece": None, "kor": None,
         "sinir": None, "kesinlik": "belirtilmemiş", "kaynak": None, "etiket_degisti": 0, "not": "", "pencere_notu": "",
         "belirsiz_neden": None, "elle_anahtar": None}
    if "nt" in k:
        k["not"] = k.pop("nt") or ""
    r.update(k)
    return r


# ================================================================ K2: kaynak okuyucular
def k_bolgeler() -> List[Dict[str, Any]]:
    d = _json(Y["bolgeler"]); out = []
    for b in d["bolgeler"]:
        et = {"col": 1, "degil": 0}.get(b["sinif"])
        r = _satir(pazar="BIST", sembol=b["hisse"], periyot=_per(b["periyot"]), ilk=_tarih(b["ilk_mum"]), son=_tarih(b["son_mum"]),
                   etiket=et, kor=0, sinir=b["sinir"], kesinlik="kesin" if b["sinir"] == "cemal" else "orta",
                   kaynak=f"{Y['bolgeler']}#{b['kimlik']}")
        r["not"] = "uçları ana model okudu, Cemal onayı bekliyor" if b["sinir"] == "ana_model" else ""
        if et is None:
            r["belirsiz_neden"] = f"sınıf tanımsız: {b['sinif']}"
        out.append(r)
    return out


def k_ornekler(O: Dict[str, Any], kutu_csv: Dict[str, Dict[str, str]]) -> List[Dict[str, Any]]:
    """kucuk_mum_ornekler.json: bütün Cemal işaretli bölümler."""
    out: List[Dict[str, Any]] = []
    F = Y["ornekler"]
    # --- 'ornekler'
    for o in O["ornekler"]:
        kay = f"{F}#ornekler/{o['kod']}"
        et = {"olumlu": 1, "olumsuz": 0}[o["tur"]]
        per = _per(o["periyot"]) if o.get("periyot") else None
        if o["kod"] == "TEHOL_B02":
            s, p, a, b = ELLE_ORNEK_B02
            out.append(_satir(pazar="BIST", sembol=s, periyot=p, ilk=a, son=b, etiket=et, kor=0, sinir="ana_model", kesinlik="orta",
                              kaynak=kay, nt="elle eşleme: 'soz' alanındaki B02 tarihleri"))
            continue
        if not o.get("bolge_ilk") or not o.get("bolge_son"):
            out.append(_satir(pazar=o["pazar"], sembol=o["sembol"], periyot=per, son=_tarih(o.get("zorunlu_karar")), etiket=et,
                              kaynak=kay, belirsiz_neden="bölge ilk / son tarihi kaynakta yok (yalnız karar günü)"))
            continue
        if per is None:                                   # ESAB: Cemal'in 3 aylık GÜNLÜK grafiği (CLAUDE.md 6 Ara; 'soz' alanı)
            per = "1D" if o["sembol"] == "ESAB" else None
        if per is None:
            out.append(_satir(pazar=o["pazar"], sembol=o["sembol"], ilk=_tarih(o["bolge_ilk"]), son=_tarih(o["bolge_son"]), etiket=et,
                              kaynak=kay, belirsiz_neden="periyot kaynakta yok"))
            continue
        kod_kutu = "kodun" in str(o.get("uc_kaynagi", "")) and "v4" in str(o.get("uc_kaynagi", ""))
        out.append(_satir(pazar=o["pazar"], sembol=o["sembol"], periyot=per, ilk=_tarih(o["bolge_ilk"]), son=_tarih(o["bolge_son"]),
                          etiket=et, kor=0, sinir="kod" if kod_kutu else "cemal", kesinlik="belirtilmemiş", kaynak=kay,
                          nt=("" if kod_kutu else "Cemal'in dairesi; uçlar ana modelin grafik okuması")))
    # --- cemal_isaret_2026_12_06 ('1' = Cemal'in kutusu, '2' = kodun v4 kutusu, ✓ = kodun kutusu doğru)
    C = O["cemal_isaret_2026_12_06"]; ki = f"{F}#cemal_isaret_2026_12_06"
    for o in C["olumlu"]:
        m = kutu_csv.get(o["kod"])
        n = "Cemal'in '1' kutusu (geriye bakış); uçlar ana modelin okuması (±1 hafta / ±3 gün)"
        if m and (m.get("ilk"), m.get("son")) != (o["bolge_ilk"], o["bolge_son"]):
            n += f"; mürekkep ölçümü (kucuk_mum_cemal_kutu_2026-12-06.csv): {m.get('ilk')}..{m.get('son')}"
        out.append(_satir(pazar=o["pazar"], sembol=o["sembol"], periyot=_per(o["panel"]), ilk=_tarih(o["bolge_ilk"]),
                          son=_tarih(o["bolge_son"]), etiket=1, kor=0, sinir="cemal", kesinlik=_kes(o.get("kesinlik")),
                          kaynak=f"{ki}/olumlu/{o['kod']}", nt=n))
    for o in C["olumsuz"]:
        r = _satir(pazar=o["pazar"], sembol=o["sembol"], periyot="1W", ilk=_tarih(o["bolge_ilk"]), son=_tarih(o["bolge_son"]), etiket=0,
                   kor=0, sinir="kod", kesinlik=_kes(o.get("kesinlik")), kaynak=f"{ki}/olumsuz/{o['kod']}",
                   nt="kodun v4 kutusu (6 hafta; '2'): Cemal'e göre farklı şey")
        out.append(r)   # düşük kesinlik: birleştirmede karar (aynı bölgede kesin kaynak yoksa belirsiz)
    for o in C["onay"]:
        nt = o.get("not", "")
        per = "1D" if ("günlük panelde" in nt and "haftalık" not in nt) else "1W"
        out.append(_satir(pazar=o["pazar"], sembol=o["sembol"], periyot=per, ilk=_tarih(o["bolge_ilk"]), son=_tarih(o["bolge_son"]),
                          etiket=1, kor=0, sinir="kod", kesinlik="belirtilmemiş", kaynak=f"{ki}/onay/{o['kod']}",
                          nt=f"kodun v4 kutusuna ✓ ({nt})"))
    # --- cemal_yuruyen_2026_12
    for o in O["cemal_yuruyen_2026_12"]["isaretler"]:
        kay = f"{F}#cemal_yuruyen_2026_12/{o['kod']}"
        et = 0 if o["karar"] == "✗" else (1 if o["karar"] in ("✓", "1") else None)
        sin = "kod" if o["tur"] == "kod_kutusu" else "cemal"
        r = _satir(pazar=o["pazar"], sembol=o["sembol"], periyot="1W", ilk=_tarih(o["bolge_ilk"]), son=_tarih(o["bolge_son"]), etiket=et,
                   kor=1 if sin == "kod" else 0, sinir=sin, kesinlik=_kes(o.get("kesinlik")), kaynak=kay,
                   nt=("yürüyen PDF s.3, adsız, sayfa günü = bölge sonu" if sin == "kod" else o.get("gelecek", "")))
        out.append(r)   # düşük kesinlik: birleştirmede karar (aynı bölgede kesin kaynak yoksa belirsiz)
    # --- cemal_ornek_2026_12_06 (çalışma örneği; ad ve sonrası görünür)
    for o in O["cemal_ornek_2026_12_06"]["isaretler"]:
        et = 0 if o["karar"] == "✗" else (1 if o["karar"] in ("✓", "1") else None)
        sin = "kod" if o["tur"] == "kod_kutusu" else "cemal"
        r = _satir(pazar=o["pazar"], sembol=o["sembol"], periyot="1W", ilk=_tarih(o["bolge_ilk"]), son=_tarih(o["bolge_son"]), etiket=et,
                   kor=0, sinir=sin, kesinlik=_kes(o.get("kesinlik")), kaynak=f"{F}#cemal_ornek_2026_12_06/{o['kod']}",
                   nt="çalışma örneği (geriye bakışlı)")
        out.append(r)   # düşük kesinlik: birleştirmede karar (aynı bölgede kesin kaynak yoksa belirsiz)
    # --- cemal_kor_set_2026_12_06 + anahtar (kör; haftalık; kutu = pencere_bas .. T)
    A = {int(x["sayfa"]): x for x in _json(Y["kor1_anahtar"])["sayfalar"]}
    for o in O["cemal_kor_set_2026_12_06"]["isaretler"]:
        a = A.get(int(o["sayfa"]))
        if a is None:
            raise GTHata(f"kör set 1: anahtarda sayfa yok: {o['sayfa']}")
        out.append(_satir(pazar=a["pazar"], sembol=a["sembol"], periyot="1W", ilk=_tarih(a["pencere_bas"]), son=_tarih(a["T"]),
                          etiket={"✓": 1, "✗": 0}[o["karar"]], kor=1, sinir="kod", kesinlik=_kes(o.get("kesinlik")),
                          kaynak=f"{F}#cemal_kor_set_2026_12_06/s{o['sayfa']};{Y['kor1_anahtar']}#s{o['sayfa']}",
                          nt=f"kör set 1 kol {a['kol']}" + (" (rastgele pencere)" if a["kol"] == "R" else "")
                          + (f"; {o['not']}" if o.get("not") else ""), elle_anahtar=f"KOR1_s{o['sayfa']}"))
    # --- cemal_iki_gorunum_2026_12_06 (ad + sonrası görünür; bölüm 2 = kör set sayfaları)
    for o in O["cemal_iki_gorunum_2026_12_06"]["sayfalar"]:
        kay = f"{F}#cemal_iki_gorunum_2026_12_06/s{o['sayfa']}"
        isr = o["isaret"]
        et = 1 if isr == "✓" else (0 if (isr == "✗" or isr.startswith("Kutu Değil") or isr.endswith("+ ✗")) else None)
        if "daire x3 + ✗" in isr:
            et = 0
        if o["bolum"] == 2:
            ks = int(o["not_"].split("kör set s.")[1].split(" ")[0])
            a = A[ks]
            r = _satir(pazar=a["pazar"], sembol=a["sembol"], periyot="1W", ilk=_tarih(a["pencere_bas"]), son=_tarih(a["T"]), etiket=et,
                       kor=0, sinir="kod", kesinlik="belirtilmemiş", kaynak=kay,
                       nt=f"iki görünüm (sonrası görünür) = kör set s.{ks}", elle_anahtar=f"KOR1_s{ks}")
        else:
            sem = o["not_"].split(" ")[0]; uc = o["not_"].split("▲")[1][:10]
            r = _satir(pazar="ABD" if sem == "RKLB" else "BIST", sembol=sem, periyot="1W", ilk=None, son=_tarih(uc), etiket=et, kor=0,
                       sinir="kod", kesinlik="belirtilmemiş", kaynak=kay, nt=f"iki görünüm bölüm 1 ({o['not_'][:60]})",
                       pencere_notu="son = ▲ (kodun kutuyu ilk gördüğü hafta, sol panel kesik); kutunun ilk haftası kaynakta yok")
        if et is None:
            r["belirsiz_neden"] = f"✓ / ✗ yok: '{isr}'"
        out.append(r)
        for j, (h0, h1) in enumerate(o.get("cemal_obek_hafta", []) or []):
            out.append(_satir(pazar=r["pazar"], sembol=r["sembol"], periyot="1W", etiket=None, kaynak=f"{kay}/obek{j+1}",
                              belirsiz_neden=f"Cemal'in öbek dairesi; yalnız göreli hafta ({h0}..{h1}), gözle ±2 hafta; hüküm yok"))
    # --- cemal_bolge_butun_2026_12_06
    for j, o in enumerate(O["cemal_bolge_butun_2026_12_06"]["isaretler"]):
        kay = f"{F}#cemal_bolge_butun_2026_12_06/{j+1}"
        if o.get("kor_sayfa") == 4 and o["okuma"].startswith("OLUMSUZ"):
            a = A[4]
            out.append(_satir(pazar=a["pazar"], sembol=a["sembol"], periyot="1W", ilk=_tarih(a["pencere_bas"]), son=_tarih(a["T"]),
                              etiket=0, kor=0, sinir="kod", kesinlik="yüksek", kaynak=kay,
                              nt="düzen levhası '2' ✗ = kör set s.4", elle_anahtar="KOR1_s4"))
        else:
            out.append(_satir(etiket=None, kaynak=kay, sembol=("TEHOL" if "TEHOL" in o["gorsel"] else None),
                              belirsiz_neden=f"bölge tarihi yaklaşık / göreli ({o['gorsel'][:50]}; {o['okuma'][:50]})"))
    # --- cemal_bollinger_2026_12_07 (TEHOL; çalışma örneği)
    for o in O["cemal_bollinger_2026_12_07"]["isaretler"]:
        k = o["karar"]; et = {"OLUMLU": 1, "OLUMSUZ": 0}.get(k)
        cem = o["no"].startswith("SENIN_KUTUN")
        r = _satir(pazar="BIST", sembol="TEHOL", periyot=_per(o["periyot"]), ilk=_tarih(o["ilk"]), son=_tarih(o["son"]), etiket=et,
                   kor=0, sinir="cemal" if cem else "kod", kesinlik="yüksek",
                   kaynak=f"{F}#cemal_bollinger_2026_12_07/{o['no'].split(' ')[0]}", nt=o.get("neden", "")[:80])
        if et is None:
            r["belirsiz_neden"] = f"ikili etiket yok: {k}"
        out.append(r)
    # --- cemal_zemin_v3_2026_12_07 (çalışma örneği; ad ve tarih görünür)
    Z = O["cemal_zemin_v3_2026_12_07"]
    for o in Z["sayfalar"]:
        c = o["cemal"]; et = {"✓": 1, "✗": 0}.get(c)
        r = _satir(pazar="BIST", sembol=o["hisse"], periyot=_per(o["periyot"]), ilk=_tarih(o["ilk"]), son=_tarih(o["son"]), etiket=et,
                   kor=0, sinir="kod", kesinlik=_kes(o.get("kesinlik")), kaynak=f"{F}#cemal_zemin_v3_2026_12_07/{o['sayfa']}",
                   nt=(o.get("not") or "")[:90])
        if et is None:
            r["belirsiz_neden"] = f"ikili etiket yok: {c}"
        out.append(r)   # düşük kesinlik: birleştirmede karar
    for o in Z["cemal_cizim"]:
        kay = f"{F}#cemal_zemin_v3_2026_12_07/cizim_{o['sayfa']}"
        if ELLE_T2_CIZIM_T1 and o["sayfa"] == "T2":
            t1 = next(x for x in Z["sayfalar"] if x["sayfa"] == "T1")
            out.append(_satir(pazar="BIST", sembol="TEHOL", periyot="1W", ilk=_tarih(t1["ilk"]), son=_tarih(t1["son"]), etiket=1, kor=0,
                              sinir="kod", kesinlik="yüksek", kaynak=kay, nt="T2 sayfasında okla ✓ = T1 bölgesi (elle eşleme)"))
        else:
            out.append(_satir(pazar="BIST", sembol=o["hisse"], periyot=_per(o["periyot"]), ilk=_tarih(o["ilk_yaklasik"]),
                              son=_tarih(o["son_yaklasik"]), etiket=1, kaynak=kay,
                              belirsiz_neden="Cemal'in dairesi; uçlar kaynakta 'yaklaşık' (kesin değil)"))
    # --- cemal_zemin_kor_2026_12_07 (kör; BIST; anahtar ayrı)
    ZA = _json(Y["zkor_anahtar"])["sayfa"]; ZK = O["cemal_zemin_kor_2026_12_07"]
    for o in ZK["sayfalar"]:
        a = ZA.get(str(o["sayfa"]))
        if a is None:
            raise GTHata(f"zemin kör: anahtarda sayfa yok: {o['sayfa']}")
        degisti = 1 if o["sayfa"] in (22, 24) else 0
        out.append(_satir(pazar="BIST", sembol=a["hisse"], periyot=_per(a["periyot"]), ilk=_tarih(a["ilk"]), son=_tarih(a["son"]),
                          etiket={"✓": 1, "✗": 0}[o["cemal"]], kor=1, sinir="kod", kesinlik=_kes(o.get("kesinlik")),
                          kaynak=f"{F}#cemal_zemin_kor_2026_12_07/s{o['sayfa']};{Y['zkor_anahtar']}#s{o['sayfa']}",
                          etiket_degisti=degisti,
                          nt=f"zemin kör kol {a['kol']}" + (" (rastgele pencere)" if a["kol"] == "R" else "")
                          + ("; ✓ -> ✗ -> ✓ (duzeltme / duzeltme2; teyit kör değil)" if degisti else "")))
    for o in ZK["cemal_cizim"]:
        out.append(_satir(pazar="BIST", etiket=1, kaynak=f"{F}#cemal_zemin_kor_2026_12_07/cizim_s{o['sayfa']}",
                          sembol=ZA.get(str(o["sayfa"]), {}).get("hisse"),
                          belirsiz_neden="Cemal'in kendi önceki bölgesi; yalnız yaklaşık çerçeve mum numarası (tarih yok)"))
    # --- cemal_zemin_tara_2026_12_07 (YBTAS ekran görüntüsü; adlı)
    for o in O["cemal_zemin_tara_2026_12_07"]["isaretler"]:
        out.append(_satir(pazar=o["pazar"], sembol=o["hisse"], periyot=_per(o["periyot"]), ilk=_tarih(o["ilk"]), son=_tarih(o["son"]),
                          etiket={"✓": 1, "✗": 0}[o["cemal"]], kor=0, sinir="kod", kesinlik="yüksek",
                          kaynak=f"{F}#cemal_zemin_tara_2026_12_07/{o['hisse']}", nt="ZEMİN v3 adayı; adlı ekran görüntüsü"))
    # --- cemal_abd_calisma / cemal_abd_sonra_goster: sayfa etiketi yok (Cemal genel söz) -> satır yok (raporda sayılır)
    return out


def k_abd100() -> List[Dict[str, Any]]:
    I = _json(Y["abd100_isaret"])["hucre"]; K = {int(x["no"]): x for x in _json(Y["abd100_kimlik"])["hucre"]}
    if len(I) != 100 or len(K) != 100:
        raise GTHata(f"ABD 100: hücre sayısı {len(I)} / {len(K)}")
    out = []
    for no in range(1, 101):
        h = I[str(no)]; k = K[no]
        out.append(_satir(pazar="ABD", sembol=k["sembol"], periyot="1D", ilk=None, son=_tarih(k["t"]), etiket={"✓": 1, "✗": 0}[h["isaret"]],
                          derece=h.get("derece"), kor=1, sinir="kod", kesinlik=_kes(h.get("kutu_kesinlik")),
                          kaynak=f"{Y['abd100_isaret']}#hucre/{no};{Y['abd100_kimlik']}#{no}",
                          nt=("derece: " + h["derece_not"]) if h.get("derece_not") else "",
                          pencere_notu=("ÇÖL_H (iz_ara3_sert.py): sağ uç = t; turuncu gölge = t dahil son 20 geçerli günlük mum "
                                        "(SR_F3_YARI x 2); ilk mum fiyat verisi olmadan çıkmaz")))
    return out


def k_kitaplik() -> List[Dict[str, Any]]:
    """COL_SKOR6.CS_KITAPLIK (BIST, günlük; Cemal'in kendi çizdiği kitaplık çölleri). Modül içe alınmaz (ağır); liste kaynaktan ayrıştırılır."""
    import ast
    p = _yol(Y["col_skor6"])
    with open(p, encoding="utf-8") as f:
        ag = ast.parse(f.read())
    lst = None
    for n in ast.walk(ag):
        if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", "") == "CS_KITAPLIK":
            lst = ast.literal_eval(n.value)
        elif isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "CS_KITAPLIK" for t in n.targets):
            lst = ast.literal_eval(n.value)
    if not lst:
        raise GTHata("CS_KITAPLIK bulunamadı")
    out = []
    for i, (s, a, b) in enumerate(lst, 1):
        out.append(_satir(pazar="BIST", sembol=s, periyot="1D", ilk=_tarih(a), son=_tarih(b), etiket=1, kor=0, sinir="cemal",
                          kesinlik="kesin", kaynak=f"{Y['col_skor6']}#CS_KITAPLIK/{i}", nt="kitaplık çölü (geriye bakış)",
                          elle_anahtar=f"KIT{i}"))
    return out, {i: (s, a, b) for i, (s, a, b) in enumerate(lst, 1)}


def k_kalibre() -> List[Dict[str, Any]]:
    out = []
    for i, r in enumerate(_csv(Y["kalibre"]), 1):
        et = {"COL": 1, "OLUMSUZ": 0}.get(r["sinif"])
        out.append(_satir(pazar="BIST", sembol=r["sembol"], periyot="1D", ilk=_tarih(r["bas"]), son=_tarih(r["son"]), etiket=et, kor=0,
                          sinir="cemal", kesinlik="kesin", kaynak=f"{Y['kalibre']}#satir{i}",
                          nt="18 Eylül göz seti (Cemal'in gözü; geriye bakış)",
                          belirsiz_neden=None if et is not None else f"sınıf tanımsız: {r['sinif']}"))
    return out


def k_goz_esle() -> List[Dict[str, Any]]:
    out = []
    for r in _csv(Y["goz_esle"]):
        c = r["cemal"].strip()
        et = 0 if c.startswith("DEGIL") else (1 if c.startswith("COL") else None)
        out.append(_satir(pazar="BIST", sembol=r["sembol"], periyot="1D", ilk=_tarih(r["kutu_bas"]), son=_tarih(r["kutu_son"]), etiket=et,
                          kor=None, sinir="kod", kesinlik="belirtilmemiş", kaynak=f"{Y['goz_esle']}#no{r['no']}",
                          nt=f"GOZ_ESLE kod kutusu ({r['bar']} bar); Cemal 21 Eki: {c[:40]}",
                          belirsiz_neden=None if et is not None else f"etiket okunamadı: {c}"))
    return out


def k_gt(kit: Dict[int, Tuple[str, str, str]]) -> List[Dict[str, Any]]:
    out = []
    for ad, af, cf in GT_SETLER:
        A = _json(f"{GT_DIZIN}/{af}"); Cm = _json(f"{GT_DIZIN}/{cf}")
        s4 = Cm.get("sinif4") or Cm.get("sayfalar")
        if not s4:
            raise GTHata(f"{ad}: Cemal sınıfı yok")
        isz = set(int(x) for x in Cm.get("isaretsiz", []))
        eb = set(int(x) for x in Cm.get("erken_belirsiz", []))
        uc = Cm.get("sayfalar") if "sinif4" in Cm else None          # GT1: 3 sınıflı ilk okuma
        for p in A["sayfalar"]:
            sf = int(p["sayfa"]); kay = f"{GT_DIZIN}/{cf}#s{sf};{GT_DIZIN}/{af}#s{sf}"
            c = s4.get(str(sf))
            kit_kopya = str(p.get("kol", "")).startswith("KITAPLIK")
            ilk = _tarih(p.get("bas")); son = _tarih(p.get("son")); pn = ""
            if kit_kopya and p.get("kitaplik_no"):
                s0, a0, b0 = kit[int(p["kitaplik_no"])]
                if s0 != p["sembol"]:
                    raise GTHata(f"{ad} s{sf}: kitaplık no {p['kitaplik_no']} sembolü {s0} != {p['sembol']}")
                if son and son != b0:
                    pn = f"kitaplık kopyası ama son {son} != kitaplık bitişi {b0}"
                ilk = ilk or a0; son = son or b0
            if not ilk:
                pn = f"bölge = son dahil son L = {p.get('L')} geçerli günlük bar (anahtar s..t = {p.get('s')}..{p.get('t')}); ilk tarih fiyat verisi olmadan çıkmaz"
            et = {"EVET": 1, "HAYIR": 0}.get(c)
            nt = f"{ad} kol {p.get('kol')}" + (" (rastgele pencere)" if str(p.get("kol")) == "RASTGELE" else "") \
                 + (" (kitaplık kopyası)" if kit_kopya else "")
            notlar = Cm.get("notlar", {}) or {}
            if str(sf) in notlar:
                nt += f"; not: {notlar[str(sf)][:60]}"
            cz = Cm.get("cizim", {}) or {}
            if str(sf) in cz:
                nt += f"; çizim: {cz[str(sf)][:60]}"
            degisti = 1 if (ad == "GT9" and sf == 4) else 0
            r = _satir(pazar=p["pazar"], sembol=p["sembol"], periyot="1D", ilk=ilk, son=son, etiket=et, kor=1,
                       sinir="cemal" if kit_kopya else "kod", kesinlik="yüksek", kaynak=kay, etiket_degisti=degisti, nt=nt,
                       pencere_notu=pn, elle_anahtar=(f"KIT{int(p['kitaplik_no'])}" if kit_kopya else None))
            if sf in isz or c is None:
                r["belirsiz_neden"] = "işaretsiz"
            elif sf in eb:
                r["belirsiz_neden"] = f"sınıf {c} ama kaynakta 'erken_belirsiz' (ERKEN olabilir; Cemal'e soruldu)"
            elif et is None:
                r["belirsiz_neden"] = f"dört sınıflı etiket '{c}' (ikili karşılığı yok)"
            if uc and r["belirsiz_neden"] is None and uc.get(str(sf)) and uc.get(str(sf)) != c:
                r["belirsiz_neden"] = f"üç sınıflı okuma {uc.get(str(sf))} / dört sınıflı {c} çelişiyor"
            out.append(r)
    return out


# ================================================================ K3 - K4: birleştir, ayıkla
def _ayni(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    if a["sembol"] != b["sembol"] or a["periyot"] != b["periyot"]:
        return False
    if a.get("elle_anahtar") and a.get("elle_anahtar") == b.get("elle_anahtar"):
        return True
    if not (a["ilk"] and b["ilk"] and a["son"] and b["son"]):
        return False
    t = TOL_GUN[a["periyot"]]
    d = lambda x, y: abs((dt.date.fromisoformat(x) - dt.date.fromisoformat(y)).days)
    return d(a["ilk"], b["ilk"]) <= t and d(a["son"], b["son"]) <= t


def birlestir(S: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str]]:
    hata: List[str] = []
    bel: List[Dict[str, Any]] = []
    tam = []
    for r in S:
        if r["belirsiz_neden"] or r["etiket"] is None or not r["sembol"] or not r["periyot"] or not r["son"]:
            bel.append(r)
        else:
            tam.append(r)
    # birleşim kümeleri (union-find)
    ata = list(range(len(tam)))

    def bul(i: int) -> int:
        while ata[i] != i:
            ata[i] = ata[ata[i]]; i = ata[i]
        return i
    for i in range(len(tam)):
        for j in range(i + 1, len(tam)):
            if _ayni(tam[i], tam[j]):
                ata[bul(i)] = bul(j)
    kume: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    for i, r in enumerate(tam):
        kume[bul(i)].append(r)
    # belirsiz satırlarla aynı bölgedeki tohum adayları notlansın (ör. GT1 kitaplık kopyası erken_belirsiz)
    tohum: List[Dict[str, Any]] = []
    for k, R in kume.items():
        R = sorted(R, key=lambda r: (SINIR_ONCELIK.get(r["sinir"], 9), 0 if r["kaynak"].startswith(Y["bolgeler"]) else 1,
                                   KES_ONCELIK.get(r["kesinlik"], 5), r["kaynak"]))
        et = sorted({r["etiket"] for r in R})
        bas = R[0]
        kaynak = ";".join(r["kaynak"] for r in R)
        if len(et) > 1:
            dag = ", ".join(f"{r['kaynak'].split(';')[0]}={r['etiket']}(kör {r['kor']})" for r in R)
            bel.append(dict(bas, kaynak=kaynak, belirsiz_neden=f"etiketler çelişiyor: {dag}"))
            hata.append(f"ÇELİŞKİ {bas['sembol']} {bas['periyot']} {bas['ilk']}..{bas['son']}: {dag}")
            continue
        if all(r["kesinlik"] == "düşük" for r in R):
            bel.append(dict(bas, kaynak=kaynak, belirsiz_neden="yalnız düşük kesinlikli kaynak (kaynakta kesinlik düşük / belirsiz)")); continue
        kor_v = [r["kor"] for r in R if r["kor"] is not None]
        sat = dict(bas)
        sat["kaynak"] = kaynak
        sat["kor"] = max(kor_v) if kor_v else None
        sat["derece"] = next((r["derece"] for r in R if r["derece"] is not None), None)
        sat["etiket_degisti"] = max(int(r["etiket_degisti"]) for r in R)
        sat["kesinlik"] = min((r["kesinlik"] for r in R), key=lambda x: KES_ONCELIK.get(x, 5))
        notlar = [r["not"] for r in R if r["not"]]
        diger = [f"{r['kaynak'].split(';')[0].split('#')[-1]}: {r['ilk']}..{r['son']}" for r in R[1:]
                 if (r["ilk"], r["son"]) != (bas["ilk"], bas["son"])]
        if len(R) > 1:
            notlar.append(f"{len(R)} kaynak birleşti (kör kaynak {sum(1 for r in R if r['kor'] == 1)})")
        if diger:
            notlar.append("öteki uçlar: " + "; ".join(diger))
        sat["not"] = " | ".join(dict.fromkeys(notlar))
        sat["pencere_notu"] = next((r["pencere_notu"] for r in R if r["pencere_notu"]), "")
        tohum.append(sat)
    # aynı bölgeye düşen belirsiz kaynaklar tohum satırına not olarak
    for t in tohum:
        ek = [b["kaynak"].split(";")[0] for b in bel if b.get("sembol") == t["sembol"] and b.get("periyot") == t["periyot"]
              and b.get("son") and b.get("etiket") is not None and _ayni(dict(b, elle_anahtar=b.get("elle_anahtar")), t)]
        if ek:
            t["not"] = (t["not"] + " | " if t["not"] else "") + "aynı bölgede belirsiz kaynak: " + ", ".join(ek)
    return tohum, bel, hata


# ================================================================ K5 - K6
def _kimlik(t: Dict[str, Any]) -> str:
    return f"{t['pazar']}_{t['sembol']}_{t['periyot']}_{(t['son'] or '').replace('-', '')}"


def yaz(tohum: List[Dict[str, Any]], bel: List[Dict[str, Any]]) -> Tuple[str, str]:
    tohum.sort(key=lambda r: (r["pazar"], r["sembol"], r["periyot"], r["son"], r["ilk"] or ""))
    sayac: Counter = Counter()
    for t in tohum:
        k = _kimlik(t); sayac[k] += 1
        t["kimlik"] = k if sayac[k] == 1 else f"{k}_{sayac[k]}"
    if len({t["kimlik"] for t in tohum}) != len(tohum):
        raise GTHata("kimlik benzersiz değil")
    p1 = os.path.join(CIKTI, "goz_tohum_v1.csv"); p2 = os.path.join(CIKTI, "goz_tohum_belirsiz_v1.csv")
    with open(p1, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUN, extrasaction="ignore"); w.writeheader()
        for t in tohum:
            w.writerow({k: ("" if t.get(k) is None else t.get(k)) for k in SUTUN})
    with open(p2, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUN_B); w.writeheader()
        for b in sorted(bel, key=lambda r: r["kaynak"]):
            w.writerow({"kaynak": b["kaynak"], "pazar": b.get("pazar") or "", "sembol": b.get("sembol") or "",
                        "periyot": b.get("periyot") or "", "ilk": b.get("ilk") or "", "son": b.get("son") or "",
                        "isaret": "" if b.get("etiket") is None else b["etiket"], "neden": b["belirsiz_neden"] or "etiket yok",
                        "not": b.get("not") or ""})
    return p1, p2


def denetle(tohum: List[Dict[str, Any]], bel: List[Dict[str, Any]]) -> None:
    for t in tohum:
        assert t["etiket"] in (0, 1), t
        assert t["periyot"] in ("1D", "1W") and t["pazar"] in ("BIST", "ABD"), t
        assert t["sinir"] in SINIR_ONCELIK, t
        _tarih(t["son"]); _tarih(t["ilk"])
        if t["ilk"]:
            assert t["ilk"] <= t["son"], t
        assert t["kor"] in (0, 1, None) and t["etiket_degisti"] in (0, 1)
    for b in bel:
        assert b["belirsiz_neden"] or b.get("etiket") is None


# Rastgele 6 satırın kaynağından elle doğrulanması (ana model / alt ajan, 2026-12-17): kimlik -> not. Kod yalnız listeler.
KONTROL_ELLE: Dict[str, str] = {
    "ABD_CIFR_1W_20241011": "kör anahtar s15 = CIFR ABD 2024-08-16..2024-10-11 kol S; kör karar ✗; iki görünüm s18 ✗ (= kör s.15): TUTTU",
    "BIST_GSDDE_1W_20260403": "iki görünüm s10 'GSDDE GEVŞEK ▲2026-04-03' işaret ✗ (bölüm 1, ad görünür): TUTTU",
    "ABD_SEDG_1D_20230414": "kimlik no 2 = SEDG t 2023-04-14; hücre 2 ✗ derece 2: TUTTU",
    "ABD_WT_1D_20220218": "kimlik no 47 = WT t 2022-02-18; hücre 47 ✗ derece 2: TUTTU",
    "ABD_BCTX_1D_20210415": "GT10 anahtar s2 = BCTX ABD son 2021-04-15 L 20 kol K3+C; sinif4 s2 EVET: TUTTU",
    "ABD_PFE_1W_20171124": "kör anahtar s14 = PFE ABD 2017-09-29..2017-11-24; kör karar ✗; iki görünüm s17 hükümsüz (belirsizde): TUTTU",
}
KONTROL_TOHUM = 20261217


def rapor(S: List[Dict[str, Any]], tohum, bel, hata, ek: Dict[str, Any]) -> str:
    L: List[str] = []
    a = L.append
    a(f"# GÖZ ÖĞREN — tohum dosyası raporu (v1; {GT_SURUM})")
    a("")
    a("Yalnız sayılar. Kaynak: arastirma_cikti/goz_ogren/goz_tohum_kur.py; ön kayıt GOZ_OGREN_ON_KAYIT_2026-12-17.md §1.")
    a("")
    a(f"- Ham satır: {len(S)}; tohum (birleşmiş bölge): {len(tohum)}; belirsiz: {len(bel)}")
    a("")
    a("## 1. Kaynak başına ham satır (tohuma giren / belirsize düşen)")
    a("")
    a("| kaynak | ham | tohum satırına katkı | belirsiz |")
    a("|---|---|---|---|")
    def ks(k: str) -> str:
        x = k.split(";")[0].split("#")
        if len(x) > 1 and "kucuk_mum_ornekler" in x[0]:
            return x[0] + "#" + x[1].split("/")[0]
        if "goz_tespit" in x[0]:
            return x[0]
        return x[0]
    ham = Counter(ks(r["kaynak"]) for r in S)
    def _anahtar_mi(k: str) -> bool:
        return ("anahtar_2026-12-0" in k) or ("kimlik.json" in k) or ("_onay_anahtar" in k)
    kat = Counter(ks(k) for t in tohum for k in t["kaynak"].split(";") if not _anahtar_mi(k))
    bl = Counter(ks(k) for b in bel for k in b["kaynak"].split(";") if not _anahtar_mi(k))
    for k in sorted(ham):
        a(f"| {k} | {ham[k]} | {kat.get(k, 0)} | {bl.get(k, 0)} |")
    a("")
    a("Not: sayılar birleşmeden önceki kaynak satırıdır (bir tohum / belirsiz satırı birden çok kaynaktan gelebilir); "
      "ham = tohum katkısı + belirsiz katkısı (çelişkiden belirsize düşen bölgenin kaynakları belirsiz sütunundadır).")
    a("")
    a("Satırı olmayan Cemal kaynakları: cemal_abd_calisma_2026_12_07 (24 kod bölgesi, 'cemal' alanı boş; genel söz), "
      "cemal_abd_sonra_goster_2026_12_07 ('isaretler' boş; genel söz), GT2 / GT6 / GT7 / GT8 / GT11 (Cemal işareti yok).")
    a("")
    a("## 2. Etiket x pazar x periyot x kör (tohum)")
    a("")
    a("| pazar | periyot | kör | etiket 1 | etiket 0 | toplam |")
    a("|---|---|---|---|---|---|")
    T = Counter((t["pazar"], t["periyot"], "boş" if t["kor"] is None else t["kor"], t["etiket"]) for t in tohum)
    keys = sorted({k[:3] for k in T}, key=str)
    for k in keys:
        e1, e0 = T.get(k + (1,), 0), T.get(k + (0,), 0)
        a(f"| {k[0]} | {k[1]} | {k[2]} | {e1} | {e0} | {e1 + e0} |")
    tot = Counter(t["etiket"] for t in tohum)
    a(f"| **toplam** | | | **{tot[1]}** | **{tot[0]}** | **{len(tohum)}** |")
    a("")
    kp = Counter((t["pazar"], "boş" if t["kor"] is None else t["kor"], t["etiket"]) for t in tohum)
    a("Pazar x kör özet: " + "; ".join(f"{p} kör={k} etiket={e}: {n}" for (p, k, e), n in sorted(kp.items(), key=str)))
    a("")
    a("Sınır kimin: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(t["sinir"] for t in tohum).items())) +
      f"; ilk mumu boş: {sum(1 for t in tohum if not t['ilk'])}; derece dolu: {sum(1 for t in tohum if t['derece'] is not None)}; "
      f"etiket_degisti = 1: {sum(1 for t in tohum if t['etiket_degisti'] == 1)}")
    a("")
    a("ABD 9 Aralık derece dağılımı (tohum): " + ", ".join(
        f"etiket {e} derece {d}: {n}" for (e, d), n in sorted(Counter((t['etiket'], t['derece']) for t in tohum
                                                                     if '#hucre/' in t['kaynak']).items(), key=str)))
    a("")
    a(f"## 3. Belirsiz ({len(bel)})")
    a("")
    nd = Counter()
    for b in bel:
        n = b["belirsiz_neden"] or "etiket yok"
        for anah in ("etiketler çelişiyor", "dört sınıflı", "işaretsiz", "yaklaşık", "çerçeve mum", "öbek dairesi",
                     "ikili etiket yok", "✓ / ✗ yok", "düşük", "ilk / son tarihi", "erken_belirsiz", "üç sınıflı", "göreli", "belirsiz"):
            if anah in n:
                n = anah; break
        nd[n] += 1
    a("| neden | sayı |")
    a("|---|---|")
    for k, v in nd.most_common():
        a(f"| {k} | {v} |")
    a("")
    a("## HATA")
    a("")
    a("Kaynaklarda görülen çelişki / eksik (kod bulguları):")
    a("")
    for h in hata:
        a(f"- {h}")
    for h in ek.get("hata_sabit", []):
        a(f"- {h}")
    a("")
    a("## KONTROL")
    a("")
    rng = random.Random(KONTROL_TOHUM)
    sec = rng.sample(tohum, min(6, len(tohum)))
    a(f"Rastgele 6 tohum satırı (tohum {KONTROL_TOHUM}); her biri kaynağından elle okundu:")
    a("")
    for t in sec:
        a(f"- {t['kimlik']} | etiket {t['etiket']} | {t['ilk'] or '-'}..{t['son']} | kör {t['kor']} | kaynak: {t['kaynak'][:160]}"
          + (f" | DOĞRULAMA: {KONTROL_ELLE[t['kimlik']]}" if t["kimlik"] in KONTROL_ELLE else " | DOĞRULAMA: (bekliyor)"))
    a("")
    p = os.path.join(CIKTI, "GOZ_TOHUM_RAPOR.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return p


HATA_SABIT = [
    "CLAUDE.md '18 Eylül göz setinden gözle onayladıkları' der; IZ_DEFTERI H448 ve GOZ_ESLE.py 'Cemal'in kendi çizdiği / gözü' der. "
    "Tohumda kalibre_etiketler.csv satırları sinir = cemal yazıldı (dosyanın kendi tanımı).",
    "CS_KITAPLIK 20 bölgedir; CLAUDE.md / COL_QWEN 'kitaplık 12' der (8'i fiyat verisi yok / veri kusuru yüzünden paketten çıkmıştı). "
    "Tohuma 20'si de alındı (etiket kaynağı; veri bulunurluğu tohumun işi değil).",
    "GT1 s.17: sinif4 'HAYIR' ama 'isaretsiz' listesinde ('ters çöl bulmuş' yazısı, kutu işareti yok): belirsiz.",
    "GT1 s.29: üç sınıflı okuma HAYIR, dört sınıflı ERKEN; GT1 s.8 ve s.28 'erken_belirsiz': belirsiz.",
    "Kör set 1 s.21: kör ✗, iki görünüm s.23 (sonrası görünür) ✓: çelişki, belirsiz.",
    "Zemin kör s.22 ve s.24: ✓ -> ✗ -> ✓ (iki kez değişti; son teyit kör değil): tohumda ✓, etiket_degisti = 1.",
    "ABD 9 Aralık 100: bölgenin ilk mumu koddan tanımlı (t dahil son 20 geçerli günlük mum) ama fiyat verisi olmadan tarihe çevrilemez: ilk boş.",
    "GT3 - GT12 anahtarlarında 'bas' yok (yalnız bar sırası s, t ve L): ilk boş, pencere_notu'nda L yazılı.",
    "cemal_isaret_2026_12_06 '1' kutularının uçları json'da ana model okuması, kucuk_mum_cemal_kutu_2026-12-06.csv'de mürekkep ölçümü; "
    "farklı olanlarda not sütununda ikisi de var (tohumda json).",
    "cemal_isaret_2026_12_06 'onay' ✓'leri kodun v4 kutusu içindir ama bazıları yalnız günlük panelde (ESTA): periyot panel notundan okundu.",
    "goz_esle/etiket_2026-10-20.csv: Cemal'in DEGIL'leri; körlük kaynakta yazılı değil (kor boş).",
    "HDFGS: kitaplık (2025-04-28..06-23) ✓ ama GT1 s.5'te aynı kutu kör ✗ (belirsize düştü); 18 Eylül seti HDFGS 2025-04-22..06-12 ✓ "
    "uçları 6 / 11 gün farklı olduğu için ayrı bölge sayıldı ve tohumda 1 kaldı (aynı hisse, yakın bölge, kör ✗ ile gerilim).",
    "TEHOL kitaplık 2026-01-26..03-02 ✓; aynı kutu GT1 s.28'de kör HAYIR ama 'erken_belirsiz' (belirsiz kaynak; tohum satırının notunda).",
    "KAPLM: kitaplık ✓, GT3 s.7 (kitaplık kopyası, kör) HAYIR: çelişki, belirsiz.",
    "cemal_iki_gorunum bölüm 1 ve GT3 - GT12 satırlarında ilk boş: bölge yalnız son tarihle tanımlı (199 satır ilk boş, 100'ü ABD 9 Aralık).",
    "Kapsam dışı bırakılan Cemal işaret dosyaları (çöl / kutu sorusu değil): mum_izi (mum parmak izi), goz_uyum DS (dip savunması), "
    "goz_etiket hakem turları (S6 taban kırılımı), fitil_obek / fitil_v2, bollinger_toparlanma, buyuk_kazanan, fon_izi k23, "
    "goz_tespit cemal_isaret_* (alım mumu / kırılım / sonrası).",
]


def gt_kos() -> Dict[str, Any]:
    log.info("K1-K2 kaynaklar okunuyor (%s)", GT_SURUM)
    O = _json(Y["ornekler"])
    kutu = {r["kod"]: r for r in _csv(Y["cemal_kutu_csv"])}
    S: List[Dict[str, Any]] = []
    S += k_bolgeler()
    S += k_ornekler(O, kutu)
    S += k_abd100()
    kit_sat, kit = k_kitaplik()
    S += kit_sat
    S += k_kalibre()
    S += k_goz_esle()
    S += k_gt(kit)
    log.info("ham satır %d", len(S))
    log.info("K3-K4 birleştirme / ayıklama")
    tohum, bel, hata = birlestir(S)
    denetle(tohum, bel)
    log.info("K5 yazılıyor: tohum %d, belirsiz %d, çelişki %d", len(tohum), len(bel), len(hata))
    p1, p2 = yaz(tohum, bel)
    p3 = rapor(S, tohum, bel, hata, {"hata_sabit": HATA_SABIT})
    e = Counter(t["etiket"] for t in tohum)
    log.info("TAMAM: %s (%d; etiket 1 %d / 0 %d), %s (%d), %s", p1, len(tohum), e[1], e[0], p2, len(bel), p3)
    return {"tohum": p1, "belirsiz": p2, "rapor": p3, "n": len(tohum), "n_bel": len(bel)}


if __name__ == "__main__":
    try:
        gt_kos()
    except (GTHata, AssertionError, KeyError, ValueError) as e:
        log.error("DURDU: %s: %s", type(e).__name__, e)
        sys.exit(1)
    sys.exit(0)
