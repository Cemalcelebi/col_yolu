# -*- coding: utf-8 -*-
"""
iz_ara_t1_denetim.py  --  IZ ARAMA DEVRI 1, T1 (sirket eylemleri) BAGIMSIZ DENETIM

Is tanimi: arastirma_cikti/iz_ara/IZ_ARA_IS_TANIMI_2026-12-07.md, bolum 4 'Denetci'.
Bagimsizlik: olcum ajaninin kodu (iz_ara_t1.py), raporu ve ortak cetvel modulu
(iz_ara_cetvel.py) KULLANILMAZ. Cetvel bu dosyada is taniminin metninden yeniden yazildi.

Komutlar (onek dn_; yuklenirken bellekteki adi ezerse duran cakisma kapisi):
  python iz_ara_t1_denetim.py panel        # fiyat panelini diziye cevir (IA_SCR/t1_denetim/panel.npz)
  python iz_ara_t1_denetim.py olay         # olay listesini HAM veriden kur (getiri okunmaz)
  python iz_ara_t1_denetim.py dogrula      # adim 1: olcum ajaninin listesinden tohumlu 25 olay / hipotez
  python iz_ara_t1_denetim.py test         # sentetik + kesme testi
  python iz_ara_t1_denetim.py kos          # adim 2-4: birincil istatistik, PL1 (50), PL2 (50), curutme
  python iz_ara_t1_denetim.py karsilastir  # adim 5: EN SON olcum ajaninin satirlari ve json'u
Ham veri ve ara dosyalar yalniz IA_SCR altinda; repoya yalniz bu kod, rapor ve kucuk json girer.
"""
import os
import sys
import json
import time
import logging

# ---------------------------------------------------------------- cakisma kapisi
_DN_ADLAR = ['dn_panel_kur', 'dn_panel_yukle', 'dn_olay_kur', 'dn_fark_hesapla', 'dn_istatistik',
             'dn_bootstrap', 'dn_pl1', 'dn_pl2', 'dn_curutme', 'dn_dogrula', 'dn_test', 'dn_kos',
             'dn_karsilastir', 'dn_olasilik', 'dn_ozet']
_g = globals()
if _g.get('__name__') != '__main__':
    import builtins
    for _ad in _DN_ADLAR:
        if hasattr(builtins, _ad):
            raise RuntimeError('cakisma kapisi: %s zaten tanimli' % _ad)
for _ad in _DN_ADLAR:
    if _ad in _g:
        raise RuntimeError('cakisma kapisi: %s bellekte zaten var; calisma zamanini yeniden baslat' % _ad)

import numpy as np
import pandas as pd

DN_SCR = '/tmp/claude-0/-home-user-col-yolu/ae23a9a3-75cf-5c4e-8842-1d71a1d89fe2/scratchpad'
DN_IA = os.path.join(DN_SCR, 'iz_ara')
DN_FIYAT = os.path.join(DN_SCR, 'oneri_zemin', 'zemin_sonra_abd', 'fiyat_2013.pkl')
DN_EYLEM = os.path.join(DN_IA, 'veri', 'eylem.parquet')
DN_EYLEM_HAM = os.path.join(DN_IA, 'veri', 'eylem_ham')
DN_SEC = os.path.join(DN_IA, 'veri', 'sec_bildirim.parquet')
DN_OUT = os.path.join(DN_IA, 't1_denetim')
DN_AJAN = os.path.join(DN_IA, 't1')
DN_REPO = os.path.dirname(os.path.abspath(__file__))
DN_JSON = os.path.join(DN_REPO, 'iz_ara_t1_denetim.json')
DN_SONUC_AJAN = os.path.join(DN_REPO, 'iz_ara_t1_sonuc.json')

DN_H = 60               # ufuk (islem gunu)
DN_H_OL = 250           # olasilik tablosu ufku
DN_MIN_ES = 15
DN_B = 2000             # bootstrap tekrar
DN_PL_TEKRAR = 50       # denetci PL1 / PL2 tekrar
DN_ANLAMLI = 0.05       # 60 gunde 5 puan
DN_TOHUM = 20261207
DN_HIPO = {
    'E1': dict(ad='ILERI BOLUNME', yon=+1, dv_min=500e3),
    'E2': dict(ad='TERS BOLUNME', yon=-1, dv_min=200e3),
    'E3': dict(ad='TEMETTU BASLATMA', yon=+1, dv_min=500e3),
    'E4': dict(ad='TEMETTU KESINTISI', yon=-1, dv_min=500e3),
}
DN_HUCRE = [('2013-17', 2013, 2017), ('2018-22', 2018, 2022), ('2023-26', 2023, 2026)]
DN_DISLA = ['ARI']      # T0b: Yahoo bugun baska seri veriyor; eylemleri atildi -> evrenden cikar
DN_SICRAMA = os.environ.get('DN_SICRAMA', '1') == '1'   # 1 = cetvel 1.1 (kalibre); 0 = is taniminin ham metni
DN_NEGAC = os.environ.get('DN_NEGAC', '0') == '1'      # 1 = AC <= 0 uzerinden hesaplanan r atilir (duyarlilik)
DN_EK = ('' if DN_SICRAMA else '_sicramasiz') + ('_negac' if DN_NEGAC else '')

os.makedirs(DN_OUT, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s',
                    handlers=[logging.StreamHandler(sys.stdout),
                              logging.FileHandler(os.path.join(DN_OUT, 'denetim.log'))])
LOG = logging.getLogger('t1_denetim')


# ================================================================ PANEL
def dn_panel_kur():
    """Fiyat panelini (T x N) diziye cevirir. Takvim = en az 500 sembolun gecerli bari olan gunler."""
    import pickle
    t0 = time.time()
    d = pickle.load(open(DN_FIYAT, 'rb'))['veri']
    semb = sorted(s for s in d if s not in DN_DISLA)
    tum = pd.DatetimeIndex(sorted(set().union(*[set(d[s].index) for s in semb])))
    cnt = pd.Series(0, index=tum)
    for s in semb:
        x = d[s]
        g = (x['Volume'] > 0) & (x['High'] > x['Low'])
        cnt = cnt.add(g.astype(int).reindex(tum, fill_value=0), fill_value=0)
    takvim = tum[cnt.values >= 500]
    LOG.info('takvim %d gun (%s .. %s); sembol %d', len(takvim), takvim[0].date(), takvim[-1].date(), len(semb))
    T, N = len(takvim), len(semb)
    A = {k: np.full((T, N), np.nan) for k in ['O', 'H', 'L', 'C', 'AC', 'V']}
    for j, s in enumerate(semb):
        x = d[s].reindex(takvim)
        A['O'][:, j] = x['Open'].values
        A['H'][:, j] = x['High'].values
        A['L'][:, j] = x['Low'].values
        A['C'][:, j] = x['Close'].values
        A['AC'][:, j] = x['Adj Close'].values
        A['V'][:, j] = x['Volume'].values
    np.savez(os.path.join(DN_OUT, 'panel.npz'), takvim=takvim.values.astype('datetime64[D]'),
             semb=np.array(semb), **A)
    LOG.info('panel yazildi (%.0f sn)', time.time() - t0)


