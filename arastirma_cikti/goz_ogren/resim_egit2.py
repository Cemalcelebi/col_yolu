import numpy as np, pandas as pd, torch, torch.nn as nn, time
torch.set_num_threads(2)
m=pd.read_csv('/tmp/rs/abd_m.csv',parse_dates=['t']);X1=np.load('/tmp/rs/abd_X.npy',mmap_mode='r');X2=np.load('/tmp/rs/abd_X2.npy',mmap_mode='r')
tr=np.where(m.t<='2020-09-30')[0];va=np.where((m.t>='2021-01-01')&(m.t<='2021-09-15'))[0];te=np.where(m.t>='2022-01-01')[0]
ma=pd.read_csv('/tmp/rs/avr_m.csv',parse_dates=['t']);A1=np.load('/tmp/rs/avr_X.npy',mmap_mode='r');A2=np.load('/tmp/rs/avr_X2.npy',mmap_mode='r')
y=torch.tensor(m.p.values-0.5,dtype=torch.float32)
def govde():
    def b(i,o): return nn.Sequential(nn.Conv2d(i,o,3,padding=1),nn.BatchNorm2d(o),nn.LeakyReLU(0.01),nn.MaxPool2d(2))
    return nn.Sequential(b(2,16),b(16,32),b(32,64),b(64,64),nn.AdaptiveAvgPool2d((1,4)),nn.Flatten(),nn.Dropout(0.3))
class Tek(nn.Module):
    def __init__(s): super().__init__(); s.g=govde(); s.f=nn.Linear(256,1)
    def forward(s,a,b): return s.f(s.g(b)).squeeze(1)
class Iki(nn.Module):
    def __init__(s): super().__init__(); s.g1=govde(); s.g2=govde(); s.f=nn.Sequential(nn.Linear(512,64),nn.LeakyReLU(0.01),nn.Linear(64,1))
    def forward(s,a,b): return s.f(torch.cat([s.g1(a),s.g2(b)],1)).squeeze(1)
T=lambda Z,j: torch.from_numpy(np.asarray(Z[j],dtype=np.float32)/255.)
def tahmin(M,Z1,Z2,idx,tek):
    M.eval();o=[]
    with torch.no_grad():
        for i in range(0,len(idx),1024):
            j=idx[i:i+1024];o.append(M(None if tek else T(Z1,j),T(Z2,j)).numpy())
    return np.concatenate(o)
for ad,cls,tek in (('M2',Tek,True),('M12',Iki,False)):
    Pt=np.zeros(len(te));Pa=np.zeros(len(ma))
    for seed in range(2):
        torch.manual_seed(seed);rng=np.random.default_rng(seed);M=cls();opt=torch.optim.Adam(M.parameters(),lr=1e-3,weight_decay=1e-4);L=nn.MSELoss();best=(-9,None)
        for ep in range(2):
            M.train();p=rng.permutation(tr);t0=time.time()
            for i in range(0,len(p),256):
                j=np.sort(p[i:i+256]);opt.zero_grad();l=L(M(None if tek else T(X1,j),T(X2,j)),y[j]);l.backward();opt.step()
            c=np.corrcoef(tahmin(M,X1,X2,va,tek),m.p.values[va])[0,1];print(ad,'tohum',seed,'tur',ep,'ayar ilişkisi %.4f'%c,'süre %.0fs'%(time.time()-t0),flush=True)
            if c>best[0]: best=(c,{k:v.clone() for k,v in M.state_dict().items()})
        M.load_state_dict(best[1]);Pt+=tahmin(M,X1,X2,te,tek)/2;Pa+=tahmin(M,A1,A2,np.arange(len(ma)),tek)/2
    np.save('/tmp/rs/%s_abd.npy'%ad,Pt);np.save('/tmp/rs/%s_avr.npy'%ad,Pa);print(ad,'BİTTİ',flush=True)
