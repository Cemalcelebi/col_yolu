# -*- coding: utf-8 -*-
"""IZ ARAMA DEVRI 7 / Y3 / EK17: EN DERIN DUSMUS HISSEDE BILANCO GUNU BUYUK HAREKET.

On kayit: IZ_ARA_EK17_DERIN_DUSMUS_BUYUK_HAREKET_ON_KAYIT_2026-12-08.md (DEGISTIRILMEZ). Uygulama: IZ_ARA_GD_KONTROL.md.
iz_ara_g.py (EK14) ve iz_ara_a4_denetim.py ice aktarilir, DEGISTIRILMEZ.
Komut sirasi (kod zorlar): test -> olay -> kapi -> kesme -> plasebo -> kos -> ileri -> liste
Satirlar: IA_SCR/gd/
"""
import sys, os, json, time, importlib.util, warnings
import numpy as np
import pandas as pd
warnings.filterwarnings('ignore')

if any(k.startswith('gd_') for k in list(globals().keys())):
    raise SystemExit('CAKISMA KAPISI: gd_ onekli ad zaten bellekte')

gd_DIR = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location('iz_ara_g', os.path.join(gd_DIR, 'iz_ara_g.py'))
G = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(G)
D4 = G.D4
import IZ_KARNE  # noqa: E402  (iz_ara_g sys.path'e repo kokunu ekler)

gd_OUT = os.path.join(G.g_IA, 'gd'); os.makedirs(gd_OUT, exist_ok=True)
gd_KONTROL = os.path.join(gd_DIR, 'IZ_ARA_GD_KONTROL.md')
gd_SONUC = os.path.join(gd_DIR, 'iz_ara_gd_sonuc.json')
gd_LISTE = os.path.join(gd_DIR, 'iz_ara_gd_ileri2_liste.csv')
gd_SEED = 20261209
gd_TANIM = ['G1D', 'G1D+', 'G1D-', 'G1S']
gd_MIN_IKIZ = 5
gd_ILERI2 = (pd.Timestamp('2026-09-09'), pd.Timestamp('2026-12-03'))


def gd_log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def gd_kapi():
    IZ_KARNE.ik_kontrol_kapisi(gd_KONTROL)


def gd_durum(adim, **k):
    d = {'adim': adim, 'zaman': time.strftime('%Y-%m-%d %H:%M:%S')}; d.update(k)
    json.dump(d, open(os.path.join(gd_OUT, 'durum.json'), 'w'), indent=1, ensure_ascii=False)


def gd_gerek(*dosyalar):
    for f in dosyalar:
        p = os.path.join(gd_OUT, f)
        if not os.path.exists(p):
            raise SystemExit(f'sira: once {f}')
    return True


# ===================================================================== VERI
def gd_derinlik(z):
    """DR(t) = ACf(t-1) / max ACf(t-250 .. t-1)  (iz_ara_a4_denetim DUSMUS ile ayni pencere)."""
    acf = z['ACf']
    prev = np.vstack([np.full((1, acf.shape[1]), np.nan), acf[:-1]])
    tepe = pd.DataFrame(prev).rolling(250, min_periods=1).max().values
    with np.errstate(invalid='ignore', divide='ignore'):
        return prev / tepe


def gd_yukle():
    cal, syms, z, ev = G.g_yukle()
    DR = gd_derinlik(z)
    dus_chk = np.isfinite(DR) & (DR <= 0.60)
    fark = int((dus_chk != z['DUS']).sum())
    if fark:
        raise SystemExit(f'derinlik orani DUSMUS ile tutmuyor: {fark} hucre')
    tg = np.nan_to_num(z['TG'], nan=0.0); ok = np.isfinite(z['TG'])
    M = ev['M202']
    der = np.isfinite(DR) & (DR <= 0.45)
    sig = np.isfinite(DR) & (DR > 0.45) & (DR <= 0.60)
    ev['GD_G1D'] = M & der & ok & (np.abs(tg) >= 0.10)
    ev['GD_G1D+'] = M & der & ok & (tg >= 0.10)
    ev['GD_G1D-'] = M & der & ok & (tg <= -0.10)
    ev['GD_G1S'] = M & sig & ok & (np.abs(tg) >= 0.10)
    ev['GD_DER'] = der; ev['GD_SIG'] = sig
    z['DR'] = DR
    return cal, syms, z, ev


def gd_ikz(ev, tn, gecmis):
    base = ev['IKZ_gecmis'] if gecmis else ev['IKZ_ileri']
    return base & (ev['GD_SIG'] if tn == 'G1S' else ev['GD_DER'])


