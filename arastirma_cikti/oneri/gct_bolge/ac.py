"""fiyat_gunluk.csv.gz paketini betiklerin beklediği düzene açar.
Kullanım: python3 -I ac.py <hedef_klasor>
Üretir: <hedef>/gct/gct_gunluk.csv (date,open,high,low,close,volume) ve <hedef>/alti/<AD>.csv (başlıksız: tarih,o,h,l,c).
"""
import os, sys
import pandas as pd

def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__); return 2
    hedef = sys.argv[1]
    kaynak = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fiyat_gunluk.csv.gz")
    D = pd.read_csv(kaynak)
    os.makedirs(os.path.join(hedef, "gct"), exist_ok=True)
    os.makedirs(os.path.join(hedef, "alti"), exist_ok=True)
    g = D[D["sembol"] == "GCT"][["tarih", "o", "h", "l", "c", "hacim"]].copy()
    g["hacim"] = g["hacim"].astype("int64")
    g.columns = ["date", "open", "high", "low", "close", "volume"]
    g.to_csv(os.path.join(hedef, "gct", "gct_gunluk.csv"), index=False)
    for ad in ("FCX", "SU", "ABBN", "ENR", "DUE"):
        d = D[D["sembol"] == ad][["tarih", "o", "h", "l", "c"]]
        if d.empty:
            print("HATA: pakette yok:", ad); return 1
        d.to_csv(os.path.join(hedef, "alti", ad + ".csv"), index=False, header=False)
    print("açıldı:", hedef, "| satır:", len(D))
    return 0

if __name__ == "__main__":
    sys.exit(main())
