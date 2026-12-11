# Cemal'in isteği (10 Aralık 2026): 'kaç işlem yapıldı, hangi hisse nereden alındı, nereden satıldı, satınca yerine kim alındı'.
# Bir yılın (varsayılan 2024) bütün işlemleri, yuva yuva zincir olarak tek PDF. Düzeltilmiş kural (tepeden yeniden giriş yok; Ç394 temiz küme).
# Kullanım: cd arastirma_cikti/iz_ara && SCR=<scratchpad> IA_SCR=<scratchpad>/iz_ara python -I para_denetim/islem_listesi.py <yil> <cikti.pdf>
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/col_yolu/arastirma_cikti/iz_ara")
import iz_ara7_para as PA
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
yil = int(sys.argv[1]); cikti = sys.argv[2]
P, K = PA.pa_panel()
V, d = PA.pa_islem_yukle(os.path.join(PA.PA_SCR, "denet_para", "islem_C1_temiz.parquet"), P)
tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
d0 = int(np.searchsorted(tar, np.datetime64(f"{yil}-01-01"))); d1 = int(np.searchsorted(tar, np.datetime64(f"{yil}-12-31"), side="right")) - 1
NT = 200
son = [PA.pa_sim(V, PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k), d0, d1, "V1")["toplam_son"] for k in range(NT)]
med = float(np.median(son)); th = int(np.argmin(np.abs(np.array(son) - med)))
o = PA.pa_sim(V, PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + th), d0, d1, "V1", gunluk_kayit=True, tarih=tar, denetim=True)
anah = {(V.sembol[i], str(tar[V.g[i]])): int(i) for i in o["_sec"]}
bos = list(range(1, 11)); yuva = {}; zin = {}; son_no = 10; olay = []
for r in o["_kayit"]:
    if r["islem"].startswith("SAT"):
        sm = r["islem"].split()[1]; y, gg, i = yuva.pop(sm); bos.append(y); bos.sort()
        zin.setdefault(y, []).append(dict(sm=sm, al=gg, alf=float(d.giris.iloc[i]), sat=r["gun"], satf=float(d.cikis.iloc[i]), gun=int(d.sure.iloc[i]), net=r["tahsilat"] - 100.0, acik=False))
    elif r["islem"].startswith("AL"):
        sm = r["islem"].split()[1]; y = bos.pop(0); yuva[sm] = (y, r["gun"], anah[(sm, r["gun"])])
    else:
        son_no += 1; bos.append(son_no); bos.sort(); olay.append((r["gun"], son_no))
for sm, (y, gg, i) in yuva.items():
    f = float(P["ACf"][d1, V.j[i]]); a = float(P["AO"][V.g[i], V.j[i]])
    zin.setdefault(y, []).append(dict(sm=sm, al=gg, alf=float(d.giris.iloc[i]), sat="AÇIK", satf=float(d.giris.iloc[i]) * f / a, gun=int(d1 - V.g[i] + 1), net=100.0 * f / a - 100.0, acik=True))
kap = [t for z in zin.values() for t in z if not t["acik"]]; ac = [t for z in zin.values() for t in z if t["acik"]]
for t in kap:
    assert abs(100.0 * t['satf'] / t['alf'] * (1 - PA.PA_MALIYET) - 100.0 - t['net']) < 0.02, t
