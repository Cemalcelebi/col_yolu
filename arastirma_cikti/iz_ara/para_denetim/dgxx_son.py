# -*- coding: utf-8 -*-
"""
DGXX SON İKİ AY: 'üç kez +%20 fırsat vardı; test olmayacak diyor' (Cemal, 10 Aralık 2026) — TEK HİSSE BİLGİ SAYIMI.

TANIM (sonuç görülmeden yazıldı; ham günlük fiyat tablosu indirme sırasında görüldü, kural çıktısı görülmedi):
  Veri: Yahoo günlük (düzeltilmemiş O / H / L / C; DGXX'te pencere içinde bölünme / temettü yok: Adj Close = Close sınanır).
  Pencere A = 2026-10-15 .. son gün ('neredeyse iki ay'); pencere B = 2026-11-03 .. son gün (dosya raporu günü).
  (1) GERİYE BAKIŞ SALINIMLARI: kapanışlarla zikzak; dönüş eşiği %10 (tepe = sonradan en az %10 düşülen en yüksek
      kapanış; dip = sonradan en az %10 çıkılan en düşük kapanış). Her yükselen bacak: dip günü, tepe günü, kapanıştan
      kapanışa %, gün içi en düşükten en yükseğe %. '+%20 fırsat' = kapanıştan kapanışa >= +%20 olan yükselen bacak.
  (2) DÜZELTİLMİŞ BOLLINGER KURALI (Ç386 C1 SIKI + Ç394 düzeltmesi; parametre yok):
      bant = 20 gün kapanış ortalaması -+ 2 x std (N'e bölünen); ALT TEMAS = düşük <= alt bant; ÜST TEMAS = yüksek >= üst bant;
      AL sinyali t: t-5 .. t-1'de ALT TEMAS var VE kapanış > alt bant VE kapanış > açılış VE kapanış > önceki kapanış;
      giriş t+1 açılış; çıkış: giriş gününden başlayarak ilk ÜST TEMAS gününün ertesi açılışı; stop yok;
      düzeltme: bir işlemden sonra yeni sinyal, ancak o işlemin ÜST TEMAS gününden SONRA yeni bir ALT TEMAS olduysa sayılır.
      Likidite şartı uygulanmaz (DGXX günlük işlem değeri milyon $ düzeyinde; yazılır).
  (3) AYNI GİRİŞ, +%20 HEDEFLE ÇIKIŞ (Cemal'in gördüğü 'yüzde 20 kazanç'): giriş aynı; çıkış = giriş x 1,20 limit emri
      (gün içi yüksek >= hedef ise hedeften; açılış >= hedef ise açılıştan); stop yok; hedefe varmayan işlem açık kalır,
      son kapanışla değerlenir. Yeni giriş şartı (2)'deki gibi (çıkış gününden sonra yeni ALT TEMAS).
  (4) BEKLEMEK: pencere başı açılışından ve Cemal'in maliyetinden (2,01 $) son kapanışa.
  Aynı (2) ve (3), DGXX'in bütün geçmişinde (2025-01-01'den bugüne ayrı satır) de yazılır.
  Maliyet: işlem başına %0,2 ayrı satırda.
EK (ilk sonuç görüldükten SONRA eklendi; gösterimdir): 'BOŞ PARAYLA BAŞLANGIÇ': makine pencere başında elinde hisse
  yokmuş gibi yalnız o günden sonraki sinyallere bakar (2026-11-03 ve 2026-10-15). Neden: asıl makine Ekim'de / Temmuz'da
  girdiği işlemde takılı olduğu için pencerede yeni alım yapamıyor; Cemal'in sorusu 'o iki ayda' fırsat var mıydı.
Koşu: python -I para_denetim/dgxx_son.py <csv>
Öneri ya da çıkış çağrısı DEĞİLDİR; DGXX Cemal'in açık pozisyonudur.
"""
import sys
import numpy as np
import pandas as pd

W, KAT, GERI = 20, 2.0, 5
PEN_A, PEN_B = "2026-10-15", "2026-11-03"
MALIYET = 0.002
CEMAL_MALIYET = 2.01


def bant(c):
    n = len(c)
    alt = np.full(n, np.nan); ust = np.full(n, np.nan)
    for i in range(W - 1, n):
        p = c[i - W + 1:i + 1]
        m = p.mean(); s = p.std()
        alt[i] = m - KAT * s; ust[i] = m + KAT * s
    return alt, ust


