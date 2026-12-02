"""Soba + çöl birlikte ölçümü (ön kayıt: BT_COL_ON_KAYIT.md). Girdi: bt2_satir.pkl, bt2_olay_col.pkl, bt2_kon_col.pkl."""
import json, sys, os, math, logging, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/col_yolu')
import IZ_KARNE as IK
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s'); log = logging.getLogger('bt_col')
BURASI = os.path.dirname(os.path.abspath(__file__)); K = '/root/.kasa/ham/bollinger_toparlanma/'
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def esle(ev, ct, cols):
    g = ct.groupby(cols).agg(nn=('K', 'size'), KPk=('K', 'mean'), ZPk=('Z', 'mean'), KP10k=('K10', 'mean'), ZP10k=('Z10', 'mean')).reset_index()
    m = ev.merge(g, on=cols, how='left'); m['nn'] = m.nn.fillna(0); return m
def olc(m, rng, B=2000, nmin=30):
    essiz = int((m.nn < 10).sum()); m = m[m.nn >= 10]
    if len(m) == 0: return dict(n=0, essiz=essiz)
    dK = (m.K - m.KPk).values; dZ = (m.Z - m.ZPk).values; ay = m.ay.values; aylar = np.unique(ay); ix = {a: np.where(ay == a)[0] for a in aylar}
    bk = []
    for _ in range(B):
        s = np.concatenate([ix[a] for a in rng.choice(aylar, len(aylar))]); bk.append(dK[s].mean())
    se = float(np.std(bk)); lo, hi = np.percentile(bk, [2.5, 97.5])
    r = dict(n=int(len(m)), essiz=essiz, KP=float(m.K.mean()), KPk=float(m.KPk.mean()), Fark_K=float(dK.mean()), GA=[float(lo), float(hi)], ZP=float(m.Z.mean()), ZPk=float(m.ZPk.mean()), Fark_Z=float(dZ.mean()),
             se=se, guc=float(phi(0.05 / se - 1.96)) if se > 0 else None, KP10=float(m.K10.mean()), KP10k=float(m.KP10k.mean()), ZP10=float(m.Z10.mean()), ZP10k=float(m.ZP10k.mean()))
    r['TUTAR'] = bool(r['n'] >= nmin and r['Fark_K'] > 0 and lo > 0 and r['Fark_Z'] <= 0); return r
