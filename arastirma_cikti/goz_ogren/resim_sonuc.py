import numpy as np, pandas as pd
rng=np.random.default_rng(11)
w=pd.read_csv('/tmp/rs/taban_w.csv',index_col=0).iloc[:,0].values;oc=pd.read_csv('/tmp/rs/taban_olcek.csv',index_col=0);F=['f1','f2','f3','f4']
def oku(yol):
    d=pd.read_csv(yol,parse_dates=['t']);d=d[d.t<='2026-06-30'].dropna(subset=F+['r']).copy()
    Z=((d[F]-oc.mu)/oc.sd).clip(-5,5).values;d['taban']=w[0]+Z@w[1:]
    b=np.polyfit(d.taban,d.puan,1);d['artik']=d.puan-(b[0]*d.taban+b[1]);return d
def olc(d,kol,ad):
    d=d.copy();d['q']=d.groupby('t')[kol].transform(lambda x:np.ceil(x.rank(pct=True)*10).clip(1,10))
    U=d[d.q==10];A=d[d.q==1];f=lambda X:X[X.q==10].r.mean()-X[X.q==1].r.mean()
    d['ay']=d.t.dt.to_period('M').astype(str);ay=d.ay.unique();gr={a:d[d.ay==a] for a in ay}
    bt=[f(pd.concat([gr[a] for a in rng.choice(ay,len(ay))])) for _ in range(1000)]
    print('%-22s üst-alt ortalama %+5.2f puan [%+.2f; %+.2f] | üst onda bir: n %d, ort %+.1f%%, ortanca %+.1f%%, uçan %.1f%%, sert düşen %.1f%% | alt onda bir: ort %+.1f%%, ortanca %+.1f%%, uçan %.1f%%, sert düşen %.1f%% | sıra ilişkisi %.3f'%(ad,100*f(d),100*np.percentile(bt,5),100*np.percentile(bt,95),len(U),100*U.r.mean(),100*U.r.median(),100*(U.p>=.95).mean(),100*(U.p<=.15).mean(),100*A.r.mean(),100*A.r.median(),100*(A.p>=.95).mean(),100*(A.p<=.15).mean(),d[[kol,'p']].corr(method='spearman').iloc[0,1]))
for pz in ('abd','avr'):
    d=oku('/tmp/rs/sinama_%s.csv'%pz);print('==',pz.upper(),'n',len(d),'hafta',d.t.nunique(),'| resim-taban puan ilişkisi %.2f'%d[['puan','taban']].corr().iloc[0,1])
    olc(d,'puan','RESİM');olc(d,'taban','TABAN (4 sayı)');olc(d,'artik','RESMİN EKLEDİĞİ')
    for y in sorted(d.t.dt.year.unique()):
        e=d[d.t.dt.year==y].copy();e['q']=e.groupby('t').puan.transform(lambda x:np.ceil(x.rank(pct=True)*10).clip(1,10));print('   %d resim üst-alt %+.1f'%(y,100*(e[e.q==10].r.mean()-e[e.q==1].r.mean())),end='')
    print()
