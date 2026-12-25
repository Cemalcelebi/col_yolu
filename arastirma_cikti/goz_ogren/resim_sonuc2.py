import numpy as np, pandas as pd
rng=np.random.default_rng(21)
w=pd.read_csv('/tmp/rs/taban_w.csv',index_col=0).iloc[:,0].values;oc=pd.read_csv('/tmp/rs/taban_olcek.csv',index_col=0);F=['f1','f2','f3','f4']
def olc(d,kol,ad):
    d=d.copy();d['q']=d.groupby('t')[kol].transform(lambda x:np.ceil(x.rank(pct=True)*10).clip(1,10));U=d[d.q==10];A=d[d.q==1];f=lambda X:X[X.q==10].r.mean()-X[X.q==1].r.mean()
    d['ay']=d.t.dt.to_period('M').astype(str);ay=d.ay.unique();gr={a:d[d.ay==a] for a in ay};bt=[f(pd.concat([gr[a] for a in rng.choice(ay,len(ay))])) for _ in range(1000)]
    print('%-34s üst-alt %+5.2f [%+.2f; %+.2f] | üst: uçan %.1f%%, sert düşen %.1f%%, ortanca %+.1f%% | alt: uçan %.1f%%, sert düşen %.1f%%, ortanca %+.1f%%'%(ad,100*f(d),100*np.percentile(bt,5),100*np.percentile(bt,95),100*(U.p>=.95).mean(),100*(U.p<=.15).mean(),100*U.r.median(),100*(A.p>=.95).mean(),100*(A.p<=.15).mean(),100*A.r.median()))
def art(d,y,xs):
    A=np.c_[np.ones(len(d)),d[xs].values];b=np.linalg.lstsq(A,d[y].values,rcond=None)[0];return d[y].values-A@b
for pz in ('abd','avr'):
    d=pd.read_csv('/tmp/rs/sinama_%s.csv'%pz,parse_dates=['t']).rename(columns={'puan':'M1'});d['M2']=np.load('/tmp/rs/M2_%s.npy'%pz);d['M12']=np.load('/tmp/rs/M12_%s.npy'%pz)
    d=d[d.t<='2026-06-30'].dropna(subset=F+['r']).copy();Z=((d[F]-oc.mu)/oc.sd).clip(-5,5).values;d['taban']=w[0]+Z@w[1:]
    d['ek']=art(d,'M12',['M1','M2']);d['ek_taban']=art(d,'M12',['taban']);d['ort']=(d.M1.rank()+d.M2.rank())
    print('==',pz.upper(),'n',len(d),'| ilişkiler M1-M2 %.2f, M12-M1 %.2f, M12-M2 %.2f'%(d.M1.corr(d.M2),d.M12.corr(d.M1),d.M12.corr(d.M2)))
    for k,a in (('M1','M1 Midas 1Y (haftalık)'),('M2','M2 Midas 6A (günlük)'),('M12','M12 ikisi birlikte'),('ort','M1 + M2 sıra ortalaması'),('ek','BİRLİKTE GÖRMENİN EKLEDİĞİ'),('ek_taban','M12 nin 4 sayıya eklediği'),('taban','taban (4 sayı)')): olc(d,k,a)