def dn_panel_yukle():
    z = np.load(os.path.join(DN_OUT, 'panel.npz'), allow_pickle=False)
    P = {k: z[k] for k in z.files}
    P['takvim'] = pd.DatetimeIndex(P['takvim'])
    return _turet(P)


def _turet(P):
    """Ham dizilerden turetilmis seriler (hepsi geriye bakan pencereler)."""
    C, AC, O, V, H, L = P['C'], P['AC'], P['O'], P['V'], P['H'], P['L']
    T, N = C.shape
    valid = (V > 0) & (H > L)
    valid &= np.isfinite(C) & np.isfinite(AC) & np.isfinite(O)
    P['valid'] = valid
    with np.errstate(invalid='ignore', divide='ignore'):
        AO = O * (AC / C)
    P['AO'] = AO
    ACf = pd.DataFrame(AC).ffill().values
    P['ACf'] = ACf
    DV = np.where(np.isfinite(C) & np.isfinite(V), C * V, 0.0)
    ilk = np.argmax(np.isfinite(C), axis=0)          # ilk satir
    satir_var = np.arange(T)[:, None] >= ilk[None, :]
    DV = np.where(satir_var, DV, np.nan)
    P['DV20'] = pd.DataFrame(DV).rolling(20, min_periods=20).median().values
    P['ngec'] = np.cumsum(valid, axis=0)
    with np.errstate(invalid='ignore', divide='ignore'):
        ret = ACf[1:] / ACf[:-1] - 1
    ret = np.vstack([np.full((1, N), np.nan), ret])
    P['OYN'] = pd.DataFrame(ret).rolling(60, min_periods=60).std().values
    mom = np.full((T, N), np.nan)
    with np.errstate(invalid='ignore', divide='ignore'):
        mom[60:] = ACf[60:] / ACf[:-60] - 1
    P['MOM'] = mom
    # ileri getiri: giris gunu d (satir), r = ACf[d+H-1] / AO[d] - 1 ; giris bari gecerli olmali
    R = np.full((T, N), np.nan)
    with np.errstate(invalid='ignore', divide='ignore'):
        R[:T - DN_H + 1] = ACf[DN_H - 1:] / AO[:T - DN_H + 1] - 1
    R[~valid] = np.nan
    # T0a kalibrasyon duzeltmesi (cetvel 1.1, IZ_ARA_CETVEL_RAPOR HATA 1; metinden yeniden yazildi):
    # pencerede (giris gunu .. giris + H - 1) AC'nin bir gunde x3'ten fazla arttigi olay / es olculmez.
    with np.errstate(invalid='ignore', divide='ignore'):
        J = np.zeros((T, N), dtype=bool)
        J[1:] = ACf[1:] / ACf[:-1] > 3
    cj = np.vstack([np.zeros((1, N), dtype=int), np.cumsum(J, axis=0)])   # cj[k] = J[0..k-1] toplami
    W = np.zeros((T, N), dtype=bool)
    if T - DN_H + 1 > 0:
        W[:T - DN_H + 1] = (cj[DN_H:T + 1] - cj[:T - DN_H + 1]) > 0
    P['SICRAMA'] = W
    P['J'] = J
    P['n_sicrama_gun'] = int(J.sum())
    if DN_SICRAMA:
        R[W] = np.nan
    # veri kusuru (Yahoo): 6 sembolde Adj Close <= 0; bu degerlerden hesaplanan r anlamsiz (r < -1 cikabiliyor)
    neg = np.zeros((T, N), dtype=bool)
    if T - DN_H + 1 > 0:
        with np.errstate(invalid='ignore'):
            neg[:T - DN_H + 1] = (AO[:T - DN_H + 1] <= 0) | (ACf[DN_H - 1:] <= 0)
    P['NEGAC'] = neg
    if DN_NEGAC:
        R[neg] = np.nan
    P['R'] = R
    P['T'], P['N'] = T, N
    P['sidx'] = {s: j for j, s in enumerate(P['semb'])}
    return P


def _kova_gun(P, t, dv_min):
    """Gun t icin evren ve kovalar (yalniz t'ye kadarki veri)."""
    dv = P['DV20'][t]
    u = (dv >= dv_min) & (P['ngec'][t] >= 120) & np.isfinite(P['OYN'][t]) & np.isfinite(P['MOM'][t])
    oyn = np.full(P['N'], -1)
    mom = np.full(P['N'], -1)
    lik = np.full(P['N'], -1)
    idx = np.where(u)[0]
    if len(idx) == 0:
        return u, oyn, mom, lik
    def q(v, k):
        r = pd.Series(v).rank(pct=True, method='average').values
        return np.minimum((np.ceil(r * k) - 1).astype(int), k - 1)
    oyn[idx] = q(P['OYN'][t, idx], 5)
    mom[idx] = q(P['MOM'][t, idx], 3)
    lik[idx] = q(dv[idx], 2)
    return u, oyn, mom, lik


_KOVA_CACHE = {}


def _kova(P, t, dv_min):
    k = (t, dv_min)
    if k not in _KOVA_CACHE:
        _KOVA_CACHE[k] = _kova_gun(P, t, dv_min)
    return _KOVA_CACHE[k]


# ================================================================ OLAYLAR
def _gun_esle(P, tarih):
    """Takvim gunuyse o gun, degilse sonraki ilk takvim gunu (satir indeksi)."""
    i = P['takvim'].searchsorted(pd.Timestamp(tarih))
    return int(i) if i < P['T'] else None