def gd_havuz(IKZ, R, q5, t, i, q, enaz=gd_MIN_IKIZ):
    """(degerler, basamak, (satirlar, sutunlar)); basamak 0: +-10, 1: +-20, 2: +-20 OYN'suz, -1 yok."""
    D = IKZ.shape[0]
    for lev, (w, oyn) in enumerate([(10, True), (20, True), (20, False)]):
        a, b = max(0, t - w), min(D, t + w + 1)
        m = IKZ[a:b].copy()
        m[:, i] = False
        if oyn:
            m &= (q5[a:b] == q)
        if m.sum() >= enaz:
            rr, cc = np.nonzero(m)
            return R[a:b][m], lev, (rr + a, cc)
    return np.array([]), -1, (np.array([], int), np.array([], int))


def gd_olaylar(cal, syms, z, ev, tn, gecmis=True):
    M = ev['GD_' + tn]
    if gecmis:
        df, say = D4.d4_kur_olaylar(cal, syms, z, ev, M, 'U1', (pd.Timestamp('2013-01-01'), D4.d4_GIRIS_SON), None)
    else:
        df, say = D4.d4_kur_olaylar(cal, syms, z, ev, M, 'U1', None, (D4.d4_ILERI_T0, D4.d4_ILERI_T1))
    IKZ = gd_ikz(ev, tn, gecmis)
    R, q5 = z['R60'], z['q5']
    rows, hv, kim = [], [], []
    for t, j in zip(df.row.values, df.col.values):
        v, lev, rc = gd_havuz(IKZ, R, q5, t, j, q5[t, j])
        hv.append(v); kim.append(rc)
        rows.append((t, j, lev, len(v)))
    o = pd.DataFrame(rows, columns=['row', 'col', 'basamak', 'ikiz_n'])
    o['T'] = cal[o.row.values]; o['giris'] = cal[o.row.values + 1]
    o['hucre'] = o.giris.dt.year.apply(D4.d4_hucre)
    o['sembol'] = [syms[j] for j in o.col.values]
    return o, hv, kim, say


# ===================================================================== TEST (sentetik)
def gd_cmd_test():
    gd_kapi()
    rng = np.random.default_rng(3)
    S = {}
    D, N = 80, 40
    R = np.full((D, N), np.nan); IKZ = np.zeros((D, N), bool); q5 = np.zeros((D, N), np.int8)
    t, i = 40, 0
    # 1) +-10'da 5 ikiz (0,00 .. 0,04) -> esik 5 ile basamak 0; FARK = 0,05 - 0,02 = 0,03; SIRA = 1,0 - 0,5 = 0,5
    for k in range(5):
        IKZ[t - 2 + k, k + 1] = True; R[t - 2 + k, k + 1] = k / 100
    R[t, i] = 0.05
    v, lev, _ = gd_havuz(IKZ, R, q5, t, i, 0)
    S['1_esik5'] = (len(v), 5, lev, 0, round(float(R[t, i] - v.mean()), 12), 0.03, round(G.g_sira(R[t, i], v), 12), 0.5)
    # 2) 4 ikiz -> +-20'ye gecer; +-20'de de 4 -> OYN'suz; yine 4 -> olculmez
    IKZ[t + 2, 5] = False
    v2, lev2, _ = gd_havuz(IKZ, R, q5, t, i, 0)
    S['2_eksik'] = (len(v2), lev2, -1)
    # 3) derinlik dilimi: ikiz maskesi dilimle kesilir (G1S ikizi derin dilimden alinmaz)
    der = np.zeros((D, N), bool); sig = np.zeros((D, N), bool)
    IKZ[:] = False
    for k in range(6):
        IKZ[t, k + 1] = True; R[t, k + 1] = 0.0
        (der if k < 3 else sig)[t, k + 1] = True
    vd, ld, _ = gd_havuz(IKZ & der, R, q5, t, i, 0)
    vs, ls, _ = gd_havuz(IKZ & sig, R, q5, t, i, 0)
    S['3_dilim'] = (len(vd), ld, len(vs), ls, 'beklenen: 3 ikizle iki dilim de olculmez (-1, -1)')
    # 4) (g) fark bootstrap: G1D gomulu +0,05, G1S 0 -> alt uc > 0; ikisi esit -> aralik 0'i kapsar
    ay = np.repeat(np.arange(60), 10).astype(str)
    a1 = rng.normal(0.05, 0.2, 600); a0 = rng.normal(0.0, 0.2, 600)
    g1 = gd_fark_boot(a1, ay, a0, ay)
    g0 = gd_fark_boot(rng.normal(0, 0.2, 600), ay, rng.normal(0, 0.2, 600), ay)
    S['4_g'] = (round(g1['ort'], 4), round(g1['alt'], 4), round(g0['alt'], 4), round(g0['ust'], 4))
    # 5) PL1 sahte olay sentetik havuzda yansiz (g_pl1)
    hv = [rng.normal(0, 0.2, 12) for _ in range(300)]
    a = G.g_pl1(hv, ay[:300], 30, rng)
    S['5_pl1_yanlilik_puan'] = round(float(a[:, 0].mean() * 100), 3)
    # 6) yol: once +%20 / once -%20
    acf = np.ones((400, 1)); AO = np.ones((400, 1))
    acf[5:, 0] = 1.25  # giris g=t+1=2; t=1; 5. satirda +%25
    S['6_yol'] = gd_yol(acf, AO, 1, 0, 399)
    ok = (S['1_esik5'][0] == 5 and S['1_esik5'][2] == 0 and abs(S['1_esik5'][4] - 0.03) < 1e-12 and abs(S['1_esik5'][6] - 0.5) < 1e-12
          and S['2_eksik'][1] == -1 and S['3_dilim'][1] == -1 and S['3_dilim'][3] == -1
          and g1['alt'] > 0 and g0['alt'] < 0 < g0['ust'] and abs(S['5_pl1_yanlilik_puan']) < 1.0
          and S['6_yol'][2] == 1.0 and S['6_yol'][3] == 0.0)
    S['GECTI'] = bool(ok)
    json.dump(S, open(os.path.join(gd_OUT, 'test.json'), 'w'), indent=1, default=str)
    gd_log('test', 'GECTI' if ok else 'KALDI', S)
    gd_durum('test', gecti=bool(ok))
    if not ok:
        raise SystemExit(1)


