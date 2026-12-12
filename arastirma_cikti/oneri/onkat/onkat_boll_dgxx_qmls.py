# Bilgi sayımı (12 Aralık 2026; ana model): ölçülmüş düzeltilmiş Bollinger kuralı (para_denetim/dgxx_son.py kural / bant) DGXX ve QMLS üzerinde; beklemek ve geriye bakış (10% zikzak bacakları) yanında. Öneri ya da çıkış çağrısı değildir. Koşu: python -I onkat_boll_dgxx_qmls.py
import sys, json, urllib.request, numpy as np, pandas as pd
sys.path.insert(0, '/home/user/col_yolu/arastirma_cikti/iz_ara/para_denetim')
import dgxx_son as D
def al(s):
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1704067200&period2=1797465600&interval=1d&events=split'
    j=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read())['chart']['result'][0]
    q=j['indicators']['quote'][0]
    df=pd.DataFrame(dict(t=pd.to_datetime(j['timestamp'],unit='s').normalize(),o=q['open'],h=q['high'],l=q['low'],c=q['close'])).dropna()
    sp=j.get('events',{}).get('splits',{})
    return df.reset_index(drop=True), sp
for s,bas_list in [('DGXX',['2025-01-02','2026-11-06']),('QMLS',['2025-01-02','2026-07-01'])]:
    df,sp=al(s); o,h,l,c=[df[k].values.astype(float) for k in 'ohlc']; tar=df.t.dt.strftime('%Y-%m-%d').values
    print('==',s,'son gün',tar[-1],'son kapanış %.2f'%c[-1],'bölünme:',{pd.to_datetime(int(k),unit='s').strftime('%Y-%m-%d'):v['splitRatio'] for k,v in sp.items()})
    a,u=D.bant(c)
    for b in bas_list:
        i0=int(np.searchsorted(tar,b))
        I=D.kural(o,h,l,c,a,u,bas=i0)
        I=I[I.g>=i0] if len(I) else I
        r=(I.cikis/I.giris).values if len(I) else np.array([])
        kz=np.prod(r)-1 if len(r) else 0; kzm=np.prod(r*(0.998**2))-1 if len(r) else 0
        bek=c[-1]/o[i0]-1
        leg=D.zikzak(tar,o,h,l,c,i0,0.10); up=[(c[e]/c[s_]) for y,s_,e in leg if y in (1,9)]
        print(f'  {b}->: kural {len(I)} işlem, kazanan {int((r>1).sum())}, bileşik {kz*100:+.0f}% (maliyetli {kzm*100:+.0f}%), açık {int(I.acik.sum()) if len(I) else 0} | beklemek {bek*100:+.0f}% | geriye bakış: bütün yükselen bacakları dipten tepeye yakalamak {(np.prod(up)-1)*100:+.0f}% ({len(up)} bacak)')
        for _,x in I.iterrows(): print(f'     al {tar[int(x.g)]} {x.giris:.2f} -> {"AÇIK" if x.acik else "sat"} {tar[int(x.x)]} {x.cikis:.2f} {(x.cikis/x.giris-1)*100:+.0f}%')