def dn_olay_kur(P=None, yaz=True):
    """HAM eylem verisinden E1-E4 olaylari (getiri okunmaz). Doner: dict kod -> DataFrame."""
    if P is None:
        P = dn_panel_yukle()
    e = pd.read_parquet(DN_EYLEM)
    e = e[~e['sembol'].isin(DN_DISLA)]
    e = e[e['sembol'].isin(P['sidx'])].copy()
    e['t'] = [_gun_esle(P, x) for x in e['tarih']]
    e = e[e['t'].notna()].copy()
    e['t'] = e['t'].astype(int)
    ham = {}
    # E1 / E2
    b = e[e['bolunme_orani'] > 0]
    ham['E1'] = b[b['bolunme_orani'] >= 1.5][['sembol', 'tarih', 't', 'bolunme_orani']].rename(
        columns={'bolunme_orani': 'doz'})
    e2 = b[b['bolunme_orani'] < 1][['sembol', 'tarih', 't', 'bolunme_orani']].copy()
    e2 = e2.sort_values(['sembol', 't']).reset_index(drop=True)
    # doz: son 500 islem gununde kacinci ters bolunme (bu dahil)
    dz = np.zeros(len(e2), dtype=int)
    for s, g in e2.groupby('sembol', sort=False):
        ts = g['t'].values
        for ii, tt in zip(g.index, ts):
            dz[ii] = ((ts > tt - 500) & (ts <= tt)).sum()
    e2['doz'] = dz
    ham['E2'] = e2.drop(columns='bolunme_orani')
    # temettuler
    tm = e[e['temettu'] > 0].sort_values(['sembol', 'tarih'])
    e3, e4 = [], []
    for s, g in tm.groupby('sembol'):
        j = P['sidx'][s]
        ts = g['t'].values
        tar = g['tarih'].values
        amt = g['temettu'].values
        for k in range(len(g)):
            t = ts[k]
            # E3
            if k == 0:
                gecmis = int(P['ngec'][t - 1, j]) if t > 0 else 0
                if gecmis >= 500:
                    e3.append((s, tar[k], t, np.nan, 'ilk'))
            else:
                if t - ts[k - 1] >= 500:
                    e3.append((s, tar[k], t, np.nan, 'ara'))
            # E4
            onceki_tar = tar[:k]
            pen = (onceki_tar >= tar[k] - np.timedelta64(730, 'D'))
            if pen.sum() >= 6 and k >= 1:
                # bir onceki olagan odeme: ozel olanlari atla
                p = k - 1
                taban = None
                while p >= 0:
                    once4 = amt[max(0, p - 4):p]
                    if len(once4) >= 4 and amt[p] > 2 * np.median(once4):
                        p -= 1
                        continue
                    taban = amt[p]
                    break
                if taban is not None and taban > 0 and amt[k] <= 0.75 * taban:
                    e4.append((s, tar[k], t, 1 - amt[k] / taban, 'kesinti'))
    ham['E3'] = pd.DataFrame(e3, columns=['sembol', 'tarih', 't', 'doz', 'tur'])
    ham['E4'] = pd.DataFrame(e4, columns=['sembol', 'tarih', 't', 'doz', 'tur'])
    # olcum kosullari
    out = {}
    sayim = {}
    for kod, df in ham.items():
        df = df.sort_values(['sembol', 't']).reset_index(drop=True)
        dvm = DN_HIPO[kod]['dv_min']
        kayit = dict(ham=len(df))
        rows = []
        for r in df.itertuples(index=False):
            j = P['sidx'][r.sembol]
            t = r.t
            neden = None
            if t + DN_H >= P['T']:
                neden = 'pencere_kesik'
            else:
                u, *_ = _kova(P, t, dvm)
                if not u[j]:
                    neden = 'evren_disi'
                elif not P['valid'][t + 1, j]:
                    neden = 'gecersiz_giris'
                elif P['SICRAMA'][t + 1, j] and DN_SICRAMA:
                    neden = 'sicrama'
                elif not np.isfinite(P['R'][t + 1, j]):
                    neden = 'getiri_yok'
            rows.append(neden)
        df['neden'] = rows
        for n_ in ['pencere_kesik', 'evren_disi', 'gecersiz_giris', 'sicrama', 'getiri_yok']:
            kayit[n_] = int((df['neden'] == n_).sum())
        ok = df[df['neden'].isna()].copy()
        # K4: ayni hissede 60 islem gunu icinde ikinci olay atilir
        keep = []
        son = {}
        for r in ok.itertuples():
            if r.sembol in son and r.t - son[r.sembol] < 60:
                keep.append(False)
            else:
                keep.append(True)
                son[r.sembol] = r.t
        ok['tekil'] = keep
        kayit['olculebilir'] = len(ok)
        kayit['tekillestirme_atilan'] = int((~ok['tekil']).sum())
        ok['giris_gunu'] = [P['takvim'][t + 1].date() for t in ok['t']]
        ok['t_tarih'] = [P['takvim'][t].date() for t in ok['t']]
        ok['hucre'] = [_hucre(P['takvim'][t + 1].year) for t in ok['t']]
        kayit['hucre'] = ok[ok['tekil']]['hucre'].value_counts().to_dict()
        out[kod] = (df, ok)
        sayim[kod] = kayit
        LOG.info('%s: %s', kod, kayit)
    if yaz:
        for kod, (df, ok) in out.items():
            ok.to_csv(os.path.join(DN_OUT, 'olay_%s%s.csv' % (kod, DN_EK)), index=False)
            df.to_csv(os.path.join(DN_OUT, 'ham_%s%s.csv' % (kod, DN_EK)), index=False)
        json.dump(sayim, open(os.path.join(DN_OUT, 'olay_sayim%s.json' % DN_EK), 'w'), indent=1, default=str)
    return out, sayim


def _hucre(y):
    for ad, a, b in DN_HUCRE:
        if a <= y <= b:
            return ad
    return None


def _olay_maskesi(P, ham):
    """Hipotez olayi (ham, filtresiz) son 60 islem gununde (t-59..t) yasanmis mi: T x N bool."""
    M = np.zeros((P['T'], P['N']), dtype=bool)
    for r in ham.itertuples(index=False):
        j = P['sidx'][r.sembol]
        M[r.t:min(r.t + 60, P['T']), j] = True
    return M


# ================================================================ FARK
def dn_fark_hesapla(P, j, t, dvm, M, haric=None):
    """Olay (sembol j, karar gunu t). Doner dict ya da None."""
    u, oyn, mom, lik = _kova(P, t, dvm)
    if not u[j]:
        return None
    r = P['R'][t + 1, j]
    if not np.isfinite(r):
        return None
    Rr = P['R'][t + 1]
    aday = u & ~M[t] & np.isfinite(Rr)
    aday[j] = False
    if haric is not None:
        aday[haric] = False
    duz = 0
    es = aday & (oyn == oyn[j]) & (mom == mom[j]) & (lik == lik[j])
    if es.sum() < DN_MIN_ES:
        duz = 1
        es = aday & (oyn == oyn[j]) & (mom == mom[j])
        if es.sum() < DN_MIN_ES:
            duz = 2
            es = aday & (oyn == oyn[j])
    er = Rr[es]
    if len(er) == 0:
        return None
    sira = ((er < r).sum() + 0.5 * (er == r).sum()) / len(er) - 0.5
    return dict(r=r, es_ort=er.mean(), es_n=int(len(er)), fark=r - er.mean(), sira=sira, duz=duz,
                oyn=int(oyn[j]))