# ===================================================================== YARDIMCILAR
def gd_fark_boot(v1, ay1, v2, ay2, B=1000, seed=7):
    v1 = np.asarray(v1, float); v2 = np.asarray(v2, float)
    k1 = np.isfinite(v1); k2 = np.isfinite(v2)
    v1, ay1 = v1[k1], np.asarray(ay1)[k1]; v2, ay2 = v2[k2], np.asarray(ay2)[k2]
    u = np.unique(np.concatenate([ay1, ay2]))
    i1 = np.searchsorted(u, ay1); i2 = np.searchsorted(u, ay2)
    S1 = np.bincount(i1, weights=v1, minlength=len(u)); N1 = np.bincount(i1, minlength=len(u)).astype(float)
    S2 = np.bincount(i2, weights=v2, minlength=len(u)); N2 = np.bincount(i2, minlength=len(u)).astype(float)
    W = np.random.default_rng(seed).multinomial(len(u), np.ones(len(u)) / len(u), size=B).astype(float)
    bm = (W @ S1) / (W @ N1) - (W @ S2) / (W @ N2)
    return dict(ort=float(v1.mean() - v2.mean()), alt=float(np.nanpercentile(bm, 2.5)), ust=float(np.nanpercentile(bm, 97.5)),
                n1=int(len(v1)), n2=int(len(v2)))


def gd_yol(acf, AO, t, j, kes):
    """(ikiye_250, yariya_250, once_+20_60, once_-20_60)."""
    g = t + 1
    gir = AO[g, j]
    if not np.isfinite(gir):
        return (np.nan,) * 4
    up = dn = np.nan
    if g + 59 <= kes:
        p = acf[g:g + 60, j] / gir - 1
        a = np.nonzero(p >= 0.20)[0]; b = np.nonzero(p <= -0.20)[0]
        a = a[0] if len(a) else 999; b = b[0] if len(b) else 999
        up = float(a < b); dn = float(b < a)
    if g + 249 > kes:
        return np.nan, np.nan, up, dn
    p = acf[g:g + 250, j] / gir
    return float(np.nanmax(p) >= 2), float(np.nanmin(p) <= 0.5), up, dn


def gd_bilgi_boot(v, ay):
    return D4.d4_boot(v, ay)


