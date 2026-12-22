import pandas as pd,numpy as np
U='/mnt/user-data/uploads/default-workspace/'
f=pd.read_csv(U+'g14/g14_fiyat.csv.gz',parse_dates=['tarih']).sort_values(['sembol','tarih'])
g=f.groupby('sembol',sort=False)
f['pc']=g.kapanis.shift(1); f['dv']=(f.kapanis*f.hacim); f['dv20']=f.groupby('sembol',sort=False).dv.transform(lambda s:s.rolling(20).median().shift(1))
for h in (1,5,15): f[f'c{h}']=g.kapanis.shift(-h)
f['n']=g.cumcount()
f['bos']=f.acilis/f.pc-1; f['kap']=f.kapanis/f.pc-1; f['yuk']=f.yuksek/f.pc-1
E=f[(f.tarih<'2024-12-01')&(f.n>=60)&(f.dv20>=2e5)&(f.pc>=1)&(f.hacim>0)&(f.bos<4)&(f.kap<4)].copy()
b=pd.read_csv(U+'g16/g16_bildirim_tam_v1.csv.gz',usecols=['sembol','form','acceptanceDateTime','items'],dtype=str)
b=b[b.form.isin(['8-K','6-K'])]
t=pd.to_datetime(b.acceptanceDateTime,utc=True).dt.tz_convert('America/New_York')
# haber: önceki kapanış 16:00 .. bugün 09:30 NY -> işlem günü
d=t.dt.normalize().dt.tz_localize(None); dk=t.dt.hour*60+t.dt.minute
b['gun']=np.where(dk>=960,d+pd.Timedelta(days=1),d); b['gun']=pd.to_datetime(b.gun); b['acilis_once']=(dk<570)|(dk>=960)
gunler=np.array(sorted(E.tarih.unique()),dtype='datetime64[ns]')
ix=np.searchsorted(gunler,b.gun.values.astype('datetime64[ns]')); ok=ix<len(gunler); b=b[ok].copy(); b['gun']=gunler[ix[ok]]
b=b[b.acilis_once]; h=b.groupby(['sembol','gun'])['items'].agg(lambda s:','.join(x for x in s if isinstance(x,str))).rename('it')
E=E.merge(h,left_on=['sembol','tarih'],right_index=True,how='left'); E['haber']=E['it'].notna()
yil=(E.tarih.max()-E.tarih.min()).days/365.25
print('hisse',E.sembol.nunique(),'gün',len(E),'yıl',round(yil,1))
print('\nA) GÜN KAPANIŞI bandı: sayı, yılda, SEC bildirimi olan, açılışta zaten gelen pay (ortanca)')
for a,z in ((.2,.4),(.4,.6),(.6,.8),(.8,1),(1,9)):
    x=E[(E.kap>=a)&(E.kap<z)]; print(f'+%{a*100:.0f}-{z*100:.0f}',len(x),round(len(x)/yil,1),f'{x.haber.mean():.0%}',f'{(x.bos/x.kap).median():.0%}')
def oz(x,ad):
    r=[ad,len(x)]
    for c in ('kapanis','c1','c5','c15'):
        y=(x[c]/x.acilis-1).dropna(); r.append(f'{c}: ort {y.mean():+.1%} orta {y.median():+.1%} art {np.mean(y>0):.0%} >=10 {np.mean(y>=.1):.0%} <=-10 {np.mean(y<=-.1):.0%}')
    print(' | '.join(map(str,r)))
print('\nB) AÇILIŞTA boşluklu (açılışta bilinir), açılıştan al')
for a,z in ((.1,.2),(.2,.4),(.4,9)):
    for hb in (True,False): oz(E[(E.bos>=a)&(E.bos<z)&(E.haber==hb)],f'boşluk {a:.0%}-{z:.0%} haber={hb}')
print('\nC) boşluk>=%20 ve haber: madde türü')
G=E[(E.bos>=.2)&E.haber]
for ad,k in (('2.02 bilanço',lambda s:'2.02' in s),('1.01 sözleşme (bilanço yok)',lambda s:'1.01' in s and '2.02' not in s),('7.01/8.01 duyuru (öteki yok)',lambda s:('8.01' in s or '7.01' in s) and '2.02' not in s and '1.01' not in s)): oz(G[G['it'].map(k)],ad)
print('\nD) eş taban: bütün günler'); oz(E,'hepsi')
print('\nE) 2.02/1.01/8.01 bildirimi olan bütün sabahlar: boşluk dağılımı')
for ad,k in (('bilanço',lambda s:'2.02' in s),('sözleşme',lambda s:'1.01' in s and '2.02' not in s),('duyuru',lambda s:('8.01' in s or '7.01' in s) and '2.02' not in s and '1.01' not in s)):
    x=E[E.haber]; x=x[x['it'].map(k)]; print(ad,len(x),*(f'gün içi yüksek>=+{q:.0%}: {np.mean(x.yuk>=q):.2%}' for q in (.2,.4,.6,1)))
E.to_pickle('/tmp/sicra.pkl')