kar = [t["net"] for t in kap if t["net"] > 0]; zar = [t["net"] for t in kap if t["net"] <= 0]
tr = lambda s: "%s.%s.%s" % (s[8:10], s[5:7], s[0:4]) if s != "AÇIK" else "yıl sonu açık"
FONT = "DejaVu Sans Mono"
def sayfa(pdf, satirlar):
    fig = plt.figure(figsize=(8.27, 11.69)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    y = 0.965
    for txt, renk, boy, kalin in satirlar:
        ax.text(0.05, y, txt, family=FONT, fontsize=boy, color=renk, fontweight="bold" if kalin else "normal", va="top", parse_math=False)
        y -= 0.0155 * boy / 8.0
    pdf.savefig(fig); plt.close(fig)
S = []
S.append((f"BOLLINGER KURALI - {yil} YILININ BÜTÜN İŞLEMLERİ", "black", 12, True))
S.append(("1.000 $ ile başla; aynı anda 10 hisse; her alım 100 $", "black", 9, False))
S.append(("", "black", 8, False))
S.append(("KURAL: fiyat alt banda değip yeşil mumla dönünce ERTESİ AÇILIŞ AL;", "black", 8, False))
S.append(("       üst banda değince ERTESİ AÇILIŞ SAT; satılan paranın yerine o gün sinyal", "black", 8, False))
S.append(("       veren başka bir hisse alınır (çok sinyal varsa kurayla). Stop yok.", "black", 8, False))
S.append(("       Bant: 20 gün, 2 sapma. İşlem maliyeti: alım-satım başına 0,20 $.", "black", 8, False))
S.append(("", "black", 8, False))
S.append((f"SONUÇ: yıl sonu {o['toplam_son']:.0f} $  (başlangıç 1.000 $)", "black", 10, True))
S.append((f"  Kapanan işlem : {len(kap)}   kârlı {len(kar)}   zararlı {len(zar)}", "black", 9, False))
S.append((f"  Kârların toplamı   : +{sum(kar):.0f} $   (ortalama +{np.mean(kar):.1f} $)", "#0a7a2f", 9, False))
S.append((f"  Zararların toplamı : {sum(zar):.0f} $   (ortalama {np.mean(zar):.1f} $)", "#b00020", 9, False))
S.append((f"  Gerçekleşen net    : {sum(kar) + sum(zar):+.0f} $", "black", 9, False))
S.append((f"  Yıl sonunda açık {len(ac)} hisse, kâğıt üstünde: {sum(t['net'] for t in ac):+.0f} $", "black", 9, False))
S.append((f"  Depoya ayrılan: {o['D']:.0f} $   yuva sayısı: {o['N']}", "black", 9, False))
S.append(("", "black", 8, False))
S.append(("NASIL OKUNUR: her YUVA 100 $'lık bir sıradır. Satırlar sırayla okunur:", "black", 8, False))
S.append(("  üstteki hisse satılınca, o parayla bir alttaki hisse alınmıştır.", "black", 8, False))
S.append(("  Fiyatlar bölünme / temettü düzeltmeli fiyattır (grafikte küçük fark olabilir).", "black", 8, False))
S.append(("  'Gün' = işlem günü sayısı.  Sonuç = 100 $'lık alımın kâr / zararı (maliyet düşülmüş).", "black", 8, False))
S.append(("  Aynı gün çok sinyal geldiği için hangi 10 hissenin alındığı kuraya bağlıdır; bu liste", "black", 8, False))
S.append((f"  200 kuradan sonucu ortada olanıdır (kuraların yarısı daha iyi, yarısı daha kötü bitti).", "black", 8, False))
S.append(("  Yalnız bugün yaşayan ABD hisseleri. Öneri değildir.", "black", 8, False))
S.append(("", "black", 8, False))
S.append(("YUVA ÖZETİ", "black", 9, True))
S.append(("  Yuva  İşlem  Kârlı  Gerçekleşen $   Yıl sonunda açık", "black", 8, True))
for y in sorted(zin):
    z = [t for t in zin[y] if not t["acik"]]; a = [t for t in zin[y] if t["acik"]]
    S.append(("  %3d   %4d   %4d   %+10.1f     %s" % (y, len(z), sum(t["net"] > 0 for t in z), sum(t["net"] for t in z), ("%s %+.1f $" % (a[0]["sm"], a[0]["net"])) if a else "-"), "black", 8, False))
with PdfPages(cikti) as pdf:
    sayfa(pdf, S)
    S = []; say = 0
    bas = "  %-6s %-13s %9s   %-13s %9s %4s %9s" % ("Hisse", "Alış tarihi", "Alış $", "Satış tarihi", "Satış $", "Gün", "Sonuç $")
    for y in sorted(zin):
        blok = len(zin[y]) + 4
        if say + blok > 68 and S:
            sayfa(pdf, S); S = []; say = 0
        z = [t for t in zin[y] if not t["acik"]]
        S.append((f"YUVA {y}   ({len(z)} işlem; gerçekleşen {sum(t['net'] for t in z):+.1f} $)", "black", 9, True)); S.append((bas, "black", 8, True))
        for t in zin[y]:
            renk = "#555555" if t["acik"] else ("#0a7a2f" if t["net"] > 0 else "#b00020")
            S.append(("  %-6s %-13s %9.2f   %-13s %9.2f %4d %+9.1f" % (t["sm"], tr(t["al"]), t["alf"], tr(t["sat"]), t["satf"], t["gun"], t["net"]), renk, 8, False))
        S.append(("", "black", 8, False)); say += blok
    if S: sayfa(pdf, S)
print("tohum", th, "toplam %.1f" % o["toplam_son"], "ortanca %.1f" % med, "| kapanan", len(kap), "karli", len(kar), "| karlar %.1f zararlar %.1f | acik %d kagit %.1f | D %.0f N %d | yuva %d" % (sum(kar), sum(zar), len(ac), sum(t["net"] for t in ac), o["D"], o["N"], len(zin)))
print("korunum: 1000 + gerceklesen + kagit = %.2f" % (1000 + sum(kar) + sum(zar) + sum(t["net"] for t in ac)))
