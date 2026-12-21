#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nobet_bekle.py - DeepSeek nöbet yardımcısı (Çöl Yolu; 21 Aralık 2026).

Amaç: kullanıcı bilgisayar başında değilken DeepSeek'in görevleri sırayla,
kendiliğinden yapması. Kuyruğa YALNIZ ana model (Claude) dosya koyar:

    default-workspace\\nobet\\kuyruk\\NNN_<ad>.txt
    (ilk dolu satır = default-workspace kökündeki görev dosyasının adı,
     ör. DEEPSEEK_GOREV_16_HABER_OKUMA_2026-12-21.md)

Komutlar (yollar betiğin yerinden bulunur; çalışma klasörü fark etmez):
    python nobet_bekle.py --bekle 3300
        -> tek satır yazar: 'YENI <kuyruk> <gorev>' | 'YARIM <kuyruk> <gorev>' | 'YOK' | 'DUR'
    python nobet_bekle.py --basla <kuyruk>
    python nobet_bekle.py --bitti <kuyruk> --durum TAMAM|EKSIK|HATA
    python nobet_bekle.py --goster

Dosyalar (hepsi nobet klasöründe; hiçbir dosya silinmez):
    yapilan.txt     her olay bir satır (zaman, olay, kuyruk, gorev, durum / neden)
    son_durum.txt   son olayın tek satırlık özeti
    nabiz.txt       nöbetin son yoklama saati (canlı mı diye bakmak için)
    nobet_log.txt   olay günlüğü
    DUR.txt         varsa nöbet durur ('DUR' yazar)
