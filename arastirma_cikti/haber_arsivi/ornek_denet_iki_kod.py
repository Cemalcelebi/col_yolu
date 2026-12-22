import json,gzip,re,csv
U='/mnt/user-data/uploads/default-workspace/g19/'
o=json.load(gzip.open(U+'g19_ornek.json.gz','rt',encoding='utf-8'));H={x['haber'][0]:x for v in o['bildirim'].values() for x in v}
csv.field_size_limit(10**9);s=lambda t:re.sub(r'\W+','',t).lower();ok=n=0
for r in csv.DictReader(gzip.open(U+'g19_metin_2026_v1.csv.gz','rt',encoding='utf-8')):
    if r['accn'] in H:
        for z in H[r['accn']]['metin']:
            if z[1]==r['dosya']:
                p,q=s(z[2]),s(r['metin']);i=p.find('unitedstates');j=q.find('unitedstates') if i>=0 else 0;i=max(i,0);m=min(len(p)-i,len(q)-j);n+=1;ok+=p[i:i+m]==q[j:j+m]
                if p[i:i+m]!=q[j:j+m]: print('fark',r['accn'],z[1],m)
print('metin govdesi ayni',ok,'/',n)
import difflib
D={(r['accn'],r['dosya']):r for r in csv.DictReader(gzip.open(U+'g19_metin_2026_v1.csv.gz','rt',encoding='utf-8'))}
print('---')
for a in H:
    for z in H[a]['metin']:
        r=D.get((a,z[1]))
        if r:
            p,q=s(z[2]),s(r['metin']);i=p.find('unitedstates');j=q.find('unitedstates') if i>=0 else 0;i=max(i,0);p,q=p[i:],q[j:];m=min(len(p),len(q));p,q=p[:m],q[:m]
            if p!=q:
                k=next(n for n in range(m) if p[n]!=q[n]);print(a,z[1],z[3],r['uzunluk'],k,m,'|BEN',p[k-30:k+60],'|DS',q[k-30:k+60],round(difflib.SequenceMatcher(None,p,q,autojunk=False).ratio(),4))
print('+++')
for a,d in (('0000005272-26-000101','q32026earningsrelease.htm'),('0000005513-26-000085','unm09302026exhibit992.htm'),('0000014272-26-000022','a2026q3ex991-filing.htm'),('0000015615-26-000127','mtz930268-kex991.htm'),('0000004962-26-000405','q326exhibit992.htm')):
    p=s([z for z in H[a]['metin'] if z[1]==d][0][2]);q=s(D[a,d]['metin']);b=next((p.find(q[k:k+60]),k) for k in range(0,3000,20) if p.find(q[k:k+60])>=0);p,q=p[b[0]:],q[b[1]:];m=min(len(p),len(q));print(a,b,m,p[:m]==q[:m])
