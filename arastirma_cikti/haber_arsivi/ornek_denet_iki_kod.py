import json,gzip,re,csv
U='/mnt/user-data/uploads/default-workspace/g19/'
o=json.load(gzip.open(U+'g19_ornek.json.gz','rt',encoding='utf-8'));H={x['haber'][0]:x for v in o['bildirim'].values() for x in v}
x=H['0001018840-26-000055'];print(x['dizin'][0][1],x['haber'][5]);print(re.sub(r'\s+',' ',x['metin'][0][2])[900:3600])
for a,k in(('0001104659-26-127669','children'),('0001104659-26-127621','corporaci'),('0001654954-26-010237','bp p')):
    t=H[a]['metin'][0][2];i=t.lower().find(k);print(a,repr(t[max(0,i-20):i+50]))
csv.field_size_limit(10**9);s=lambda t:re.sub(r'\W+','',t).lower();ok=n=0
for r in csv.DictReader(gzip.open(U+'g19_metin_2026_v1.csv.gz','rt',encoding='utf-8')):
    if r['accn'] in H:
        for z in H[r['accn']]['metin']:
            if z[1]==r['dosya']:
                p,q=s(z[2]),s(r['metin']);i=p.find('unitedstates');j=q.find('unitedstates') if i>=0 else 0;i=max(i,0);m=min(len(p)-i,len(q)-j);n+=1;ok+=p[i:i+m]==q[j:j+m]
                if p[i:i+m]!=q[j:j+m]: print('fark',r['accn'],z[1],m)
print('metin govdesi ayni',ok,'/',n)
