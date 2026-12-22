import pandas as pd,numpy as np
E=pd.read_pickle('/tmp/sicra.pkl'); U='/mnt/user-data/uploads/default-workspace/'
f=pd.read_csv(U+'g14/g14_fiyat.csv.gz',usecols=['sembol','tarih','kapanis'],parse_dates=['tarih']).sort_values(['sembol','tarih'])
f['r']=f.groupby('sembol',sort=False).kapanis.pct_change(); f['vol']=f.groupby('sembol',sort=False).r.transform(lambda s:s.rolling(60).std().shift(1))
E=E.merge(f[['sembol','tarih','vol']],on=['sembol','tarih'])
E['ay']=E.tarih.dt.to_period('M'); E['vd']=E.groupby('ay').vol.transform(lambda s:pd.qcut(s,20,labels=False,duplicates='drop'))
for h in ('kapanis','c1','c5','c15'): E['r'+h]=E[h]/E.acilis-1
T=E[E.rc15.notna()]
tab=T.groupby(['ay','vd']).agg(o=('rc15','mean'),m=('rc15','median'),a=('rc15',lambda s:(s>0).mean()),p=('rc15',lambda s:(s>=.1).mean()),n=('rc15',lambda s:(s<=-.1).mean())).reset_index()
def yaz(x,ad):
    x=x[x.rc15.notna()]; y=x.merge(tab,on=['ay','vd'],suffixes=('','_e'))
    fark=(y.rc15-y.o); ay=y.groupby('ay').apply(lambda d:pd.Series({'s':(d.rc15-d.o).sum(),'k':len(d)}),include_groups=False)
    rng=np.random.default_rng(1); B=[]
    for _ in range(2000):
        q=ay.iloc[rng.integers(0,len(ay),len(ay))]; B.append(q.s.sum()/q.k.sum())
    print(ad,len(y),f'aynı gün artı {np.mean(x.rkapanis>0):.0%} orta {x.rkapanis.median():+.1%} | 15g orta {x.rc15.median():+.1%}/{y.m.mean():+.1%} artı {np.mean(x.rc15>0):.0%}/{y.a.mean():.0%} >=10 {np.mean(x.rc15>=.1):.0%}/{y.p.mean():.0%} <=-10 {np.mean(x.rc15<=-.1):.0%}/{y.n_e.mean():.0%} | ort fark {fark.mean():+.1%} [{np.percentile(B,2.5):+.1%};{np.percentile(B,97.5):+.1%}]')
G=E[E.bos>=.2]
yaz(G,'boşluk>=20 hepsi'); yaz(G[G.haber],'haberli'); yaz(G[~G.haber],'habersiz')
b2=G[G.haber&G['it'].fillna('').str.contains('2.02',regex=False)]; yaz(b2,'bilanço'); yaz(G[G.haber&~G['it'].fillna('').str.contains('2.02',regex=False)],'bilanço dışı bildirim')
for a,z in ((2014,2019),(2020,2024)): yaz(b2[(b2.tarih.dt.year>=a)&(b2.tarih.dt.year<=z)],f'bilanço {a}-{z}')
# gün içi dahil herhangi bildirim
b=pd.read_csv(U+'g16/g16_bildirim_tam_v1.csv.gz',usecols=['sembol','form','acceptanceDateTime'],dtype=str); b=b[b.form.isin(['8-K','6-K'])]
t=pd.to_datetime(b.acceptanceDateTime,utc=True).dt.tz_convert('America/New_York'); d=t.dt.normalize().dt.tz_localize(None); b['gun']=np.where(t.dt.hour>=16,d+pd.Timedelta(days=1),d); b['gun']=pd.to_datetime(b.gun)
gl=np.array(sorted(E.tarih.unique()),dtype='datetime64[ns]'); ix=np.searchsorted(gl,b.gun.values.astype('datetime64[ns]')); ok=ix<len(gl); b=b[ok]; b['gun']=gl[ix[ok]]
s=b.drop_duplicates(['sembol','gun'])[['sembol','gun']].rename(columns={'gun':'tarih'}); s['her']=True
J=E[E.kap>=.2].merge(s,on=['sembol','tarih'],how='left'); print('kapanış >=+20 gün',len(J),'açılıştan önce bildirimli',f'{J.haber.mean():.0%}','gün içi dahil',f'{J.her.notna().mean():.0%}', 'yıl başına',round(len(J)/10.9))
for q in (.2,.4,.6,.8,1): print(q,(E.kap>=q).sum(),f'{((E.bos>=q/2)&(E.kap>=q)).sum()/(E.kap>=q).sum():.0%} yarısı açılışta')