"""
from __future__ import annotations

import argparse
import logging
import os
import re
import sys
import time
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ----------------------------------------------------------------------------- yapılandırma
NOBET = Path(__file__).resolve().parent          # ...\default-workspace\nobet
CALISMA = NOBET.parent                           # ...\default-workspace
KUYRUK = NOBET / "kuyruk"
YAPILAN = NOBET / "yapilan.txt"
SON_DURUM = NOBET / "son_durum.txt"
NABIZ = NOBET / "nabiz.txt"
GUNLUK = NOBET / "nobet_log.txt"
DUR_DOSYASI = NOBET / "DUR.txt"

KUYRUK_AD = re.compile(r"^\d{3}_[A-Za-z0-9_\-]+\.txt$")
GOREV_AD = re.compile(r"^DEEPSEEK_GOREV_[A-Za-z0-9_\-]+\.md$")
DURUMLAR = ("TAMAM", "EKSIK", "HATA")
EN_COK_BEKLE = 6 * 3600                          # tek çağrıda en çok 6 saat
VARSAYILAN_ARALIK = 30                           # saniye

log = logging.getLogger("nobet")


# ----------------------------------------------------------------------------- yardımcılar
def simdi() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def gunluk_kur() -> None:
    NOBET.mkdir(parents=True, exist_ok=True)
    if log.handlers:
        return
    h = RotatingFileHandler(GUNLUK, maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(h)
    log.setLevel(logging.INFO)


def atomik_yaz(yol: Path, metin: str) -> None:
    gecici = yol.with_name(yol.name + ".tmp")
    with open(gecici, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)
        f.flush()
        os.fsync(f.fileno())
    os.replace(gecici, yol)


def kayit_ekle(olay: str, kuyruk: str, gorev: str, aciklama: str) -> None:
    satir = "\t".join([simdi(), olay, kuyruk, gorev, aciklama.replace("\t", " ").replace("\n", " ")])
    with open(YAPILAN, "a", encoding="utf-8", newline="\n") as f:
        f.write(satir + "\n")
        f.flush()
        os.fsync(f.fileno())
    atomik_yaz(SON_DURUM, satir + "\n")
    log.info("%s %s %s %s", olay, kuyruk, gorev, aciklama)


def kayitlari_oku() -> Dict[str, List[Tuple[str, str]]]:
    """kuyruk adı -> [(olay, aciklama), ...]"""
    durum: Dict[str, List[Tuple[str, str]]] = {}
    if not YAPILAN.exists():
        return durum
    with open(YAPILAN, encoding="utf-8") as f:
        for ham in f:
            parca = ham.rstrip("\n").split("\t")
            if len(parca) < 5:
                continue
            _, olay, kuyruk, _, aciklama = parca[:5]
            durum.setdefault(kuyruk, []).append((olay, aciklama))
    return durum


def gorev_adi_oku(kuyruk_yolu: Path) -> Tuple[Optional[str], str]:
    try:
        with open(kuyruk_yolu, encoding="utf-8-sig") as f:
            for ham in f:
                ad = ham.strip()
                if ad:
                    break
            else:
                return None, "kuyruk dosyası boş"
    except OSError as e:
        return None, f"kuyruk dosyası okunamadı: {e}"
    if not GOREV_AD.match(ad):
        return None, f"görev adı kurala uymuyor: {ad[:80]}"
    if not (CALISMA / ad).is_file():
        return None, f"görev dosyası yok: {ad}"
    return ad, ""


def sira_bul() -> Optional[Tuple[str, str, str]]:
    """Sıradaki iş: ('YENI' | 'YARIM', kuyruk, gorev); yoksa None. Bozuk kuyruk satırı RED ile kapanır."""
    if not KUYRUK.is_dir():
        return None
    kayit = kayitlari_oku()
    for yol in sorted(KUYRUK.iterdir(), key=lambda p: p.name):
        if not yol.is_file() or yol.name.endswith(".tmp"):
            continue
        olaylar = [o for o, _ in kayit.get(yol.name, [])]
        if "BITTI" in olaylar or "RED" in olaylar:
            continue
        if not KUYRUK_AD.match(yol.name):
            kayit_ekle("RED", yol.name, "-", "kuyruk adı kurala uymuyor (NNN_ad.txt)")
            continue
        gorev, neden = gorev_adi_oku(yol)
        if gorev is None:
            kayit_ekle("RED", yol.name, "-", neden)
            continue
        return ("YARIM" if "BASLA" in olaylar else "YENI"), yol.name, gorev
    return None


def bekleyen_mi(kuyruk: str) -> Tuple[bool, str]:
    yol = KUYRUK / kuyruk
    if not KUYRUK_AD.match(kuyruk) or not yol.is_file():
        return False, "-"
    olaylar = [o for o, _ in kayitlari_oku().get(kuyruk, [])]
    if "BITTI" in olaylar or "RED" in olaylar:
        return False, "-"
    gorev, _ = gorev_adi_oku(yol)
    return gorev is not None, gorev or "-"


# ----------------------------------------------------------------------------- komutlar
def komut_bekle(sure: int, aralik: int) -> int:
    sure = max(1, min(int(sure), EN_COK_BEKLE))
    aralik = max(1, int(aralik))
    son = time.monotonic() + sure
    while True:
        atomik_yaz(NABIZ, simdi() + "\n")
        if DUR_DOSYASI.exists():
            log.info("DUR dosyası görüldü")
            print("DUR")
            return 0
        is_ = sira_bul()
        if is_ is not None:
            tur, kuyruk, gorev = is_
            print(f"{tur} {kuyruk} {gorev}")
            return 0
        kalan = son - time.monotonic()
        if kalan <= 0:
            print("YOK")
            return 0
        time.sleep(min(aralik, kalan))


def komut_basla(kuyruk: str) -> int:
    tamam, gorev = bekleyen_mi(kuyruk)
    if not tamam:
        print(f"HATA bekleyen kuyruk değil: {kuyruk}")
        return 2
    kayit_ekle("BASLA", kuyruk, gorev, "")
    print(f"BASLADI {kuyruk} {gorev}")
    return 0


def komut_bitti(kuyruk: str, durum: str) -> int:
    durum = durum.upper()
    if durum not in DURUMLAR:
        print(f"HATA durum {DURUMLAR} olmalı")
        return 2
    tamam, gorev = bekleyen_mi(kuyruk)
    if not tamam:
        print(f"HATA bekleyen kuyruk değil: {kuyruk}")
        return 2
    kayit_ekle("BITTI", kuyruk, gorev, durum)
    print(f"KAYDEDILDI {kuyruk} {durum}")
    return 0


def komut_goster() -> int:
    nabiz = NABIZ.read_text(encoding="utf-8").strip() if NABIZ.exists() else "yok"
    print(f"nabız: {nabiz}")
    print(f"DUR dosyası: {'var' if DUR_DOSYASI.exists() else 'yok'}")
    kayit = kayitlari_oku()
    if KUYRUK.is_dir():
        for yol in sorted(KUYRUK.iterdir(), key=lambda p: p.name):
            if yol.is_file() and not yol.name.endswith(".tmp"):
                olaylar = kayit.get(yol.name, [])
                son = olaylar[-1] if olaylar else ("BEKLIYOR", "")
                print(f"{yol.name}: {son[0]} {son[1]}".rstrip())
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="DeepSeek nöbet yardımcısı")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--bekle", type=int, metavar="SANIYE", help="yeni iş gelene kadar en çok bu kadar bekle")
    g.add_argument("--basla", metavar="KUYRUK", help="kuyruk işinin başladığını kaydet")
    g.add_argument("--bitti", metavar="KUYRUK", help="kuyruk işinin bittiğini kaydet")
    g.add_argument("--goster", action="store_true", help="kuyruk durumunu yaz")
    p.add_argument("--durum", default="TAMAM", help="--bitti ile: TAMAM | EKSIK | HATA")
    p.add_argument("--aralik", type=int, default=VARSAYILAN_ARALIK, help="yoklama aralığı (saniye)")
    a = p.parse_args(argv)
    gunluk_kur()
    KUYRUK.mkdir(parents=True, exist_ok=True)
    try:
        if a.bekle is not None:
            return komut_bekle(a.bekle, a.aralik)
        if a.basla:
            return komut_basla(a.basla)
        if a.bitti:
            return komut_bitti(a.bitti, a.durum)
        return komut_goster()
    except KeyboardInterrupt:
        print("YOK")
        return 0
    except Exception as e:  # beklenmeyen her hata günlüğe; DeepSeek'e tek satır
        log.exception("beklenmeyen hata")
        print(f"HATA {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
