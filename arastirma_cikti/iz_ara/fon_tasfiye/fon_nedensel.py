# -*- coding: utf-8 -*-
"""Geleceği bilmeyen kural: zirveden en az %50 düşmüş fon hissesinde, tavan olmayan günden sonra gelen ilk tavan kapanışının
ertesi günü (gün kilitli değilse) açılıştan al. Sonuç: 10 işlem günü sonra ve bugüne; olay tarihi 1 Kasım öncesi / sonrası ayrı. BİLGİ sayımı."""
import numpy as np, pandas as pd
d=pd.read_csv("g9_fiyat_v1.csv").dropna(subset=["close"]).sort_values(["sembol","gun"]); R=[]
for s,g in d.groupby("sembol"):
    if s=="XU100": continue
    g=g.reset_index(drop=True); c=g.close.values; o=g.open.values; n=len(g)
    chg=np.r_[np.nan,c[1:]/c[:-1]-1]; kil=g.high.values==g.low.values; zir=np.maximum.accumulate(c)
    for j in range(2,n-1):
        if chg[j]>=0.09 and not (chg[j-1]>=0.09) and c[j]<=zir[j]*0.5 and not kil[j+1]:
            e=o[j+1]; k=min(j+11,n-1)
            R.append(dict(sembol=s,gun=g.gun[j+1],giris=e,r10=c[k]/e-1 if j+11<=n-1 else np.nan,bugun=c[-1]/e-1,en_dusuk=c[j+1:].min()/e-1))
r=pd.DataFrame(R); r.to_csv("fon_nedensel.csv",index=False)
for ad,m in [("1 Kasım öncesi",r.gun<"2026-11-01"),("1 Kasım ve sonrası",r.gun>="2026-11-01")]:
    x=r[m]; print(ad,"olay",len(x),"hisse",x.sembol.nunique(),"| 10 gün: ort %.3f ortanca %.3f artıda %d/%d"%(x.r10.mean(),x.r10.median(),(x.r10>0).sum(),x.r10.notna().sum()),"| bugüne: ort %.3f ortanca %.3f artıda %d"%(x.bugun.mean(),x.bugun.median(),(x.bugun>0).sum()),"| en düşük ortanca %.3f; -%%30 altı %d"%(x.en_dusuk.median(),(x.en_dusuk<=-0.3).sum()))
print(pd.read_csv("fon_tablo.csv").dip_gun.value_counts().sort_index().to_string())
