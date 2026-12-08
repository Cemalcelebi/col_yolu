"""İZ ARAMA DEVRİ 6 — EK14 İLERİ TEST 2 LİSTESİ (dondurma; getiri HESAPLANMAZ).

Tepki günü T 2026-09-09 .. 2026-12-03; EK14'ün dört tanımı (A4, G2, G1, G3) iz_ara_g.g_yukle'den değiştirilmeden alınır
(8-K 2.02, DÜŞMÜŞ, TG eşikleri; tekilleştirme ve U1 iz_ara_a4_denetim.d4_tekil / U1 ile aynı). Her sütun T gününe kadarki
veriden: TG (T günü tepkisi), düşüş oranı (C(T-1) / önceki 250 günün tepesi), DV20 (T günü). giriş günü yalnız takvim
bilgisidir (T+1 işlem günü; o gün geçerli bar yoksa boş). r60, fark, sıra YAZILMAZ ve HESAPLANMAZ.

Komut: python -I iz_ara_g_ileri2.py liste   (A4 sağlaması: iz_ara_a4_ileri2_liste.csv A4_U1 satırları)
"""
from __future__ import annotations

import os
import sys
import json

# ---- çakışma kapısı
_gi2_ONCE = set(globals())
for _ad in ('gi2_T', 'gi2_liste', 'gi2_saglama'):
    if _ad in _gi2_ONCE:
        raise SystemExit(f'cakisma kapisi: {_ad} zaten tanimli')

import numpy as np
import pandas as pd

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)
import iz_ara_g as G  # noqa: E402

D4 = G.D4
gi2_T = (pd.Timestamp('2026-09-09'), pd.Timestamp('2026-12-03'))
gi2_CIKTI = os.path.join(_DIR, 'iz_ara_g_ileri2_liste.csv')
gi2_A4 = os.path.join(_DIR, 'iz_ara_a4_ileri2_liste.csv')
gi2_OZET = os.path.join(G.g_OUT, 'ileri2_ozet.json')


def gi2_liste():
    G.g_kapi()
    cal, syms, z, ev = G.g_yukle()
    D = len(cal)
    acf, DV20, TG, U1, valid = z['ACf'], z['DV20'], z['TG'], z['U1'], z['valid']
    say, satir = {}, []
    for tn in G.g_TANIMLAR:
        r, c = D4.d4_tekil(ev['G_' + tn])
        Tt = cal[r]
        k = (Tt >= gi2_T[0]) & (Tt <= gi2_T[1])
        r, c = r[k], c[k]
        s = {'tekil_donemde': int(len(r))}
        u = U1[r, c]
        s['evren_disi'] = int((~u).sum()); r, c = r[u], c[u]
        gir = []
        for t, j in zip(r, c):
            gir.append(str(cal[t + 1].date()) if (t + 1 < D and valid[t + 1, j]) else '')
            dr = acf[t - 1, j] / np.nanmax(acf[max(0, t - 250):t, j])
            satir.append({'tanim': tn, 'sembol': syms[j], 'T': str(cal[t].date()), 'giris_gunu': gir[-1],
                          'TG': round(float(TG[t, j]) * 100, 4), 'dusus_orani': round(float(dr), 4),
                          'DV20': round(float(DV20[t, j]) / 1e6, 4)})
        s['liste'] = int(len(r)); s['giris_olusmamis'] = int(sum(g == '' for g in gir))
        say[tn] = s
    L = pd.DataFrame(satir)
    # mekanik kapılar
    if (L.dusus_orani > 0.60 + 1e-9).any():
        raise SystemExit('DÜŞMÜŞ kapı ihlali')
    for tn, f in [('A4', lambda x: x >= 10), ('G2', lambda x: x <= -10), ('G1', lambda x: x.abs() >= 10), ('G3', lambda x: x.abs() < 5)]:
        if not f(L.loc[L.tanim == tn, 'TG'] + 0).all():
            raise SystemExit(f'{tn} TG kapı ihlali')
    assert not any(c in L.columns for c in ('r60', 'fark_d3', 'sira_d3'))
    L.to_csv(gi2_CIKTI, index=False)
    oz = {'T': [str(gi2_T[0].date()), str(gi2_T[1].date())], 'takvim_son_gun': str(cal[-1].date()), 'sayim': say,
          'saglama_A4': gi2_saglama(L)}
    json.dump(oz, open(gi2_OZET, 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(oz, ensure_ascii=False, indent=1))
    return oz


def gi2_saglama(L):
    A = pd.read_csv(gi2_A4)
    A = A[A.tanim == 'A4_U1']
    a = set(zip(A.sembol, A['T'].astype(str)))
    b = set(zip(L.loc[L.tanim == 'A4', 'sembol'], L.loc[L.tanim == 'A4', 'T']))
    return {'a4_dosyasi_n': len(a), 'bu_liste_n': len(b), 'ortak': len(a & b),
            'yalniz_a4_dosyasi': sorted(map(list, a - b)), 'yalniz_bu_liste': sorted(map(list, b - a)), 'esit': a == b}


if __name__ == '__main__':
    {'liste': gi2_liste}[sys.argv[1] if len(sys.argv) > 1 else 'liste']()
