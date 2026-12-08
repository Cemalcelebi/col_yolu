# -*- coding: utf-8 -*-
"""IZ ARAMA DEVRI 6 / EK14: DUSMUS HISSEDE BILANCO GUNU BUYUK HAREKET - YON MU, HAREKET MI, BILANCO ACIKLAYAN SIRKET OLMAK MI?

Tanimlar: IZ_ARA_EK14_YONSUZ_BILANCO_HAREKETI_ON_KAYIT_2026-12-08.md. Uygulama ayrintilari: IZ_ARA_G_KONTROL.md.
Altyapi (T, TG, DUSMUS, U1, r60, kova, EŞ D2) iz_ara_a4_denetim.py'den ice aktarilir (DEGISTIRILMEZ).
Komutlar: test | olay | kapi | plasebo | kos | ileri
Satirlar: IA_SCR/g/
"""
import sys, os, json, time, importlib.util, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings('ignore')

if any(k.startswith('g_') for k in list(globals().keys())):
    raise SystemExit('CAKISMA KAPISI: g_ onekli ad zaten bellekte')

g_DIR = os.path.dirname(os.path.abspath(__file__))
g_REPO = os.path.abspath(os.path.join(g_DIR, '..', '..'))
sys.path.insert(0, g_REPO)
import IZ_KARNE  # noqa: E402
_sp = importlib.util.spec_from_file_location('iz_ara_a4_denetim', os.path.join(g_DIR, 'iz_ara_a4_denetim.py'))
D4 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(D4)

g_IA = D4.d4_IA
g_OUT = os.path.join(g_IA, 'g'); os.makedirs(g_OUT, exist_ok=True)
g_KONTROL = os.path.join(g_DIR, 'IZ_ARA_G_KONTROL.md')
g_SEED = 20261208
g_TANIMLAR = ['A4', 'G2', 'G1', 'G3']


def g_log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def g_kapi():
    IZ_KARNE.ik_kontrol_kapisi(g_KONTROL)


# ===================================================================== VERI
def g_yukle():
    cal, syms, z = D4.d4_yukle()
    ev = D4.d4_olaylar(cal, syms, z)
    TG, DUS, M202 = z['TG'], z['DUS'], ev['M202']
    tg = np.nan_to_num(TG, nan=0.0); ok = np.isfinite(TG)
    ev['G_A4'] = M202 & DUS & ok & (tg >= 0.10)
    ev['G_G2'] = M202 & DUS & ok & (tg <= -0.10)
    ev['G_G1'] = M202 & DUS & ok & (np.abs(tg) >= 0.10)
    ev['G_G3'] = M202 & DUS & ok & (np.abs(tg) < 0.05)
    kes = int(z['kes'])
    D = len(cal)
    IKZ = ev['G_G3'] & z['U1'] & np.isfinite(z['R60'])
    satir = np.arange(D)[:, None]
    ev['IKZ_ileri'] = IKZ
    ev['IKZ_gecmis'] = IKZ & (satir + 60 <= kes)
    # son 100 gunde 2.02
    c = np.cumsum(M202.astype(np.int32), axis=0)
    p = np.vstack([np.zeros((100, c.shape[1])), c[:-100]])
    ev['H202_100'] = (c - p) > 0
    return cal, syms, z, ev


# ===================================================================== ES D3
def g_d3_havuz(IKZ, R, q5, t, i, q):
    """Olay (t, i, OYN beste biri q) icin D3 ikiz r60 dizisi ve basamak (0: +-10, 1: +-20, 2: +-20 OYN'suz, -1 yok)."""
    D = IKZ.shape[0]
    for lev, (w, oyn) in enumerate([(10, True), (20, True), (20, False)]):
        a, b = max(0, t - w), min(D, t + w + 1)
        m = IKZ[a:b].copy()
        m[:, i] = False
        if oyn:
            m &= (q5[a:b] == q)
        if m.sum() >= 10:
            return R[a:b][m], lev
    return np.array([]), -1


def g_sira(x, v):
    return ((v < x).sum() + 0.5 * (v == x).sum()) / len(v) - 0.5