# ===================================================================== OLAY TABLOSU (yalniz sayilar)
def gd_cmd_olay():
    gd_kapi(); gd_gerek('test.json')
    cal, syms, z, ev = gd_yukle()
    tab, kim = {}, []
    for tn in gd_TANIM:
        o, hv, _, say = gd_olaylar(cal, syms, z, ev, tn)
        tab[tn] = {'sayim': say, 'n_r60': int(len(o)), 'olculemeyen': int((o.basamak < 0).sum()),
                   'basamak': {int(k): int(v) for k, v in o.basamak.value_counts().sort_index().items()},
                   'hucre': o[o.basamak >= 0].hucre.value_counts().sort_index().to_dict(),
                   'ikiz_n_ortanca': float(o.ikiz_n[o.basamak >= 0].median()) if (o.basamak >= 0).any() else None}
        kim += [(tn, s, T.strftime('%Y-%m-%d')) for s, T in zip(o.sembol, o['T'])]
        gd_log(tn, tab[tn])
    pd.DataFrame(kim, columns=['tanim', 'sembol', 'T']).to_csv(os.path.join(gd_OUT, 'olay_kimlik.csv'), index=False)
    json.dump(tab, open(os.path.join(gd_OUT, 'olay_tablosu.json'), 'w'), indent=1, default=int)
    gd_durum('olay')


# ===================================================================== BILINEN CEVAP KAPISI
def gd_cmd_kapi():
    """EK14 G1 n 5.748 ve EK14 derinlik bilgi kolu (G1, derinlik <= 0,45; EK14 ikizi): n 2.961, FARK_D3 +4,13."""
    gd_kapi(); gd_gerek('olay_tablosu.json')
    cal, syms, z, ev = gd_yukle()
    o, havuz, say = G.g_olay_satirlari(cal, syms, z, ev, 'G1', True)
    o['r60'] = z['R60'][o.row.values, o.col.values]
    o['es'] = [v.mean() if len(v) else np.nan for v in havuz]
    o = o[o.d3_basamak >= 0]
    o['dr'] = z['DR'][o.row.values, o.col.values]
    d = o[o.dr <= 0.45]
    f = float((d.r60 - d.es).mean())
    out = {'G1_n': int(len(o)), 'G1_hedef': 5748, 'derin_n': int(len(d)), 'derin_hedef_n': 2961,
           'derin_fark_d3': f, 'derin_hedef': 0.0413}
    out['GECTI'] = bool(out['G1_n'] == 5748 and out['derin_n'] == 2961 and round(f * 100, 2) == 4.13)
    json.dump(out, open(os.path.join(gd_OUT, 'kapi.json'), 'w'), indent=1)
    gd_log('kapi', out); gd_durum('kapi', gecti=out['GECTI'])
    if not out['GECTI']:
        raise SystemExit(1)


# ===================================================================== KESME
def gd_cmd_kesme():
    """300 olay (G1D, G1S) + olay basina 2 ikiz: TG, derinlik, U1, OYN besi, 2.02 veri o gunde kesilerek yeniden."""
    gd_kapi(); gd_gerek('kapi.json')
    cal, syms, z, ev = gd_yukle()
    d = np.load(os.path.join(D4.d4_OUT, 'ham.npz'))
    H = {k: d[k].copy() for k in ['H', 'L', 'C', 'AC', 'V']}
    for k in ['H', 'L', 'C', 'AC']:
        H[k][~(H[k] > 0)] = np.nan
    s = pd.read_parquet(os.path.join(G.g_IA, 'veri', 'sec_bildirim.parquet'))
    s = s[(s.form == '8-K') & s.kabul_ny.notna()]
    s = s[s['items'].fillna('').str.split(',').apply(lambda y: '2.02' in [w.strip() for w in y])]
    rng = np.random.default_rng(301)
    parca, kimler = [], {}
    for tn in ['G1D', 'G1S']:
        o, hv, kim, _ = gd_olaylar(cal, syms, z, ev, tn)
        o = o.assign(tanim=tn, k=np.arange(len(o)))
        kimler[tn] = kim
        parca.append(o[o.basamak >= 0])
    o = pd.concat(parca).reset_index(drop=True)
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
        dr = acf[-2] / np.nanmax(acf[-251:-1], axis=0)
        cache[t] = (u1, q5, tg, dr)
        if len(cache) > 50:
            cache.pop(next(iter(cache)))
        return cache[t]

    def m202(t, j):
        ss = s[s.sembol == syms[j]]
        k = D4.d4_karar_satiri(pd.DatetimeIndex(cal[:t + 1]), ss.kabul_ny)
        return bool((k == t).any())

    def dilim(dr, tn):
        return (dr <= 0.45) if tn != 'G1S' else (0.45 < dr <= 0.60)

    fark = {'olay_tanim': 0, 'olay_q5': 0, 'olay_dr': 0, 'ikiz_uyelik': 0, 'ikiz_q5': 0}
    nik = 0; q5f = z['q5']
    for _, x in sec.iterrows():
        t, j = int(x.row), int(x.col)
        u1, q5, tg, dr = nokta(t)
        ok = abs(tg[j]) >= 0.10 and dilim(dr[j], x.tanim) and u1[j] and m202(t, j)
        fark['olay_tanim'] += int(not ok)
        fark['olay_q5'] += int(q5[j] != q5f[t, j])
        fark['olay_dr'] += int(not np.isclose(dr[j], z['DR'][t, j], rtol=1e-9, equal_nan=True))
        rr_, cc_ = kimler[x.tanim][int(x.k)]
        for k in rng.choice(len(rr_), min(2, len(rr_)), replace=False):
            si, sj = int(rr_[k]), int(cc_[k])
            u1s, q5s, tgs, drs = nokta(si)
            uy = u1s[sj] and dilim(drs[sj], x.tanim) and abs(tgs[sj]) < 0.05 and m202(si, sj)
            fark['ikiz_uyelik'] += int(not uy); fark['ikiz_q5'] += int(q5s[sj] != q5f[si, sj]); nik += 1
    out = {'olay': 300, 'ikiz': nik, 'fark': fark, 'GECTI': bool(sum(fark.values()) == 0)}
    json.dump(out, open(os.path.join(gd_OUT, 'kesme.json'), 'w'), indent=1, default=int)
    gd_log('kesme', out); gd_durum('kesme', gecti=out['GECTI'])
    if not out['GECTI']:
        raise SystemExit(1)


