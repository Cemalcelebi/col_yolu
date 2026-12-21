import json, sys, pandas as pd, numpy as np
from zoneinfo import ZoneInfo
ET=ZoneInfo('America/New_York')
gn=sys.argv[1]
h=pd.read_csv(f'/mnt/user-data/uploads/default-workspace/{gn}/{gn}_haber_v1.csv',dtype={'items':str})
key=json.load(open(sys.argv[2]))['anahtar']
print('satir',len(h),'kolon',list(h.columns))
ev=h.groupby('kod').agg(sembol=('sembol','first'),t=('t','first'),n=('kod','size'))
bad=[k for k,r in ev.iterrows() if key[k]['sembol']!=r.sembol or key[k]['t']!=r.t]
print('olay',len(ev),'anahtarla uyumsuz',bad, 'kaynak',h.kaynak.value_counts().to_dict())
f=pd.read_csv('/mnt/user-data/uploads/default-workspace/g14/g14_fiyat.csv.gz',usecols=['sembol','tarih'],parse_dates=['tarih'])
f=f[f.sembol.isin(ev.sembol)]
cal={s:sorted(d.tarih) for s,d in f.groupby('sembol')}
def bil(s,acc):
    ts=pd.Timestamp(acc)
    if ts.tzinfo is None: ts=ts.tz_localize('UTC')
    e=ts.tz_convert(ET); d=pd.Timestamp(e.date())
    c=cal[s]
    if e.hour<16 and d in c: return d
    nxt=[x for x in c if x>d]; return nxt[0] if nxt else None
fark=0; satirsay=0; eksik=[]; fazla=[]
for kod,r in ev.iterrows():
    s=r.sembol; t=pd.Timestamp(r.t); c=cal[s]; j=c.index(t)
    lo=c[max(0,j-30)]; hi=c[min(len(c)-1,j+15)]
    d=json.load(open(f'/mnt/user-data/uploads/deepseek/g10/ham/{s}_subs.json'))['filings']['recent']
    beklenen={}
    for i,a in enumerate(d['accessionNumber']):
        b=bil(s,d['acceptanceDateTime'][i])
        if b is not None and lo<=b<=hi: beklenen[a]=(b,c.index(b)-j)
    g=h[(h.kod==kod)]
    gelen=set(g.accn_veya_url.astype(str))
    eksik+= [(kod,a) for a in beklenen if a not in gelen]
    fazla+= [(kod,a) for a in gelen if a not in beklenen]
    for x in g.itertuples():
        a=str(x.accn_veya_url)
        if a in beklenen:
            satirsay+=1
            b,k=beklenen[a]
            if str(b.date())!=str(x.bilinme)[:10] or int(x.k)!=k: fark+=1
print('denetlenen satir',satirsay,'bilinme/k farki',fark)
print('beklenip gelmeyen',len(eksik),eksik[:10]); print('fazla gelen',len(fazla),fazla[:10])
print('k araligi',h.k.min(),h.k.max(),' k<=0 satir',int((h.k<=0).sum()))
