import json, re, sys
from math import comb
def p_ge(k,n): return sum(comb(n,i) for i in range(k,n+1))/2**n
key=json.load(open('/home/claude/col_yolu/arastirma_cikti/oneri/onkat/G18_ANAHTAR_2026-12-21.json'))['anahtar']
T='/home/claude/col_yolu/arastirma_cikti/goz_ogren/g18_haber_grup/'
def oku(f):
    d={}
    for l in open(f,encoding='utf-8'):
        m=re.match(r'\s*(J\d\d)\s*\|\s*(TUTAR|BOZULUR)\s*\|\s*güven\s*(\d)\s*\|\s*tanidim\s*(true|false)',l)
        if m: d[m.group(1)]=(m.group(2),int(m.group(3)),m.group(4)=='true')
    return d
R={'Sonnet':oku(T+'okuyucu1_sonnet_yanit_2026-12-21.txt'),'Opus':oku(T+'okuyucu2_opus_yanit_2026-12-21.txt')}
SIZ={'J02','J12','J13'}
def lab(k): return 'TEKRAR ETTİ' if k>=15 else ('BELİRSİZ' if k>=12 else 'TEKRAR ETMEDİ')
for ad,d in R.items():
    assert len(d)==20, (ad,len(d))
    dog={k:(v[0]=='TUTAR')==(key[k]['sinif']=='TUTTU') for k,v in d.items()}
    n=sum(dog.values()); ns=sum(v for k,v in dog.items() if k not in SIZ)
    print(f'{ad}: {n}/20 dogru, p(>= {n}) {p_ge(n,20):.3f} -> {lab(n)} | sizintisiz {ns}/17 p {p_ge(ns,17):.3f}')
    for s in ('TUTAR','BOZULUR'):
        ks=[k for k,v in d.items() if v[0]==s]; print(f'   {s} dedigi {len(ks)}, dogru {sum(dog[k] for k in ks)}')
    for g in (1,2,3):
        ks=[k for k,v in d.items() if v[1]==g]
        if ks: print(f'   guven {g}: {sum(dog[k] for k in ks)}/{len(ks)}')
    print('   tanidim:',[k for k,v in d.items() if v[2]],' yanlislar:',sorted(k for k,v in dog.items() if not v))
    if ad=='Sonnet': print(f'   IKI SET BIRLIKTE: {15+n}/40, p(>= {15+n}) {p_ge(15+n,40):.3f} -> {"KURALA CEVIR" if 15+n>=27 else "IPUCU TEKRAR ETMEDI"}')
a,b=R['Sonnet'],R['Opus']
ay=[k for k in a if a[k][0]==b[k][0]]
print('iki okuyucu ayni karar',len(ay),'/20; ayni olanlarda dogru',sum((a[k][0]=='TUTAR')==(key[k]['sinif']=='TUTTU') for k in ay))
for k in sorted(key): print(k,key[k]['sembol'],key[k]['sinif'],round(key[k]['R15'],3),'S:',a[k][0],a[k][1],'O:',b[k][0],b[k][1])