# ===================================================================== TEST (sentetik)
def g_cmd_test():
    rng = np.random.default_rng(1)
    D, N = 80, 60
    R = np.full((D, N), np.nan); IKZ = np.zeros((D, N), bool); q5 = np.zeros((D, N), np.int8)
    sonuc = {}
    # 1) +-10 gunde 10 ikiz, degerleri 0,00 .. 0,09; olay 0,055 -> FARK = 0,055 - 0,045 = 0,010; SIRA = 6/10 - 0,5 = 0,10
    t, i = 40, 0
    for k in range(10):
        IKZ[t - 5 + k, k + 1] = True; R[t - 5 + k, k + 1] = k / 100
    R[t, i] = 0.055
    v, lev = g_d3_havuz(IKZ, R, q5, t, i, 0)
    sonuc['1_fark'] = (round(R[t, i] - v.mean(), 12), 0.010, lev, 0)
    sonuc['1_sira'] = (round(g_sira(R[t, i], v), 12), 0.10)
    # 2) kendi hissesi haric: olayin kendi hissesine ikiz eklenir -> sonuc degismez
    IKZ[t + 3, i] = True; R[t + 3, i] = 5.0
    v2, _ = g_d3_havuz(IKZ, R, q5, t, i, 0)
    sonuc['2_kendi_haric'] = (len(v2), 10)
    IKZ[t + 3, i] = False
    # 3) +-10'da 5 ikiz -> +-20'ye gecis
    IKZ[:] = False
    for k in range(5):
        IKZ[t - 2 + k, k + 1] = True
    for k in range(5):
        IKZ[t + 15, k + 10] = True; R[t + 15, k + 10] = 0.0
    v3, lev3 = g_d3_havuz(IKZ, R, q5, t, i, 0)
    sonuc['3_basamak'] = (lev3, 1, len(v3), 10)
    # 4) farkli OYN -> OYN duser
    q5[:] = 1
    v4, lev4 = g_d3_havuz(IKZ, R, q5, t, i, 0)
    sonuc['4_oyn_duser'] = (lev4, 2)
    # 5) gomulu etki / etkisiz seri: 400 olay, her biri 30 ikiz N(0, 0,2); olay = rastgele ikiz + etki
    for etki in (0.0, 0.05):
        f, s = [], []
        for e in range(400):
            v = rng.normal(0, 0.2, 31)
            x = v[0] + etki
            f.append(x - v[1:].mean()); s.append(g_sira(x, v[1:]))
        sonuc[f'5_etki_{etki}'] = (round(float(np.mean(f)), 4), etki, round(float(np.mean(s)), 4),
                                   'beklenen SIRA ~ ' + ('0' if etki == 0 else '+0,070 (x - v ~ N(0,05; 0,2 x kok2) -> Phi(0,177) - 0,5)'))
    # 6) |TG| = 0,05 tam: G3 disi (< 0,05)
    sonuc['6_sinir'] = (bool(abs(0.05) < 0.05), False)
    ok = (abs(sonuc['1_fark'][0] - 0.010) < 1e-12 and sonuc['1_fark'][2] == 0 and abs(sonuc['1_sira'][0] - 0.10) < 1e-12
          and sonuc['2_kendi_haric'][0] == 10 and sonuc['3_basamak'][0] == 1 and sonuc['3_basamak'][2] == 10
          and sonuc['4_oyn_duser'][0] == 2 and abs(sonuc['5_etki_0.0'][0]) < 0.02 and abs(sonuc['5_etki_0.05'][0] - 0.05) < 0.02
          and abs(sonuc['5_etki_0.05'][2] - 0.070) < 0.02 and abs(sonuc['5_etki_0.0'][2]) < 0.03)
    sonuc['GECTI'] = bool(ok)
    json.dump(sonuc, open(os.path.join(g_OUT, 'test.json'), 'w'), indent=1, default=str)
    g_log('test', 'GECTI' if ok else 'KALDI', sonuc)
    if not ok:
        raise SystemExit(1)


# ===================================================================== OLAY TABLOSU
def g_olay_satirlari(cal, syms, z, ev, tanim, gecmis=True):
    M = ev['G_' + tanim]
    if gecmis:
        df, say = D4.d4_kur_olaylar(cal, syms, z, ev, M, 'U1', (pd.Timestamp('2013-01-01'), D4.d4_GIRIS_SON), None)
        IKZ = ev['IKZ_gecmis']
    else:
        df, say = D4.d4_kur_olaylar(cal, syms, z, ev, M, 'U1', None, (D4.d4_ILERI_T0, D4.d4_ILERI_T1))
        IKZ = ev['IKZ_ileri']
    R, q5 = z['R60'], z['q5']
    rows = []
    havuz = []
    for t, j in zip(df.row.values, df.col.values):
        v, lev = g_d3_havuz(IKZ, R, q5, t, j, q5[t, j])
        havuz.append(v)
        rows.append((t, j, lev, len(v)))
    o = pd.DataFrame(rows, columns=['row', 'col', 'd3_basamak', 'es_d3_n'])
    o['T'] = cal[o.row.values]; o['giris'] = cal[o.row.values + 1]
    o['hucre'] = o.giris.dt.year.apply(D4.d4_hucre)
    o['sembol'] = [syms[j] for j in o.col.values]
    return o, havuz, say


