import numpy as np, pandas as pd, torch, torch.nn as nn, time, sys
torch.set_num_threads(2)
m=pd.read_csv('/tmp/rs/abd_m.csv',parse_dates=['t']);X=np.load('/tmp/rs/abd_X.npy',mmap_mode='r');n=len(m)
tr=np.where(m.t<='2020-09-30')[0];va=np.where((m.t>='2021-01-01')&(m.t<='2021-09-15'))[0];te=np.where(m.t>='2022-01-01')[0]
ma=pd.read_csv('/tmp/rs/avr_m.csv',parse_dates=['t']);XA=np.load('/tmp/rs/avr_X.npy',mmap_mode='r')
print('öğrenme',len(tr),'ayar',len(va),'sınama ABD',len(te),'AVR',len(ma),flush=True)
y=torch.tensor(m.p.values-0.5,dtype=torch.float32)
def net():
    def b(i,o): return nn.Sequential(nn.Conv2d(i,o,3,padding=1),nn.BatchNorm2d(o),nn.LeakyReLU(0.01),nn.MaxPool2d(2))
    return nn.Sequential(b(2,16),b(16,32),b(32,64),b(64,64),nn.AdaptiveAvgPool2d((1,4)),nn.Flatten(),nn.Dropout(0.3),nn.Linear(256,1))
def tahmin(M,XX,idx):
    M.eval();o=[]
    with torch.no_grad():
        for i in range(0,len(idx),1024):
            j=idx[i:i+1024];o.append(M(torch.from_numpy(np.asarray(XX[j],dtype=np.float32)/255.)).squeeze(1).numpy())
    return np.concatenate(o)
P_te=np.zeros(len(te));P_av=np.zeros(len(ma));EP=4
for seed in range(3):
    torch.manual_seed(seed);rng=np.random.default_rng(seed);M=net();opt=torch.optim.Adam(M.parameters(),lr=1e-3,weight_decay=1e-4);L=nn.MSELoss();best=(-9,None)
    for ep in range(EP):
        M.train();p=rng.permutation(tr);t0=time.time()
        for i in range(0,len(p),256):
            j=np.sort(p[i:i+256]);xb=torch.from_numpy(np.asarray(X[j],dtype=np.float32)/255.);opt.zero_grad();l=L(M(xb).squeeze(1),y[j]);l.backward();opt.step()
        pv=tahmin(M,X,va);c=np.corrcoef(pv,m.p.values[va])[0,1];print('tohum',seed,'tur',ep,'ayar ilişkisi %.4f'%c,'süre %.0fs'%(time.time()-t0),flush=True)
        if c>best[0]: best=(c,{k:v.clone() for k,v in M.state_dict().items()})
    M.load_state_dict(best[1]);P_te+=tahmin(M,X,te)/3;P_av+=tahmin(M,XA,np.arange(len(ma)))/3
d=m.iloc[te].copy();d['puan']=P_te;d.to_csv('/tmp/rs/sinama_abd.csv',index=False);ma['puan']=P_av;ma.to_csv('/tmp/rs/sinama_avr.csv',index=False)
# taban
F=['f1','f2','f3','f4'];a=m.iloc[tr].dropna(subset=F);mu=a[F].mean();sd=a[F].std();A=np.c_[np.ones(len(a)),((a[F]-mu)/sd).clip(-5,5).values];w=np.linalg.lstsq(A,a.p.values-0.5,rcond=None)[0]
pd.Series(w).to_csv('/tmp/rs/taban_w.csv');pd.DataFrame({'mu':mu,'sd':sd}).to_csv('/tmp/rs/taban_olcek.csv');print('BİTTİ',flush=True)