def dn_bootstrap(fark, ay, B=DN_B, rng=None):
    fark = np.asarray(fark, float)
    ay = np.asarray(ay)
    if rng is None:
        rng = np.random.default_rng(DN_TOHUM)
    kod, inv = np.unique(ay, return_inverse=True)
    C = len(kod)
    S = np.bincount(inv, weights=fark, minlength=C)
    Nn = np.bincount(inv, minlength=C).astype(float)
    if C < 2:
        return np.nan, np.nan, np.nan
    idx = rng.integers(0, C, size=(B, C))
    bs = S[idx].sum(1) / Nn[idx].sum(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    p = 2 * min((bs <= 0).mean(), (bs >= 0).mean())
    p = max(p, 1.0 / B)
    return float(lo), float(hi), float(min(p, 1.0))


def dn_istatistik(df, yon, rng_tohum=DN_TOHUM):
    """df: fark, sira, r, es_ort, hucre, ay sutunlari."""
    o = {}
    n = len(df)
    o['n'] = n
    if n == 0:
        return o
    f = df['fark'].values
    o['fark_ort'] = float(f.mean())
    o['fark_medyan'] = float(np.median(f))
    lo, hi, p = dn_bootstrap(f, df['ay'].values, rng=np.random.default_rng(rng_tohum))
    o['ci_alt'], o['ci_ust'], o['p'] = lo, hi, p
    o['sira_ort'] = float(df['sira'].mean())
    srt = np.argsort(-np.abs(f))
    top = srt[:10]
    o['ilk10_pay'] = float(f[top].sum() / f.sum()) if f.sum() != 0 else np.nan
    rest = np.delete(f, top)
    o['ilk10_haric_ort'] = float(rest.mean()) if len(rest) else np.nan
    o['ilk10_haric_isaret'] = int(np.sign(rest.mean())) if len(rest) else 0
    hc = {}
    ters = []
    for ad, *_ in DN_HUCRE:
        g = df[df['hucre'] == ad]
        if len(g) == 0:
            hc[ad] = dict(n=0)
            continue
        l2, h2, p2 = dn_bootstrap(g['fark'].values, g['ay'].values, rng=np.random.default_rng(rng_tohum))
        hc[ad] = dict(n=int(len(g)), fark=float(g['fark'].mean()), alt=l2, ust=h2)
        if len(g) >= 30:
            if (yon > 0 and h2 < 0) or (yon < 0 and l2 > 0):
                ters.append(ad)
    o['hucreler'] = hc
    o['ters_hucre'] = ters
    o['mutlak'] = dict(olay_r=float(df['r'].mean()), es_r=float(df['es_ort'].mean()),
                       olay_arti_pay=float((df['r'] > 0).mean()))
    return o


def _olcum_tablosu(P, kod, ok, ham, haric_fn=None):
    dvm = DN_HIPO[kod]['dv_min']
    M = _olay_maskesi(P, ham)
    rows = []
    for r in ok.itertuples():
        j = P['sidx'][r.sembol]
        x = dn_fark_hesapla(P, j, r.t, dvm, M)
        if x is None:
            continue
        x.update(sembol=r.sembol, t=r.t, t_tarih=str(P['takvim'][r.t].date()),
                 giris_gunu=str(P['takvim'][r.t + 1].date()), hucre=r.hucre,
                 ay=str(P['takvim'][r.t + 1])[:7], giris=float(P['AO'][r.t + 1, j]),
                 doz=getattr(r, 'doz', np.nan), tekil=r.tekil)
        rows.append(x)
    return pd.DataFrame(rows), M


def _karar(o, yon, pl1, pl2):
    n = o['n']
    lo, hi = o['ci_alt'], o['ci_ust']
    temiz = pl1['pay'] <= 0.10 and abs(pl1['yanlilik']) <= 0.005
    if not temiz:
        return 'CETVEL KUSURLU'
    if n < 100:
        return 'OLCULEMEDI'
    if yon > 0:
        dogru = lo > 0
        terse = hi < 0
        bekl_uc = hi
    else:
        dogru = hi < 0
        terse = lo > 0
        bekl_uc = -lo
    if terse:
        return 'TERS'
    if dogru:
        pl2_ok = pl2 is not None and ((yon > 0 and pl2['alt'] > 0) or (yon < 0 and pl2['ust'] < 0))
        ok = (not o['ters_hucre']) and pl2_ok and o['ilk10_haric_isaret'] == yon and \
             np.sign(o['sira_ort']) == yon
        return 'ADAY' if ok else 'OLCULEMEDI (ADAY sartlarindan biri eksik)'
    if bekl_uc < DN_ANLAMLI:
        return 'TUTMADI'
    return 'OLCULEMEDI'


# ================================================================ PLASEBO
def dn_pl1(P, kod, tab, M, tekrar=DN_PL_TEKRAR):
    """Her olay yerine ayni gun, ayni evrenden olaysiz rastgele hisse."""
    dvm = DN_HIPO[kod]['dv_min']
    yon = DN_HIPO[kod]['yon']
    rng = np.random.default_rng(DN_TOHUM + 1)
    paylar, ortlar = [], []
    for k in range(tekrar):
        f, ay = [], []
        for r in tab.itertuples():
            u, *_ = _kova(P, r.t, dvm)
            ad = np.where(u & ~M[r.t] & np.isfinite(P['R'][r.t + 1]))[0]
            if len(ad) == 0:
                continue
            j = int(rng.choice(ad))
            x = dn_fark_hesapla(P, j, r.t, dvm, M)
            if x is None:
                continue
            f.append(x['fark'])
            ay.append(r.ay)
        f = np.array(f)
        lo, hi, p = dn_bootstrap(f, ay, B=1000, rng=np.random.default_rng(DN_TOHUM + 100 + k))
        paylar.append((lo > 0) if yon > 0 else (hi < 0))
        ortlar.append(f.mean())
    return dict(tekrar=tekrar, pay=float(np.mean(paylar)), yanlilik=float(np.mean(ortlar)),
                ort_sd=float(np.std(ortlar)), yanlilik_se=float(np.std(ortlar) / np.sqrt(tekrar)),
                tekrar_medyan=float(np.median(ortlar)))


def dn_pl2(P, kod, tab, M, ham, tekrar=DN_PL_TEKRAR):
    """Ayni sirket, olaydan (ayni turden butun olaylardan) en az 120 islem gunu uzak rastgele gun."""
    dvm = DN_HIPO[kod]['dv_min']
    rng = np.random.default_rng(DN_TOHUM + 2)
    olay_t = ham.groupby('sembol')['t'].apply(lambda s: np.array(sorted(s))).to_dict()
    uygun = {}
    for s in tab['sembol'].unique():
        j = P['sidx'][s]
        ts = olay_t.get(s, np.array([]))
        gun = np.arange(120, P['T'] - DN_H - 1)
        if len(ts):
            d = np.min(np.abs(gun[:, None] - ts[None, :]), axis=1)
            gun = gun[d >= 120]
        # hisse o gun evrende olmali (kova onbellegi gerektirmeden hizli on suzgec)
        dv = P['DV20'][gun, j]
        gun = gun[(dv >= dvm) & (P['ngec'][gun, j] >= 120) & np.isfinite(P['R'][gun + 1, j])
                  & np.isfinite(P['OYN'][gun, j]) & np.isfinite(P['MOM'][gun, j])]
        uygun[s] = gun
    # olay basina PL2 farklari (tekrar x olay); olay etkisi d_i = fark_i - ort_k(PL2 fark_ik)
    F = np.full((tekrar, len(tab)), np.nan)
    for k in range(tekrar):
        for i, r in enumerate(tab.itertuples()):
            g = uygun.get(r.sembol)
            if g is None or len(g) == 0:
                continue
            t = int(rng.choice(g))
            x = dn_fark_hesapla(P, P['sidx'][r.sembol], t, dvm, M)
            if x is not None:
                F[k, i] = x['fark']
    with np.errstate(invalid='ignore'):
        pl2_i = np.nanmean(F, axis=0)
    var = np.isfinite(pl2_i)
    d = tab['fark'].values[var] - pl2_i[var]
    lo, hi, p = dn_bootstrap(d, tab['ay'].values[var], rng=np.random.default_rng(DN_TOHUM + 4))
    tekrar_ort = np.nanmean(F, axis=1)
    return dict(tekrar=tekrar, ort=float(np.nanmean(pl2_i)), gercek_eksi_pl2=float(d.mean()),
                alt=lo, ust=hi, p=p, olay_pl2_yok=int((~var).sum()),
                gercek_eksi_pl2_medyan=float(np.median(d)), tekrar_ort_medyan=float(np.median(tekrar_ort)),
                yontem='olay basina d = fark - PL2 farklarinin ortalamasi (50 tekrar); ay kumeli bootstrap 2000')


# ================================================================ OLASILIK (250 gun; bilgi)
def dn_olasilik(P, kod, tab):
    dvm = DN_HIPO[kod]['dv_min']
    T = P['T']
    ACf, AO = P['ACf'], P['AO']
    rows = []
    for r in tab.itertuples():
        d = r.t + 1
        if d + DN_H_OL - 1 >= T:
            continue
        u, oyn, *_ = _kova(P, r.t, dvm)
        j = P['sidx'][r.sembol]
        w = ACf[d:d + DN_H_OL]
        g = AO[d]
        ok = u & P['valid'][d] & np.isfinite(g) & np.all(np.isfinite(w), axis=0)
        if DN_SICRAMA:
            ok &= ~P['J'][d:d + DN_H_OL].any(axis=0)
        es = ok & (oyn == oyn[j])
        es[j] = False
        if not ok[j] or es.sum() == 0:
            continue
        mx = np.nanmax(w, axis=0) / g
        mn = np.nanmin(w, axis=0) / g
        rows.append(dict(ay=r.ay, o100=mx[j] >= 2, o50=mn[j] <= 0.5,
                         e100=(mx[es] >= 2).mean(), e50=(mn[es] <= 0.5).mean()))
    df = pd.DataFrame(rows)
    out = dict(n=int(len(df)))
    if len(df) == 0:
        return out
    rng = np.random.default_rng(DN_TOHUM + 3)
    kod_, inv = np.unique(df['ay'].values, return_inverse=True)
    C = len(kod_)
    for a, b, ad in [('o100', 'e100', '100'), ('o50', 'e50', '50')]:
        po, pe = df[a].mean(), df[b].mean()
        So = np.bincount(inv, weights=df[a].values.astype(float), minlength=C)
        Se = np.bincount(inv, weights=df[b].values, minlength=C)
        idx = rng.integers(0, C, size=(DN_B, C))
        with np.errstate(invalid='ignore', divide='ignore'):
            kat = So[idx].sum(1) / Se[idx].sum(1)
        out['p%s_olay' % ad] = float(po)
        out['p%s_es' % ad] = float(pe)
        out['kat%s' % ad] = float(po / pe) if pe > 0 else np.nan
        out['kat%s_alt' % ad], out['kat%s_ust' % ad] = [float(x) for x in np.nanpercentile(kat, [2.5, 97.5])]
    return out


# ================================================================ CURUTME
def dn_curutme(P, kod, tab, ham, M):
    yon = DN_HIPO[kod]['yon']
    sonuc = {}
    f = tab['fark'].values
    srt = np.argsort(-np.abs(f))
    t1 = tab.drop(tab.index[srt[:10]])
    sonuc['ilk10_haric'] = _kisa(dn_istatistik(t1, yon))
    ay_en = tab['ay'].value_counts().idxmax()
    sonuc['en_kalabalik_ay_haric'] = dict(ay=ay_en, n_ay=int((tab['ay'] == ay_en).sum()),
                                          **_kisa(dn_istatistik(tab[tab['ay'] != ay_en], yon)))
    # B evreni: olay ve esler DV20 >= 5 M$
    rows = []
    for r in tab.itertuples():
        x = dn_fark_hesapla(P, P['sidx'][r.sembol], r.t, 5e6, M)
        if x is None:
            continue
        x.update(hucre=r.hucre, ay=r.ay)
        rows.append(x)
    tb = pd.DataFrame(rows)
    sonuc['B_evreni'] = _kisa(dn_istatistik(tb, yon)) if len(tb) else dict(n=0)
    for ad, *_ in DN_HUCRE:
        sonuc['%s_haric' % ad] = _kisa(dn_istatistik(tab[tab['hucre'] != ad], yon))
    # ayakta mi: beklenen yonde aralik sifiri kesmiyor
    for k, v in sonuc.items():
        if v.get('n', 0) > 0 and 'ci_alt' in v:
            v['beklenen_yonde_anlamli'] = bool(v['ci_alt'] > 0) if yon > 0 else bool(v['ci_ust'] < 0)
            v['ters_anlamli'] = bool(v['ci_ust'] < 0) if yon > 0 else bool(v['ci_alt'] > 0)
    return sonuc


def _kisa(o):
    return {k: o[k] for k in ['n', 'fark_ort', 'fark_medyan', 'ci_alt', 'ci_ust', 'p', 'sira_ort'] if k in o}


def _doz(tab, kod):
    if kod == 'E3' or tab['doz'].isna().all():
        return None
    from scipy.stats import spearmanr
    rho, p = spearmanr(tab['doz'], tab['fark'])
    return dict(rho=float(rho), p=float(p))


# ================================================================ KOMUTLAR
def dn_kos():
    P = dn_panel_yukle()
    out, sayim = dn_olay_kur(P, yaz=True)
    sonuc = dict(surum='iz_ara_t1_denetim 1.0 (2026-12-07)', olay_sayim=sayim, hipotez={})
    for kod, (ham, ok) in out.items():
        t0 = time.time()
        yon = DN_HIPO[kod]['yon']
        tab_tum, M = _olcum_tablosu(P, kod, ok, ham)
        tab_tum.to_csv(os.path.join(DN_OUT, 'satir_%s%s.csv' % (kod, DN_EK)), index=False)
        tab = tab_tum[tab_tum['tekil']].reset_index(drop=True)
        o = dn_istatistik(tab, yon)
        o['tekillestirmesiz'] = _kisa(dn_istatistik(tab_tum, yon))
        o['es_duzey'] = tab['duz'].value_counts().to_dict()
        o['doz'] = _doz(tab, kod)
        o['pl1'] = dn_pl1(P, kod, tab, M)
        o['pl2'] = dn_pl2(P, kod, tab, M, ham)
        o['pl1_200_bilgi'] = dn_pl1(P, kod, tab, M, tekrar=200)  # is taniminin olcum ajani tekrar sayisi
        o['curutme'] = dn_curutme(P, kod, tab, ham, M)
        o['olasilik'] = dn_olasilik(P, kod, tab)
        o['ad'], o['yon'] = DN_HIPO[kod]['ad'], yon
        o['denetci_karar_mekanik'] = _karar(o, yon, o['pl1_200_bilgi'], o['pl2'])
        o['denetci_karar_mekanik_pl1_50'] = _karar(o, yon, o['pl1'], o['pl2'])
        sonuc['hipotez'][kod] = o
        LOG.info('%s bitti (%.0f sn): n %d fark %.4f [%.4f; %.4f] karar %s', kod, time.time() - t0,
                 o['n'], o['fark_ort'], o['ci_alt'], o['ci_ust'], o['denetci_karar_mekanik'])
    json.dump(sonuc, open(os.path.join(DN_OUT, 'denetim_kos%s.json' % DN_EK), 'w'), indent=1, default=_js)
    return sonuc


def _js(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.bool_,)):
        return bool(x)
    return str(x)


