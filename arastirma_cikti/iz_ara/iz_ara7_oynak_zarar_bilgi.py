#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BİLGİ SAYIMI (ön kayıtsız; plasebo / kalibrasyon yok; hüküm ve öneri değil): Bollinger kuralında ZARARINA ÇIKIŞ
(üst bant girişin altına inmiş) ve OYNAK HİSSE dökümü.

Soru (Cemal, 10 Aralık 2026): 'oynak hisse seçmek en iyisidir ama ... aldığın bir hisse yukarı değil de aşağı kırıp
daha çok kırılınca sonraki üst bandı alım noktasının altında kalması hâlinde zararına satılmış olunacak bunu biliyor
musun'. Ana modelin kısa kodu; yeni işlem üretmez, Ç389 taban işlem dosyasını (ABD sınama 2021 - Mayıs 2026; kural
Ç386 SIKI; ayar 20, 2; stop yok) döker.

(1) ZARARINA ÇIKIŞ: işlemin tek çıkışı üst banda temastan sonraki açılıştır; r < 0 olan her kapanmış işlem, üst bandın
    giriş fiyatının altına indiği işlemdir. Payı, zarar büyüklüğü, süresi.
(2) OYNAKLIK DÖKÜMÜ: sinyal günündeki 60 günlük günlük getiri oynaklığı (panel oyn60): < %2, %2 - 3, >= %3 (Cemal'in
    9 Aralık eşiği). İşlem başına pay / ortalama / ortanca / en kötü %5 / -%20 ve altı / +%20 ve üstü / süre.
(3) KIYAS: aynı oynaklık diliminde rastgele hisse, sabit 16 işlem günü (Ç391 ile aynı tanım) ve 16 günde bir
    dengelenen eşit ağırlıklı sepet / 10 rastgele hisselik döner portföy (500 çekim; tur başına %0,2 maliyet).
Sınır: yalnız bugün yaşayan hisseler. Girdi: <scratchpad>/iz_ara/cetvel/panel.npz, panel_meta.json, kova_500000.npz,
<scratchpad>/iz_ara/t7a/satir/ABD_sinama_taban_islem.parquet.

