"""GUNLUK SOSYAL SAYAC: Reddit (ApeWisdom) ve Stocktwits'te en cok anilan hisselerin gunluk arsivi.

SINYAL / ONERI DEGILDIR; yalniz sayim. Yalniz Python standart kutuphanesi.

Kullanim:
    python -I sosyal_sayac.py topla [--tarih YYYY-MM-DD] [--klasor <yol>]
    python -I sosyal_sayac.py ozet  [--gun N] [--filtre all-stocks] [--klasor <yol>]
    python -I sosyal_sayac.py test
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import tempfile
import time
import urllib.request

SURUM = 1
KLASOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gunluk")
AW_URL = "https://apewisdom.io/api/v1.0/filter/{filtre}/page/{sayfa}"
ST_URL = "https://api.stocktwits.com/api/2/trending/symbols.json"
AW_FILTRELER = {"all-stocks": 5, "wallstreetbets": 2, "stocks": 2, "investing": 2, "pennystocks": 2}
KULLANICI = "Mozilla/5.0 (sosyal-sayac)"
ASGARI_SATIR = 50  # saglik kapisi: all-stocks satiri bunun altindaysa dosya yazilmaz
DENEME = 3
ZAMAN_ASIMI = 30
BEKLEME = 1.0
DOSYA_ADI = re.compile(r"^(\d{4}-\d{2}-\d{2})\.json$")


def log(mesaj):
    damga = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    print(f"[{damga}] {mesaj}", flush=True)


def getir(url):
    """URL'den JSON ceker; DENEME kez, artan beklemeyle. Basarisizsa RuntimeError."""
    son_hata = None
    for deneme in range(1, DENEME + 1):
        try:
            istek = urllib.request.Request(url, headers={"User-Agent": KULLANICI, "Accept": "application/json"})
            with urllib.request.urlopen(istek, timeout=ZAMAN_ASIMI) as yanit:
                return json.loads(yanit.read().decode("utf-8"))
        except Exception as e:  # ag, HTTP, zaman asimi, bozuk JSON
            son_hata = f"{type(e).__name__}: {e}"
            log(f"UYARI istek basarisiz ({deneme}/{DENEME}) {url}: {son_hata}")
            if deneme < DENEME:
                time.sleep(2 * deneme)
    raise RuntimeError(f"{url}: {son_hata}")


def tam_sayi(deger):
    try:
        return int(deger)
    except (TypeError, ValueError):
        return None


def metin(deger):
    return html.unescape(str(deger)).strip() if deger is not None else ""


def aw_ayristir(yanit):
    """ApeWisdom sayfasi -> satir listesi. 'results' listesi yoksa ValueError."""
    sonuclar = yanit.get("results") if isinstance(yanit, dict) else None
    if not isinstance(sonuclar, list):
        raise ValueError("apewisdom yanitinda 'results' listesi yok")
    satirlar = []
    for r in sonuclar:
        if not isinstance(r, dict) or not r.get("ticker") or tam_sayi(r.get("mentions")) is None:
            continue
        satirlar.append({
            "sira": tam_sayi(r.get("rank")),
            "kod": metin(r.get("ticker")),
            "ad": metin(r.get("name")),
            "anilma": tam_sayi(r.get("mentions")),
            "begeni": tam_sayi(r.get("upvotes")),
            "sira_24s_once": tam_sayi(r.get("rank_24h_ago")),
            "anilma_24s_once": tam_sayi(r.get("mentions_24h_ago")),
        })
    return satirlar


def st_ayristir(yanit):
    """Stocktwits trending -> satir listesi. 'symbols' bos ya da yoksa ValueError."""
    semboller = yanit.get("symbols") if isinstance(yanit, dict) else None
    if not isinstance(semboller, list):
        raise ValueError("stocktwits yanitinda 'symbols' listesi yok")
    satirlar = []
    for s in semboller:
        if not isinstance(s, dict) or not s.get("symbol"):
            continue
        satirlar.append({
            "sira": len(satirlar) + 1,
            "kod": metin(s.get("symbol")),
            "ad": metin(s.get("title")),
            "izleyen": tam_sayi(s.get("watchlist_count")),
        })
    if not satirlar:
        raise ValueError("stocktwits listesi bos")
    return satirlar


