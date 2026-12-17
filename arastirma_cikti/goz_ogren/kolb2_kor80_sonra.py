# -*- coding: utf-8 -*-
"""KÖR 80'in sonrası (Cemal işaretledikten SONRA): aynı 80 yer, aynı numara; sol görülen an, sağ 60 mum.
Kullanım: python kolb2_kor80_sonra.py <satir.csv.gz> <V_BIST.pkl> <kor80_anahtar.json> <isaret.json> <cikti.pdf>"""
import sys, json
import pandas as pd
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import kolb2_goster80 as g
AD = {"dogru": "sen: ✓", "X": "sen: X", "X_kendi_kutu": "sen: X + kutu", "soru_tam_olusmamis": "sen: ?", "isaretsiz": "işaretsiz"}
def main(satir, vpkl, anahtar, isaret, cikti):
    k = pd.DataFrame(json.load(open(anahtar))["satirlar"]); et = json.load(open(isaret))["isaret"]
    d = pd.read_csv(satir, low_memory=False); d = d[(d.tur == "olay") & (d.pazar == "BIST") & (d.periyot == "1D")]
    m = k[["no", "sembol", "olay_gunu"]].merge(d, on=["sembol", "olay_gunu"]).sort_values("no").reset_index(drop=True)
    assert len(m) == 80
    m["sembol_ad"] = m.sembol
    g.sec = lambda _s: (m, 7539)
    # başlıkta Cemal'in işareti görünsün diye olay_gunu alanına eklenir (yalnız yazı)
    V = __import__("pickle").load(open(vpkl, "rb"))
    m["olay_gunu_asil"] = m.olay_gunu
    g.pd.Timestamp = pd.Timestamp
    m["olay_gunu"] = m.olay_gunu  # tarih aynen
    eski = g.plt.Axes.set_title
    def baslik(self, s, *a, **kw):
        if ")" in s[:4] and "☐" in s:
            no = s.split(")")[0]; s = s.replace("☐✓  ☐✗", AD[et[no]])
        return eski(self, s, *a, **kw)
    g.plt.Axes.set_title = baslik
    g.main(satir, vpkl, cikti)
if __name__ == "__main__": main(*sys.argv[1:6])
