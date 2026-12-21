import pandas as pd, re, glob, os, json
h=pd.read_csv('/mnt/user-data/uploads/default-workspace/g17/g17_haber_v1.csv')
TXT=glob.glob('/tmp/g17m/metin/*.txt')
IT={'1.01':'önemli sözleşme','1.02':'sözleşme feshi','2.01':'varlık alımı / satımı tamamlandı','2.02':'bilanço sonuçları','2.03':'yeni borç','2.05':'yeniden yapılanma maliyeti','2.06':'değer düşüklüğü','3.01':'borsa kotu uyarısı','3.02':'kayıtsız pay satışı','3.03':'pay sahibi hakları değişti','4.01':'denetçi değişikliği','4.02':'mali tablolara güvenilmez','5.02':'yönetici değişikliği / ücret','5.03':'esas sözleşme değişikliği','5.07':'genel kurul oy sonuçları','7.01':'duyuru','8.01':'diğer duyuru'}
FORM={'4':'içeriden işlem bildirimi (alım / satım ayrımı yok)','4/A':'içeriden işlem bildirimi düzeltmesi','3':'yeni içeriden kişi bildirimi','144':'içeriden kişinin pay SATIŞ NİYETİ bildirimi','SC 13G':'%5 üstü pasif ortak bildirimi','SC 13G/A':'%5 üstü pasif ortak değişiklik bildirimi','SCHEDULE 13G':'%5 üstü pasif ortak bildirimi','SCHEDULE 13G/A':'%5 üstü pasif ortak değişiklik bildirimi','SC 13D':'%5 üstü AKTİF ortak bildirimi','SC 13D/A':'%5 üstü aktif ortak değişiklik bildirimi','DEFA14A':'genel kurul ek belgesi','DEF 14A':'genel kurul çağrısı','PX14A6G':'ortak oy çağrısı belgesi','CORRESP':'SEC ile yazışma','UPLOAD':'SEC yorum mektubu','S-3':'pay satışı için kayıt','S-3ASR':'pay satışı için kayıt','S-1':'pay satışı için kayıt','S-8':'çalışan pay planı kaydı','11-K':'çalışan planı raporu','SD':'maden kaynağı raporu','ARS':'yıllık rapor (ortaklara)'}
def etiket(form,items):
    if form in('8-K','8-K/A'):
        its=[i for i in str(items).split(',') if i and i!='9.01' and i!='nan']
        return form+': '+'; '.join(IT.get(i,i) for i in its) if its else form
    if form.startswith('424B'): return form+': izahname (pay / borç satışı)'
    if form=='6-K': return '6-K: yabancı şirket duyurusu'
    return form+': '+FORM.get(form,form)
def maske(s,adlar,tick):
    s=re.sub(r'\b(19|20)\d\d\b','YYYY',s); s=re.sub(r'\b([1-4])Q\d\d\b',r'\1Q-YY',s); s=re.sub(r'\bFY\d\d\b','FY-YY',s)
    for a in sorted(adlar,key=len,reverse=True):
        if len(a)>=3: s=re.sub(r'\b'+re.escape(a)+r'\b','ŞİRKET',s,flags=re.I)
    for tk in tick:
        s=re.sub(r'\b'+re.escape(tk)+r'\b','TICK',s)
    return s
def metin(kod,accn):
    fs=[f for f in TXT if os.path.basename(f).startswith(kod+'_'+accn) and '.jpg' not in f and '.gif' not in f]
    if not fs: return None
    fs.sort(); t=open(fs[0],encoding='utf-8',errors='ignore').read()
    lines=[l.strip() for l in t.splitlines() if l.strip()]
    lines=[l for l in lines if not re.fullmatch(r'(EX-99[\.\d]*|\d+|[\w\-\.]+\.htm)',l)]
    return ' '.join(lines)
