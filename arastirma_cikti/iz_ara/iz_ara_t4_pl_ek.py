"""IZ ARAMA T4 — EK PLASEBO (BİLGİ; karar değiştirmez). Gerçek ölçümden (kos) ÖNCE koşulur.

Neden: ön kayıtlı PL1 (U9, U15) üç hipotezde de 'kusurlu' çıktı. Ön kayıtlı PL1 rastgele coinleri OLAYLI coinlerden de
çekiyor (K3: rastgele evren coini üst beşte birden de gelebiliyor; K1/K2: rastgele kategorinin üyeleri o gün rüzgârdaki bir
kategorinin üyesi olabiliyor), oysa eş havuzu bu coinleri dışlıyor. İş tanımı bölüm 1'deki genel PL1 tanımı 'olaysız rastgele'
der. Bu dosya PL1'i OLAYSIZ çekimle (yalnız eş havuzundaki coinlerden) yeniden koşar: kusur cetvelde mi, plasebo
çekiminde mi, ayrılsın. Ön kayıtlı karar kuralı DEĞİŞMEZ (PL1 kusurlu -> ÖLÇÜLEMEDİ); bu sonuç yalnız raporda bilgi.
Komut: python -I iz_ara_t4_pl_ek.py
"""
import os, sys, json, importlib.util
import numpy as np

_y = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iz_ara_t4.py')
_s = importlib.util.spec_from_file_location('iz_ara_t4_mod', _y)
T4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T4)


def main():
    if os.path.exists(os.path.join(T4.t4_DIR, 'kos_bitti.json')):
        raise RuntimeError('ek plasebo kos öncesi koşulmalıydı; kos_bitti.json var')
    D, H, ids, M, Z = T4.t4_yukle()
    T = len(H['gun'])
    F15 = T4.t4_ileri(H, 15); F7 = T4.t4_ileri(H, 7)
    E = T4.t4_olaylar(H, M, Z)
    hv = {k: T4.t4_havuz_maske(H, Z, k) for k in ('K1', 'K3')}
    rng = np.random.default_rng(20261208)
    out = {'K1': [], 'K2': [], 'K3': []}
    for r in range(200):
        for kod, h, F in (('K1', 15, F15), ('K2', 15, F15), ('K3', 7, F7)):
            te = E[kod]['t']
            pool = hv['K3'] if kod == 'K3' else hv['K1']
            tt, ii = [], []
            for t, c in zip(*np.unique(te, return_counts=True)):
                cand = np.nonzero(pool[t] & H['Uret'][t])[0]          # olaysız: yalnız eş havuzundan
                if not len(cand):
                    continue
                sel = rng.choice(cand, min(c, len(cand)), replace=False)
                tt += [t] * len(sel); ii += list(sel)
            tt, ii = np.array(tt, int), np.array(ii, int)
            s, _, _, _ = T4.t4_sira(H, F, pool, tt, ii)
            b = T4.t4_ort_ci(s, H['gun'][tt + 1], tohum=r)
            out[kod].append(dict(n=b['n'], ort=b['ort'], alt=b['alt'], ust=b['ust']))
    oz = {}
    for kod, L in out.items():
        o = np.array([x['ort'] for x in L]); a = np.array([x['alt'] for x in L])
        oz[kod] = dict(tekrar=len(L), n_ort=float(np.mean([x['n'] for x in L])), ort=float(o.mean()), sd=float(o.std()),
                       alt_pozitif_pay=float((a > 0).mean()),
                       temiz=bool((a > 0).mean() <= 0.10 and abs(o.mean()) <= 0.005))
    json.dump(dict(not_='BİLGİ: olaysız çekimli PL1 (aynı olay günleri ve sayıları); karar kuralını değiştirmez', ozet=oz),
              open(os.path.join(T4.t4_DIR, 'plasebo_ek.json'), 'w'), indent=1)
    print(json.dumps(oz, indent=1))


if __name__ == '__main__':
    main()