def aw_topla(filtre, azami_sayfa):
    """Bir filtrenin sayfalarini birlestirir -> (satirlar, hata ya da None)."""
    satirlar, gorulen = [], set()
    for sayfa in range(1, azami_sayfa + 1):
        try:
            yanit = getir(AW_URL.format(filtre=filtre, sayfa=sayfa))
            yeni = aw_ayristir(yanit)
        except Exception as e:
            return satirlar, f"sayfa {sayfa}: {e}"
        finally:
            time.sleep(BEKLEME)
        for satir in yeni:  # sayfalar arasinda sira kayarsa ayni kod iki kez gelebilir
            if satir["kod"] not in gorulen:
                gorulen.add(satir["kod"])
                satirlar.append(satir)
        if sayfa >= (tam_sayi(yanit.get("pages")) or 1):
            break
    return satirlar, None


def topla(tarih=None, klasor=KLASOR):
    """Gunun dosyasini yazar. Donus: cikis kodu. Var olan dosya EZILMEZ."""
    tarih = tarih or dt.datetime.now(dt.timezone.utc).date().isoformat()
    yol = os.path.join(klasor, f"{tarih}.json")
    if os.path.exists(yol):
        log(f"zaten var, ezilmedi: {yol}")
        return 0

    apewisdom, hatalar = {}, {}
    for filtre, azami in AW_FILTRELER.items():
        satirlar, hata = aw_topla(filtre, azami)
        apewisdom[filtre] = satirlar
        if hata:
            hatalar[filtre] = hata
            log(f"UYARI apewisdom {filtre} eksik: {hata}")
        log(f"apewisdom {filtre}: {len(satirlar)} satir")

    if len(apewisdom["all-stocks"]) < ASGARI_SATIR:
        log(f"HATA saglik kapisi: all-stocks {len(apewisdom['all-stocks'])} < {ASGARI_SATIR} satir; dosya yazilmadi")
        return 1

    veri = {
        "tarih": tarih,
        "toplanma_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "kaynaklar": {"apewisdom": apewisdom, "stocktwits": []},
        "sayim": {f: len(s) for f, s in apewisdom.items()},
        "surum": SURUM,
    }
    if hatalar:
        veri["apewisdom_hata"] = hatalar
    try:
        veri["kaynaklar"]["stocktwits"] = st_ayristir(getir(ST_URL))
    except Exception as e:
        veri["stocktwits_hata"] = str(e)
        log(f"UYARI stocktwits alinamadi, kosu suruyor: {e}")
    veri["sayim"]["stocktwits"] = len(veri["kaynaklar"]["stocktwits"])

    os.makedirs(klasor, exist_ok=True)
    fd, gecici = tempfile.mkstemp(dir=klasor, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
        os.chmod(gecici, 0o644)
        os.replace(gecici, yol)
    finally:
        if os.path.exists(gecici):
            os.remove(gecici)
    log(f"yazildi: {yol} ({os.path.getsize(yol) / 1024:.0f} KB)")
    return 0


def gunleri_oku(klasor, filtre):
    """[(tarih, {kod: anilma})] tarih sirali; okunamayan dosya atlanir (uyariyla)."""
    if not os.path.isdir(klasor):
        return []
    gunler = []
    for ad in sorted(os.listdir(klasor)):
        eslesme = DOSYA_ADI.match(ad)
        if not eslesme:
            continue
        try:
            with open(os.path.join(klasor, ad), encoding="utf-8") as f:
                veri = json.load(f)
            satirlar = veri["kaynaklar"]["apewisdom"][filtre]
            tarih = dt.date.fromisoformat(eslesme.group(1))
            gunler.append((tarih, {s["kod"]: s["anilma"] for s in satirlar}))
            if filtre in veri.get("apewisdom_hata", {}):
                log(f"UYARI {ad}: {filtre} listesi EKSIK")
        except (OSError, ValueError, KeyError, TypeError) as e:
            log(f"UYARI {ad} okunamadi: {type(e).__name__}: {e}")
    return gunler


def ozet_tablo(gunler, gun):
    """Son gun ile son N takvim gunu icindeki en eski gunu karsilastirir.

    Donus: (referans_tarih, son_tarih, satirlar). Listede olmayan sembol None'dur (0 degil).
    'ilk' butun arsivdeki ilk gorulme gunudur.
    """
    son_tarih, son = gunler[-1]
    ref_tarih, ref = next(g for g in gunler if (son_tarih - g[0]).days <= gun)
    ilk = {}
    for tarih, sayim in gunler:
        for kod in sayim:
            ilk.setdefault(kod, tarih)
    satirlar = []
    for kod in set(son) | set(ref):
        yeni, eski = son.get(kod), ref.get(kod)
        degisim = yeni - eski if yeni is not None and eski is not None else None
        satirlar.append({"kod": kod, "ilk": ilk[kod], "son": yeni, "once": eski, "degisim": degisim})
    # once iki gunde de olanlar (artis buyukten kucuge), sonra yalniz son gun, sonra listeden cikanlar
    satirlar.sort(key=lambda s: (
        0 if s["degisim"] is not None else (1 if s["son"] is not None else 2),
        -(s["degisim"] if s["degisim"] is not None else (s["son"] or s["once"] or 0)),
        -(s["son"] or 0),
        s["kod"],
    ))
    return ref_tarih, son_tarih, satirlar


def ozet(gun=7, klasor=KLASOR, filtre="all-stocks"):
    gunler = gunleri_oku(klasor, filtre)
    if not gunler:
        log(f"arsivde okunabilen gun yok: {klasor}")
        return 1
    ref_tarih, son_tarih, satirlar = ozet_tablo(gunler, gun)

    def yaz(deger, isaretli=False):
        if deger is None:
            return "-"
        return f"{deger:+d}" if isaretli else str(deger)

    if ref_tarih == son_tarih:
        print(f"Yalniz tek gun var ({son_tarih}); degisim hesaplanamaz.")
    else:
        print(f"{filtre}: {ref_tarih} -> {son_tarih} (arsiv {gunler[0][0]} tarihinden beri). '-' = listede yok.")
    print(f"{'kod':<8}{'ilk_gorulme':<13}{'son':>7}{'once':>7}{'degisim':>9}")
    for s in satirlar:
        once = s["once"] if ref_tarih != son_tarih else None
        degisim = s["degisim"] if ref_tarih != son_tarih else None
        print(f"{s['kod']:<8}{s['ilk'].isoformat():<13}{yaz(s['son']):>7}{yaz(once):>7}{yaz(degisim, True):>9}")
    return 0


def ic_sinama():
    """Agsiz: ayristirma islevleri sahte yanitla."""
    aw = aw_ayristir({"results": [
        {"rank": 1, "ticker": "AAA", "name": "A &amp; B", "mentions": 5, "upvotes": "7",
         "rank_24h_ago": 2, "mentions_24h_ago": None},
        {"rank": 2, "name": "kodsuz", "mentions": 1},
    ]})
    st = st_ayristir({"symbols": [{"symbol": "BBB", "title": "Şirket", "watchlist_count": 9}]})
    kosullar = [len(aw) == 1, aw[0]["ad"] == "A & B", aw[0]["begeni"] == 7, aw[0]["anilma_24s_once"] is None,
                st == [{"sira": 1, "kod": "BBB", "ad": "Şirket", "izleyen": 9}]]
    for bozuk in (aw_ayristir, st_ayristir):
        try:
            bozuk({})
            kosullar.append(False)
        except ValueError:
            kosullar.append(True)
    log(f"ic sinama: {sum(kosullar)}/{len(kosullar)} OK")
    return 0 if all(kosullar) else 1


def tarih_arg(deger):
    try:
        return dt.date.fromisoformat(deger).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"tarih YYYY-MM-DD olmali: {deger}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gunluk sosyal sayac (oneri degildir)")
    alt = ap.add_subparsers(dest="komut", required=True)
    t = alt.add_parser("topla")
    t.add_argument("--tarih", type=tarih_arg)
    t.add_argument("--klasor", default=KLASOR)
    o = alt.add_parser("ozet")
    o.add_argument("--gun", type=int, default=7)
    o.add_argument("--filtre", choices=list(AW_FILTRELER), default="all-stocks")
    o.add_argument("--klasor", default=KLASOR)
    alt.add_parser("test")
    a = ap.parse_args(argv)
    try:
        if a.komut == "topla":
            return topla(a.tarih, a.klasor)
        if a.komut == "ozet":
            return ozet(a.gun, a.klasor, a.filtre)
        return ic_sinama()
    except Exception as e:
        log(f"HATA {a.komut}: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