# ===================================================================== PL1 + KALIBRASYON (getiri sonucu okunmadan)
def gd_cmd_plasebo():
    gd_kapi(); gd_gerek('kesme.json')
    if not json.load(open(os.path.join(gd_OUT, 'kesme.json')))['GECTI']:
        raise SystemExit('kesme gecmedi')
    cal, syms, z, ev = gd_yukle()
    rng = np.random.default_rng(gd_SEED)
    out = {}
    for tn in ['G1D', 'G1S']:
        o, havuz, _, _ = gd_olaylar(cal, syms, z, ev, tn)
        ok = (o.basamak >= 0).values
        hv = [havuz[k] for k in np.nonzero(ok)[0]]
        ay = o.giris.dt.strftime('%Y-%m').values[ok]
        R = {}
        a = G.g_pl1(hv, ay, 200, rng)
        R['pl1'] = {'tekrar': 200, 'yanlilik_puan': float(a[:, 0].mean() * 100), 'alt_gt0_pay': float((a[:, 1] > 0).mean()),
                    'ust_lt0_pay': float((a[:, 2] < 0).mean()),
                    'temiz': bool(abs(a[:, 0].mean() * 100) <= 0.5 and (a[:, 1] > 0).mean() <= 0.10)}
        for etki in (0.0, 0.03, 0.05):
            a = G.g_pl1(hv, ay, 200, rng, etki=etki)
            s = G.g_pl1(hv, ay, 200, rng, etki=etki, sira=True)
            R[f'kal_{etki}'] = {'fark_yakalama': float((a[:, 1] > 0).mean()), 'fark_ort': float(a[:, 0].mean()),
                                'sira_yakalama': float((s[:, 1] > 0).mean()), 'sira_ort': float(s[:, 0].mean())}
        out[tn] = R
        gd_log('plasebo', tn, R)
        json.dump(out, open(os.path.join(gd_OUT, 'plasebo.json.yarim'), 'w'), indent=1)
    json.dump(out, open(os.path.join(gd_OUT, 'plasebo.json'), 'w'), indent=1)
    gd_durum('plasebo')


# ===================================================================== OLCUM
def gd_olc(cal, syms, z, ev, tn, gecmis=True):
    o, havuz, kim, say = gd_olaylar(cal, syms, z, ev, tn, gecmis)
    t_, j_ = o.row.values, o.col.values
    o['r60'] = z['R60'][t_, j_]; o['tg'] = z['TG'][t_, j_]; o['dv20'] = z['DV20'][t_, j_]; o['dr'] = z['DR'][t_, j_]
    o['ikiz_ort'] = [v.mean() if len(v) else np.nan for v in havuz]
    o['fark'] = o.r60 - o.ikiz_ort
    o['sira'] = [G.g_sira(x, v) if len(v) else np.nan for x, v in zip(o.r60, havuz)]
    o['ay'] = o.giris.dt.strftime('%Y-%m'); o['yil'] = o.giris.dt.year
    for k in ['TB', 'GB', 'PS']:
        o[k] = ev[k][t_, j_].astype(int)
    ok = (o.basamak >= 0).values
    olc = o[ok].reset_index(drop=True)
    hv = [havuz[k] for k in np.nonzero(ok)[0]]
    kk = [kim[k] for k in np.nonzero(ok)[0]]
    return o, olc, hv, kk, say


