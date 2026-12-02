"""ÇÖL-B taslak tanımı: sayım (SONUÇ / GETİRİ OKUNMAZ). Büyük düşüş kapısı + bant genişliği düşüş bölgesinin en çok yarısı + bu hâl kesintisiz >= 40 bar + dip korunur."""
import pickle, sys, json, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/user/col_yolu')
import MUM_IZI as MI, GOZ_TESPIT as GT
V = MI.mi_veri('ABD', GT.GT_YOL['acik'])['V']
AYAR = dict(ref=120, oran=0.50, dip_bar=20, en_az=40, L=500, zirve_yas=120, yil=250)
def bolgeler(sym):
    d = V[sym]; d = d[(d.High > d.Low) & (d.Volume > 0) & (d.Low > 0)]
    if len(d) < 400: return []
    H, L, C, Vol = d.High.values, d.Low.values, d.Close.values, d.Volume.values; ix = d.index
    m = pd.Series(C).rolling(20).mean().values; sd = pd.Series(C).rolling(20).std(ddof=0).values; w = 4 * sd / m
    wref = pd.Series(w).rolling(AYAR['ref']).max().shift(1).values; deg = pd.Series(C * Vol).rolling(20).mean().values
    out = []; i = AYAR['yil'] + 20; n = len(C)
    while i < n:
        if not (np.isfinite(wref[i]) and np.isfinite(w[i]) and w[i] <= AYAR['oran'] * wref[i]): i += 1; continue
        s = i; lo = max(0, s - AYAR['L']); j0 = lo + int(np.argmax(H[lo:s]))
        kapi = (C[s] <= 0.5 * H[lo:s].max()) and (s - j0 >= AYAR['zirve_yas']) and (C[s] <= 0.7 * C[s - AYAR['yil']])
        W = wref[s]; j = s; dip = None; neden = 'veri sonu'
        while j < n:
            if not (np.isfinite(w[j]) and w[j] <= AYAR['oran'] * W): neden = 'bant açıldı'; break
            if j - s == AYAR['dip_bar']: dip = L[s:j].min()
            if dip is not None and C[j] < dip: neden = 'dip kırıldı'; break
            j += 1
        e = j - 1; uz = e - s + 1
        if kapi and uz >= AYAR['en_az']:
            t = s + AYAR['en_az'] - 1  # çölün 'olgunlaştığı' bar: tespit anı (geleceğe bakmaz)
            if 2016 <= ix[t].year <= 2022 and C[t] >= 1 and deg[t] >= 5e5:
                out.append(dict(sembol=sym, s=s, t40=t, e=e, uz=uz, bitis=neden, s_tarih=ix[s], t40_tarih=ix[t], e_tarih=ix[e], yil=ix[t].year))
        i = max(j, s + 1)
    return out
if __name__ == '__main__':
    R = []
    for sym in V: R += bolgeler(sym)
    B = pd.DataFrame(R); B.to_pickle('/root/.kasa/ham/bollinger_toparlanma/colb_bolge.pkl')
    print('ÇÖL-B bölge (>= 40 bar):', len(B), '| hisse', B.sembol.nunique(), '| >= 60 bar:', int((B.uz >= 60).sum()), '| >= 90 bar:', int((B.uz >= 90).sum()), '| uzunluk çeyrekler', B.uz.quantile([.25, .5, .75]).tolist())
    print('yıl:', B.groupby('yil').size().to_dict()); print('bitiş nedeni:', B.bitis.value_counts().to_dict())
    k3 = pickle.load(open('/root/.kasa/ham/goz_tespit/k3/k3_olay.pkl', 'rb')); k3 = k3[(k3.pazar == 'ABD') & (k3.kol == 'ANA')]
    ar = {}
    for r in k3.itertuples(): ar.setdefault(r.sembol, []).append((V[r.sembol].index[r.s], pd.Timestamp(r.tarih)))
    B['K3'] = [any(a <= r.e_tarih and b >= r.s_tarih for a, b in ar.get(r.sembol, [])) for r in B.itertuples()]
    cb = {k: list(zip(g.s_tarih, g.e_tarih)) for k, g in B.groupby('sembol')}
    k3c = [any(a <= pd.Timestamp(r.tarih) and b >= V[r.sembol].index[r.s] for a, b in cb.get(r.sembol, [])) for r in k3.itertuples()]
    print('ÇÖL-B bölgelerinin eski çöl kodu (KURAL-3 ANA) bölgesiyle kesişeni: %d / %d (%%%.0f)' % (B.K3.sum(), len(B), 100 * B.K3.mean()), '| eski kod bölgelerinin ÇÖL-B ile kesişeni: %d / %d (%%%.0f)' % (sum(k3c), len(k3c), 100 * np.mean(k3c)))
    ol = pd.read_pickle('/root/.kasa/ham/bollinger_toparlanma/bt2_olay.pkl'); ol = ol[(ol.zd == 'gunluk') & (ol.grup == 'V1') & (ol.tanim == 'BT-2D') & (ol.N == 1)]
    sb = [any(a <= pd.Timestamp(r.t_tarih) and b >= pd.Timestamp(r.s_tarih) for a, b in cb.get(r.sembol, [])) for r in ol.itertuples()]
    print('soba olaylarının (BT-2D, N = 1; %d) ÇÖL-B bölgesiyle kesişeni: %d (%%%.0f)' % (len(ol), sum(sb), 100 * np.mean(sb)))
    json.dump(dict(ayar=AYAR, n=int(len(B)), hisse=int(B.sembol.nunique()), n60=int((B.uz >= 60).sum()), yil={int(k): int(v) for k, v in B.groupby('yil').size().items()}, k3_kesisen=int(B.K3.sum()), k3_toplam=int(len(k3c)), k3_colb_kesisen=int(sum(k3c)), soba_kesisen=int(sum(sb)), soba_toplam=int(len(ol))), open('arastirma_cikti/bollinger_toparlanma/colb_sayim.json', 'w'), ensure_ascii=False, indent=1)
