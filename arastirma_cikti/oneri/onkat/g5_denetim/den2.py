import sys,os,re,html,gzip,json,time,urllib.request,collections
import pandas as pd
S=sys.argv[1]; P=f'{S}/g5d1/paket/raw'
C=dict(NAMS=1936258,FDMT=1650648,CPIX=1087294,XNCR=1326732,SATL=1874315,AGIO=1439222,RHLD=2039497,RXRX=1601830,NUVB=1811063,BCYC=1761612,KROS=1664710,ETON=1710340,INR=2029118,EGY=894627,VOYG=1788060,BKSY=1753539,ANGX=1865200,RPAY=1720592,GEVO=1392380,GNK=1326200,TRC=96869,REPX=1001614,EVC=1109116,LGN=2052568,AII=2007587,ABEO=318306,DGXX=1854368,QMLS=2084026)
UA={'User-Agent':'col-yolu-arastirma/1.0','Accept-Encoding':'gzip'}
def getj(kind,cik):
    fn=f'{S}/g5/{"cf" if kind=="cf" else "sub"}/{kind}_{cik}.json.gz'
    if not os.path.exists(fn):
        u=f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json' if kind=='cf' else f'https://data.sec.gov/submissions/CIK{cik:010d}.json'
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60); b=r.read()
        if r.headers.get('Content-Encoding')!='gzip': b=gzip.compress(b)
        open(fn,'wb').write(b); time.sleep(0.2)
    return json.load(gzip.open(fn))
files=set(os.listdir(P))
accform={}; # acc -> (sembol, form, date, primaryDoc)
for s,c in C.items():
    j=getj('sub',c); rc=j.get('recent') or j['filings']['recent']
    for f,d,a,pdc in zip(rc['form'],rc['filingDate'],rc['accessionNumber'],rc['primaryDocument']):
        accform.setdefault(a,(s,f,d,pdc))
# 3) accession / form / birincil belge
say=collections.Counter(); yabanci=[]
for fn in files:
    a,doc=fn.split('__',1)
    if a not in accform: say['acc_submissions_yok']+=1; yabanci.append(fn); continue
    s,f,d,pdc=accform[a]
    base=pdc.rsplit('/',1)[-1]
    say['birincil' if doc==base else 'ek']+=1
print('dosya',len(files),dict(say)); print('submissions disi ornek',yabanci[:5])
# 2) XBRL butunluk
CONC={'Revenues','RevenueFromContractWithCustomerExcludingAssessedTax','NetIncomeLoss','Assets'}
def ctxs(t):
    out={}
    for m in re.finditer(r'(?is)<xbrli:context[^>]*id="([^"]+)"[^>]*>(.*?)</xbrli:context>',t):
        cid,body=m.group(1),m.group(2)
        seg='xbrldi:explicitMember' in body or 'xbrldi:typedMember' in body
        st=re.search(r'<xbrli:startDate>([^<]+)',body); en=re.search(r'<xbrli:endDate>([^<]+)',body); ins=re.search(r'<xbrli:instant>([^<]+)',body)
        out[cid]=(seg,st.group(1).strip() if st else None,(en or ins).group(1).strip() if (en or ins) else None)
    return out
def val(attrs,inner):
    s=re.sub(r'<[^>]+>','',inner).strip().replace(',','')
    if s in ('','-','—','–'): v=0.0
    else:
        try: v=float(s)
        except: return None
    sc=re.search(r'scale="(-?\d+)"',attrs); v*=10**int(sc.group(1)) if sc else 1
    if re.search(r'sign="-"',attrs): v=-v
    return v
cf={}
rows=[]
for fn in sorted(files):
    a,doc=fn.split('__',1)
    if a not in accform: continue
    s,f,d,pdc=accform[a]
    if f not in ('10-K','10-Q') or doc!=pdc.rsplit('/',1)[-1]: continue
    t=open(f'{P}/{fn}',encoding='utf8',errors='replace').read()
    cx=ctxs(t)
    if s not in cf: cf[s]=getj('cf',C[s])['facts']
    facts=cf[s]
    for m in re.finditer(r'(?is)<ix:nonFraction([^>]*)>(.*?)</ix:nonFraction>',t):
        attrs,inner=m.group(1),m.group(2)
        nm=re.search(r'name="([^"]+)"',attrs).group(1)
        pre,loc=nm.split(':',1)
        if pre!='us-gaap' or loc not in CONC: continue
        cr=re.search(r'contextRef="([^"]+)"',attrs).group(1)
        if cr not in cx or cx[cr][0]: continue
        v=val(attrs,inner)
        if v is None: continue
        _,st,en=cx[cr]
        U=facts.get('us-gaap',{}).get(loc,{}).get('units',{}).get('USD',[])
        cand=[x['val'] for x in U if x.get('accn')==a and x.get('end')==en and x.get('start')==st]
        if not cand: rows.append((s,a,f,loc,'cf_yok',v,None)); continue
        ok=any(abs(c-v)<=max(1000,abs(c)*0.005) for c in cand)
        rows.append((s,a,f,loc,'esit' if ok else 'FARKLI',v,cand[0]))
r=pd.DataFrame(rows,columns=['sembol','acc','form','kavram','sonuc','belge','cf'])
r.to_csv(f'{S}/g5d1k/butunluk.csv',index=False)
print('belge sayisi',r.acc.nunique(),'olgu',len(r)); print(r.sonuc.value_counts())
print(r.groupby('acc').sonuc.apply(lambda x:(x=='esit').sum()).describe())
print('esit olgusu olmayan belge:',sorted(set(r.acc)-set(r[r.sonuc=='esit'].acc)))
print(r[r.sonuc=='FARKLI'].head(10).to_string())
