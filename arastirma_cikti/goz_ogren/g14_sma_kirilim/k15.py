import pandas as pd, numpy as np, sys
D='/mnt/user-data/uploads/default-workspace/g14/'
f=pd.read_csv(D+'g14_fiyat.csv.gz',usecols=['sembol','tarih','acilis','yuksek','dusuk','kapanis'])
f['tarih']=pd.to_datetime(f['tarih']);f=f.sort_values(['sembol','tarih'])
A={}
for s,g in f.groupby('sembol',sort=False):
    c=g.kapanis.values;lr=np.r_[np.nan,np.diff(np.log(c))]
    A[s]=dict(t=g.tarih.values,o=g.acilis.values,h=g.yuksek.values,l=g.dusuk.values,c=c,
              s200=pd.Series(c).rolling(200).mean().values,
              vol=pd.Series(lr).rolling(60).std().values,
              wd=g.tarih.dt.isocalendar().week.values.astype(int)*10000+g.tarih.dt.isocalendar().year.values.astype(int))
def ix(a,t): return int(np.searchsorted(a['t'],np.datetime64(t)))
def yol(a,j0,stop=None,H=15):
    # entry at open of j0; window j0..j0+H-1
    if j0+H-1>=len(a['c']): return None
    G=a['o'][j0];h=a['h'][j0:j0+H];l=a['l'][j0:j0+H];c=a['c'][j0+H-1]
    def first(up,dn):
        iu=np.argmax(h>=up) if (h>=up).any() else 99; idn=np.argmax(l<=dn) if (l<=dn).any() else 99
        if iu==99 and idn==99: return 0
        return 1 if iu<idn else -1
    r=dict(G=G,R15=c/G-1,u5=(h.max()>=G*1.05),u10=(h.max()>=G*1.10),d5=(l.min()<=G*0.95),p5m5=first(G*1.05,G*0.95))
    if stop is not None:
        r['h5']=first(G*1.05,stop)==1 if G>stop else False
        r['h10']=first(G*1.10,stop)==1 if G>stop else False
    return r
o=pd.read_csv(D+'g14_olay_v1.csv',parse_dates=['t']);k=pd.read_csv(D+'g14_kontrol_v1.csv',parse_dates=['t'])
rows=[]
for r in o.itertuples():
    a=A[r.sembol];j=ix(a,r.t);assert a['t'][j]==np.datetime64(r.t)
    stop=a['s200'][j]*0.98;y=yol(a,j+1,stop)
    if y is None: continue
    z=np.log(a['c'][j+15]/a['o'][j+1])/(a['vol'][j]*np.sqrt(15))
    d=1-stop/a['o'][j+1]
    # bekleme
    wk=a['wd'];w0=wk[j];
    fr=[i for i in range(j,min(j+30,len(a['c'])-1)) if wk[i]!=wk[i+1]]  # last day of each week from t's week
    g2=g3=None
    if len(fr)>=1 and a['c'][fr[0]]>a['s200'][fr[0]]: g2=yol(a,fr[0]+1)
    if len(fr)>=3 and all(a['c'][fr[q]]>a['s200'][fr[q]] for q in range(3)): g3=yol(a,fr[2]+1)
    rows.append(dict(olay_id=r.olay_id,t=r.t,bant=r.bant,z=z,d=d,**y,
        g2=g2 is not None,g2p=(g2['p5m5'] if g2 else np.nan),g2R=(g2['R15'] if g2 else np.nan),g2u5=(g2['u5'] if g2 else np.nan),g2pr=(g2['G']/a['o'][j+1]-1 if g2 else np.nan),
        g3=g3 is not None,g3p=(g3['p5m5'] if g3 else np.nan),g3R=(g3['R15'] if g3 else np.nan),g3u5=(g3['u5'] if g3 else np.nan),g3pr=(g3['G']/a['o'][j+1]-1 if g3 else np.nan)))
E=pd.DataFrame(rows).set_index('olay_id')
kr=[]
for r in k.itertuples():
    if r.olay_id not in E.index: continue
    a=A[r.sembol];j=ix(a,r.t)
    if j+15>=len(a['c']) or a['t'][j]!=np.datetime64(r.t): continue
    G=a['o'][j+1];stop=G*(1-E.at[r.olay_id,'d'])
    y=yol(a,j+1,stop);z=np.log(a['c'][j+15]/G)/(a['vol'][j]*np.sqrt(15))
    kr.append(dict(olay_id=r.olay_id,z=z,**y))
K=pd.DataFrame(kr)
E.to_csv('/tmp/k15/olay15.csv');K.to_csv('/tmp/k15/kontrol15.csv',index=False)
print(len(E),len(K),K.groupby('olay_id').size().describe()[['min','mean']].round(2).to_dict())
