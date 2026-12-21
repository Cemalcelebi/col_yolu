import pandas as pd, numpy as np, json, re, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':14})
h=pd.read_csv('/mnt/user-data/uploads/default-workspace/g17/g17_haber_v1.csv',parse_dates=['t','bilinme'])
key=json.load(open('/home/claude/col_yolu/arastirma_cikti/oneri/onkat/G17_ANAHTAR_2026-12-21.json'))['anahtar']
oku={}
for l in open('/home/claude/col_yolu/arastirma_cikti/goz_ogren/g17_haber_grup/okuyucu1_yanit_2026-12-21.txt'):
    m=re.match(r'(H\d\d) \| (TUTAR|BOZULUR) \| güven (\d)',l)
    if m: oku[m.group(1)]=m.group(2)
f=pd.read_csv('/mnt/user-data/uploads/default-workspace/g14/g14_fiyat.csv.gz',usecols=['sembol','tarih','acilis','kapanis'])
f=f[f.sembol.isin(h.sembol.unique())]; f['tarih']=pd.to_datetime(f['tarih'])
def lab(r):
    fm=str(r.form); it=str(r.items)
    if fm in('8-K','8-K/A'):
        if '2.02' in it: return 'BİLANÇO',  'tab:blue'
        if '3.02' in it: return 'PAY SATIŞI','tab:red'
        if '4.01' in it: return 'DENETÇİ',  'tab:red'
        if '1.01' in it or '2.01' in it: return 'SÖZLEŞME / ALIM','tab:green'
        if '5.02' in it: return 'YÖNETİCİ', 'tab:purple'
        if '7.01' in it or '8.01' in it: return 'DUYURU','tab:gray'
        if '5.07' in it: return 'GENEL KURUL','tab:gray'
        return '8-K','tab:gray'
    if fm in('10-Q','10-K'):
        s=''
        if pd.notna(r.satis_q0) and pd.notna(r.satis_q0_4) and r.satis_q0>0 and r.satis_q0_4>0: s=f' satış {100*(r.satis_q0/r.satis_q0_4-1):+.0f}%'
        return fm+s,'tab:blue'
    if fm=='144': return '144 SATIŞ NİYETİ','tab:orange'
    if fm.startswith('NT '): return 'GEÇ BİLDİRİM','tab:red'
    if fm.startswith('424B') or fm in('S-3','S-1','POS AM'): return 'İZAHNAME','tab:red'
    if fm in('UPLOAD','CORRESP'): return 'SEC MEKTUBU','tab:orange'
    if fm=='6-K': return 'DUYURU (6-K)','tab:gray'
    return None,None
with PdfPages('/tmp/g17k/G17_ACIK_DEFTER_2026-12-21.pdf') as pdf:
    fig=plt.figure(figsize=(11.7,8.3)); fig.text(0.05,0.85,'Açık defter: 20 sert kırılım, haber ve fiyat yan yana',fontsize=22,weight='bold')
    fig.text(0.05,0.70,'Her sayfa bir hisse. Gri kesik çizgi = kırılım günü (gün 0); alım ertesi gün açılışta.\nYeşil çizgi = alıştan +%5, kırmızı çizgi = alıştan -%5. Etiketler o gün bilinen şirket bildirimleri\n(alttaki gri çentikler = içeriden işlem bildirimi, alım / satım ayrımı yok).\nBaşlıkta: 15 günde önce hangisine değdi + ayrı modelin kör okuması (yalnız gün 0\'a kadarki haberlerle).\nKör okuma sonucu: 20\'de 15 doğru. +%5 / -%5 gün içi en yüksek / en düşükle ölçüldü; çizgi kapanış fiyatı.\nBu dosya ölçüm değil, gözlem içindir.',fontsize=15,va='top')
    pdf.savefig(fig); plt.close(fig)
    for kod in sorted(key):
        K=key[kod]; sym=K['sembol']; t=pd.Timestamp(K['t'])
        p=f[f.sembol==sym].sort_values('tarih').reset_index(drop=True)
        j=p.index[p.tarih==t][0]; w=p.iloc[max(0,j-30):j+16].copy(); w['k']=np.arange(len(w))-(j-max(0,j-30))
        O1=p.acilis[j+1]
        fig,ax=plt.subplots(figsize=(11.7,8.3))
        ax.plot(w.k,w.kapanis,color='black',lw=2.2)
        ax.axvline(0,color='gray',ls='--',lw=1.5); ax.axhline(O1*1.05,color='green',lw=1.3); ax.axhline(O1*0.95,color='red',lw=1.3)
        g=h[h.kod==kod]; ymin,ymax=w.kapanis.min(),w.kapanis.max(); rng=ymax-ymin if ymax>ymin else 1
        ax.set_ylim(ymin-0.35*rng,ymax+0.45*rng)
        n4=g[g.form.isin(['4','4/A'])].groupby('k').size()
        for k,n in n4.items(): ax.plot([k,k],[ymin-0.33*rng,ymin-0.33*rng+0.05*rng*min(n,4)],color='gray',lw=3)
        lv=0
        for r in g.sort_values('k').itertuples():
            L,c=lab(r)
            if not L: continue
            y=ymax+0.08*rng+0.09*rng*(lv%4); lv+=1
            ax.annotate(f'{L}',xy=(r.k,ymax),xytext=(r.k,y),fontsize=12,color=c,ha='center',arrowprops=dict(arrowstyle='-',color=c,lw=0.8))
        sonuc='önce +%5 (TUTTU)' if K['sinif']=='TUTTU' else 'önce -%5 (BOZULDU)'
        ok='doğru' if (oku[kod]=='TUTAR')==(K['sinif']=='TUTTU') else 'yanlış'
        ax.set_title(f"{kod} {sym}  kırılım {K['t']}  |  15 günde {sonuc}, 15. gün {100*K['R15']:+.0f}%\nkör okuma: {oku[kod]} ({ok})",fontsize=16)
        ax.set_xlabel('işlem günü (0 = kırılım)'); ax.set_ylabel('kapanış ($)'); ax.grid(alpha=0.25)
        pdf.savefig(fig); plt.close(fig)
print('ok')
