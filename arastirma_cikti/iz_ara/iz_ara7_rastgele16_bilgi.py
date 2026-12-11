#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BİLGİ SAYIMI (ön kayıtsız; plasebo / kalibrasyon yok; hüküm ve öneri değil): rastgele hisse, SABİT 16 işlem günü tut.

Soru (Cemal, 10 Aralık 2026): 'rastgele hisse seçmek ve 16 günde bir hisse almak mı en iyisi' (16 gün = Ç386 / Ç389
taban Bollinger kuralının tipik işlem süresi). Ana modelin kısa kodu.

Tanım: ABD; karar günü t (2021-01-04 .. 2026-05-29); evren = Ç386 ile aynı likit evren (kova_500000 'ev');
giriş = t+1 açılışı, çıkış = t+16 kapanışı (düzeltilmiş fiyat); getiri = çıkış / giriş - 1.
(1) NÜFUS: bütün hisse-günler (5 / 40 / 60 gün satırları her 3. günden; yalnız kıyas).
(2) DÖNER PORTFÖY: her 16 işlem gününde 10 rastgele hisse, eşit ağırlık, tohum 20261210, 500 çekim;
    maliyet her turda %0,2 (B7_MALIYET ile aynı). Kıyas: evrendeki bütün hisseler eşit ağırlık, 16 günde bir dengeleme.
Sınır: yalnız bugün yaşayan hisseler. Girdi: <scratchpad>/iz_ara/cetvel/panel.npz, panel_meta.json, kova_500000.npz.

Kullanım: python -I arastirma_cikti/iz_ara/iz_ara7_rastgele16_bilgi.py <scratchpad>
"""
import sys, json, numpy as np
scr = sys.argv[1]
z = np.load(scr + "/iz_ara/cetvel/panel.npz"); m = json.load(open(scr + "/iz_ara/cetvel/panel_meta.json"))
ev = np.load(scr + "/iz_ara/cetvel/kova_500000.npz")["ev"]
AO, AC, gec = z["AO"], z["ACf"], z["gec"]
tar = np.array(m["tarih"], dtype="datetime64[D]")
H, MAL = 16, 0.002
i0 = int(np.searchsorted(tar, np.datetime64("2021-01-04"))); i1 = int(np.searchsorted(tar, np.datetime64("2026-05-29"), side="right")) - 1
T = len(tar)
def getiri(t, h=H):
    # karar t kapanışı; giriş t+1 açılış; çıkış t+h kapanış
    with np.errstate(invalid="ignore", divide="ignore"):
        r = AC[t + h] / AO[t + 1] - 1.0
    ok = ev[t] & gec[t + 1] & np.isfinite(r) & (AO[t + 1] > 0)
    return r, ok
# 1) nüfus: her hisse-gün
tum = []
for t in range(i0, min(i1, T - H - 1) + 1):
    r, ok = getiri(t); tum.append(r[ok])
a = np.concatenate(tum)
def oz(a): return dict(n=int(a.size), karli=round(100*np.mean(a > 0), 1), ort=round(100*a.mean(), 2), ortanca=round(100*np.median(a), 2),
                       kotu5=round(100*np.percentile(a, 5), 1), eksi20=round(100*np.mean(a <= -0.20), 1), arti20=round(100*np.mean(a >= 0.20), 1))
print("NUFUS 16 gun:", oz(a))
for h in (5, 40, 60):
    b = []
    for t in range(i0, min(i1, T - h - 1) + 1, 3):
        r, ok = getiri(t, h); b.append(r[ok])
    print("NUFUS", h, "gun:", oz(np.concatenate(b)))
# 2) döner portföy: her 16 günde 10 rastgele hisse; 500 çekim
rng = np.random.default_rng(20261210)
gunler = list(range(i0, min(i1, T - H - 1) + 1, H))
yil = (tar[gunler[-1] + H] - tar[gunler[0]]).astype(int) / 365.25
R = np.ones(500); Rm = np.ones(500); hep = 1.0
for t in gunler:
    r, ok = getiri(t); idx = np.flatnonzero(ok); hep *= 1 + r[idx].mean()
    for k in range(500):
        s = rng.choice(idx, 10, replace=False); R[k] *= 1 + r[s].mean(); Rm[k] *= 1 + r[s].mean() - MAL
y = lambda x: 100 * (x ** (1 / yil) - 1)
print("donem sayisi", len(gunler), "yil", round(yil, 2))
print("10 rastgele hisse, 16 gunde bir degistir: yillik ortanca %.1f [%%5 %.1f; %%95 %.1f]; maliyetli ortanca %.1f [%.1f; %.1f]" % (
    np.median(y(R)), np.percentile(y(R), 5), np.percentile(y(R), 95), np.median(y(Rm)), np.percentile(y(Rm), 5), np.percentile(y(Rm), 95)))
print("butun hisseler esit agirlik, 16 gunde bir dengele (maliyetsiz): yillik %.1f" % y(hep))
print("eksi biten cekim payi (maliyetli): %.0f%%" % (100 * np.mean(Rm < 1)))
