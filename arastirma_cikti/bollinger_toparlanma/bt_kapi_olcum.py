"""BT büyük düşüş kapısı ölçümü (ön kayıt: BT_KAPI_ON_KAYIT.md). Girdi: bt_kapi_bayrak.py çıktıları."""
import json, sys, os, math, logging, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/col_yolu')
import IZ_KARNE as IK
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s'); log = logging.getLogger('bt_kapi')
BURASI = os.path.dirname(os.path.abspath(__file__)); K = '/root/.kasa/ham/bollinger_toparlanma/'
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def hucre(ev, rng, B=2000):
    ev = ev[ev.es_n >= 10]
    if len(ev) == 0: return dict(n=0)
    dK = (ev.K - ev.KPk).values; dZ = (ev.Z - ev.ZPk).values; ay = ev.ay.values
    aylar = np.unique(ay); ix = {a: np.where(ay == a)[0] for a in aylar}
    bk, bz = [], []
    for _ in range(B):
        sec = np.concatenate([ix[a] for a in rng.choice(aylar, len(aylar))]); bk.append(dK[sec].mean()); bz.append(dZ[sec].mean())
    se = float(np.std(bk)); lo, hi = np.percentile(bk, [2.5, 97.5]); zlo, zhi = np.percentile(bz, [2.5, 97.5])
    r = dict(n=int(len(ev)), KP=float(ev.K.mean()), KPk=float(ev.KPk.mean()), Fark_K=float(dK.mean()), GA=[float(lo), float(hi)],
             ZP=float(ev.Z.mean()), ZPk=float(ev.ZPk.mean()), Fark_Z=float(dZ.mean()), GA_Z=[float(zlo), float(zhi)], se=se, guc=float(phi(0.05 / se - 1.96)) if se > 0 else None,
             KP10=float(ev.K10.mean()), KP10k=float(ev.KP10k.mean()), ZP10=float(ev.Z10.mean()), ZP10k=float(ev.ZP10k.mean()), R15_ortanca=float(ev.R15.median()), R15k_ortanca=float(ev.R15k.mean()))
    r['TUTAR'] = bool(r['n'] >= 100 and r['Fark_K'] > 0 and lo > 0 and r['Fark_Z'] <= 0); return r