AD={'H01':['Lightwave Logic'],'H02':['VAALCO Energy','VAALCO'],'H03':['Maravai LifeSciences','Maravai'],'H04':['Bitdeer Technologies Group','Bitdeer'],'H05':['Lyft'],'H06':['Shoe Carnival','Shoe Station'],'H07':['Tesla','Musk'],'H08':['Vir Biotechnology','Vir'],'H09':['Dentsply Sirona','Dentsply'],'H10':['Adient'],'H11':['Truist Financial','Truist'],'H12':['ASP Isotopes','Quantum Leap Energy'],'H13':['First Horizon'],'H15':['Grid Dynamics'],'H16':['Peabody Energy','Peabody'],'H17':['Whirlpool'],'H18':['Stagwell'],'H19':['Dollar Tree','Family Dollar'],'H20':['IonQ']}
kartlar=[]; adlar_tum={}
for kod,g in h.groupby('kod'):
    sym=g.sembol.iloc[0]; tick={sym}; adlar=set()
    for r in g.itertuples():
        if str(r.accn_veya_url)!='nan':
            tx=metin(kod,str(r.accn_veya_url))
            if tx:
                for m in re.finditer(r'([A-Z][\w&\.,\'’ \-]{2,70}?)\s*\(\s*(?:NASDAQ|Nasdaq|NYSE American|NYSE|NYSE MKT|OTCQX|TSX)\s*[:\-]?\s*([A-Z\.]{1,6})\s*\)',tx):
                    nm=m.group(1).strip(' ,'); tick.add(m.group(2)); adlar.add(nm)
                    adlar.add(re.sub(r',?\s*(Inc\.?|Corporation|Corp\.?|Ltd\.?|Limited|plc|N\.V\.|Holdings?|Company|Co\.)$','',nm).strip())
    w=set()
    for a in list(adlar):
        p=a.split()
        if p and len(p[0])>=4 and p[0].lower() not in('the','first','new','second','third','fourth'): w.add(p[0])
    adlar|=w
    adlar=set(AD.get(kod,[])); adlar_tum[kod]=sorted(adlar)+sorted(tick)
    satir=[]
    gg=g[g.k<=0].sort_values(['k','zaman_et'])
    say={}
    for r in gg.itertuples():
        e=etiket(str(r.form),r.items)
        if r.form in('4','4/A','3','DEFA14A','PX14A6G'):
            say[(r.k,e)]=say.get((r.k,e),0)+1; continue
        line=f'- gün {r.k}: {e}'
        if r.form in('10-Q','10-K') and pd.notna(r.satis_q0) and pd.notna(r.satis_q0_4) and (r.satis_q0<=0 or r.satis_q0_4<=0):
            line+=' | (çeyrek sayısı güvenilmez: yeniden sınıflama)'
        elif r.form in('10-Q','10-K') and pd.notna(r.satis_q0) and pd.notna(r.satis_q0_4) and r.satis_q0_4>0:
            line+=f' | çeyrek satışı geçen yılın aynı çeyreğine göre {100*(r.satis_q0/r.satis_q0_4-1):+.0f}%'
            if pd.notna(r.faaliyet_q0) and pd.notna(r.faaliyet_q0_4):
                line+=f'; faaliyet kârı {r.faaliyet_q0/1e6:,.1f} M$ (geçen yıl {r.faaliyet_q0_4/1e6:,.1f} M$)'
        tx=metin(kod,str(r.accn_veya_url)) if r.form in('8-K','8-K/A','6-K') else None
        if tx: line+='\n  metin (ilk kısım): "'+maske(tx,adlar,tick)[:700]+'"'
        satir.append((r.k,line))
    for (k,e),n in say.items(): satir.append((k,f'- gün {k}: {e} x{n}'))
    satir.sort(key=lambda x:x[0])
    kartlar.append(f'### {kod}\n'+('\n'.join(s for _,s in satir) if satir else '- (kırılım gününe kadar bildirim yok)'))
out='\n\n'.join(kartlar)
open('/tmp/g17k/kartlar.md','w').write(out)
json.dump(adlar_tum,open('/tmp/g17k/maske_adlar.json','w'),ensure_ascii=False,indent=1)
print(len(out)); 
for kod,a in adlar_tum.items(): print(kod,a[:6])