def g_cmd_olay():
    g_kapi()
    cal, syms, z, ev = g_yukle()
    tab = {}; kim = []
    for tn in g_TANIMLAR:
        o, hv, say = g_olay_satirlari(cal, syms, z, ev, tn)
        tab[tn] = {'sayim': say, 'n_r60': int(len(o)), 'hucre': o.hucre.value_counts().sort_index().to_dict(),
                   'd3_olculemeyen': int((o.d3_basamak < 0).sum()), 'd3_basamak': o.d3_basamak.value_counts().sort_index().to_dict(),
                   'es_d3_n_ortanca': float(o.es_d3_n[o.d3_basamak >= 0].median())}
        for s, T in zip(o.sembol, o['T']):
            kim.append((tn, s, T.strftime('%Y-%m-%d')))
        g_log(tn, tab[tn])
    pd.DataFrame(kim, columns=['tanim', 'sembol', 'T']).to_csv(os.path.join(g_OUT, 'olay_kimlik.csv'), index=False)
    json.dump(tab, open(os.path.join(g_OUT, 'olay_tablosu.json'), 'w'), indent=1, default=int)


# ===================================================================== BILINEN CEVAP KAPISI
def g_cmd_kapi():
    g_kapi()
    cal, syms, z, ev = g_yukle()
    out = {}
    for tn, hedef, hn in [('A4', 0.0325, 2997), ('G2', 0.0317, 3073)]:
        res = D4.d4_olc_tanim(cal, syms, z, ev, tn, ev['G_' + tn], ev['G_' + tn], fark_b=False, sira=False)
        o = res['satir']
        f = float(o.fark_d2.mean())
        out[tn] = {'n': int(len(o)), 'fark_d2': f, 'hedef': hedef, 'hedef_n': hn,
                   'tuttu': bool(len(o) == hn and round(f * 100, 2) == round(hedef * 100, 2))}
    out['GECTI'] = all(v['tuttu'] for v in out.values() if isinstance(v, dict))
    json.dump(out, open(os.path.join(g_OUT, 'kapi.json'), 'w'), indent=1)
    g_log('bilinen cevap kapisi', out)
    if not out['GECTI']:
        raise SystemExit(1)


# ===================================================================== KESME (300 olay + ikiz)
def g_cmd_kesme():
    g_kapi()
    cal, syms, z, ev = g_yukle()
    d = np.load(os.path.join(D4.d4_OUT, 'ham.npz'))
    H = {k: d[k].copy() for k in ['H', 'L', 'C', 'AC', 'V']}
    for k in ['H', 'L', 'C', 'AC']:
        H[k][~(H[k] > 0)] = np.nan
    s = pd.read_parquet(os.path.join(g_IA, 'veri', 'sec_bildirim.parquet'))
    s = s[(s.form == '8-K') & s.kabul_ny.notna()]
    s = s[s['items'].fillna('').str.split(',').apply(lambda y: '2.02' in [w.strip() for w in y])]
    rng = np.random.default_rng(300)
    ornek = []
    for tn in ['A4', 'G2', 'G3']:
        o, hv, _ = g_olay_satirlari(cal, syms, z, ev, tn)
        ornek.append(o.assign(tanim=tn))
    o = pd.concat(ornek).reset_index(drop=True)
    sec = o.iloc[rng.choice(len(o), 300, replace=False)]
    cache = {}

    def nokta(t):
        if t in cache:
            return cache[t]
        ac = H['AC'][:t + 1]; c = H['C'][:t + 1]; v = H['V'][:t + 1]
        va = (v > 0) & (H['H'][:t + 1] > H['L'][:t + 1])
        acf = pd.DataFrame(ac[-320:]).ffill().values
        ret = acf[1:] / acf[:-1] - 1
        dv = np.where(va[-20:], c[-20:] * v[-20:], np.nan)
        dv20 = np.where(np.isfinite(dv).sum(0) >= 15, np.nanmedian(dv, axis=0), np.nan)
        rr = ret[-60:]
        oyn = np.where(np.isfinite(rr).sum(0) >= 40, np.nanstd(rr, axis=0, ddof=1), np.nan)
        mom = acf[-1] / acf[-61] - 1
        u1 = np.isfinite(ac[-1]) & (dv20 >= 2e5) & (va.sum(0) >= 120) & np.isfinite(oyn) & np.isfinite(mom)
        q = pd.Series(oyn[u1]).rank(pct=True).values
        q5 = np.full(len(u1), -1); q5[u1] = np.clip(np.ceil(q * 5) - 1, 0, 4)
        tg = ret[-1] - np.nanmedian(ret[-1][u1])
        dus = acf[-2] <= 0.6 * np.nanmax(acf[-251:-1], axis=0)
        cache[t] = (u1, q5, tg, dus)
        if len(cache) > 50:
            cache.pop(next(iter(cache)))
        return cache[t]

    def m202(t, j):
        ss = s[s.sembol == syms[j]]
        k = D4.d4_karar_satiri(pd.DatetimeIndex(cal[:t + 1]), ss.kabul_ny)
        return bool((k == t).any())

    fark = {'olay_tanim': 0, 'olay_q5': 0, 'ikiz_uyelik': 0, 'ikiz_q5': 0}
    nik = 0
    IKZ = ev['IKZ_gecmis']; q5f = z['q5']
    for _, x in sec.iterrows():
        t, j = int(x.row), int(x.col)
        u1, q5, tg, dus = nokta(t)
        tgj = tg[j]
        ok = {'A4': tgj >= 0.10, 'G2': tgj <= -0.10, 'G3': abs(tgj) < 0.05}[x.tanim] and dus[j] and u1[j] and m202(t, j)
        fark['olay_tanim'] += int(not ok)
        fark['olay_q5'] += int(q5[j] != q5f[t, j])
        # ikiz: getiri oncesi uyelik (2.02, DUSMUS, |TG|<0,05, U1, OYN besi) ikiz gununde kesilerek
        a, b = max(0, t - 10), t + 11
        rr_, cc_ = np.nonzero(IKZ[a:b])
        if len(rr_):
            for k in rng.choice(len(rr_), min(2, len(rr_)), replace=False):
                si, sj = rr_[k] + a, cc_[k]
                u1s, q5s, tgs, duss = nokta(si)
                uy = u1s[sj] and duss[sj] and abs(tgs[sj]) < 0.05 and m202(si, sj)
                fark['ikiz_uyelik'] += int(not uy); fark['ikiz_q5'] += int(q5s[sj] != q5f[si, sj]); nik += 1
    out = {'olay': 300, 'ikiz': nik, 'fark': fark}
    json.dump(out, open(os.path.join(g_OUT, 'kesme.json'), 'w'), indent=1, default=int)
    g_log('kesme', out)


