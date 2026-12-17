# -*- coding: utf-8 -*-
"""Fon tasfiye hisseleri: düşüş, dip, zıplama ve 'alınabilir miydi' tablosu (ön kayıtsız BİLGİ sayımı; 17 Aralık 2026).
Girdi: g9_fiyat_v1.csv (DeepSeek görev 9; Yahoo). Çıktı: fon_tablo.csv + özet. Öneri değildir."""
import sys, logging
import numpy as np, pandas as pd
logging.basicConfig(level=logging.INFO, format="%(message)s"); log = logging.getLogger("fon")
KILIT = lambda r: (r.high == r.low)
def tablo(yol="g9_fiyat_v1.csv"):
    d = pd.read_csv(yol).dropna(subset=["close"]).sort_values(["sembol", "gun"])
    out = []
    for s, g in d.groupby("sembol"):
        g = g.reset_index(drop=True); c = g.close.values; n = len(g)
        chg = np.r_[np.nan, c[1:] / c[:-1] - 1]
        kil = (g.high.values == g.low.values)
        taban = chg <= -0.09; tavan = chg >= 0.09
        i0 = g.index[g.gun >= "2026-08-01"]
        if len(i0) == 0: continue
        a = i0[0]
        iz = a + int(np.argmax(c[a:]))            # 1 Ağustos sonrası en yüksek kapanış (zirve; sonradan bilinir)
        # kriz zirvesi: 15 Ekim öncesi en yüksek kapanış
        pre = g.index[(g.gun >= "2026-08-01") & (g.gun <= "2026-10-15")]
        iz = pre[0] + int(np.argmax(c[pre[0]:pre[-1] + 1]))
        idp = iz + int(np.argmin(c[iz:]))          # zirveden sonraki en düşük kapanış (dip; sonradan bilinir)
        dus = c[idp] / c[iz] - 1
        kt = int((taban & kil)[iz:idp + 1].sum())   # düşüşte kilitli taban günü
        # dip bölgesi: dip kapanışının %20 üstüne kadar olan, kilitli olmayan günler (dipten önce ve sonra)
        bolge = [j for j in range(iz, n) if c[j] <= c[idp] * 1.20 and not kil[j]]
        dip_gun = len(bolge)
        tepe = idp + int(np.argmax(c[idp:])); zip_ = c[tepe] / c[idp] - 1; son = c[-1] / c[idp] - 1
        tv = tavan[idp + 1:]; tvk = (tavan & kil)[idp + 1:]
        tb_s = int(taban[tepe + 1:].sum()); tb_sk = int((taban & kil)[tepe + 1:].sum())
        # K1: taban serisi bozulunca al = en az 3 kilitli tabandan sonraki ilk kilitsiz günün kapanışı
        k1 = None
        run = 0
        for j in range(iz + 1, n):
            if taban[j] and kil[j]: run += 1; continue
            if run >= 3 and not kil[j]: k1 = j; break
            run = 0 if not (taban[j] and kil[j]) else run
        # K2: dipten sonra ilk tavan kapanışının ertesi günü, gün kilitli değilse açılıştan al
        k2 = None
        for j in range(idp + 1, n - 1):
            if tavan[j]:
                if not kil[j + 1]: k2 = j + 1
                break
        r = dict(sembol=s, zirve_gun=g.gun[iz], zirve=round(c[iz], 2), dip_gun=g.gun[idp], dip=round(c[idp], 2), dusus=round(dus, 3),
                 kilitli_taban=kt, dipte_alinabilir_gun=dip_gun, tepe_gun=g.gun[tepe], dipten_tepeye=round(zip_, 3), dipten_bugune=round(son, 3),
                 tavan_gun=int(tv.sum()), tavan_kilitli=int(tvk.sum()), tepeden_sonra_taban=tb_s, tepeden_sonra_taban_kilitli=tb_sk, son=round(c[-1], 2), son_gun=g.gun[n - 1])
        if k1 is not None:
            r.update(k1_gun=g.gun[k1], k1_fiyat=round(c[k1], 2), k1_bugun=round(c[-1] / c[k1] - 1, 3), k1_en_dusuk=round(c[k1:].min() / c[k1] - 1, 3), k1_en_yuksek=round(c[k1:].max() / c[k1] - 1, 3))
        if k2 is not None:
            o = g.open.values[k2]
            r.update(k2_gun=g.gun[k2], k2_fiyat=round(o, 2), k2_bugun=round(c[-1] / o - 1, 3), k2_en_dusuk=round(c[k2:].min() / o - 1, 3), k2_en_yuksek=round(c[k2:].max() / o - 1, 3))
        # E: 30 Eylül kapanışından bugüne (o gün kilitliyse de yazılır; 'alınabilir' sütunu ayrı)
        e = g.index[g.gun <= "2026-09-30"]
        if len(e):
            e = e[-1]; r.update(e30_bugun=round(c[-1] / c[e] - 1, 3), e30_kilitli=bool(kil[e]))
        out.append(r)
    t = pd.DataFrame(out); t.to_csv("fon_tablo.csv", index=False); return t
if __name__ == "__main__":
    try:
        t = tablo(); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40)
        x = t[t.sembol != "XU100"]
        print(t[["sembol", "zirve", "dip", "dusus", "kilitli_taban", "dip_gun", "dipte_alinabilir_gun", "dipten_tepeye", "dipten_bugune", "tavan_gun", "tavan_kilitli", "tepeden_sonra_taban", "son"]].to_string())
        print(t[["sembol", "k1_gun", "k1_fiyat", "k1_bugun", "k1_en_dusuk", "k1_en_yuksek", "k2_gun", "k2_bugun", "k2_en_dusuk", "e30_bugun", "e30_kilitli"]].to_string())
        d50 = x[x.dusus <= -0.5]
        log.info("hisse %d; düşüşü -%%50'den derin: %d; bunlardan dipten 2 kat ve üstü tepe gören: %d; bugün dipten 2 kat ve üstünde: %d", len(x), len(d50), (d50.dipten_tepeye >= 1).sum(), (d50.dipten_bugune >= 1).sum())
        for k in ["k1_bugun", "k2_bugun", "e30_bugun"]:
            v = x[k].dropna(); log.info("%s n=%d ortalama %.3f ortanca %.3f artıda %d en kötü %.3f en iyi %.3f", k, len(v), v.mean(), v.median(), (v > 0).sum(), v.min(), v.max())
        v = x.k1_en_dusuk.dropna(); log.info("k1 girişten sonra en düşük: ortanca %.3f; -%%30 altını gören %d / %d", v.median(), (v <= -0.3).sum(), len(v))
    except Exception as e:
        log.exception("HATA: %s", e); sys.exit(1)
