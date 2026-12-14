import sys,os,re,html,gzip,json,time,urllib.request,collections
import pandas as pd
S=sys.argv[1]; P=f'{S}/g5d1/paket/raw'
o=pd.read_csv(f'{S}/g5d1/ozut_v2.csv')
C=dict(NAMS=1936258,FDMT=1650648,CPIX=1087294,XNCR=1326732,SATL=1874315,AGIO=1439222,RHLD=2039497,RXRX=1601830,NUVB=1811063,BCYC=1761612,KROS=1664710,ETON=1710340,INR=2029118,EGY=894627,VOYG=1788060,BKSY=1753539,ANGX=1865200,RPAY=1720592,GEVO=1392380,GNK=1326200,TRC=96869,REPX=1001614,EVC=1109116,LGN=2052568,AII=2007587,ABEO=318306,DGXX=1854368,QMLS=2084026)
def norm(t,ixh=True):
    t=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1\s*>',' ',t)
    if ixh: t=re.sub(r'(?is)<ix:header>.*?</ix:header>',' ',t)
    t=re.sub(r'(?s)<[^>]+>',' ',t); t=html.unescape(t)
    t=t.replace('​',' ').replace('\xa0',' ')
    return re.sub(r'\s+',' ',t).strip()
cache={}
def txt(fn,ixh=True):
    k=(fn,ixh)
    if k not in cache:
        cache[k]=norm(open(f'{P}/{fn}',encoding='utf8',errors='replace').read(),ixh)
    return cache[k]
files=set(os.listdir(P)); byacc=collections.defaultdict(list)
for f in files: byacc[f.split('__')[0]].append(f)
res=[]
q=o[o.alinti.notna()&o.belge_url.notna()]
for i,r in q.iterrows():
    fn=f"{r.accession}__{str(r.belge_url).rsplit('/',1)[-1]}"
    a=re.sub(r'\s+',' ',html.unescape(str(r.alinti)).replace('​',' ').replace('\xa0',' ')).strip()
    if fn not in files: res.append((i,r.sembol,r.alan_kodu,'DOSYA_YOK')); continue
    if a in txt(fn): res.append((i,r.sembol,r.alan_kodu,'BULUNDU')); continue
    if a in txt(fn,False): res.append((i,r.sembol,r.alan_kodu,'BULUNDU_ixh')); continue
    if a.lower() in txt(fn).lower(): res.append((i,r.sembol,r.alan_kodu,'BULUNDU_harf')); continue
    if any(a in txt(g) for g in byacc[str(r.accession)] if g!=fn): res.append((i,r.sembol,r.alan_kodu,'BASKA_DOSYADA')); continue
    res.append((i,r.sembol,r.alan_kodu,'YOK'))
d=pd.DataFrame(res,columns=['satir','sembol','alan','sonuc']); d.to_csv(f'{S}/g5d1k/alinti_sonuc.csv',index=False)
print('alinti satiri',len(q)); print(d.sonuc.value_counts())
print(pd.crosstab(d.sembol,d.sonuc).loc[lambda x: (x.drop(columns=[c for c in ['BULUNDU'] if c in x.columns]).sum(axis=1))>0])
print(d[d.sonuc!='BULUNDU'].groupby('alan').size())
for _,x in d[d.sonuc.isin(['YOK','DOSYA_YOK'])].head(8).iterrows():
    r=o.loc[x.satir]; print('  ',x.sonuc,r.sembol,r.alan_kodu,r.accession,str(r.belge_url)[-40:],'|',str(r.alinti)[:100])
