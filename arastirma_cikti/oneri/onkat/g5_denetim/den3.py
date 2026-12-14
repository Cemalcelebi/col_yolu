import sys,os,re,gzip,json,collections
import xml.etree.ElementTree as ET
import pandas as pd
S=sys.argv[1]; P=f'{S}/g5d1/paket/raw'
o=pd.read_csv(f'{S}/g5d1/ozut_v2.csv')
C=dict(NAMS=1936258,AGIO=1439222,BKSY=1753539)
files=os.listdir(P)
for s,c in C.items():
    j=json.load(gzip.open(f'{S}/g5/sub/sub_{c}.json.gz')); rc=j.get('recent') or j['filings']['recent']
    accs=[(a,d) for f,d,a in zip(rc['form'],rc['filingDate'],rc['accessionNumber']) if f in('4','4/A')]
    tot=collections.defaultdict(lambda:[0.0,0.0]); n=0; eksik=0; dates=[]
    for a,d in accs:
        fx=[f for f in files if f.startswith(a+'__') and f.endswith('.xml')]
        if not fx:
            if d>='2025-12-12': eksik+=1
            continue
        n+=1; dates.append(d)
        r=ET.parse(f'{P}/{fx[0]}').getroot()
        name=r.findtext('.//reportingOwner/reportingOwnerId/rptOwnerName','').strip()
        for t in r.findall('.//nonDerivativeTable/nonDerivativeTransaction'):
            code=t.findtext('.//transactionCoding/transactionCode','').strip()
            if code not in('P','S'): continue
            sh=float(t.findtext('.//transactionAmounts/transactionShares/value') or 0)
            pr=float(t.findtext('.//transactionAmounts/transactionPricePerShare/value') or 0)
            tot[(name,code)][0]+=sh; tot[(name,code)][1]+=sh*pr
    g=o[(o.sembol==s)&(o.alan_kodu=='G10')]
    ds={}
    for x in g['not'].astype(str):
        m=re.match(r'(.*) kod ([PS]) adet ([\d.]+) tutar ([\d.]+)',x)
        if m: ds[(m.group(1).strip(),m.group(2))]=(float(m.group(3)),float(m.group(4)))
    print(s,'pakette form4',n,'tarih',min(dates) if dates else None,max(dates) if dates else None,'paketde olmayan(365g)',eksik,'| ben kisi-kod',len(tot),'DS',len(ds))
    es=0
    for k,(sh,amt) in tot.items():
        dv=ds.get(k)
        if dv and abs(dv[0]-sh)<0.5 and abs(dv[1]-amt)<=max(1,amt*0.001): es+=1
        else: print('   fark',k,round(sh),round(amt,2),'DS',dv)
    print('   esit',es,'/',len(tot),' DS fazlasi',[k for k in ds if k not in tot][:5])
    nets=g[g['not'].astype(str).str.contains('net',case=False)]
    print('   DS net satirlari:',nets[['deger','not']].values.tolist()[:3], '| ben net satis',round(sum(v[1] for k,v in tot.items() if k[1]=='S')-sum(v[1] for k,v in tot.items() if k[1]=='P'),2))
