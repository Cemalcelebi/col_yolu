import pandas as pd, json, gzip, os, sys
k=pd.read_csv('deepseek_g2_kapilar_v2.csv')
def ok1(c): return k[c].isna() | (k[c]==1)
m=(k.kacinma_gecti==1)&(k.buyukluk_gecti==1)&ok1('pist_gecti')&ok1('seyrelme_gecti')&(k.b1_gecti!=1)&(k.devralma_suphe!=1)&k.sic.notna()&~k.sic.between(6000,6799)
m2=m&(k.gelir_ttm.isna()|(k.gelir_ttm<20e6))
print('filtre (SIC bos degil):',m.sum(),' + gelir<20M ya da bos:',m2.sum())
h=k[m2]
sub=sys.argv[1]; eksik=[]; rows=[]
for _,r in h.iterrows():
    p=f'{sub}/sub_{r.cik}.json.gz'
    if not os.path.exists(p): eksik.append(r.sembol); continue
    j=json.load(gzip.open(p)); f=j['filings']['recent']
    for i,frm in enumerate(f['form']):
        if frm.startswith('8-K') and '1.01' in (f['items'][i] or '') and '2025-12-12'<=f['filingDate'][i]<='2026-12-12':
            rows.append((r.sembol,f['filingDate'][i],f['accessionNumber'][i],f['items'][i]))
print('submissions eksik:',len(eksik),eksik[:20])
d=pd.DataFrame(rows,columns=['sembol','tarih','acc','items'])
print('1.01 bildirimli sirket:',d.sembol.nunique(),' satir:',len(d))
d.to_csv(os.path.join(os.path.dirname(os.path.dirname(sub)),'b2k','b2_bagimsiz.csv'),index=False)
v1=pd.read_csv('deepseek_g5_b2_havuz_v1.csv')
print('v1 adlar yeni havuzda:',v1.sembol.isin(h.sembol).sum(),'/',v1.sembol.nunique())
