import sys, json
import numpy as np, pandas as pd
S = sys.argv[1]
def gunluk(ad):
    d = pd.read_csv(f"{S}/alti/{ad}.csv", header=None, names=["t","o","h","l","c"], parse_dates=["t"]).set_index("t")
    return d
def hafta(d):
    w = d.resample("W-FRI").agg({"o":"first","h":"max","l":"min","c":"last"}).dropna()
    w["n"] = d["c"].resample("W-FRI").count().reindex(w.index)
    return w
def olc(w, a, b):
    """a..b (dahil) hafta dizinleri: bolge."""
    o,h,l,c = [w[k].values for k in "ohlc"]
    boy = (h-l)/c; gov = abs(c-o)/o
    ust = np.maximum(o,c); alt = np.minimum(o,c)
    once = slice(max(0,a-26), a)
    Sn = np.median(boy[once]) if a >= 4 else np.nan
    Gn = np.median(gov[once]) if a >= 4 else np.nan
    m = b-a+1; y = m//2
    ku, ka = ust[a:b+1].max(), alt[a:b+1].min()
    yuk = (ku-ka)/np.median(c[a:b+1])
    dip1 = l[a:a+y].min() if y>0 else np.nan; dip2 = l[a+y:b+1].min()
    r = dict(hafta=m, ilk=str(w.index[a].date()), son=str(w.index[b].date()),
        kutu_yuk=round(yuk*100,1), kutu_S=round(yuk/Sn,2) if Sn==Sn else None,
        S_once=round(Sn*100,1) if Sn==Sn else None,
        dip_oran=round(dip2/dip1,3), dipler=[round(x,2) for x in l[a:b+1]],
        gov_ort=round(np.median(gov[a:b+1])*100,2), gov_once=round(Gn*100,2) if Gn==Gn else None,
        boy_ort=round(np.median(boy[a:b+1])*100,2),
        boy_oran=round(np.median(boy[a:b+1])/Sn,2) if Sn==Sn else None,
        yer=round((c[b]-ka)/(ku-ka),2), son_gov=round(gov[b]*100,2), son_boy=round(boy[b]*100,2),
        net=round((c[b]/o[a]-1)*100,1),
        kirmizi=int((c[a:b+1]<o[a:b+1]).sum()),
        altfitil=round(np.median((alt[a:b+1]-l[a:b+1])/c[a:b+1])*100,2),
        ustfitil=round(np.median((h[a:b+1]-ust[a:b+1])/c[a:b+1])*100,2))
    return r
def genel(w):
    h,l,c = w["h"].values, w["l"].values, w["c"].values
    it = int(np.argmax(h)); id_ = it + int(np.argmin(l[it:]))
    return dict(tepe=round(h[it],2), tepe_h=str(w.index[it].date()), dip=round(l[id_],2), dip_h=str(w.index[id_].date()),
        dusus=round((l[id_]/h[it]-1)*100,1), dusus_hafta=id_-it, dipten_hafta=len(w)-1-id_,
        son=round(c[-1],2), dipten=round((c[-1]/l[id_]-1)*100,1), tepeden=round((c[-1]/h[it]-1)*100,1)), it, id_
if __name__ == "__main__":
    out = {}
    # GCT referans: 2. bolge 15 May - 24 Tem 2026
    g = pd.read_csv(f"{S}/gct/gct_gunluk.csv", parse_dates=["date"]).set_index("date")
    g.columns = ["o","h","l","c","v"]; gw = hafta(g)
    a = gw.index.get_loc(pd.Timestamp("2026-05-15")); b = gw.index.get_loc(pd.Timestamp("2026-07-24"))
    r = olc(gw, a, b)
    it = int(np.argmax(gw["h"].values[:a+1]))
    r["dusus"] = round((gw["l"].values[a:b+1].min()/gw["h"].values[:a+1].max()-1)*100,1)
    out["GCT_2"] = r
    for ad in ["FCX","SU","ABBN","ENR","DUE"]:
        w = hafta(gunluk(ad)); gn, it, id_ = genel(w)
        # bolge A: dusus dibinden bir onceki ... dip haftasindan bugune
        rA = olc(w, id_, len(w)-1)
        # bolge B: fiyatin dip haftasi kutusuna ilk girdigi haftadan (kapanis <= dip haftasi sonrasi kutu ust siniri) -> elle degil: son kapanisin +/- bandina gore
        c = w["c"].values; o = w["o"].values
        ust = np.maximum(o,c); 
        ku = ust[id_:].max()
        a2 = id_
        while a2-1 > it and ust[a2-1] <= ku*1.001: a2 -= 1
        rB = olc(w, a2, len(w)-1)
        out[ad] = dict(genel=gn, dipten=rA, genis=rB, hafta_sayisi=len(w), son_hafta_gun=int(w["n"].values[-1]))
    print(json.dumps(out, ensure_ascii=False, indent=1))