def dn_dogrula():
    """Adim 1: olcum ajaninin olay dosyasindan (yalniz sembol, t) tohumlu 25 olay / hipotez ham kaynaktan."""
    P = dn_panel_yukle()
    sec = pd.read_parquet(DN_SEC, columns=['sembol', 'form', 'items', 'kabul_ny', 'karar_gunu'])
    sec8 = sec[sec['form'].isin(['8-K', '8-K/A'])]
    out = {}
    rng = np.random.default_rng(DN_TOHUM)
    for kod in DN_HIPO:
        aj = pd.read_csv(os.path.join(DN_AJAN, 'olay_%s.csv' % kod), usecols=['sembol', 't'])
        sec_i = rng.choice(len(aj), size=min(25, len(aj)), replace=False)
        rows = []
        for i in sorted(sec_i):
            s, t = aj.iloc[i]['sembol'], pd.Timestamp(aj.iloc[i]['t'])
            ham = pd.read_csv(os.path.join(DN_EYLEM_HAM, '%s.csv' % s))
            ham = ham[ham['tarih'].astype(str).str.match(r'\d{4}-')]
            ham['tarih'] = pd.to_datetime(ham['tarih'])
            # t ile eslesen ham olay: tarih <= t ve takvimde t'ye esleniyor
            ti = P['takvim'].searchsorted(t)
            ok_takvim = ti < P['T'] and P['takvim'][ti] == t
            aday = ham[[(_gun_esle(P, x) == ti) for x in ham['tarih']]]
            if kod in ('E1', 'E2'):
                aday = aday[aday['bolunme_orani'] > 0]
                kosul = bool(len(aday)) and ((aday['bolunme_orani'] >= 1.5).any() if kod == 'E1'
                                             else (aday['bolunme_orani'] < 1).any())
            else:
                aday = aday[aday['temettu'] > 0]
                kosul = bool(len(aday))
                if kosul:
                    tum = ham[ham['temettu'] > 0].sort_values('tarih')
                    tk = aday['tarih'].iloc[0]
                    once = tum[tum['tarih'] < tk]
                    j = P['sidx'][s]
                    if kod == 'E3':
                        if len(once) == 0:
                            kosul = bool(P['ngec'][ti - 1, j] >= 500)
                        else:
                            t_on = _gun_esle(P, once['tarih'].iloc[-1])
                            kosul = bool(ti - t_on >= 500)
                    else:
                        pen = once[once['tarih'] >= tk - pd.Timedelta(days=730)]
                        a = once['temettu'].values
                        p = len(a) - 1
                        taban = None
                        while p >= 0:
                            o4 = a[max(0, p - 4):p]
                            if len(o4) >= 4 and a[p] > 2 * np.median(o4):
                                p -= 1
                                continue
                            taban = a[p]
                            break
                        kosul = bool(len(pen) >= 6 and taban and aday['temettu'].iloc[0] <= 0.75 * taban)
            j = P['sidx'][s]
            giris_gunu = P['takvim'][ti + 1].date() if ti + 1 < P['T'] else None
            # bilgi t'den once kamuya acik mi: bolunmede ayni sirketin [t-90g, t] 8-K'si (5.03 / 8.01 / 3.03)
            kamu = None
            if kod in ('E1', 'E2'):
                g = sec8[(sec8['sembol'] == s) & (sec8['karar_gunu'] <= t) &
                         (sec8['karar_gunu'] >= t - pd.Timedelta(days=90))]
                kamu = bool(g['items'].str.contains(r'5\.03|8\.01|3\.03').any())
            rows.append(dict(sembol=s, t=str(t.date()), t_takvimde=bool(ok_takvim), ham_olay_var=bool(len(aday)),
                             ham_tarih=str(aday['tarih'].iloc[0].date()) if len(aday) else None,
                             kosul_tutar=bool(kosul), giris_gunu_dn=str(giris_gunu),
                             giris_dn=float(P['AO'][ti + 1, j]) if giris_gunu else None,
                             giris_gecerli=bool(P['valid'][ti + 1, j]) if giris_gunu else False,
                             sec_8k_once=kamu))
        out[kod] = rows
        LOG.info('%s dogrulama: ham olay %d / %d, kosul %d / %d, 8-K once %s', kod,
                 sum(r['ham_olay_var'] for r in rows), len(rows), sum(r['kosul_tutar'] for r in rows),
                 len(rows), sum(bool(r['sec_8k_once']) for r in rows) if kod in ('E1', 'E2') else '-')
    json.dump(out, open(os.path.join(DN_OUT, 'dogrula.json'), 'w'), indent=1, default=_js)
    return out