def zikzak(tar, o, h, l, c, i0, esik=0.10):
    """Kapanışlarla zikzak; döner: [(yon, i_bas, i_son)] bacaklar (yon +1 yükselen)."""
    bac = []
    i_dip = i_tep = i0; yon = 0; pivot = i0
    for i in range(i0 + 1, len(c)):
        if yon >= 0:                                  # tepe arıyor (ya da yön belirsiz)
            if c[i] > c[i_tep]:
                i_tep = i
            if c[i] <= c[i_tep] * (1 - esik) and (yon == 1 or i_tep != pivot or True):
                if yon == 1 or c[i_tep] >= c[pivot] * (1 + esik):
                    bac.append((+1, pivot, i_tep))
                    pivot = i_tep; yon = -1; i_dip = i
                    continue
                elif yon == 0:
                    yon = -1; pivot = i_tep; i_dip = i
                    continue
        if yon <= 0:
            if c[i] < c[i_dip]:
                i_dip = i
            if c[i] >= c[i_dip] * (1 + esik):
                if yon == -1 or c[i_dip] <= c[pivot] * (1 - esik):
                    bac.append((-1, pivot, i_dip))
                    pivot = i_dip; yon = +1; i_tep = i
                    continue
                elif yon == 0:
                    yon = +1; pivot = i_dip; i_tep = i
    # son (tamamlanmamış) bacak
    if yon == 1:
        bac.append((+1, pivot, i_tep))
        if i_tep < len(c) - 1:
            bac.append((-9, i_tep, len(c) - 1))       # tepe sonrası süren düşüş (dönüş eşiği dolmadı)
    elif yon == -1:
        bac.append((-1, pivot, i_dip))
        if i_dip < len(c) - 1:
            bac.append((+9, i_dip, len(c) - 1))       # dip sonrası süren çıkış (dönüş eşiği dolmadı)
    return bac


def kural(o, h, l, c, alt, ust, hedef=None, bas=None):
    """Düzeltilmiş durum makinesi. hedef None -> üst bant çıkışı; sayı -> giriş x (1 + hedef) limit."""
    n = len(c)
    at = np.isfinite(alt) & (l <= alt)
    ut = np.isfinite(ust) & (h >= ust)
    isl = []
    serbest = W if bas is None else max(W, bas)   # bu satırdan itibaren sinyal aranır
    yeni_alt_sonra = -1    # son işlemin 'kilit' günü: sinyali doğuran ALT TEMAS bu günden SONRA olmalı
    t = max(W, GERI + 1)
    while t < n - 1:
        if t < serbest:
            t += 1; continue
        son_alt = -1
        for k in range(1, GERI + 1):
            if at[t - k]:
                son_alt = t - k; break
        sig = (son_alt >= 0) and np.isfinite(alt[t]) and c[t] > alt[t] and c[t] > o[t] and c[t] > c[t - 1]
        if sig and son_alt > yeni_alt_sonra:
            g = t + 1; gir = o[g]
            x = None; cik = None; kilit = None
            if hedef is None:
                for u in range(g, n):
                    if ut[u]:
                        if u + 1 < n:
                            x = u + 1; cik = o[x]; kilit = u
                        break
            else:
                hf = gir * (1 + hedef)
                for u in range(g, n):
                    if u > g and o[u] >= hf:
                        x = u; cik = o[u]; kilit = u; break
                    if h[u] >= hf:
                        x = u; cik = hf; kilit = u; break
            if x is None:
                isl.append(dict(t=t, g=g, x=n - 1, giris=gir, cikis=c[-1], acik=True, son_alt=son_alt))
                break
            isl.append(dict(t=t, g=g, x=x, giris=gir, cikis=cik, acik=False, son_alt=son_alt))
            yeni_alt_sonra = kilit
            serbest = x
            t = x
            continue
        t += 1
    return pd.DataFrame(isl)


def yaz_islem(ad, I, tar, i0):
    s = I[I.g >= i0] if len(I) else I
    print("\n%s: %d işlem" % (ad, len(s)))
    bil = 1.0; bilm = 1.0
    for _, r in s.iterrows():
        rr = r.cikis / r.giris - 1
        bil *= 1 + rr; bilm *= (1 + rr) * (1 - MALIYET)
        print("  sinyal %s | al %s %.3f | %s %s %.3f | %+.1f%% | %d gün | sinyali doğuran alt temas %s" % (
            tar[int(r.t)], tar[int(r.g)], r.giris, "AÇIK, son kapanış" if r.acik else "sat", tar[int(r.x)], r.cikis,
            100 * rr, int(r.x - r.g), tar[int(r.son_alt)]))
    if len(s):
        k = (s.cikis / s.giris - 1)
        print("  kârlı %d / %d | bileşik %+.1f%% | maliyetli %+.1f%% | piyasada geçen gün %d" % (
            int((k > 0).sum()), len(s), 100 * (bil - 1), 100 * (bilm - 1), int((s.x - s.g).sum())))
    return s