# ===================================================================== OLCUM YARDIMCILARI
def g_pl1(havuz, ay, reps, rng, etki=0.0, sira=False):
    """Sahte olay = havuzdan rastgele ikiz (+etki); esleri kalan ikizler. Donus: (ort, alt, ust) listesi."""
    out = []
    for rep in range(reps):
        f = np.empty(len(havuz))
        for e, v in enumerate(havuz):
            k = rng.integers(len(v))
            x = v[k] + etki
            rest = np.delete(v, k)
            f[e] = g_sira(x, rest) if sira else x - rest.mean()
        b = D4.d4_boot(f, ay, B=1000, seed=rep + 11)
        out.append((b['ort'], b['alt'], b['ust']))
    return np.array(out, float)


def g_portfoy(o, rng_seed, r_degis=None):
    """10 yuvali portfoy; o: giris satiri 'grow', 'r'. r_degis: alinan olay indeksine yeni r veren fonksiyon."""
    rng = np.random.default_rng(rng_seed)
    gr = o.row.values + 1
    sira = np.lexsort((rng.random(len(o)), gr))
    bos = np.zeros(10, int); deger = np.ones(10)
    alinan = []
    for k in sira:
        g = gr[k]
        y = np.nonzero(bos <= g)[0]
        if len(y) == 0:
            continue
        y = y[0]
        r = o.r60.values[k] if r_degis is None else r_degis(k)
        deger[y] *= (1 + r); bos[y] = g + 60
        alinan.append(k)
    return deger.mean() - 1, alinan


def g_olc(cal, syms, z, ev, tn, gecmis=True, rng=None, pl1=200, tam=True):
    R = z['R60']
    o, havuz, say = g_olay_satirlari(cal, syms, z, ev, tn, gecmis)
    o['r60'] = R[o.row.values, o.col.values]
    o['tg'] = z['TG'][o.row.values, o.col.values]
    o['dv20'] = z['DV20'][o.row.values, o.col.values]
    o['es_d3_ort'] = [v.mean() if len(v) else np.nan for v in havuz]
    o['fark_d3'] = o.r60 - o.es_d3_ort
    o['sira_d3'] = [g_sira(x, v) if len(v) else np.nan for x, v in zip(o.r60, havuz)]
    o['ay'] = o.giris.dt.strftime('%Y-%m')
    # D2 ve D4 (denetim altyapisi; bilinen cevap kapisindan gecti)
    kw = dict(giris_aralik=(pd.Timestamp('2013-01-01'), D4.d4_GIRIS_SON)) if gecmis else dict(giris_aralik=None, T_aralik=(D4.d4_ILERI_T0, D4.d4_ILERI_T1))
    M = ev['G_' + tn]
    r2 = D4.d4_olc_tanim(cal, syms, z, ev, tn, M, M, fark_b=False, sira=True, **kw)['satir']
    r4 = D4.d4_olc_tanim(cal, syms, z, ev, tn, M, M, fark_b=False, sira=False, d2pool_extra=ev['H202_100'], **kw)['satir']
    o = o.merge(r2[['row', 'col', 'es2', 'fark_d2', 'sira_d2']].rename(columns={'es2': 'es_d2_ort'}), on=['row', 'col'], how='left')
    o = o.merge(r4[['row', 'col', 'fark_d2']].rename(columns={'fark_d2': 'fark_d4'}), on=['row', 'col'], how='left')
    if gecmis:
        # dusus derinligi (T-1 kapanisi / 250 gunluk tepe)
        acf = z['ACf']
        dep = []
        for t, j in zip(o.row.values, o.col.values):
            dep.append(acf[t - 1, j] / np.nanmax(acf[max(0, t - 250):t, j]))
        o['derinlik'] = dep
        # 250 gun: ikiye katladi / yariya indi, +%10 once
        kes = int(z['kes'])
        AO = z['AO']
        u250, d250, ilk10 = [], [], []
        for t, j in zip(o.row.values, o.col.values):
            u, d_, h = g_yol(acf, AO, t, j, kes)
            u250.append(u); d250.append(d_); ilk10.append(h)
        o['u250'] = u250; o['d250'] = d250; o['ilk10'] = ilk10
    olc = o[o.d3_basamak >= 0].reset_index(drop=True)
    hv = [havuz[k] for k in np.nonzero((o.d3_basamak >= 0).values)[0]]
    return o, olc, hv, say