def dn_test():
    """Sentetik: gomulu etki yakalanir; olaydan sonraki fiyat degisince olay / kova degismez (kesme)."""
    P = dn_panel_yukle()
    out, _ = dn_olay_kur(P, yaz=False)
    sonuc = {}
    # (a) kesme testi: ham panel t'de FIZIKSEL kesilip turetilmis seriler yeniden hesaplanir;
    #     evren ve kovalar tam paneldekiyle ayni olmali
    ham, ok = out['E4']
    secim = ok.sample(8, random_state=1)
    fark = 0
    for r in secim.itertuples():
        t = r.t
        base = _kova_gun(P, t, 500e3)
        Pc = {k: P[k][:t + 1].copy() for k in ['O', 'H', 'L', 'C', 'AC', 'V']}
        Pc['takvim'] = P['takvim'][:t + 1]
        Pc['semb'] = P['semb']
        Pc = _turet(Pc)
        yeni = _kova_gun(Pc, t, 500e3)
        fark += sum(int((a != b).sum()) for a, b in zip(base, yeni))
    sonuc['kesme_fark'] = fark
    sonuc['kesme_gun'] = int(len(secim))
    # (b) gomulu etki: E4 olaylarinin R'sine +0.05 ekle -> fark ortalamasi +0.05 artmali
    tab, M = _olcum_tablosu(P, 'E4', ok.head(150), ham)
    P3 = dict(P)
    R = P['R'].copy()
    for r in tab.itertuples():
        R[r.t + 1, P['sidx'][r.sembol]] += 0.05
    P3['R'] = R
    rows = []
    for r in tab.itertuples():
        x = dn_fark_hesapla(P3, P['sidx'][r.sembol], r.t, 500e3, M)
        rows.append(x['fark'])
    sonuc['gomulu_artis'] = float(np.mean(rows) - tab['fark'].mean())
    # (c) bootstrap: sifir etkili gurultude kapsama
    rng = np.random.default_rng(9)
    kap = 0
    for k in range(200):
        f = rng.normal(0, 0.2, 400)
        ay = rng.integers(0, 80, 400)
        lo, hi, _ = dn_bootstrap(f, ay, B=500, rng=np.random.default_rng(k))
        kap += lo <= 0 <= hi
    sonuc['bootstrap_kapsama_0'] = kap / 200
    LOG.info('test: %s', sonuc)
    assert sonuc['kesme_fark'] == 0, 'kesme testi: olay sonrasi veri kovayi degistirdi'
    assert abs(sonuc['gomulu_artis'] - 0.05) < 1e-9, 'gomulu etki yakalanmadi'
    assert 0.90 <= sonuc['bootstrap_kapsama_0'] <= 0.99
    json.dump(sonuc, open(os.path.join(DN_OUT, 'test.json'), 'w'), indent=1, default=_js)
    return sonuc