def gd_ozet(olc, hv):
    R = {'n': int(len(olc))}
    if len(olc) < 2:
        return R
    v, ay = olc.fark.values, olc.ay.values
    R['fark'] = D4.d4_boot(v, ay); R['sira'] = D4.d4_boot(olc.sira.values, ay)
    lo, hi = np.nanpercentile(v, [1, 99]); m = (v >= lo) & (v <= hi)
    R['kirpilmis'] = D4.d4_boot(v[m], ay[m])
    m = np.ones(len(v), bool); m[np.argsort(-v)[:10]] = False
    R['ilk10_haric'] = D4.d4_boot(v[m], ay[m])
    R['maliyet_1'] = D4.d4_boot(v - 0.01, ay)
    R['hucre_fark'] = {h: D4.d4_boot(g.fark.values, g.ay.values) for h, g in olc.groupby('hucre')}
    R['hucre_sira'] = {h: D4.d4_boot(g.sira.values, g.ay.values) for h, g in olc.groupby('hucre')}
    hc = np.concatenate(hv)
    R['mutlak'] = {'olay_ort': float(olc.r60.mean()), 'olay_ortanca': float(olc.r60.median()), 'olay_arti': float((olc.r60 > 0).mean()),
                   'ikiz_ort': float(np.mean([x.mean() for x in hv])), 'ikiz_ortanca': float(np.median(hc)),
                   'ikiz_arti': float(np.mean([(x > 0).mean() for x in hv]))}
    return R


def gd_olasilik(z, olc, kk):
    acf, AO, kes = z['ACf'], z['AO'], int(z['kes'])
    ov, iv = [], []
    for t, j, (rr, cc) in zip(olc.row.values, olc.col.values, kk):
        ov.append(gd_yol(acf, AO, t, j, kes))
        vals = np.array([gd_yol(acf, AO, r, c, kes) for r, c in zip(rr, cc)], float)
        iv.append([np.nanmean(vals[:, q]) if np.isfinite(vals[:, q]).any() else np.nan for q in range(4)])
    ov = np.array(ov, float); iv = np.array(iv, float)
    out = {}
    for q, ad in enumerate(['ikiye_250', 'yariya_250', 'once_arti20_60', 'once_eksi20_60']):
        m = np.isfinite(ov[:, q]) & np.isfinite(iv[:, q])
        out[ad] = {'n': int(m.sum()), 'olay': float(ov[m, q].mean()) if m.any() else None,
                   'ikiz': float(iv[m, q].mean()) if m.any() else None}
    return out


def gd_karar(R, P, g):
    a = R['fark']['ort'] > 0 and R['fark']['alt'] > 0
    b = not any(v['n'] >= 30 and v['ust'] is not None and v['ust'] < 0 for v in R['hucre_fark'].values())
    c = P['pl1']['temiz']
    e = (R['sira']['alt'] > 0 and R['kirpilmis']['ort'] > 0 and R['kirpilmis']['alt'] > 0 and R['ilk10_haric']['ort'] > 0)
    f = (R['mutlak']['olay_ortanca'] > 0 and R['mutlak']['olay_ortanca'] > R['mutlak']['ikiz_ortanca']
         and R['maliyet_1']['alt'] > 0 and R['portfoy']['sart'])
    gg = g['alt'] > 0
    s = {'a': bool(a), 'b': bool(b), 'c': bool(c), 'e': bool(e), 'f': bool(f), 'g': bool(gg)}
    if not c:
        et = 'ÖLÇÜLEMEDİ (CETVEL KUSURLU)'
    elif not a:
        et = 'TUTMADI (İZ DEĞİL)' if R['fark']['ust'] < 0.03 else 'ÖLÇÜLEMEDİ'
    elif not b:
        et = 'TUTMADI'
    elif not (e and f and gg):
        et = 'ETKİ VAR, ŞARTLI (EMARE; kalan: ' + ', '.join(k for k in 'efg' if not s[k]) + ')'
    else:
        et = 'EMARE (GÜÇLÜ; seçim sonrası)'
    return s, et


