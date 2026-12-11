# -*- coding: utf-8 -*-
"""
+%20 HEDEFLİ ÇIKIŞ: 'dipte al, +%20'de sat, tekrarla' (Cemal, 10 Aralık 2026: "dgxx iyi temel olduğunu
anladığımızda neredeyse iki ayda üç defa yüzde 20 kazanç ... var gibi ama test bunun böyle olmayacak diyor").
ÖN KAYITSIZ BİLGİ SAYIMI (hüküm değil). Tanım sonuç görülmeden yazıldı. Görülmüş olan: yalnız DGXX'in tek hisse
sayımı (dgxx_son.py; 2021 - Aralık 2026: +%20 hedefle 14 işlemin 13'ü hedefe vardı, biri 689 gün sürdü, sonuncusu
açık ve -%55). Bütün hisselerde bu çıkış daha önce HİÇ ölçülmedi (Ç386 - Ç397 hep 'üst bantta sat' çıkışıydı).

TEK DEĞİŞEN ŞEY ÇIKIŞTIR (grup düzeni):
  GİRİŞ (aynı; Ç386 C1 SIKI): son 5 günde alt banda temas + kapanış alt bandın üstünde + yeşil mum + önceki
    kapanışın üstünde + likit evren; giriş ertesi gün açılış.
  ÇIKIŞ H(h): hedef = giriş x (1 + h) limit emri. Giriş gününden başlayarak geçerli ilk barda yüksek >= hedef ise o gün
    satılır: giriş günü dışında açılış >= hedef ise açılıştan, değilse hedeften. STOP YOK. Panelin son gününe
    (31 Ağustos 2026) kadar hedefe varmayan işlem AÇIK kalır ve kapanışla değerlenir.
  YENİDEN GİRİŞ (düzeltilmiş kural, Ç394): yalnız satış gününden sonraki sinyaller; sinyali doğuran alt temas satış
    gününden SONRA olmalı.
  h = 0,20 ana kol; h = 0,10 ve 0,30 yalnız KAPI grubunda bilgi satırı.
PARA (Ç393 V1): 1.000 $; her alım 100 $; 10 yuva; maliyet tur başına %0,2; satışın parası ertesi gün kullanılır.
  200 kura sırası. Her yıl baştan 2015 .. 2024 ve SÜREN hesap 2015 - 24, 2021 - 24 (ana sayı süren hesaptır: her yıl
  baştan başlamak takılı zararlı hisseleri temizler).
GRUPLAR (Ç397 ile aynı; sinyal gününden en çok 35 gün önceki ay sonu satırı): TUM, KAPI (ters bölünme yok, geç
  bildirim yok, piyasa değeri >= 50 M$; oynak havuz), KALITE (KAPI + 12 aylık faaliyet kârı artı + gelir >= 10 M$),
  TEMEL (KAPI + çeyrek faaliyet kârı artı + çeyrek geliri yıllık >= +%10), ISARETLI (kaçınma işaretli).
YAN YANA: aynı grubu beklemek ve 'üst bantta sat' kuralı (Ç397; temel_genis_sonuc.json).
KONTROL (zorunlu; Devir 6 kural 3): RASTGELE GİRİŞ, AYNI ÇIKIŞ: her işlem için aynı gün, aynı gruptan (o gün üye,
  likit, ertesi gün geçerli bar, o gün AL sinyali yok) rastgele hisse; aynı +%20 hedef; 5 çekim; işlem düzeyi.
İŞLEM DÜZEYİ ÖLÇÜLER (giriş 2015 - 2024): hedefe 20 / 60 / 120 / 250 işlem gününde varan pay (ufku dolan
  işlemlerde); panel sonunda açık kalan pay; hedefe varış ortanca günü; yolda en derin kâğıt zararı <= -%30 ve
  <= -%50 olan pay; açık kalanların bugünkü kâğıt getirisi ortancası.
SÜREN HESAP SONUNDA: açık pozisyon sayısı, 250 günden eski açık pozisyon sayısı, açık pozisyonların kâğıt getirisi.
SINIR: veride batan şirket YOK (yalnız yaşayan hisseler): 'zarardakini hedefe kadar tut' kuralı bu veride olduğundan
  iyi görünür; batan hisse hedefe hiç varmaz ve yuvayı sonsuza dek tutar.
MEKANİK DENETİM (koşunun içinde): aynı makine, 'üst bant' çıkışı ve yeni temas şartı olmadan Ç386 işlem tablosunu
  (129.768 işlem) birebir üretmelidir; üretmezse koşu durur.
EK (sonuç görülmeden; ilk koşu mekanik denetimde durdu, hiçbir sonuç basılmadı): Ç386 tablosu makine çıktısından üç
  süzgeçle yazılmış (çıkış açılışı geçersiz; penceresinde kapanışın bir günde 3 katından fazla arttığı 'x3' işlem =
  veri kuşkusu; eşi olmayan işlem). Denetim 'Ç386 tablosunun her satırı makine çıktısında var + fazlalar bu üç
  nedenle açıklanıyor' olarak yazıldı. Hedefli işlemlere de AYNI x3 temizliği uygulanır (sinyal gününden satış /
  son güne kadar x3 günü olan işlem atılır; sayısı yazılır). DUYARLILIK (KAPI): dolum her zaman tam hedeften
  (açılış boşluğu primi yok).
Koşu: cd arastirma_cikti/iz_ara && SCR=... IA_SCR=... python -I para_denetim/hedef20.py
Öneri DEĞİLDİR.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iz_ara7_boll as B7   # noqa: E402
import iz_ara7_para as PA   # noqa: E402
import temel_genis as TG    # noqa: E402  (gruplar, SUT, T4)

NT = 200
YILLAR = list(range(2015, 2025))
GECICI = os.path.join(PA.PA_SCR, "denet_para", "h20")
CIKTI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hedef20_sonuc.json")
C1_HAM = os.path.join(PA.PA_IA_SCR, "t7b", "islem_C1.parquet")
UFUK = (20, 60, 120, 250)
KONTROL_CEKIM = 5
KONTROL_TOHUM = 20261210


def son_alt_satir(alt: np.ndarray) -> np.ndarray:
    """LA[t, j] = t ve öncesindeki son ALT TEMAS satırı (yoksa -1)."""
    T = alt.shape[0]
    idx = np.where(alt, np.arange(T, dtype=np.int32)[:, None], np.int32(-1))
    return np.maximum.accumulate(idx, axis=0)


def hedef_cikis(hf_j, ge_j, ao_j, g, h):
    """Döner: (u, dolum fiyatı) ya da (-1, nan)."""
    hd = ao_j[g] * (1.0 + h)
    m = (hf_j[g:] >= hd) & ge_j[g:]
    if not m.any():
        return -1, np.nan
    u = g + int(np.argmax(m))
    return u, (hd if u == g else max(hd, float(ao_j[u])))


def makine(sig, gec, AO, Hf, LA, nx_ust, rbas, rson, mod, h=None, yeni=True) -> pd.DataFrame:
    T, N = sig.shape
    son = T - 1
    sj, st = np.nonzero(sig.T)
    bas = np.searchsorted(sj, np.arange(N), side="left"); bit = np.searchsorted(sj, np.arange(N), side="right")
    out = []
    for j in range(N):
        ts = st[bas[j]:bit[j]]
        ts = ts[(ts + 1 >= rbas) & (ts + 1 <= rson)]
        if not len(ts):
            continue
        kilit = -1; serbest = -1
        hf_j = Hf[:, j]; ge_j = gec[:, j]; ao_j = AO[:, j]
        for t in ts:
            t = int(t)
            if t < serbest:
                continue
            g = t + 1
            if not ge_j[g]:
                continue
            if yeni and int(LA[t - 1, j]) <= kilit:
                continue
            if mod == "UST":
                u = int(nx_ust[g, j])
                if u >= son:
                    out.append((j, t, g, son, -1, np.nan, True)); break
                x = u + 1
                out.append((j, t, g, x, u, float(ao_j[x] / ao_j[g] - 1.0), False)); kilit = u; serbest = x
            else:
                u, dol = hedef_cikis(hf_j, ge_j, ao_j, g, h)
                if u < 0:
                    out.append((j, t, g, son, -1, np.nan, True)); break
                out.append((j, t, g, u + 1, u, float(dol / ao_j[g] - 1.0), False)); kilit = u; serbest = u + 1
    return pd.DataFrame(out, columns=["j", "t", "g", "x", "u", "r", "acik"])


def main() -> int:
    os.makedirs(GECICI, exist_ok=True)
    P, K = PA.pa_panel()
    Hf, Lf = B7.b7_hl_yukle(P)
    AO, ACf, gec = P["AO"], P["ACf"], P["gec"]
    ev = K["ev"]
    T, N = ACf.shape
    son = T - 1
    tar = np.array([str(t)[:10] for t in P["tarih"]], dtype="datetime64[D]")
    sem = np.array(list(P["sem"])); jmap = {s: i for i, s in enumerate(sem)}
    ix = lambda s, side="left": int(np.searchsorted(tar, np.datetime64(s), side=side))
    ALT, UST = B7.b7_bant(ACf, gec)
    alt, ust = B7.b7_temas(Hf, Lf, ALT, UST, gec, "C1")
    sig = B7.b7_ham_sinyal(ACf, AO, gec, ALT, alt, ev)
    nx_ust = B7.b7_sonraki(ust)
    LA = son_alt_satir(alt)
    rbas, rson = B7.b7_satir_sinir(P["tarih"])

    # ---------------- mekanik denetim: Ç386 tablosunun her satırı makine çıktısında var mı; fazlalar açıklanıyor mu
    import iz_ara_cetvel as IA
    cs = IA.ia_sicrama_cs(P, IA.IA_SICRAMA_MOD)
    ref = pd.read_parquet(C1_HAM)[["j", "t", "g", "x", "acik"]]
    m0 = makine(sig, gec, AO, Hf, LA, nx_ust, rbas, rson, "UST", yeni=False)
    mm = m0.merge(ref.assign(ref=True), on=["j", "t", "g", "x", "acik"], how="outer", indicator=True)
    yalniz_ref = int((mm["_merge"] == "right_only").sum())
    faz = mm[mm["_merge"] == "left_only"]
    cg = (~faz["acik"].to_numpy(bool)) & (~gec[faz["x"].to_numpy(), faz["j"].to_numpy()])
    x3 = (cs[faz["x"].to_numpy(), faz["j"].to_numpy()] - cs[faz["t"].to_numpy(), faz["j"].to_numpy()]) > 0
    # tersinden: Ç386 tablosunda x3'lü ya da çıkışı geçersiz satır olmamalı
    rx3 = int(((cs[ref["x"].to_numpy(), ref["j"].to_numpy()] - cs[ref["t"].to_numpy(), ref["j"].to_numpy()]) > 0).sum())
    ayni = (yalniz_ref == 0) and (rx3 == 0)
    print("MEKANIK DENETIM: makine %d islem | C386 tablosu %d | tabloda olup makinede olmayan %d | fazla %d = cikis gecersiz %d + x3 %d + essiz (kalan) %d | tabloda x3'lu %d | gecti: %s" % (
        len(m0), len(ref), yalniz_ref, len(faz), int(cg.sum()), int((x3 & ~cg).sum()), int((~cg & ~x3).sum()), rx3, ayni))
    if not ayni:
        print("DURDU: makine C386 tablosunu uretmiyor"); return 2
    m1 = makine(sig, gec, AO, Hf, LA, nx_ust, rbas, rson, "UST", yeni=True)
    print("bilgi: ust bant + yeni temas sarti (makine icinde, suzgecsiz): %d islem (C394 temiz kumesi 108.775; o kume bayat islemleri sonradan ayikliyordu)" % len(m1))

    # ---------------- ay sonu satırları, grup bayrakları, üyelik matrisi
    M = pd.concat([pd.read_parquet(os.path.join(TG.T4, f))[TG.SUT] for f in ("satir_k1.parquet", "satir_k2_tam.parquet")], ignore_index=True)
    M["t"] = pd.to_datetime(M["t"]).astype("datetime64[ns]")
    M = M.sort_values(["t", "sembol"]).drop_duplicates(["sembol", "t"]).reset_index(drop=True)
    Mg = pd.concat([M, TG.gruplar(M)], axis=1)
    GR = ["KAPI", "KALITE", "TEMEL", "ISARETLI"]
    uye = {g: np.zeros((T, N), bool) for g in GR}
    mt = Mg["t"].to_numpy().astype("datetime64[D]")
    i0s = np.searchsorted(tar, mt, side="left"); i1s = np.searchsorted(tar, mt + np.timedelta64(36, "D"), side="left")
    mj = np.array([jmap.get(s, -1) for s in Mg["sembol"]])
    fl = {g: Mg[g].to_numpy(bool) for g in GR}
    for k in range(len(Mg)):                      # t artan sırada: sonraki satır öncekini ezer
        if mj[k] < 0:
            continue
        for g in GR:
            uye[g][i0s[k]:i1s[k], mj[k]] = fl[g][k]
    uye["TUM"] = ev

    def etiketle(d: pd.DataFrame) -> pd.DataFrame:
        d = d.sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
        d["sembol"] = sem[d["j"].to_numpy()]
        d["sinyal_gunu"] = pd.to_datetime(tar[d["t"].to_numpy()].astype(str))
        d["sg"] = d["sinyal_gunu"].astype("datetime64[ns]")
        d["sira0"] = np.arange(len(d))
        b = pd.merge_asof(d[["sira0", "sembol", "sg"]].sort_values("sg"), M.rename(columns={"t": "t_ay"}).assign(t=lambda x: x["t_ay"]).sort_values("t_ay"),
                          left_on="sg", right_on="t_ay", by="sembol", direction="backward", tolerance=pd.Timedelta(days=35))
        b = b.sort_values("sira0").reset_index(drop=True)
        assert (b["sira0"].to_numpy() == d["sira0"].to_numpy()).all()
        assert (b["t"].isna() | (b["t"] <= b["sg"])).all()
        G = TG.gruplar(b)
        for g in GR:
            d[g] = G[g].to_numpy()
        d["TUM"] = True
        d["yil"] = d["sinyal_gunu"].dt.year
        # satır bağlama sayımı (kural: bağlanan satır sayısı ve gecikme)
        gk = (b["sg"] - b["t"]).dt.days
        print("   baglanan ay sonu satiri: %d / %d | gecikme gun en az %s en cok %s" % (int(b["t"].notna().sum()), len(d), gk.min(), gk.max()))
        # üyelik matrisiyle tutarlılık
        tt = d["t"].to_numpy(); jj = d["j"].to_numpy()
        for g in GR:
            fark = int((uye[g][tt, jj] != d[g].to_numpy()).sum())
            if fark:
                print("   UYARI: uyelik matrisi ile islem etiketi farkli (%s): %d" % (g, fark))
        return d

    def islem_olcu(d: pd.DataFrame) -> pd.DataFrame:
        g = d["g"].to_numpy(); u = d["u"].to_numpy(); j = d["j"].to_numpy(); ac = d["acik"].to_numpy()
        dip = np.empty(len(d)); bugun = np.full(len(d), np.nan)
        for k in range(len(d)):
            e = son if ac[k] else int(u[k])
            dip[k] = np.nanmin(Lf[g[k]:e + 1, j[k]]) / AO[g[k], j[k]] - 1.0
            if ac[k]:
                bugun[k] = ACf[son, j[k]] / AO[g[k], j[k]] - 1.0
        d["dip"] = dip; d["bugun"] = bugun
        d["gun"] = np.where(ac, son - g, u - g)
        return d

    def ozet_islem(z: pd.DataFrame) -> dict:
        g = z["g"].to_numpy(); ac = z["acik"].to_numpy(); gun = z["gun"].to_numpy()
        o = dict(n=int(len(z)), acik=float(ac.mean() * 100), ortanca_gun=float(np.median(gun[~ac])) if (~ac).any() else np.nan,
                 dip30=float((z["dip"] <= -0.30).mean() * 100), dip50=float((z["dip"] <= -0.50).mean() * 100),
                 acik_bugun=float(np.nanmedian(z["bugun"])) * 100 if ac.any() else np.nan,
                 acik_gun=float(np.median(gun[ac])) if ac.any() else np.nan)
        for U in UFUK:
            m = g + U <= son
            o["u%d" % U] = float(((~ac[m]) & (gun[m] <= U)).mean() * 100) if m.any() else np.nan
        return o

    def kontrol(d: pd.DataFrame, grup: str, h: float) -> dict:
        rng = np.random.default_rng(KONTROL_TOHUM)
        z = d[d[grup] & (d["yil"] >= 2015) & (d["yil"] <= 2024)]
        ts = z["t"].to_numpy()
        sat = []
        aday_cache = {}
        for c in range(KONTROL_CEKIM):
            for t in ts:
                t = int(t)
                if t not in aday_cache:
                    aday_cache[t] = np.flatnonzero(uye[grup][t] & ev[t] & gec[t + 1] & ~sig[t] & np.isfinite(AO[t + 1]))
                a = aday_cache[t]
                if not len(a):
                    continue
                j = int(a[rng.integers(len(a))]); g = t + 1
                u, dol = hedef_cikis(Hf[:, j], gec[:, j], AO[:, j], g, h)
                e = son if u < 0 else u
                sat.append((j, t, g, u, u < 0, np.nanmin(Lf[g:e + 1, j]) / AO[g, j] - 1.0, (ACf[son, j] / AO[g, j] - 1.0) if u < 0 else np.nan, (son - g) if u < 0 else (u - g)))
        k = pd.DataFrame(sat, columns=["j", "t", "g", "u", "acik", "dip", "bugun", "gun"])
        return ozet_islem(k)

    out = {"islem": {}, "kontrol": {}, "para": {}, "mekanik": {"ayni": bool(ayni), "n": int(len(m0)), "yeni_temasli_ust": int(len(m1))}}
    eski = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "temel_genis_sonuc.json"), encoding="utf-8"))

    def bekle_dolar(grup, ys):
        b = eski["bekle"][grup]
        return 1000.0 * float(np.prod([(b[str(y)] if grup == "TUM" else b[str(y)]["dolar"]) / 1000.0 for y in ys]))

    def para(ad: str, d: pd.DataFrame, grup: str) -> None:
        z = d[d[grup]].sort_values(["g", "j"], kind="mergesort").reset_index(drop=True)
        g = z["g"].to_numpy(np.int64); x = z["x"].to_numpy(np.int64); j = z["j"].to_numpy(np.int64); ac = z["acik"].to_numpy(bool)
        r = np.where(ac, 0.0, z["r"].to_numpy(float))
        V = PA.PAVeri(g, x, j, r, ac, z["sembol"].to_numpy(), z["sinyal_gunu"].to_numpy("datetime64[ns]"), T, *PA.pa_yol_kur(g, x, j, ac, T, ACf, AO))
        S = [PA.pa_sira_rastgele(V, PA.PA_TOHUM_TABAN + k) for k in range(NT)]
        yil = {}
        for y in YILLAR:
            d0 = ix("%d-01-01" % y); d1 = ix("%d-12-31" % y, "right") - 1
            a = [PA.pa_sim(V, s, d0, d1, "V1") for s in S]
            tt = np.array([o["toplam_son"] for o in a])
            yil[y] = dict(ortanca=float(np.median(tt)), p5=float(np.percentile(tt, 5)), p95=float(np.percentile(tt, 95)), kapali=float(np.median([o["n_kapali"] for o in a])),
                          doluluk=float(np.mean([o["doluluk"] for o in a])), kar_payi=float(np.nanmean([o["kar_payi"] for o in a])))
        kz = np.array([yil[y]["ortanca"] - 1000 for y in YILLAR])
        sur = {}
        for kn, b0, ys in (("2015-24", "2015-01-02", YILLAR), ("2021-24", "2021-01-04", YILLAR[6:])):
            d1 = ix("2024-12-31", "right") - 1
            a = [PA.pa_sim(V, s, ix(b0), d1, "V1", denetim=True) for s in S]
            tt = np.array([o["toplam_son"] for o in a])
            nac = []; nes = []; kag = []; nak = []; nkap = []; dol = []
            for o in a:
                sec = o["_sec"]
                am = V.acik[sec] | (V.x[sec] > d1)
                sa = sec[am]
                nac.append(len(sa)); nes.append(int(((d1 - V.g[sa]) > 250).sum()))
                kag.append(float(np.mean(ACf[d1, V.j[sa]] / AO[V.g[sa], V.j[sa]] - 1.0)) if len(sa) else np.nan)
                nak.append(o["nakit_son"] + o["D"]); nkap.append(o["n_kapali"]); dol.append(o["doluluk"])
            sur[kn] = dict(ortanca=float(np.median(tt)), p5=float(np.percentile(tt, 5)), p95=float(np.percentile(tt, 95)), alti=float((tt < 1000).mean()),
                           dd=float(np.median([o["dd_yuzde"] for o in a])), bekle=bekle_dolar(grup, ys), acik_n=float(np.median(nac)), eski_n=float(np.median(nes)),
                           acik_kagit=float(np.nanmedian(kag)) * 100, nakit_depo=float(np.median(nak)), kapali=float(np.median(nkap)), doluluk=float(np.mean(dol)),
                           yuva=float(np.median([o["N"] for o in a])))
        out["para"][ad] = dict(yil=yil, surekli=sur, islem=int(len(z)), ort=float(kz.mean()), ort1520=float(kz[:6].mean()), ort2124=float(kz[6:].mean()))
        ek = eski["para"].get(grup + " KURA", {})
        print("\n== %s (%d islem; %d kura)" % (ad, len(z), NT))
        print("   her yil bastan, yil sonu $: " + " ".join("%d:%.0f" % (y, yil[y]["ortanca"]) for y in YILLAR))
        print("   ort k/z %+.0f (2015-20 %+.0f | 2021-24 %+.0f) | doluluk %.0f%% | yilda %.0f kapanan islem" % (kz.mean(), kz[:6].mean(), kz[6:].mean(),
              100 * np.mean([yil[y]["doluluk"] for y in YILLAR]), np.mean([yil[y]["kapali"] for y in YILLAR])))
        for kn in sur:
            s_ = sur[kn]
            eu = ek.get("surekli", {}).get(kn, {})
            print("   SUREN %s: %.0f [%.0f; %.0f] | 1000 alti %.0f%% | en derin dusus %.0f%% | AYNI GRUBU BEKLEMEK %.0f | UST BANTTA SATAN KURAL %s" % (
                kn, s_["ortanca"], s_["p5"], s_["p95"], s_["alti"] * 100, s_["dd"] * 100, s_["bekle"], ("%.0f [%.0f; %.0f]" % (eu["ortanca"], eu["p5"], eu["p95"])) if eu else "-"))
            print("        sonda: nakit+depo %.0f | acik pozisyon %.0f (yuva %.0f) | 250 gunden eski %.0f | acik pozisyonlarin kagit getirisi ort %+.0f%% | kapanan islem %.0f | doluluk %.0f%%" % (
                s_["nakit_depo"], s_["acik_n"], s_["yuva"], s_["eski_n"], s_["acik_kagit"], s_["kapali"], s_["doluluk"] * 100))

    # ---------------- kollar
    for h, gruplar_ in ((0.20, ["TUM", "KAPI", "KALITE", "TEMEL", "ISARETLI"]), (0.10, ["KAPI"]), (0.30, ["KAPI"])):
        ad_h = "H%d" % round(h * 100)
        print("\n################ +%%%d HEDEF" % round(h * 100))
        d = makine(sig, gec, AO, Hf, LA, nx_ust, rbas, rson, "H", h=h, yeni=True)
        e_ = np.where(d["acik"].to_numpy(bool), son, d["u"].to_numpy())
        x3h = (cs[e_, d["j"].to_numpy()] - cs[d["t"].to_numpy(), d["j"].to_numpy()]) > 0
        print("   makine %d islem | x3 (veri kuskusu) atilan %d (bunlarin %d'i kapanmis, getirisi ortanca %+.0f%%) | kalan %d | acik kalan %d (%.1f%%)" % (
            len(d), int(x3h.sum()), int((x3h & ~d["acik"].to_numpy(bool)).sum()), 100 * float(np.nanmedian(d["r"].to_numpy()[x3h])) if x3h.any() else 0.0,
            int((~x3h).sum()), int(d["acik"].to_numpy(bool)[~x3h].sum()), 100 * d["acik"].to_numpy(bool)[~x3h].mean()))
        d = d[~x3h].reset_index(drop=True)
        kp = d[~d["acik"]]["r"].to_numpy()
        print("   kapanan islemlerin getirisi: ortanca %+.1f%% | ortalama %+.1f%% | +%%%d'den fazla (acilis boslugu) %.1f%% | en buyuk %+.0f%%" % (
            100 * np.median(kp), 100 * kp.mean(), round(h * 100) + 10, 100 * (kp > h + 0.10).mean(), 100 * kp.max()))
        d = etiketle(d); d = islem_olcu(d)
        d.drop(columns=["sg", "sira0"]).to_parquet(os.path.join(GECICI, "islem_%s.parquet" % ad_h))
        dd = d[(d["yil"] >= 2015) & (d["yil"] <= 2024)]
        print("   ISLEM DUZEYI (giris 2015-24) | n | hedefe 20 / 60 / 120 / 250 gunde varan %% | acik kalan %% | ortanca gun | yolda <=-30%% / <=-50%% | acik kalanin bugunku kagit getirisi ortanca | acik kalanin yasi (gun)")
        for g in gruplar_:
            for don, m in (("2015-24", dd["yil"] >= 2015), ("2015-20", dd["yil"] <= 2020), ("2021-24", dd["yil"] >= 2021)):
                z = dd[m & dd[g]]
                if len(z) < 20:
                    continue
                o = ozet_islem(z); out["islem"]["%s|%s|%s" % (ad_h, g, don)] = o
                print("   %-9s %s %6d | %5.1f %5.1f %5.1f %5.1f | %4.1f | %4.0f | %5.1f %5.1f | %+6.1f | %5.0f" % (
                    g, don, o["n"], o["u20"], o["u60"], o["u120"], o["u250"], o["acik"], o["ortanca_gun"], o["dip30"], o["dip50"], o["acik_bugun"], o["acik_gun"]))
            if h == 0.20 and g in ("TUM", "KAPI", "KALITE"):
                o = kontrol(d, g, h); out["kontrol"]["%s|%s" % (ad_h, g)] = o
                print("   %-9s RASTGELE GIRIS, AYNI CIKIS (2015-24) %6d | %5.1f %5.1f %5.1f %5.1f | %4.1f | %4.0f | %5.1f %5.1f | %+6.1f | %5.0f" % (
                    g, o["n"], o["u20"], o["u60"], o["u120"], o["u250"], o["acik"], o["ortanca_gun"], o["dip30"], o["dip50"], o["acik_bugun"], o["acik_gun"]))
        for g in gruplar_:
            para("%s %s" % (ad_h, g), d, g)
        if h == 0.20:
            ds = d.copy(); ds["r"] = np.where(ds["acik"], np.nan, h)
            para("H20 KAPI (duyarlilik: dolum tam hedeften, bosluk primi yok)", ds, "KAPI")
        # Cemal'in hisseleri (bilgi)
        if h == 0.20:
            for s in ("DGXX", "COLL", "JBS"):
                zs = d[d["sembol"] == s].sort_values("g")
                print("\n%s +%%20 hedef islemleri (panel; likit evren sartiyla): %d" % (s, len(zs)))
                for _, r_ in zs.iterrows():
                    print("   sinyal %s | al %s %.3f | %s | %s | %d gun | yolda en derin %+.0f%%" % (
                        str(r_["sinyal_gunu"])[:10], str(tar[int(r_["g"])]), AO[int(r_["g"]), int(r_["j"])],
                        ("ACIK, bugun %+.1f%%" % (100 * r_["bugun"])) if r_["acik"] else ("sat %s %+.1f%%" % (str(tar[int(r_["u"])]), 100 * r_["r"])),
                        "KAPI" if r_["KAPI"] else ("ISARETLI" if r_["ISARETLI"] else "grup yok"), int(r_["gun"]), 100 * r_["dip"]))
    with open(CIKTI, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    print("\nyazildi:", CIKTI)
    return 0


if __name__ == "__main__":
    sys.exit(main())
