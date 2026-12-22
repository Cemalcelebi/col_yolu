import json,gzip,re,csv,collections,statistics as st
U='/mnt/user-data/uploads/default-workspace/g19/'
print(open(U+'g19_indir_log.txt',encoding='utf-8').read())
o=json.load(gzip.open(U+'g19_ornek.json.gz','rt',encoding='utf-8'))
print(o['zaman']); print('sayim',*o['sayim'],sep='\n '); print('hata',o['hatalar'])
B=o['bildirim']; print({k:len(v) for k,v in B.items()})
hepsi={x['haber'][0]:x for v in B.values() for x in v}; X=list(hepsi.values()); T=[x for x in X if x['haber'][8]=='TAMAM']
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
it=ad=gun=n8=0; k_it=[];k_ad=[];kisa=[]
for x in T:
    h=x['haber'];m=x['metin'];tum=' '.join(z[2] for z in m)
    if h[2].startswith('8-K'):
        n8+=1
        # belgede gecen maddeler
        b={f"{a}.{c}" for a,c in re.findall(r'(?i)item\s*([1-9])\s*\.\s*(\d\d)',m[0][2])}; hd=set(h[5].split(','))
        eks=hd-b
        if not eks: it+=1
        else: k_it.append((h[0],sorted(hd),sorted(b),m[0][3],m[0][4]))
    isim=[norm(d[1]).split() for d in x['dizin']]
    N=norm(tum)
    if any(' '.join(i[:2]) in N or (i and len(i[0])>3 and i[0] in N) for i in isim): ad+=1
    else: k_ad.append((h[0],[d[1] for d in x['dizin']],m[0][3] if m else None, tum[:120]))
    if abs((__import__('datetime').date.fromisoformat(h[4][:10])-__import__('datetime').date.fromisoformat(h[3])).days)<=4: gun+=1
    if not m or m[0][3]<600: kisa.append((h[0],h[2],m[0][3] if m else 0,tum[:200]))
print('TAMAM',len(T),'8-K',n8,'maddeler tuttu',it,'ad tuttu',ad,'gun tuttu',gun)
print('madde uymayan',len(k_it),*k_it[:12],sep='\n '); print('ad uymayan',len(k_ad),*k_ad[:12],sep='\n '); print('kisa',len(kisa),*kisa[:10],sep='\n ')
print('EX-99 sayisi',collections.Counter(len(x['metin'])-1 for x in T)); print('kesik',sum(z[4] for x in T for z in x['metin']),'/',sum(len(x['metin']) for x in T))
print('borsasiz',sum(1 for x in X if not any(d[2] for d in x['dizin'])),'/',len(X)); print('tarih',min(x['haber'][3] for x in X),max(x['haber'][3] for x in X))
print('saat dagilimi',collections.Counter(x['haber'][4][11:13] for x in X).most_common())
csv.field_size_limit(10**9); D=collections.defaultdict(dict)
for r in csv.DictReader(gzip.open(U+'g19_metin_2026_v1.csv.gz','rt',encoding='utf-8')): D[r['accn']][r['dosya']]=r
H={r['accn']:r for r in csv.DictReader(gzip.open(U+'g19_haber_2026_v1.csv.gz','rt',encoding='utf-8'))}
s=lambda t:re.sub(r'\W+','',t).lower()
es=0;fark=[];bas=0;ort=[a for a in hepsi if a in H]
for a in ort:
    h=hepsi[a]['haber'];d=H[a]
    if (h[4],h[5],h[6].lstrip('0'))==(d['kabul_et'],d['maddeler'],d['sic'].lstrip('0')): bas+=1
    else: fark.append((a,h[4:7],d['kabul_et'],d['maddeler'],d['sic']))
    for z in hepsi[a]['metin']:
        r=D[a].get(z[1])
        if r is None: fark.append((a,z[1],'DeepSeekte yok'));continue
        p,q=s(z[2]),s(r['metin']);n=min(len(p),len(q)); 
        import difflib
        if p[:n]==q[:n] and n>100 or p in q or q in p: es+=1
        else: fark.append((a,z[1],z[3],r['uzunluk'],round(difflib.SequenceMatcher(None,p[:3000],q[:3000],autojunk=False).ratio(),3)))
print('iki kod ortak',len(ort),'baslik esit',bas,'metin esit',es,'fark',len(fark),*fark[:15],sep='\n ')
json.dump([x for x in B['rastgele'][:6]],open('/tmp/orn6.json','w'))