def gd_cmd_kos():
    gd_kapi(); gd_gerek('test.json', 'olay_tablosu.json', 'kapi.json', 'kesme.json', 'plasebo.json')
    if os.path.exists(os.path.join(gd_OUT, 'kos_yapildi.txt')):
        raise SystemExit('kos bir kez yapilir')
    open(os.path.join(gd_OUT, 'kos_yapildi.txt'), 'w').write(time.strftime('%Y-%m-%d %H:%M:%S'))
    P = json.load(open(os.path.join(gd_OUT, 'plasebo.json')))
    cal, syms, z, ev = gd_yukle()
    S = {'surum': 'iz_ara_g_derin 1.0 (2026-12-08; EK17)', 'plasebo': P, 'tanim': {}}
    tut = {}
    for tn in gd_TANIM:
        gd_log('kos', tn)
        o, olc, hv, kk, say = gd_olc(cal, syms, z, ev, tn)
        R = gd_ozet(olc, hv)
        R.update({'sayim': say, 'n_r60': int(len(o)), 'olculemeyen': int((o.basamak < 0).sum()),
                  'basamak': {int(k): int(v) for k, v in o.basamak.value_counts().items()},
                  'ikiz_n_ortanca': float(olc.ikiz_n.median()) if len(olc) else None,
                  'hucre_n': olc.hucre.value_counts().sort_index().to_dict()})
        if tn in ('G1D', 'G1S'):
            gercek, alinan = G.g_portfoy(olc, G.g_SEED)
            rng2 = np.random.default_rng(G.g_SEED + 1)
            taban = []
            for rep in range(200):
                ch = {k: rng2.choice(hv[k]) for k in alinan}
                taban.append(G.g_portfoy(olc, G.g_SEED, r_degis=lambda k: ch[k])[0])
            kar = [G.g_portfoy(olc, G.g_SEED + 100 + rep)[0] for rep in range(200)]
            R['portfoy'] = {'gercek': float(gercek), 'alinan': len(alinan), 'taban_p90': float(np.percentile(taban, 90)),
                            'taban_ort': float(np.mean(taban)), 'gercek_taban_payi': float(np.mean(np.array(taban) < gercek)),
                            'sart': bool(gercek > np.percentile(taban, 90)),
                            'karistirma_p5': float(np.percentile(kar, 5)), 'karistirma_p95': float(np.percentile(kar, 95))}
        R['olasilik'] = gd_olasilik(z, olc, kk)
        # bilgi tablolari
        R['yil_fark'] = {int(y): {'n': int(len(g)), 'ort': float(g.fark.mean()), 'medyan': float(g.fark.median())}
                         for y, g in olc.groupby('yil')}
        R['dv20_sira'] = {}
        for ad, lo, hi in [('<1M', 0, 1e6), ('1-5M', 1e6, 5e6), ('>=5M', 5e6, np.inf)]:
            k = ((olc.dv20 >= lo) & (olc.dv20 < hi)).values
            R['dv20_sira'][ad] = D4.d4_boot(olc.sira.values[k], olc.ay.values[k])
        isr = (olc.TB + olc.GB + olc.PS) > 0
        R['durum'] = {'isaretli': D4.d4_boot(olc.fark.values[isr.values], olc.ay.values[isr.values]),
                      'isaretsiz': D4.d4_boot(olc.fark.values[~isr.values], olc.ay.values[~isr.values])}
        tut[tn] = olc
        S['tanim'][tn] = R
        cols = ['sembol', 'T', 'giris', 'hucre', 'r60', 'tg', 'dr', 'dv20', 'basamak', 'ikiz_n', 'ikiz_ort', 'fark', 'sira', 'TB', 'GB', 'PS']
        o[cols].to_csv(os.path.join(gd_OUT, f'satir_{tn}.csv'), index=False)
        json.dump(S, open(gd_SONUC, 'w'), indent=1, ensure_ascii=False, default=float)
        gd_durum('kos', tanim_bitti=tn)
    g = gd_fark_boot(tut['G1D'].fark.values, tut['G1D'].ay.values, tut['G1S'].fark.values, tut['G1S'].ay.values)
    S['g_G1D_eksi_G1S'] = g
    S['g_G1D_eksi_G1S_sira'] = gd_fark_boot(tut['G1D'].sira.values, tut['G1D'].ay.values, tut['G1S'].sira.values, tut['G1S'].ay.values)
    S['sart'], S['etiket'] = gd_karar(S['tanim']['G1D'], P['G1D'], g)
    json.dump(S, open(gd_SONUC, 'w'), indent=1, ensure_ascii=False, default=float)
    gd_log('kos bitti', S['sart'], S['etiket'])
    gd_durum('kos', bitti=True)