def dn_karsilastir():
    """Adim 5: EN SON. Olcum ajaninin satirlari ve json'u acilir, sayi sayi karsilastirilir."""
    P = dn_panel_yukle()
    ben = json.load(open(os.path.join(DN_OUT, 'denetim_kos%s.json' % DN_EK)))
    onun = json.load(open(DN_SONUC_AJAN))
    dog = json.load(open(os.path.join(DN_OUT, 'dogrula.json')))
    sonuc = {}
    for kod in DN_HIPO:
        b = pd.read_csv(os.path.join(DN_OUT, 'satir_%s%s.csv' % (kod, DN_EK)))
        bt = b[b['tekil']]
        a = pd.read_csv(os.path.join(DN_AJAN, 'olay_%s.csv' % kod))
        a['t'] = pd.to_datetime(a['t']).dt.date.astype(str)
        kb = set(zip(bt['sembol'], bt['t_tarih']))
        kb_tum = set(zip(b['sembol'], b['t_tarih']))
        ka = set(zip(a['sembol'], a['t']))
        ortak = kb & ka
        m = bt.merge(a, left_on=['sembol', 't_tarih'], right_on=['sembol', 't'], suffixes=('_dn', '_aj'))
        c = {}
        for col in ['r', 'es_ort', 'fark', 'sira', 'giris']:
            d = (m[col + '_dn'] - m[col + '_aj']).abs()
            c[col] = dict(max_abs=float(d.max()) if len(d) else None,
                          esit_1e6=int((d < 1e-6).sum()), n=int(len(d)))
        c['es_n_esit'] = int((m['es_n_dn'] == m['es_n_aj']).sum())
        c['giris_gunu_esit'] = int((m['giris_gunu_dn'].astype(str) == m['giris_gunu_aj'].astype(str)).sum())
        # giris dogrulamasi (adim 1) -> ajanin giris / giris_gunu
        gd = []
        for r in dog[kod]:
            x = a[(a['sembol'] == r['sembol']) & (a['t'] == r['t'])]
            if len(x) and r['giris_dn'] is not None:
                gd.append(bool(abs(x['giris'].iloc[0] - r['giris_dn']) < 1e-6 * max(1, r['giris_dn'])
                               and str(x['giris_gunu'].iloc[0])[:10] == r['giris_gunu_dn']))
        sonuc[kod] = dict(ben_n=len(kb), ajan_n=len(ka), ortak=len(ortak), ben_fazla=sorted(kb - ka)[:40],
                          ajan_fazla=sorted(ka - kb)[:40], n_ben_fazla=len(kb - ka), n_ajan_fazla=len(ka - kb),
                          ajan_fazla_tekilsizde_var=len((ka - kb) & kb_tum),
                          satir=c, dogrula_giris_esit=sum(gd), dogrula_giris_n=len(gd),
                          ajan_json=next((x for x in onun.get('hipotez', []) if x.get('kod') == kod), None))
    json.dump(sonuc, open(os.path.join(DN_OUT, 'karsilastir%s.json' % DN_EK), 'w'), indent=1, default=_js)
    return sonuc