def kos():
    try:
        IK.ik_kontrol_kapisi(os.path.join(BURASI, 'BT_KAPI_ON_KAYIT.md'))
        sat = pd.read_pickle(K + 'sat_kapi.pkl'); kon = pd.read_pickle(K + 'kon_kapi.pkl')
        for df in (sat, kon):
            df['K'] = (df.sinif5 == 0).astype(float); df['Z'] = (df.sinif5 == 1).astype(float)  # bt_sonrasi.BTS_SINIF sırası: 0 KAR_ONCE, 1 ZARAR_ONCE, 2 AYNI_MUM, 3 HICBIRI
            df['K10'] = (df.sinif10 == 0).astype(float); df['Z10'] = (df.sinif10 == 1).astype(float)
        assert set(sat.sinif5.unique()) <= {0, 1, 2, 3}, sat.sinif5.unique()
        _d1 = sat[(sat.grup == 'V1') & (sat.zd == 'gunluk') & (sat.donem == 'D1')]; assert abs(_d1.K.mean() - 0.477) < 0.002 and abs(_d1.Z.mean() - 0.493) < 0.002, ('sınıf kodu eşlemesi Ç293 raporuyla uyuşmuyor', _d1.K.mean(), _d1.Z.mean())
        kk = kon[kon.KAPI]
        g = kk.groupby(['zd', 'ay', 'kova']).agg(es_n=('K', 'size'), KPk=('K', 'mean'), ZPk=('Z', 'mean'), KP10k=('K10', 'mean'), ZP10k=('Z10', 'mean'), R15k=('R15', 'median')).reset_index()
        eski = sat.rename(columns={'KPk': 'KPk_eski', 'ZPk': 'ZPk_eski'}).drop(columns=['es_hucre_n'])
        ev = eski.merge(g, on=['zd', 'ay', 'kova'], how='left'); ev['es_n'] = ev.es_n.fillna(0)
        rng = np.random.default_rng(2921); out = {'hucre': {}, 'plasebo': {}, 'kapisiz': {}}
        for grp in ('V1', 'V2'):
            for zd in ('gunluk', 'haftalik'):
                for don in ('2016-19', '2020-22'):
                    a = ev[(ev.grup == grp) & (ev.zd == zd) & (ev.donem == {'2016-19': 'D1', '2020-22': 'D2'}[don])]
                    assert len(a) == 0 or (pd.to_datetime(a.t_tarih).dt.year.between(2016, 2019).all() if don == '2016-19' else pd.to_datetime(a.t_tarih).dt.year.between(2020, 2022).all())
                    kap = a[a.KAPI]; anah = '%s|%s|%s' % (grp, zd, don)
                    r = hucre(kap, rng); r['kapidan_gecen'] = int(len(kap)); r['essiz'] = int((kap.es_n < 10).sum()); out['hucre'][anah] = r
                    # plasebo: her olay yerine eş hücresinden rastgele kapılı kontrol barı
                    kp = kap[kap.es_n >= 10]
                    if len(kp) and grp == 'V1':
                        hav = {k: v.K.values for k, v in kk[kk.zd == zd].groupby(['ay', 'kova'])}
                        fl = [float(np.mean([rng.choice(hav[(x.ay, x.kova)]) - x.KPk for x in kp.itertuples()])) for _ in range(200)]
                        out['plasebo'][anah] = dict(ort=float(np.mean(fl)), sd=float(np.std(fl)), gercek_sira=float(np.mean(np.array(fl) <= r['Fark_K'])))
                    gec = a[~a.KAPI & a.dd2.notna()]
                    if len(gec): out['kapisiz'][anah] = dict(n=int(len(gec)), KP=float(gec.K.mean()), KPk_eski=float(gec.KPk_eski.mean()), Fark_K_eski=float((gec.K - gec.KPk_eski).mean()), ZP=float(gec.Z.mean()))
        def karar(zd):
            h = [out['hucre']['V1|%s|%s' % (zd, d)] for d in ('2016-19', '2020-22')]
            if all(x.get('TUTAR') for x in h): return 'AÇIK VERİDE ADAY (dedektör + büyük düşüş kapısı)'
            if any((not x.get('TUTAR')) and (x.get('guc') or 0) >= 0.80 for x in h): return 'TUTMADI (dedektör + büyük düşüş kapısı)'
            return 'ÖLÇÜLEMEDİ'
        out['karar'] = {zd: karar(zd) for zd in ('gunluk', 'haftalik')}
        json.dump(out, open(os.path.join(BURASI, 'bt_kapi.json'), 'w'), ensure_ascii=False, indent=1)
        for k, r in out['hucre'].items():
            if r.get('n'): print('%-22s geçen %4d eşsiz %3d n %4d | KP %.1f KPk %.1f Fark_K %+.1f [%+.1f; %+.1f] | ZP %.1f ZPk %.1f Fark_Z %+.1f | güç %.2f | TUTAR %s | ±10: KP %.1f / %.1f ZP %.1f / %.1f | R15 ortanca %+.1f / eş %+.1f' % (k, r['kapidan_gecen'], r['essiz'], r['n'], 100*r['KP'], 100*r['KPk'], 100*r['Fark_K'], 100*r['GA'][0], 100*r['GA'][1], 100*r['ZP'], 100*r['ZPk'], 100*r['Fark_Z'], r['guc'], r['TUTAR'], 100*r['KP10'], 100*r['KP10k'], 100*r['ZP10'], 100*r['ZP10k'], 100*r['R15_ortanca'], 100*r['R15k_ortanca']))
            else: print(k, 'geçen', r.get('kapidan_gecen'), 'ölçülecek olay yok')
        print('PLASEBO', {k: {a: round(100*b, 1) for a, b in v.items()} for k, v in out['plasebo'].items()})
        print('KAPIDAN GEÇMEYEN (eski eşli kontrolle)', {k: {a: (round(100*b, 1) if a != 'n' else b) for a, b in v.items()} for k, v in out['kapisiz'].items()})
        print('KARAR', out['karar'])
    except Exception:
        log.exception('bt_kapi ölçümü durdu'); raise
if __name__ == '__main__': kos()