# ===================================================================== ILERI TEST 1 (ana sonuctan sonra, bir kez)
def gd_cmd_ileri():
    gd_kapi(); gd_gerek('kos_yapildi.txt')
    S = json.load(open(gd_SONUC))
    if 'etiket' not in S:
        raise SystemExit('sira: ana sonuc json yazilmadan ileri test okunmaz')
    if os.path.exists(os.path.join(gd_OUT, 'ileri_yapildi.txt')):
        raise SystemExit('ileri bir kez')
    open(os.path.join(gd_OUT, 'ileri_yapildi.txt'), 'w').write(time.strftime('%Y-%m-%d %H:%M:%S'))
    cal, syms, z, ev = gd_yukle()
    S['ileri1'] = {'tepki_gunu': ['2026-06-01', '2026-09-08'], 'tanim': {}}
    for tn in gd_TANIM:
        o, olc, hv, kk, say = gd_olc(cal, syms, z, ev, tn, gecmis=False)
        R = {'sayim': say, 'n': int(len(olc)), 'olculemeyen': int((o.basamak < 0).sum())}
        if len(olc) >= 2:
            R['fark'] = D4.d4_boot(olc.fark.values, olc.ay.values); R['sira'] = D4.d4_boot(olc.sira.values, olc.ay.values)
            R['mutlak'] = {'olay_ortanca': float(olc.r60.median()), 'ikiz_ortanca': float(np.median(np.concatenate(hv))),
                           'olay_ort': float(olc.r60.mean()), 'ikiz_ort': float(np.mean([x.mean() for x in hv]))}
            yon = olc.fark.mean() > 0 and olc.sira.mean() > 0
            R['okuma'] = ('ÖLÇÜLEMEDİ (n az; ' + ('yön +' if yon else 'yön -') + ')') if len(olc) < 30 else ('YÖN TUTTU' if yon else 'YÖN TUTMADI')
        else:
            R['okuma'] = 'ÖLÇÜLEMEDİ (n az)'
        S['ileri1']['tanim'][tn] = R
        o.to_csv(os.path.join(gd_OUT, f'ileri1_satir_{tn}.csv'), index=False)
        gd_log('ileri1', tn, R['n'], R['okuma'])
    json.dump(S, open(gd_SONUC, 'w'), indent=1, ensure_ascii=False, default=float)
    gd_durum('ileri')


# ===================================================================== ILERI TEST 2 LISTESI (getiri yok)
def gd_cmd_liste():
    gd_kapi(); gd_gerek('ileri_yapildi.txt')
    cal, syms, z, ev = gd_yukle()
    D = len(cal); satir, say = [], {}
    for tn in gd_TANIM:
        r, c = D4.d4_tekil(ev['GD_' + tn])
        k = (cal[r] >= gd_ILERI2[0]) & (cal[r] <= gd_ILERI2[1])
        r, c = r[k], c[k]
        u = z['U1'][r, c]
        say[tn] = {'tekil_donemde': int(len(r)), 'evren_disi': int((~u).sum()), 'liste': int(u.sum())}
        r, c = r[u], c[u]
        for t, j in zip(r, c):
            satir.append({'tanim': tn, 'sembol': syms[j], 'T': str(cal[t].date()),
                          'giris_gunu': str(cal[t + 1].date()) if (t + 1 < D and z['valid'][t + 1, j]) else '',
                          'TG': round(float(z['TG'][t, j]) * 100, 4), 'dusus_orani': round(float(z['DR'][t, j]), 4),
                          'DV20': round(float(z['DV20'][t, j]) / 1e6, 4)})
    L = pd.DataFrame(satir)
    assert not any(k in L.columns for k in ('r60', 'fark', 'sira'))
    if (L[L.tanim != 'G1S'].dusus_orani > 0.45 + 1e-9).any() or (L[L.tanim == 'G1S'].dusus_orani <= 0.45).any():
        raise SystemExit('derinlik kapisi ihlali')
    L.to_csv(gd_LISTE, index=False)
    S = json.load(open(gd_SONUC)); S['ileri2_liste'] = {'T': [str(gd_ILERI2[0].date()), str(gd_ILERI2[1].date())], 'sayim': say}
    json.dump(S, open(gd_SONUC, 'w'), indent=1, ensure_ascii=False, default=float)
    gd_log('liste', say); gd_durum('liste', bitti=True)


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else ''
    {'test': gd_cmd_test, 'olay': gd_cmd_olay, 'kapi': gd_cmd_kapi, 'kesme': gd_cmd_kesme, 'plasebo': gd_cmd_plasebo,
     'kos': gd_cmd_kos, 'ileri': gd_cmd_ileri, 'liste': gd_cmd_liste}[k]()