Kullanım: python -I arastirma_cikti/iz_ara/iz_ara7_oynak_zarar_bilgi.py <scratchpad>
"""
import sys, json
import numpy as np, pandas as pd

scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
ev = np.load(scr + "/iz_ara/cetvel/kova_500000.npz")["ev"]
AO, AC, gec, OY = z["AO"], z["ACf"], z["gec"], z["oyn60"]
tar = np.array(m["tarih"], dtype="datetime64[D]"); sem = np.array(m["sem"])
I = pd.read_parquet(scr + "/iz_ara/t7a/satir/ABD_sinama_taban_islem.parquet")
assert (sem[I["j"].values] == I["sembol"].values).all() and (tar[I["t"].values] == np.array([str(x)[:10] for x in I["tarih_t"]], dtype="datetime64[D]")).all()
I["oyn"] = OY[I["t"].values, I["j"].values]
pc = lambda x: round(100 * float(x), 1)

def oz(r, sure=None):
    r = np.asarray(r, float)
    d = dict(n=int(r.size), karli=pc(np.mean(r > 0)), ort=round(100 * r.mean(), 2), ortanca=round(100 * np.median(r), 2),
             kotu5=pc(np.percentile(r, 5)), kotu1=pc(np.percentile(r, 1)), eksi20=pc(np.mean(r <= -0.20)), arti20=pc(np.mean(r >= 0.20)))
    if sure is not None:
        d["sure_ortanca"] = int(np.median(sure))
    return d

print("ISLEM", len(I), "acik (veri sonunda kapanmamis)", int(I["acik"].sum()))
K = I[~I["acik"]]
z_ = K[K["r"] < 0]; k_ = K[K["r"] > 0]
print("(1) ZARARINA CIKIS (ust bant girisin altinda): pay", pc(len(z_) / len(K)), "| zarar ortanca", pc(z_["r"].median()), "ortalama", pc(z_["r"].mean()),
      "| -%10 ve alti (butun islemlerin)", pc((K["r"] <= -0.10).mean()), "-%20 ve alti", pc((K["r"] <= -0.20).mean()), "-%33 ve alti", pc((K["r"] <= -1/3).mean()),
      "| sure ortanca zarar", int(z_["sure"].median()), "kar", int(k_["sure"].median()), "| kar ortanca", pc(k_["r"].median()))
print("    toplam: karlarin toplami", round(k_["r"].sum(), 1), "zararlarin toplami", round(z_["r"].sum(), 1), "net", round(K["r"].sum(), 1))
print("(2) OYNAKLIK DOKUMU (islem)")
dil = [("<%2", I["oyn"] < 0.02), ("%2-3", (I["oyn"] >= 0.02) & (I["oyn"] < 0.03)), (">=%3", I["oyn"] >= 0.03), (">=%4", I["oyn"] >= 0.04)]
for ad, mk in dil:
    a = I[mk]; zz = a[a["r"] < 0]
    print("   ", ad, oz(a["r"], a["sure"]), "| zarar edenlerde ortanca", pc(zz["r"].median()), "sure", int(zz["sure"].median()))

print("(2b) GIRIS YILINA GORE (islem): yil | <%2: n, karli, ortalama | >=%3: n, karli, ortalama, -%20 ve alti, +%20 ve ustu")
I["yil"] = [int(str(x)[:4]) for x in I["tarih_g"]]
for yl, a in I.groupby("yil"):
    s1 = a[a["oyn"] < 0.02]; s3 = a[a["oyn"] >= 0.03]
    print("   ", yl, "|", len(s1), pc((s1["r"] > 0).mean()), round(100 * s1["r"].mean(), 2), "|", len(s3), pc((s3["r"] > 0).mean()), round(100 * s3["r"].mean(), 2),
          pc((s3["r"] <= -0.20).mean()), pc((s3["r"] >= 0.20).mean()))
print("    sure ortalamasi: butun", round(I["sure"].mean(), 1), "| >=%3", round(I[I["oyn"] >= 0.03]["sure"].mean(), 1), "| <%2", round(I[I["oyn"] < 0.02]["sure"].mean(), 1))

# (3) rastgele hisse, sabit 16 gun, ayni oynaklik dilimi (C391 tanimi)
H, MAL = 16, 0.002
i0 = int(np.searchsorted(tar, np.datetime64("2021-01-04"))); i1 = int(np.searchsorted(tar, np.datetime64("2026-05-29"), side="right")) - 1
T = len(tar)
def getiri(t):
    with np.errstate(invalid="ignore", divide="ignore"):
        r = AC[t + H] / AO[t + 1] - 1.0
    return r, ev[t] & gec[t + 1] & np.isfinite(r) & (AO[t + 1] > 0)
print("(3) RASTGELE HISSE, SABIT 16 GUN")
kap = {"<%2": lambda o: o < 0.02, "%2-3": lambda o: (o >= 0.02) & (o < 0.03), ">=%3": lambda o: o >= 0.03, ">=%4": lambda o: o >= 0.04}
for ad, f in kap.items():
    b = []
    for t in range(i0, min(i1, T - H - 1) + 1):
        r, ok = getiri(t); b.append(r[ok & f(OY[t])])
    print("   ", ad, oz(np.concatenate(b)))
rng = np.random.default_rng(20261210)
gunler = list(range(i0, min(i1, T - H - 1) + 1, H))
yil = (tar[gunler[-1] + H] - tar[gunler[0]]).astype(int) / 365.25
y = lambda x: 100 * (x ** (1 / yil) - 1)
for ad in ("<%2", ">=%3"):
    R = np.ones(500); hep = 1.0; say = []
    for t in gunler:
        r, ok = getiri(t); idx = np.flatnonzero(ok & kap[ad](OY[t])); say.append(len(idx)); hep *= 1 + r[idx].mean()
        for k in range(500):
            s = rng.choice(idx, 10, replace=False); R[k] *= 1 + r[s].mean() - MAL
    print("    sepet", ad, "| hisse sayisi ortanca", int(np.median(say)), "| hepsi esit agirlik 16 gunde bir dengele: yillik %.1f" % y(hep),
          "| 10 rastgele, maliyetli: ortanca %.1f [%.1f; %.1f], ekside biten %%%.0f" % (np.median(y(R)), np.percentile(y(R), 5), np.percentile(y(R), 95), 100 * np.mean(R < 1)))
