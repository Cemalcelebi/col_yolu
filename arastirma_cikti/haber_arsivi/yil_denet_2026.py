import pandas as pd,re,csv,gzip,sys,random,collections,glob
csv.field_size_limit(10**8); U='/mnt/user-data/uploads/default-workspace/g19/'
h=pd.read_csv(U+'g19_haber_2026_v3.csv.gz',dtype=str,keep_default_na=False); print('haber',len(h),'tekil',h.accn.nunique(),dict(h.metin_durum.value_counts()),'form',dict(h.form.value_counts()))
print('kabul boş',(h.kabul_et=='').sum(),'8-K madde boş',((h.maddeler=='')&h.form.str.startswith('8-K')).sum(),'sic boş',(h.sic=='').sum(),'tarih',h.filed.min(),h.filed.max())
print('ay',dict(h.filed.str[:7].value_counts().sort_index()))
g=pd.to_datetime(h.kabul_et,errors='coerce'); f=pd.to_datetime(h.filed); fark=(f-g.dt.normalize()).dt.days; print('filed-kabul gün',dict(fark.value_counts().head(6)))
d=pd.read_csv(U+'g19_dizin_v1.csv.gz',dtype=str,keep_default_na=False); d26=d[d.filed.str.startswith('2026')]; print('dizin 2026 tekil',d26.accn.nunique(),'haberde olmayan',len(set(d26.accn)-set(h.accn))); bs=d26.groupby('accn').sembol.max(); print('borsasız bildirim',(bs=='').sum())
H=h.set_index('accn')
random.seed(5)
for y in sorted(glob.glob(U+'g19_metin_2026_*_v3.csv.gz')):
    ay=y[-13:-10]; n=0;t=collections.Counter();u=[];kes=0;bos=0;acc=set();mt=mu=0;orn=[]
    A=collections.defaultdict(str)
    with gzip.open(y,'rt',encoding='utf-8',newline='') as F:
        for r in csv.DictReader(F):
            n+=1;t[r['belge_turu'][:6]]+=1;acc.add(r['accn']);L=len(r['metin']);u.append(L);kes+=r['kesildi']=='1';bos+=L<200
            if r['belge_turu'].startswith('8-K'): A[r['accn']]+=r['metin']
            if random.random()<.0004: orn.append((r['accn'],r['belge_turu'],L,' '.join(r['metin'][-260:].split())))
    for a,m in A.items():
        if H.maddeler.get(a):
            it=set(H.maddeler[a].split(','));b=set(re.findall(r'(?i)item\s*(\d\.\d\d)',m)); mt+=1; mu+=bool(it<=b)
    ta=h[(h.filed.str[5:7]==y[-12:-10])&(h.metin_durum=='TAMAM')]
    s=pd.Series(u); print(y[-19:],'belge',n,'bildirim',len(acc),'beklenen',len(ta),'eksik',len(set(ta.accn)-acc),'ortanca',int(s.median()),'kısa<200',bos,'kesik %.1f%%'%(100*kes/n),'madde %d/%d'%(mu,mt),dict(t.most_common(4)))
    for o in orn[:4]: print('   ',o)