def g_yol(acf, AO, t, j, kes):
    g = t + 1
    gir = AO[g, j]
    if not np.isfinite(gir):
        return np.nan, np.nan, np.nan
    h = np.nan
    if g + 59 <= kes:
        p = acf[g:g + 60, j] / gir - 1
        up = np.nonzero(p >= 0.10)[0]; dn = np.nonzero(p <= -0.10)[0]
        a = up[0] if len(up) else 999; b = dn[0] if len(dn) else 999
        h = float(a < b) if (a < 999 or b < 999) else 0.0
    if g + 249 > kes:
        return np.nan, np.nan, h
    p = acf[g:g + 250, j] / gir
    return float(np.nanmax(p) >= 2), float(np.nanmin(p) <= 0.5), h


def g_yol_ikiz(acf, AO, IKZ, R, q5, kes, o):
    """EŞ D3 olasilik paylari: olay basina ikiz ortalamasi."""
    U, Dd, Hh = [], [], []
    for t, j in zip(o.row.values, o.col.values):
        D = IKZ.shape[0]
        sel = None
        for w, oyn in [(10, True), (20, True), (20, False)]:
            a, b = max(0, t - w), min(D, t + w + 1)
            m = IKZ[a:b].copy(); m[:, j] = False
            if oyn:
                m &= (q5[a:b] == q5[t, j])
            if m.sum() >= 10:
                sel = (a, m); break
        if sel is None:
            U.append(np.nan); Dd.append(np.nan); Hh.append(np.nan); continue
        a, m = sel
        rr, cc = np.nonzero(m)
        vals = np.array([g_yol(acf, AO, r + a, c, kes) for r, c in zip(rr, cc)], float)
        U.append(np.nanmean(vals[:, 0]) if np.isfinite(vals[:, 0]).any() else np.nan)
        Dd.append(np.nanmean(vals[:, 1]) if np.isfinite(vals[:, 1]).any() else np.nan)
        Hh.append(np.nanmean(vals[:, 2]) if np.isfinite(vals[:, 2]).any() else np.nan)
    return np.array(U), np.array(Dd), np.array(Hh)


def g_hucreler(o, k):
    return {h: D4.d4_boot(g[k].values, g.ay.values) for h, g in o.groupby('hucre')}


def g_karar(R):
    a = R['fark_d3']['alt'] > 0 and R['fark_d3']['ort'] > 0
    b = not any(v['n'] >= 30 and v['ust'] is not None and v['ust'] < 0 for v in R['hucre_fark_d3'].values())
    c = R['pl1_d3']['temiz']
    e = (R['sira_d3']['ort'] > 0 and R['sira_d3']['alt'] > 0 and R['kirpilmis']['ort'] > 0 and R['kirpilmis']['alt'] > 0
         and R['ilk10_haric']['ort'] > 0)
    f = R['r60_medyan'] > 0 and R['maliyet_1']['alt'] > 0 and R['portfoy']['sart']
    s = {'a': bool(a), 'b': bool(b), 'c': bool(c), 'e': bool(e), 'f': bool(f)}
    if not a:
        et = 'TUTMADI' if R['fark_d3']['ust'] < 0.03 else 'ÖLÇÜLEMEDİ'
    elif not b:
        et = 'TUTMADI (ters hücre)'
    elif not (c and e):
        et = 'ETKİ VAR, ŞARTLI (kalan: ' + ', '.join(k for k in 'ce' if not s[k]) + ')'
    elif not f:
        et = 'ETKİ VAR, KULLANILABİLİR DEĞİL'
    else:
        et = 'ABD-ADAY (seçim sonrası)'
    return s, et


