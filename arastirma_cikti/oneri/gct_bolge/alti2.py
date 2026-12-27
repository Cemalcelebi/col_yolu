import sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from alti import gunluk, hafta, olc
S = sys.argv[1]
B = {"FCX":"2026-11-20","SU":"2026-10-23","ABBN":"2026-10-23","ENR":"2026-10-23","DUE":"2026-12-11"}
def kural(w, t, nmin=6, nmax=20):
    o,h,l,c = [w[k].values for k in "ohlc"]
    boy=(h-l)/c; ust=np.maximum(o,c); alt=np.minimum(o,c); en=None
    for m in range(nmin, nmax+1):
        a=t-m+1
        if a<4: break
        Sn=np.median(boy[:a]); ku,ka=ust[a:t+1].max(),alt[a:t+1].min()
        yuk=(ku-ka)/np.median(c[a:t+1]); y=m//2
        d1,d2=l[a:a+y].min(),l[a+y:t+1].min(); yer=(c[t]-ka)/(ku-ka)
        if yuk<=2.5*Sn and d2>=0.99*d1 and yer>=0.5:
            en=dict(m=m, ilk=str(w.index[a].date()), kutu_S=round(yuk/Sn,2), dip=round(d2/d1,3), yer=round(yer,2), son_boy_S=round(boy[t]/Sn,2))
    return en
for ad,b0 in B.items():
    w=hafta(gunluk(ad)); a=w.index.get_loc(pd.Timestamp(b0)); r=olc(w,a,len(w)-1)
    l=w["l"].values[a:]; son4=l[-4:]
    r["son4_dip_bant"]=round((son4.max()/son4.min()-1)*100,1)
    r["en_dip_sirasi"]=int(np.argmin(l))+1
    r["kural"]=kural(w,len(w)-1)
    print(ad, json.dumps(r, ensure_ascii=False))
    print(w.tail(11).round(2).to_string())
