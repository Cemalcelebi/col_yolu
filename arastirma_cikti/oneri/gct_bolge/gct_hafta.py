import pandas as pd, numpy as np, sys
d = pd.read_csv(sys.argv[1], parse_dates=["date"]).set_index("date")
print("gunluk satir", len(d), d.index[0].date(), d.index[-1].date())
iso = d.index.isocalendar()
g = d.groupby([iso.year, iso.week])
w = pd.DataFrame({"t": g.apply(lambda x: x.index[-1]), "o": g["open"].first(), "h": g["high"].max(),
                  "l": g["low"].min(), "c": g["close"].last(), "v": g["volume"].sum()}).set_index("t").sort_index()
w["govde"] = (w.c - w.o).abs() / w.o * 100
w["boy"] = (w.h - w.l) / w.c * 100
w["get"] = w.c.pct_change() * 100
pd.set_option("display.width", 200)
print(w.round(2).to_string())
w.to_csv(sys.argv[2])