def g_ozet(o, olc, hv, say, rng, pl1=True, portfoy=True):
    R = {'sayim': say, 'n_r60': int(len(o)), 'n': int(len(olc)), 'd3_olculemeyen': int((o.d3_basamak < 0).sum()),
         'd3_basamak': {int(k): int(v) for k, v in o.d3_basamak.value_counts().items()},
         'es_d3_n_ortanca': float(olc.es_d3_n.median()) if len(olc) else None,
         'hucre_n': olc.hucre.value_counts().sort_index().to_dict()}
    if len(olc) < 2:
        return R
    for k in ['fark_d3', 'sira_d3', 'fark_d2', 'sira_d2', 'fark_d4']:
        R[k] = D4.d4_boot(olc[k].values, olc.ay.values)
    R['hucre_fark_d3'] = g_hucreler(olc, 'fark_d3'); R['hucre_sira_d3'] = g_hucreler(olc, 'sira_d3')
    R['hucre_fark_d2'] = g_hucreler(olc, 'fark_d2')
    v = olc.fark_d3.values
    lo, hi = np.nanpercentile(v, [1, 99]); mm = (v >= lo) & (v <= hi)
    R['kirpilmis'] = D4.d4_boot(v[mm], olc.ay.values[mm])
    top = np.argsort(-v)[:10]; mm = np.ones(len(v), bool); mm[top] = False
    R['ilk10_haric'] = D4.d4_boot(v[mm], olc.ay.values[mm])
    R['maliyet_1'] = D4.d4_boot(v - 0.01, olc.ay.values)
    R['maliyet_2'] = D4.d4_boot(v - 0.02, olc.ay.values)
    R['r60_medyan'] = float(olc.r60.median())
    R['mutlak'] = {'olay_ort': float(olc.r60.mean()), 'olay_ortanca': float(olc.r60.median()), 'olay_arti': float((olc.r60 > 0).mean()),
                   'd3_ort': float(np.mean([x.mean() for x in hv])), 'd3_ortanca': float(np.median(np.concatenate(hv))),
                   'd3_arti': float(np.mean([(x > 0).mean() for x in hv])),
                   'd2_ort': float(olc.es_d2_ort.mean())}
    if pl1:
        a = g_pl1(hv, olc.ay.values, 200, rng)
        R['pl1_d3'] = {'tekrar': 200, 'yanlilik_puan': float(np.mean(a[:, 0]) * 100), 'alt_gt0_pay': float(np.mean(a[:, 1] > 0)),
                       'ust_lt0_pay': float(np.mean(a[:, 2] < 0)),
                       'temiz': bool(abs(np.mean(a[:, 0]) * 100) <= 0.5 and np.mean(a[:, 1] > 0) <= 0.10)}
    if portfoy:
        gercek, alinan = g_portfoy(olc, g_SEED)
        rng2 = np.random.default_rng(g_SEED + 1)
        taban = []
        for rep in range(200):
            ch = {k: rng2.choice(hv[k]) for k in alinan}
            taban.append(g_portfoy(olc, g_SEED, r_degis=lambda k: ch[k])[0])
        kar = [g_portfoy(olc, g_SEED + 100 + rep)[0] for rep in range(200)]
        R['portfoy'] = {'gercek': float(gercek), 'alinan': len(alinan), 'taban_p90': float(np.percentile(taban, 90)),
                        'taban_ort': float(np.mean(taban)), 'gercek_taban_payi': float(np.mean(np.array(taban) < gercek)),
                        'sart': bool(gercek > np.percentile(taban, 90)),
                        'karistirma_p5': float(np.percentile(kar, 5)), 'karistirma_p95': float(np.percentile(kar, 95))}
    return R


# ===================================================================== PLASEBO + KALIBRASYON
def g_cmd_plasebo():
    g_kapi()
    cal, syms, z, ev = g_yukle()
    rng = np.random.default_rng(g_SEED)
    out = {}
    for tn in ['A4', 'G2', 'G1']:
        o, havuz, say = g_olay_satirlari(cal, syms, z, ev, tn)
        ay = o.giris.dt.strftime('%Y-%m').values
        ok = (o.d3_basamak >= 0).values
        hv = [havuz[k] for k in np.nonzero(ok)[0]]; ay = ay[ok]
        R = {}
        a = g_pl1(hv, ay, 200, rng)
        R['pl1_d3'] = {'yanlilik_puan': float(a[:, 0].mean() * 100), 'alt_gt0_pay': float((a[:, 1] > 0).mean()),
                       'temiz': bool(abs(a[:, 0].mean() * 100) <= 0.5 and (a[:, 1] > 0).mean() <= 0.10)}
        for etki in (0.0, 0.03, 0.05):
            a = g_pl1(hv, ay, 200, rng, etki=etki)
            s = g_pl1(hv, ay, 200, rng, etki=etki, sira=True)
            R[f'kal_{etki}'] = {'fark_d3_yakalama': float((a[:, 1] > 0).mean()), 'fark_d3_ort': float(a[:, 0].mean()),
                                'sira_d3_yakalama': float((s[:, 1] > 0).mean()), 'sira_d3_ort': float(s[:, 0].mean())}
        out[tn] = R
        g_log('plasebo', tn, R)
    json.dump(out, open(os.path.join(g_OUT, 'plasebo.json'), 'w'), indent=1)


