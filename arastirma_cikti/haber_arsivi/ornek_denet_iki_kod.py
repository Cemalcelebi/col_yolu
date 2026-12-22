import json,gzip,re,csv
U='/mnt/user-data/uploads/default-workspace/g19/'
csv.field_size_limit(10**9);s=lambda t:re.sub(r'\W+','',t).lower()
o=json.load(gzip.open(U+'g19_ornek.json.gz','rt',encoding='utf-8'));H={x['haber'][0]:x for v in o['bildirim'].values() for x in v}
D={(r['accn'],r['dosya']):r for r in csv.DictReader(gzip.open(U+'g19_metin_2026_v1.csv.gz','rt',encoding='utf-8'))}
n=ok=0
for a,x in H.items():
    for z in x['metin']:
        r=D.get((a,z[1]))
        if not r: continue
        n+=1;p,q=s(z[2]),s(r['metin']);iyi=False
        for k in range(0,4000,20):
            i=p.find(q[k:k+60])
            if i>=0 and len(q[k:k+60])==60:
                m=min(len(p)-i,len(q)-k)
                if p[i:i+m]==q[k:k+m] and m>500: iyi=True;break
        ok+=iyi
        if not iyi: 
            i=p.find('unitedstates');j=q.find('unitedstates');m=min(len(p)-i,len(q)-j);e=next((t for t in range(m) if p[i+t]!=q[j+t]),None);print(a,z[1],m,e,'BEN',p[i+(e or 0)-20:i+(e or 0)+40],'DS',q[j+(e or 0)-20:j+(e or 0)+40])
print(ok,'/',n)
x=H['0001740797-26-000011'];t=x['metin'][0][2];i=t.find('Item 1.0');print(x['dizin'][0][1],t[i:i+200])