def main():
    d = pd.read_csv(sys.argv[1], parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    d = d.dropna(subset=["Open", "High", "Low", "Close"])
    tar = np.array([str(x)[:10] for x in d.Date])
    o, h, l, c = (d[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    print("veri: %s .. %s | %d gün | Adj Close = Close mi (2026-06-01'den beri): %s" % (
        tar[0], tar[-1], len(d), bool(np.allclose(d["Adj Close"][d.Date >= "2026-06-01"], d["Close"][d.Date >= "2026-06-01"]))))
    dv = (d.Close * d.Volume).rolling(20).mean()
    print("son 20 gün ortalama işlem değeri: %.1f M$" % (dv.iloc[-1] / 1e6))
    alt, ust = bant(c)
    for pad, pb in (("A", PEN_A), ("B", PEN_B)):
        i0 = int(np.searchsorted(tar, pb))
        print("\n================ PENCERE %s: %s .. %s (%d işlem günü)" % (pad, tar[i0], tar[-1], len(tar) - i0))
        print("(1) geriye bakış salınımları (kapanış zikzak, dönüş %10):")
        nf = 0
        for yon, a, b in zikzak(tar, o, h, l, c, i0):
            kk = c[b] / c[a] - 1
            if yon > 0:
                hl = h[a:b + 1].max() / l[a:b + 1].min() - 1
                if kk >= 0.20 and yon == 1:
                    nf += 1
                print("  %s %s %.3f -> %s %.3f | kapanış %+.1f%% | gün içi dip-tepe %+.1f%% | %d gün%s" % (
                    "YUKARI" if yon == 1 else "yukarı (sürüyor)", tar[a], c[a], tar[b], c[b], 100 * kk, 100 * hl, b - a,
                    "  <-- +%20 fırsat" if kk >= 0.20 else ""))
            else:
                print("  %s %s %.3f -> %s %.3f | kapanış %+.1f%% | %d gün" % (
                    "aşağı " if yon == -1 else "aşağı (sürüyor)", tar[a], c[a], tar[b], c[b], 100 * kk, b - a))
        print("  +%%20 ve üstü tamamlanmış yükselen bacak: %d" % nf)
        print("(4) beklemek: pencere başı açılış %.3f -> son kapanış %.3f = %+.1f%% | Cemal'in maliyeti %.2f -> %+.1f%%" % (
            o[i0], c[-1], 100 * (c[-1] / o[i0] - 1), CEMAL_MALIYET, 100 * (c[-1] / CEMAL_MALIYET - 1)))
        I2 = kural(o, h, l, c, alt, ust, None)
        I3 = kural(o, h, l, c, alt, ust, 0.20)
        yaz_islem("(2) Bollinger kuralı (üst bantta sat), girişi pencerede olanlar", I2, tar, i0)
        yaz_islem("(3) aynı giriş, +%20 hedefte sat, girişi pencerede olanlar", I3, tar, i0)
        # pencere başında açık olan işlem (girişi pencereden önce)
        for ad, I in (("(2)", I2), ("(3)", I3)):
            if len(I):
                dev = I[(I.g < i0) & (I.x >= i0)]
                for _, r in dev.iterrows():
                    print("  %s pencere başında AÇIK devreden işlem: al %s %.3f -> %s %s %.3f (%+.1f%%)" % (
                        ad, tar[int(r.g)], r.giris, "açık" if r.acik else "sat", tar[int(r.x)], r.cikis, 100 * (r.cikis / r.giris - 1)))
    # pencerede gün gün bant tablosu (izleme için)
    i0 = int(np.searchsorted(tar, PEN_A))
    print("\ngün | açılış | yüksek | düşük | kapanış | alt bant | üst bant | temas")
    for i in range(i0 - 6, len(tar)):
        print("  %s %6.3f %6.3f %6.3f %6.3f | %6.3f %6.3f | %s%s" % (
            tar[i], o[i], h[i], l[i], c[i], alt[i], ust[i], "ALT " if (np.isfinite(alt[i]) and l[i] <= alt[i]) else "", "ÜST" if (np.isfinite(ust[i]) and h[i] >= ust[i]) else ""))
    # EK: boş parayla başlangıç
    for bas_ in (PEN_B, PEN_A):
        i0 = int(np.searchsorted(tar, bas_))
        print("\n================ BOŞ PARAYLA BAŞLANGIÇ %s (yalnız bu günden sonraki sinyaller)" % tar[i0])
        yaz_islem("(2) Bollinger kuralı (üst bantta sat)", kural(o, h, l, c, alt, ust, None, bas=i0), tar, i0)
        yaz_islem("(3) +%20 hedefte sat", kural(o, h, l, c, alt, ust, 0.20, bas=i0), tar, i0)
        yaz_islem("(3b) +%10 hedefte sat", kural(o, h, l, c, alt, ust, 0.10, bas=i0), tar, i0)
    # bütün geçmiş
    for bas in ("2025-01-01", tar[0]):
        i0 = int(np.searchsorted(tar, bas))
        print("\n================ GEÇMİŞ %s .. %s" % (tar[i0], tar[-1]))
        s2 = yaz_islem("(2) Bollinger kuralı", kural(o, h, l, c, alt, ust, None), tar, i0)
        s3 = yaz_islem("(3) +%20 hedef", kural(o, h, l, c, alt, ust, 0.20), tar, i0)
        if len(s2):
            g0 = int(s2.g.iloc[0])
            print("  beklemek (ilk girişten son kapanışa): %.3f -> %.3f = %+.1f%%" % (o[g0], c[-1], 100 * (c[-1] / o[g0] - 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