# ===================================================================== KOS (bir kez)
def g_cmd_kos():
    g_kapi()
    for f in ['test.json', 'kapi.json', 'plasebo.json', 'olay_tablosu.json']:
        if not os.path.exists(os.path.join(g_OUT, f)):
            raise SystemExit(f'sira: once {f}')
    if not json.load(open(os.path.join(g_OUT, 'kapi.json')))['GECTI']:
        raise SystemExit('bilinen cevap kapisi kapali')
    if os.path.exists(os.path.join(g_OUT, 'kos_yapildi.txt')):
        raise SystemExit('kos bir kez yapilir')
    open(os.path.join(g_OUT, 'kos_yapildi.txt'), 'w').write(time.strftime('%Y-%m-%d %H:%M:%S'))
    cal, syms, z, ev = g_yukle()
    rng = np.random.default_rng(g_SEED)
    S = {'surum': 'iz_ara_g 1.0 (2026-12-08; EK14)', 'tanim': {}}
    acf, AO, kes = z['ACf'], z['AO'], int(z['kes'])
    for tn in g_TANIMLAR:
        g_log('kos', tn)
        o, olc, hv, say = g_olc(cal, syms, z, ev, tn, True, rng)
        birincil = tn != 'G3'
        R = g_ozet(o, olc, hv, say, rng, pl1=birincil, portfoy=birincil)
        if birincil:
            R['sart'], R['etiket'] = g_karar(R)
        # olasilik tablosu (olay / EŞ D3)
        U, Dd, Hh = g_yol_ikiz(acf, AO, ev['IKZ_gecmis'], z['R60'], z['q5'], kes, olc)
        olc['es_u250'] = U; olc['es_d250'] = Dd; olc['es_ilk10'] = Hh
        m = np.isfinite(olc.u250.values) & np.isfinite(U)
        R['olasilik250'] = {'n': int(m.sum()), 'ikiye_olay': float(olc.u250.values[m].mean()), 'ikiye_es': float(U[m].mean()),
                            'yariya_olay': float(olc.d250.values[m].mean()), 'yariya_es': float(Dd[m].mean())}
        R['olasilik250']['kat_ikiye'] = R['olasilik250']['ikiye_olay'] / R['olasilik250']['ikiye_es']
        R['olasilik250']['kat_yariya'] = R['olasilik250']['yariya_olay'] / R['olasilik250']['yariya_es']
        m2 = np.isfinite(olc.ilk10.values) & np.isfinite(Hh)
        R['olasilik250']['ilk10_once_olay'] = float(olc.ilk10.values[m2].mean()); R['olasilik250']['ilk10_once_es'] = float(Hh[m2].mean())
        R['olasilik250']['r60_ort_olay'] = float(olc.r60.mean()); R['olasilik250']['r60_ortanca_olay'] = float(olc.r60.median())
        R['olasilik250']['r60_ort_es'] = R['mutlak']['d3_ort']; R['olasilik250']['r60_ortanca_es'] = R['mutlak']['d3_ortanca']
        # bilgi: doz, derinlik, islem degeri
        dz = {}
        atg = olc.tg.abs()
        for ad, mm in [('10-15', (atg >= .10) & (atg < .15)), ('15-25', (atg >= .15) & (atg < .25)), ('>=25', atg >= .25)]:
            for yn, ym in [('yukari', olc.tg > 0), ('asagi', olc.tg < 0)]:
                k = (mm & ym).values
                if k.sum():
                    dz[f'{yn}_{ad}'] = D4.d4_boot(olc.fark_d3.values[k], olc.ay.values[k])
        for ad, k in [('0,60-0,45', (olc.derinlik > .45).values), ('<0,45', (olc.derinlik <= .45).values)]:
            dz['derinlik_' + ad] = D4.d4_boot(olc.fark_d3.values[k], olc.ay.values[k])
        for ad, lo, hi in [('<1M', 0, 1e6), ('1-5M', 1e6, 5e6), ('>=5M', 5e6, np.inf)]:
            k = ((olc.dv20 >= lo) & (olc.dv20 < hi)).values
            dz['dv20_' + ad] = {kk: D4.d4_boot(olc[kk].values[k], olc.ay.values[k]) for kk in ['fark_d3', 'sira_d3']}
        R['bilgi'] = dz
        S['tanim'][tn] = R
        cols = ['sembol', 'T', 'giris', 'hucre', 'r60', 'tg', 'dv20', 'es_d3_ort', 'es_d3_n', 'fark_d3', 'sira_d3', 'es_d2_ort',
                'fark_d2', 'fark_d4', 'u250', 'd250']
        o2 = o.merge(olc[['row', 'col']], on=['row', 'col'], how='left')
        o[cols].to_csv(os.path.join(g_OUT, f'satir_{tn}.csv'), index=False)
        json.dump(S, open(os.path.join(g_DIR, 'iz_ara_g_sonuc.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    # TANI
    g3 = S['tanim']['G3']['fark_d2']
    S['tani'] = {'G3_fark_d2': g3, 'G3_fark_d4': S['tanim']['G3']['fark_d4'],
                 'G3_alt_gt0': bool(g3['alt'] > 0),
                 'duzeltilmis_fark_d2': {tn: S['tanim'][tn]['fark_d2']['ort'] - g3['ort'] for tn in ['A4', 'G2', 'G1']}}
    S['ham_fiyat'] = g_ham_fiyat_dene(cal, syms, z)
    json.dump(S, open(os.path.join(g_DIR, 'iz_ara_g_sonuc.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    g_log('kos bitti')


def g_ham_fiyat_dene(cal, syms, z):
    """Ham fiyat kurgusu ancak bagimsiz ham fiyat kaynagiyla 50 olayda dogrulanirsa raporlanir."""
    import pickle
    e = pd.read_parquet(os.path.join(g_IA, 'veri', 'eylem.parquet'))
    e = e[e.bolunme_orani > 0]
    d = pickle.load(open(D4.d4_PANEL, 'rb'))['veri']
    bilinen = [('AAPL', '2020-08-28', 499.23), ('TSLA', '2020-08-28', 2213.40), ('NVDA', '2024-06-07', 1208.88)]
    chk = []
    for s, t, ham in bilinen:
        c = d[s].loc[t, 'Close']
        k = e[(e.sembol == s) & (e.tarih > pd.Timestamp(t))].bolunme_orani.prod()
        chk.append({'sembol': s, 'T': t, 'kurgu': float(c * k), 'bilinen': ham, 'fark_pay': float(c * k / ham - 1)})
    return {'durum': 'UYGULANAMADI',
            'neden': ('50 rastgele olayda ham fiyat doğrulaması için bağımsız ham (bölünmeye göre düzeltilmemiş) fiyat kaynağı yok: '
                      'panel, ileri veri ve /tmp/veri dosyaları Yahoo düzeltilmiş kapanışı; SEC JSON fiyat taşımıyor; ağ yasak. '
                      'Ayrıca eylem.parquet 2026-08-31\'de bitiyor (sonraki bölünmeler eksik).'),
            'kurgu_bilinen_3': chk}


# ===================================================================== ILERI (bir kez; json'dan sonra)
def g_cmd_ileri():
    g_kapi()
    if not os.path.exists(os.path.join(g_DIR, 'iz_ara_g_sonuc.json')) or not os.path.exists(os.path.join(g_OUT, 'kos_yapildi.txt')):
        raise SystemExit('sira: once kos')
    if os.path.exists(os.path.join(g_OUT, 'ileri_yapildi.txt')):
        raise SystemExit('ileri bir kez')
    open(os.path.join(g_OUT, 'ileri_yapildi.txt'), 'w').write(time.strftime('%Y-%m-%d %H:%M:%S'))
    cal, syms, z, ev = g_yukle()
    rng = np.random.default_rng(g_SEED + 7)
    S = json.load(open(os.path.join(g_DIR, 'iz_ara_g_sonuc.json')))
    S['ileri'] = {'tepki_gunu': ['2026-06-01', '2026-09-08'], 'not': '2026-08-31 sonrası ABD verisi kullanıldı', 'tanim': {}}
    for tn in g_TANIMLAR:
        o, olc, hv, say = g_olc(cal, syms, z, ev, tn, False, rng)
        R = g_ozet(o, olc, hv, say, rng, pl1=False, portfoy=False)
        if len(olc) >= 2:
            R['fark_d3_medyan'] = float(olc.fark_d3.median())
            R['okuma'] = ('ÖLÇÜLEMEDİ (n)' if len(olc) < 30 else
                          ('YÖN TUTTU' if (olc.fark_d3.mean() > 0 and olc.sira_d3.mean() > 0) else 'YÖN TUTMADI'))
        S['ileri']['tanim'][tn] = R
        cols = ['sembol', 'T', 'giris', 'hucre', 'r60', 'tg', 'dv20', 'es_d3_ort', 'es_d3_n', 'fark_d3', 'sira_d3', 'es_d2_ort', 'fark_d2', 'fark_d4']
        o[cols].to_csv(os.path.join(g_OUT, f'ileri_satir_{tn}.csv'), index=False)
        g_log('ileri', tn, R.get('n'), R.get('okuma'))
    json.dump(S, open(os.path.join(g_DIR, 'iz_ara_g_sonuc.json'), 'w'), indent=1, ensure_ascii=False, default=float)


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else ''
    {'test': g_cmd_test, 'olay': g_cmd_olay, 'kapi': g_cmd_kapi, 'kesme': g_cmd_kesme, 'plasebo': g_cmd_plasebo,
     'kos': g_cmd_kos, 'ileri': g_cmd_ileri}[k]()
