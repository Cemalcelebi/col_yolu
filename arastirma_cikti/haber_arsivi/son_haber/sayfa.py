#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""son_haber_veri.json + arastirma.json + son_haber.json.gz (canlı programın günlük fiyatları) -> index.html
Kullanım: python sayfa.py <son_haber.json.gz>. Takip hisselerinin haber / grafik / araştırma sayfası; ekleme-çıkarma sayfanın veritabanında (liste/<KOD>)."""
import gzip, json, re, sys
from datetime import datetime, timedelta, timezone
from html import escape as e
from pathlib import Path
from zoneinfo import ZoneInfo
K = Path(__file__).resolve().parent; D = json.loads((K / "son_haber_veri.json").read_text(encoding="utf-8"))
A = json.loads((K / "arastirma.json").read_text(encoding="utf-8")); F = json.loads(gzip.open(sys.argv[1]).read())["hisse"]
TON = {"iyi": "İyi haber", "kotu": "Kötü haber", "notr": "Etkisi belirsiz"}
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
TR, NY = ZoneInfo("Europe/Istanbul"), ZoneInfo("America/New_York")
sayi = lambda x: f"{x:,.2f}".translate(str.maketrans(",.", ".,"))
yuzde = lambda x: ("+" if x >= 0 else "-") + "\u2060%" + f"{abs(x) * 100:.1f}".replace(".", ",")


def mumlar(s: str) -> list:
    """[gün, açılış, yüksek, düşük, kapanış] (eski biçimde yalnız kapanış: açılış None)."""
    r = []
    for m in F.get(s, {}).get("gunluk", []):
        g = datetime.fromtimestamp(m[0], NY).date().isoformat()
        r.append([g, m[1], m[2], m[3], m[4]] if len(m) >= 6 else [g, None, None, None, m[1]])
    if r and r[-1][0] == datetime.fromtimestamp(json.loads(gzip.open(sys.argv[1]).read())["zaman"], NY).date().isoformat():
        r.pop()                                          # bugünün bitmemiş mumu alınmaz
    return r


def haber_gunu(tarih: str, M: list) -> int:
    """Haberin fiyata ilk yansıyabildiği işlem gününün sırası (New York 16:00 sonrası ertesi gün); henüz yoksa len(M)."""
    g, a, y, *z = re.split(r"[ ,:]+", tarih); sa, dk = (int(z[0]), int(z[1])) if z else (15, 0)
    t = datetime(int(y), AY.index(a) + 1, int(g), sa, dk, tzinfo=TR).astimezone(NY); gun = t.date() + timedelta(days=t.hour >= 16)
    return next((i for i, m in enumerate(M) if m[0] >= gun.isoformat()), len(M))


def fiyat_satiri(h: dict, M: list) -> str:
    i = haber_gunu(h["tarih"], M)
    if not M or i == 0:
        return ""
    once, son = M[i - 1][4], M[-1][4]
    if i >= len(M):
        return f'<p class=f>Haberden önce {sayi(once)} $. Günün kapanışı bekleniyor.</p>'
    return (f'<p class=f>O gün {yuzde(M[i][4] / once - 1)}<br>Haberden önce {sayi(once)} $, son kapanış {sayi(son)} $ '
            f'({yuzde(son / once - 1)})</p>')


def haber(h: dict, M: list, no: int) -> str:
    return (f'<li class={h["ton"]}><p class=z><b>{TON[h["ton"]]}</b> <span>{e(h["tarih"])}</span></p><h3>{no}. {e(h["baslik"])}</h3>'
            + (f'<p>{e(h["metin"])}</p>' if h["metin"] else "") + fiyat_satiri(h, M) + f'<p class=k><a href="{e(h["link"])}">{e(h["kaynak"])}</a></p></li>')


def durum(M: list) -> str:
    c = [m[4] for m in M]; son = c[-1]; r = [f"Yılın en yüksek kapanışından {yuzde(son / max(c[-252:]) - 1)}, en düşüğünden {yuzde(son / min(c[-252:]) - 1)}."]
    for n in (50, 200):
        r.append(f"{n} günlük ortalama {sayi(sum(c[-n:]) / n)} $: fiyat {'üstünde' if son > sum(c[-n:]) / n else 'altında'}." if len(c) >= n else f"{n} günlük ortalama için yeterli gün yok.")
    return "".join(f"<li>{x}</li>" for x in r)


def anlik(s: str, M: list) -> tuple:
    """Son kapanıştan sonraki anlık fiyat: (zaman, fiyat) ya da None."""
    for t, f in F.get(s, {}).get("son", []):
        z = datetime.fromtimestamp(t, TR)
        if z.astimezone(NY).date().isoformat() > M[-1][0]:
            return f"{z.day} {AY[z.month - 1]} {z:%H:%M}", f
    return ()


def gecmis(a: dict, M: list) -> str:
    if not a.get("gecmis"):
        return ""
    r = ""
    for t, ton, metin in a["gecmis"]:
        i = haber_gunu(t, M); once = M[i - 1][4]
        r += (f'<li class={ton}><p class=z><b>{e(t.split(" 2026")[0])}</b> <span>o gün {yuzde(M[i][4] / once - 1)}</span></p><p>{e(metin)}</p>'
              f'<p class=f>Önce {sayi(once)} $, son kapanış {sayi(M[-1][4])} $</p></li>' if 0 < i < len(M) else "")
    return f'<h2>Yılın önemli haberleri</h2><p>{e(a["yorum"])}</p><ol>{r}</ol>'


def arastirma(a: dict, M: list) -> str:
    liste = lambda ad, x: f"<h2>{ad}</h2><ul>{''.join(f'<li>{e(y)}</li>' for y in x)}</ul>" if x else ""
    tab = "".join(f"<tr><th scope=row>{e(r[0])}</th>" + "".join(f"<td>{e(x)}</td>" for x in r[1:]) + "</tr>" for r in a["tablo"])
    return ((f'<p class=sn>{e(a["sinif"])}</p>' if a.get("sinif") else "") + f'<p>{e(a["is"])}</p>'
            + liste("Güçlü yanı", a["arti"]) + liste("Zayıf yanı", a["eksi"]) + liste("Beklenen tarihler", a["takvim"])
            + (f'<p class=s><b>{e(a["kural"].split(":")[0])}:</b>{e(a["kural"].split(":", 1)[1])}</p>' if a.get("kural") else "")
            + f'<h2>Bilanço, milyon $</h2><table><tr><th scope=col>Çeyrek<th scope=col>Satış<th scope=col>Esas kâr<th scope=col>Nakit akışı</tr>{tab}</table>' + gecmis(a, M))


def hisse(v: dict, veri: dict) -> str:
    s = v["s"]; M = mumlar(s); son = v["haber"][:3]; bil = [x for x in v["haber"][3:] if x["bilanco"]]; d = M[-1][4] / M[-2][4] - 1
    goster = son + bil[:1]
    veri[s] = {"m": [[m[0], *m[1:]] for m in M], "h": [[min(haber_gunu(h["tarih"], M), len(M) - 1), h["ton"], n + 1] for n, h in enumerate(goster)]}
    return (f'<details id="h-{s}" data-s="{s}"><summary><b>{s}</b><strong>{sayi(M[-1][4])} $</strong><span>{e(v["ad"])}{" · elinde" if v.get("elde") else ""}</span>'
            f'<em>{yuzde(d)}</em><i class={son[0]["ton"]}>{e(son[0]["tarih"].split(" 2026")[0])}: {e(son[0]["baslik"])}</i></summary><div class=ic>' + (f'<p class=f>{an[0]}: {sayi(an[1])} $ ({yuzde(an[1] / M[-1][4] - 1)})</p>' if (an := anlik(s, M)) else "") +
            f'<div class=sek role=tablist>' + "".join(f'<button role=tab aria-selected={"true" if i == 0 else "false"} data-p={p}>{t}</button>' for i, (p, t) in enumerate((("haber", "Haber"), ("grafik", "Grafik"), ("bilgi", "Araştırma")))) + "</div>"
            f'<section data-p=haber><ol>{"".join(haber(h, M, n + 1) for n, h in enumerate(son))}</ol>'
            + (f'<h2>Son bilanço</h2><ol>{haber(bil[0], M, 4)}</ol>' if bil else "")
            + (f'<p class=s><b>Açık konu:</b> {e(v["sorun"])}</p>' if v.get("sorun") else "") + "</section>"
            f'<section data-p=grafik hidden><div class=dn role=group aria-label="Süre"><button data-n=63>3 ay</button><button data-n=126 aria-pressed=true>6 ay</button><button data-n=252>1 yıl</button></div>'
            f'<p class=oku aria-live=polite></p><div class=gr></div><p class=lj><span class=bb>Bollinger bandı</span><span class=s50>50 gün</span><span class=s200>200 gün</span></p>'
            f'<p>Grafikteki numaralar Haber bölümündeki numaralarla aynı.</p><ul>{durum(M)}</ul></section>'
            f'<section data-p=bilgi hidden>{arastirma(A[s], M)}</section>'
            f'<button class=cik data-s="{s}">{s} hissesini listeden çıkar</button></div></details>')


veri: dict = {}; kart = "".join(hisse(v, veri) for v in D["hisse"]); sonm = max(v["m"][-1][0] for v in veri.values()); sg = f"{int(sonm[8:])} {AY[int(sonm[5:7]) - 1]}"
H = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Takip hisseleri son haber</title>
<meta name="claude:search" content="Takip edilen ABD hisselerinin son üç haberi, mum grafiği ve araştırma özeti. Hisse adına dokununca haber, grafik ve araştırma bölümleri açılır; listeye hisse eklenir ve çıkarılır. Büyük yazılı telefon sayfası, haber akışı.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;700;800&display=swap">
<style>{(K / "sayfa.css").read_text(encoding="utf-8")}</style></head><body><header><h1>Takip listem</h1><p>Hisseye dokun: haber, grafik, araştırma. Fiyatlar {sg} kapanışı. Güncelleme: {e(D["guncel"])}.</p>
<div class=y><button id=kucult aria-label="Yazıyı küçült">A−</button><button id=buyut aria-label="Yazıyı büyüt">A+</button><span>Yazı boyu</span></div></header>
<main><div id=liste>{kart}</div><div id=bekleyen></div>
<form id=ekle><label for=kod>Listeye hisse ekle</label><div><input id=kod maxlength=6 autocomplete=off autocapitalize=characters spellcheck=false placeholder="AAPL"><button>Ekle</button></div><p id=not role=status>Şimdilik yalnız ABD hissesi, borsa koduyla.</p></form>
<div id=cikan></div></main>
<footer><p>Saatler Türkiye saati. Yorum yazıları, ödül ve tören haberleri alınmadı. Haber ve fiyatlar ben kontrol ettikçe güncellenir.</p></footer>
<script type="application/json" id=veri>{json.dumps(veri, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script>
<script>{(K / "sayfa.js").read_text(encoding="utf-8")}</script></body></html>"""
H = re.sub(r"(?<=\w) \$(?=[^{]{0,1})", "\u00a0$", H.split("<script")[0]) + H[H.index("<script"):]     # sayı ile $ ayrı satıra düşmesin
(K / "index.html").write_text(H, encoding="utf-8"); print("index.html", len(H), "son gün", sonm)