def dn_ozet():
    """Repo json'u: ana kol (cetvel 1.1, sicrama) + duyarliliklar + karsilastirma + denetci karari."""
    P = dn_panel_yukle()
    ana = json.load(open(os.path.join(DN_OUT, 'denetim_kos.json')))
    ham = json.load(open(os.path.join(DN_OUT, 'denetim_kos_sicramasiz.json')))
    neg = json.load(open(os.path.join(DN_OUT, 'denetim_kos_negac.json')))
    kar = json.load(open(os.path.join(DN_OUT, 'karsilastir.json')))
    dog = json.load(open(os.path.join(DN_OUT, 'dogrula.json')))
    e = pd.read_parquet(DN_EYLEM)
    e['t'] = [_gun_esle(P, x) for x in e['tarih']]
    duy = {}
    # E1: Yahoo 'bolunme' alaninda ayrilma (spin-off) duzeltmeleri: oran kucuk paydali kesir degil
    b = pd.read_csv(os.path.join(DN_OUT, 'satir_E1.csv'))
    b = b[b['tekil']]
    yuv = b['doz'].apply(lambda x: any(abs(x * k - round(x * k)) < 2e-3 for k in (1, 2, 3, 4, 5, 8, 10)))
    duy['E1_kesirli_oran_haric'] = dict(atilan=int((~yuv).sum()), atilan_ornek=b[~yuv]['sembol'].tolist()[:42],
                                        **_kisa(dn_istatistik(b[yuv].reset_index(drop=True), +1)))
    # E3: fiyatin %10'undan buyuk tek seferlik dagitimlar
    b = pd.read_csv(os.path.join(DN_OUT, 'satir_E3.csv'))
    b = b[b['tekil']]
    tm = e[e['temettu'] > 0][['sembol', 't', 'temettu']]
    mm = b.merge(tm, on=['sembol', 't'])
    mm['oran'] = [r.temettu / P['C'][r.t - 1, P['sidx'][r.sembol]] for r in mm.itertuples()]
    duy['E3_fiyatin_yuzde10_ustu_dagitim_haric'] = dict(
        atilan=int((mm['oran'] > 0.10).sum()), **_kisa(dn_istatistik(mm[mm['oran'] <= 0.10].reset_index(drop=True), +1)))
    karar = {
        'E1': 'OLCULEMEDI',
        'E2': 'OLCULEMEDI',
        'E3': 'TUTMADI',
        'E4': 'TUTMADI',
    }
    gerekce = {
        'E1': 'ana kolda TUTMADI sinirda (ust uc 4,69 puan; ajan 4,97); 277 olayin 42si Yahoo bolunme alanina '
              'yazilmis ayrilma / birlesme duzeltmesi (kesirli oran: EBAY 2,376, HPQ 2,202, RTX 1,589, XRX 1,518 ...); '
              'bunlar cikinca 235 olay, ust uc 5,62 puan > 5: OLCULEMEDI',
        'E2': 'ham fark -18,9 puan, her curutme kolunda anlamli; ama ayni sirketler olaysiz gunde de -9,9 puan '
              '(PL2); gercek - PL2 -6,8 puan [-14,8; +1,8] anlamli degil: etki sirket turunden ayrilamadi',
        'E3': 'aralik [-2,05; +4,64] sifiri kesiyor, ust uc < 5 puan; en buyuk 10 haric -2,3 puan [-4,6; -0,2] '
              '(medyan -2,6): ortalama birkac buyuk kazanandan',
        'E4': 'aralik [-3,54; +0,25] sifiri kesiyor, beklenen uc 3,5 puan < 5; SIRA +0,002 (ters isaret). '
              'Sicrama suzgeci olmadan -2,4 puan [-5,0; -0,02] anlamli ama SIRA yine ters: sonuc suzgece duyarli',
    }
    out = dict(surum='iz_ara_t1_denetim 1.0 (2026-12-07)', ana_kol='cetvel 1.1 tanimi (x3 sicrama penceresi olcu disi), '
               'is tanimi metninden bagimsiz yazildi', hipotez={})
    for kod in DN_HIPO:
        a = ana['hipotez'][kod]
        aj = kar[kod]['ajan_json']
        k = kar[kod]
        out['hipotez'][kod] = dict(
            ad=DN_HIPO[kod]['ad'], yon='yukari' if DN_HIPO[kod]['yon'] > 0 else 'kacinma',
            yeniden_uretildi='evet' if abs(a['fark_ort'] - aj['fark_ort']) < 0.003 and
            (a['ci_alt'] > 0) == (aj['ci_alt'] > 0) and (a['ci_ust'] < 0) == (aj['ci_ust'] < 0) else 'hayir',
            olay=dict(denetci=k['ben_n'], ajan=k['ajan_n'], ortak=k['ortak'], denetci_fazla=k['n_ben_fazla'],
                      ajan_fazla=k['n_ajan_fazla'], denetci_fazla_liste=k['ben_fazla']),
            satir_esitlik=dict(r_esit=k['satir']['r']['esit_1e6'], giris_esit=k['satir']['giris']['esit_1e6'],
                               giris_gunu_esit=k['satir']['giris_gunu_esit'], es_n_esit=k['satir']['es_n_esit'],
                               fark_maks_mutlak_ayrim=k['satir']['fark']['max_abs']),
            denetci=dict(n=a['n'], fark_ort=a['fark_ort'], fark_medyan=a['fark_medyan'], ci_alt=a['ci_alt'],
                         ci_ust=a['ci_ust'], p=a['p'], sira_ort=a['sira_ort'], ilk10_haric_ort=a['ilk10_haric_ort'],
                         hucreler=a['hucreler'], ters_hucre=a['ters_hucre'], pl1_50=a['pl1'], pl1_200=a['pl1_200_bilgi'],
                         pl2_50=a['pl2'], doz=a['doz'], mutlak=a['mutlak'], olasilik=a['olasilik']),
            ajan=dict(n=aj['n'], fark_ort=aj['fark_ort'], fark_medyan=aj['fark_medyan'], ci_alt=aj['ci_alt'],
                      ci_ust=aj['ci_ust'], p=aj['p'], sira_ort=aj['sira_ort'], pl1=aj['pl1'], pl2=aj['pl2'],
                      doz_rho=aj['doz_rho'], oneri_karar=aj.get('oneri_karar'), ajan_oneri_karar=aj.get('ajan_oneri_karar')),
            fark=dict(fark_ort=a['fark_ort'] - aj['fark_ort'], ci_alt=a['ci_alt'] - aj['ci_alt'],
                      ci_ust=a['ci_ust'] - aj['ci_ust'], sira_ort=a['sira_ort'] - aj['sira_ort']),
            sizinti=dict(bulgu='yok', dogrulama_25=dict(
                ham_olay_ayni_gun=sum(r['ham_olay_var'] and r['ham_tarih'] == r['t'] for r in dog[kod]),
                kosul_tutar=sum(r['kosul_tutar'] for r in dog[kod]),
                giris_t1_acilis=k['dogrula_giris_esit'],
                sec_8k_t_oncesi=(sum(bool(r['sec_8k_once']) for r in dog[kod]) if kod in ('E1', 'E2') else None),
                n=len(dog[kod]))),
            curutme=a['curutme'],
            duyarlilik=dict(sicramasiz=_kisa(ham['hipotez'][kod]), negatif_ac_haric=_kisa(neg['hipotez'][kod])),
            denetci_karar=karar[kod], gerekce=gerekce[kod])
    out['duyarlilik_veri'] = duy
    json.dump(out, open(DN_JSON, 'w'), indent=1, ensure_ascii=False, default=_js)
    return out


if __name__ == '__main__':
    kom = sys.argv[1] if len(sys.argv) > 1 else ''
    if kom == 'panel':
        dn_panel_kur()
    elif kom == 'olay':
        dn_olay_kur()
    elif kom == 'dogrula':
        dn_dogrula()
    elif kom == 'test':
        dn_test()
    elif kom == 'kos':
        dn_kos()
    elif kom == 'karsilastir':
        dn_karsilastir()
    elif kom == 'ozet':
        dn_ozet()
    else:
        print(__doc__)
        sys.exit(2)
