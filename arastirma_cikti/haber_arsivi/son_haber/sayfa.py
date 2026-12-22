#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""son_haber_veri.json -> index.html (takip hisselerinin son haberleri; büyük yazılı telefon sayfası)."""
import json
from html import escape as e
from pathlib import Path
K = Path(__file__).resolve().parent; D = json.loads((K / "son_haber_veri.json").read_text(encoding="utf-8"))
TON = {"iyi": "İyi haber", "kotu": "Kötü haber", "notr": "Etkisi belirsiz"}


def haber(h: dict) -> str:
    f = f'<p class=f>{e(h["fiyat"])}</p>' if h.get("fiyat") else ""
    return (f'<li class={h["ton"]}><p class=z><b>{TON[h["ton"]]}</b> <span>{e(h["tarih"])}</span></p><h3>{e(h["baslik"])}</h3>'
            + (f'<p>{e(h["metin"])}</p>' if h["metin"] else "") + f + f'<p class=k><a href="{e(h["link"])}">{e(h["kaynak"])}</a></p></li>')


def hisse(v: dict) -> str:
    son = [x for x in v["haber"]][:3]; bil = [x for x in v["haber"][3:] if x["bilanco"]]
    return (f'<details id="{v["s"].lower()}"><summary><b>{v["s"]}</b><span>{e(v["ad"])}{" · elinde" if v.get("elde") else ""}</span>'
            f'<i class={son[0]["ton"]}>{e(son[0]["baslik"])}</i><small>{e(son[0]["tarih"].split(" 2026")[0])}</small></summary><div class=ic>'
            + (f'<p class=son>{e(v["son"])}</p>' if v.get("son") else "") + f'<ol>{"".join(map(haber, son))}</ol>'
            + (f'<h2>Son bilanço</h2><ol>{haber(bil[0])}</ol>' if bil else "")
            + (f'<p class=s><b>Açık konu:</b> {e(v["sorun"])}</p>' if v.get("sorun") else "") + "</div></details>")


CSS = """:root{color-scheme:light dark;--sea:light-dark(#bfe3ee,#0d1c24);--land:light-dark(#fbfbf2,#16303c);--ink:light-dark(#13242e,#eef6f8);--mut:light-dark(#41545f,#a9c3cd);--iyi:light-dark(#0b6b3a,#7fdca6);--kotu:light-dark(#b0105f,#ff8cc4);--notr:light-dark(#8a4414,#f0b184);--cizgi:light-dark(#d8d6c2,#2b4a58);--b:20px}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--sea);color:var(--ink);font:var(--b)/1.45 Overpass,system-ui,sans-serif;overflow-x:clip;overflow-wrap:break-word}
main,header{max-width:760px;margin:auto;padding:0 16px}header{padding-top:24px}h1{font-size:1.75em;line-height:1.1;margin:0 0 8px;font-weight:800}header p{margin:0 0 14px}
.y{display:flex;gap:10px;align-items:center;margin-bottom:18px}button{font:800 20px Overpass,system-ui,sans-serif;min-width:56px;min-height:48px;border:2px solid var(--ink);background:var(--land);color:var(--ink);border-radius:10px;cursor:pointer}
:focus-visible{outline:3px solid var(--kotu);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}"""
CSS2 = """details{background:var(--land);border-radius:14px;margin:0 0 12px;overflow:hidden}summary{list-style:none;cursor:pointer;padding:16px;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;align-items:baseline}summary::-webkit-details-marker{display:none}
summary b{font-size:1.45em;font-weight:800;line-height:1.1}summary span{grid-column:1/-1;color:var(--mut);font-size:.9em}summary small{grid-row:1;grid-column:2;font-size:.9em;color:var(--mut)}summary i{grid-column:1/-1;font-style:normal;font-weight:700;margin-top:4px}
i.iyi,.iyi .z b{color:var(--iyi)}i.kotu,.kotu .z b{color:var(--kotu)}i.notr,.notr .z b{color:var(--notr)}details[open] summary i,details[open] summary small{display:none}
.ic{padding:0 16px 16px}ol{list-style:none;margin:0;padding:0}li{border-top:2px solid var(--cizgi);padding:14px 0}.ic p{margin:6px 0 0}.z{display:flex;flex-wrap:wrap;gap:2px 12px}.z span{color:var(--mut)}h2{font-size:1em;margin:14px 0 6px}h3{font-size:1.12em;line-height:1.25;margin:4px 0 0}.k a{color:var(--ink);text-underline-offset:4px;display:inline-block;padding:8px 0;font-size:.9em}
.s{border-top:2px solid var(--cizgi);padding-top:14px}.f,.son{font-weight:700}footer{max-width:760px;margin:auto;padding:8px 16px 40px;font-size:.9em}"""
H = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Takip hisseleri son haber</title>
<meta name="claude:search" content="Takip edilen on ABD hissesinin son üç haberi ve son bilançosu. Hisse adına dokununca haberler açılır; her haberde iyi, kötü ya da etkisi belirsiz etiketi, Türkçe özet ve kaynak bağlantısı var. Büyük yazılı telefon sayfası, haber akışı.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;700;800&display=swap">
<style>{CSS}</style></head><body><header><h1>Son üç haber</h1><p>Hisseye dokun, haberleri açılsın. Güncelleme: {e(D["guncel"])}.</p>
<div class=y><button id=kucult aria-label="Yazıyı küçült">A−</button><button id=buyut aria-label="Yazıyı büyüt">A+</button><span>Yazı boyu</span></div></header>
<style>{CSS2}</style><main>{"".join(map(hisse, D["hisse"]))}</main>
<footer><p>Saatler Türkiye saati. Yorum yazıları, ödül ve tören haberleri alınmadı. Bu sayfa kendiliğinden yenilenmez; kontrol ettikçe güncellenir.</p></footer>
<script>{{const r=document.documentElement;let b=20;try{{b=+localStorage.getItem("yazi")||20}}catch{{}}const u=()=>{{r.style.setProperty("--b",b+"px");try{{localStorage.setItem("yazi",b)}}catch{{}}}};u();
document.getElementById("buyut").onclick=()=>{{b=Math.min(32,b+2);u()}};document.getElementById("kucult").onclick=()=>{{b=Math.max(16,b-2);u()}};}}</script></body></html>"""
(K / "index.html").write_text(H, encoding="utf-8"); print("index.html", len(H))