def kos():
    try:
        IK.ik_kontrol_kapisi(os.path.join(BURASI, 'BT_COL_ON_KAYIT.md'))
        sat = pd.read_pickle(K + 'bt2_satir.pkl'); oc = pd.read_pickle(K + 'bt2_olay_col.pkl'); kon = pd.read_pickle(K + 'bt2_kon_col.pkl')
        ev = sat[(sat.zd == 'gunluk') & (sat.grup == 'V1')].merge(oc[['tanim', 'N', 'sembol', 't', 'COL']], on=['tanim', 'N', 'sembol', 't'], how='left')
        assert ev.COL.notna().all(), 'çöl bayrağı eksik olay var'
        ev = ev.rename(columns={'KPk': 'KPk_eski', 'ZPk': 'ZPk_eski'})  # Ç295 eşli payları; burada çöl içi / dışı kontrolle yeniden eşlenir
        for df in (ev, kon):
            df['K'] = (df.sinif5 == 0).astype(float); df['Z'] = (df.sinif5 == 1).astype(float); df['K10'] = (df.sinif10 == 0).astype(float); df['Z10'] = (df.sinif10 == 1).astype(float)
            df['ay'] = df.ay.astype(str); df['ceyrek'] = pd.PeriodIndex(df.ay, freq='M').asfreq('Q').astype(str); df['yil'] = df.ay.str[:4]
        ev['donem'] = np.where(pd.to_datetime(ev.t_tarih).dt.year <= 2019, '2016-19', '2020-22')
        d = ev[(ev.tanim == 'BT-2D') & (ev.N == 3) & (ev.donem == '2016-19') & (ev.es_hucre_n >= 10)]
        assert len(d) == 194 and abs(d.K.mean() - 0.521) < 0.002, ('sınıf kodu / satır eşlemesi Ç295 ile uyuşmuyor', len(d), d.K.mean())
        rng = np.random.default_rng(2921); out = {'hucre': {}, 'birliktelik': {}, 'plasebo': {}, 'kontrol_col': {}}
        def ctrl(N, do, col): 
            c = kon[(kon.N == N)]; c = c[c.DOk <= 0.5] if do else c; return c[c.COL == col]
        for tanim, N, do in (('BT-2D', 3, True), ('BT-2D', 1, True), ('BT-2D', 5, True), ('BT-2', 1, False)):
            for don in ('2016-19', '2020-22'):
                e = ev[(ev.tanim == tanim) & (ev.N == N) & (ev.donem == don)]; ms = {}
                for col, ad in ((True, 'ÇÖL İÇİ'), (False, 'ÇÖL DIŞI')):
                    m = esle(e[e.COL == col], ctrl(N, do, col), ['ceyrek']); ms[col] = m[m.nn >= 10]
                    out['hucre']['%s|N=%d|%s|%s' % (tanim, N, ad, don)] = olc(m, rng)
                if tanim == 'BT-2D' and N == 3:
                    out['hucre']['BT-2D|N=3|ÇÖL İÇİ (yıl x kova eşi)|%s' % don] = olc(esle(e[e.COL == True], ctrl(N, do, True), ['yil', 'kova']), rng)
                    a, b = ms[True], ms[False]; aylar = np.unique(np.concatenate([a.ay.values, b.ay.values])); fk = []
                    da = {k: (v.K - v.KPk).values for k, v in a.groupby('ay')}; db = {k: (v.K - v.KPk).values for k, v in b.groupby('ay')}
                    for _ in range(2000):
                        s = rng.choice(aylar, len(aylar)); xa = np.concatenate([da[k] for k in s if k in da] or [np.array([])]); xb = np.concatenate([db[k] for k in s if k in db] or [np.array([])])
                        if len(xa) and len(xb): fk.append(xa.mean() - xb.mean())
                    out['birliktelik'][don] = dict(fark=float((a.K - a.KPk).mean() - (b.K - b.KPk).mean()), GA=[float(x) for x in np.percentile(fk, [2.5, 97.5])])
                    hav = {k: v.K.values for k, v in ctrl(N, do, True).groupby('ceyrek')}; fl = [float(np.mean([rng.choice(hav[x.ceyrek]) - x.KPk for x in a.itertuples()])) for _ in range(200)]
                    out['plasebo'][don] = dict(ort=float(np.mean(fl)), sd=float(np.std(fl)), gercek_sira=float(np.mean(np.array(fl) <= (a.K - a.KPk).mean())))
                    ci, cd = ctrl(N, do, True), ctrl(N, do, False); yy = (2016, 2019) if don == '2016-19' else (2020, 2022)
                    ci = ci[ci.yil.astype(int).between(*yy)]; cd = cd[cd.yil.astype(int).between(*yy)]
                    out['kontrol_col'][don] = dict(col_ici_n=int(len(ci)), col_ici_KP=float(ci.K.mean()), col_ici_ZP=float(ci.Z.mean()), col_disi_n=int(len(cd)), col_disi_KP=float(cd.K.mean()), col_disi_ZP=float(cd.Z.mean()))
        h = [out['hucre']['BT-2D|N=3|ÇÖL İÇİ|%s' % d] for d in ('2016-19', '2020-22')]
        out['karar'] = ('AÇIK VERİDE ADAY (soba + çöl birlikte)' if all(x.get('TUTAR') for x in h) else 'TUTMADI (soba + çöl birlikte)' if any((not x.get('TUTAR')) and (x.get('guc') or 0) >= 0.80 for x in h) else 'ÖLÇÜLEMEDİ')
        json.dump(out, open(os.path.join(BURASI, 'bt_col.json'), 'w'), ensure_ascii=False, indent=1)
        for k, r in out['hucre'].items():
            if r.get('n'): print('%-42s n %3d eşsiz %3d | KP %.1f KPk %.1f Fark_K %+.1f [%+.1f; %+.1f] | ZP %.1f ZPk %.1f Fark_Z %+.1f | güç %.2f | TUTAR %s | ±10 KP %.1f / %.1f ZP %.1f / %.1f' % (k, r['n'], r['essiz'], 100*r['KP'], 100*r['KPk'], 100*r['Fark_K'], 100*r['GA'][0], 100*r['GA'][1], 100*r['ZP'], 100*r['ZPk'], 100*r['Fark_Z'], r['guc'], r['TUTAR'], 100*r['KP10'], 100*r['KP10k'], 100*r['ZP10'], 100*r['ZP10k']))
            else: print(k, r)
        for ad in ('birliktelik', 'plasebo', 'kontrol_col'): print(ad.upper(), json.dumps({k: {a: ([round(100*x, 1) for x in b] if isinstance(b, list) else (round(100*b, 1) if isinstance(b, float) else b)) for a, b in v.items()} for k, v in out[ad].items()}, ensure_ascii=False))
        print('KARAR:', out['karar'])
    except Exception:
        log.exception('bt_col ölçümü durdu'); raise
if __name__ == '__main__': kos()
