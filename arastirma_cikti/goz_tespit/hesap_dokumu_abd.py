# HESAP DÖKÜMÜ (ABD): işaretli kör set sayfalarının "sonrası" hesabı sayı sayı (Cemal gerçek veriyle karşılaştırsın diye). Yeni ölçüm değil:
# isaret_sonrasi_kontrol.json satırlarını ham fiyatla yeniden kurar, eşitliği denetler, tablo PDF'i yazar. GT11 / GT12 (kör) kullanılmaz.
import sys, os, json, logging
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
sys.path.insert(0, "/home/user/col_yolu")
log = logging.getLogger("hesap_dokumu"); logging.basicConfig(level=logging.WARNING)
G = os.path.dirname(os.path.abspath(__file__))
AN = {"GT1": "GT_onay_anahtar.json", "GT3": "GT3_onay_anahtar.json", "GT4": "GT4_onay_anahtar.json", "GT5": "GT5_onay_anahtar.json", "GT9": "GT9_onay_anahtar.json", "GT10": "GT10_onay_anahtar.json"}
ISR = {"EVET": "✓ çöl", "KISMEN": "K kısmen", "ERKEN": "E erken", "HAYIR": "× değil"}
def tr(x: float) -> str:
    s = f"{x:,.2f}" if abs(x) >= 100 else (f"{x:.3f}" if abs(x) >= 1 else f"{x:.4f}")
    return s.replace(",", "§").replace(".", ",").replace("§", ".")
def gun(t) -> str: return pd.Timestamp(t).strftime("%d.%m.%Y")
def yz(x: float) -> str: return ("+" if x >= 0 else "−") + "%" + f"{abs(100 * x):.1f}".replace(".", ",")
def blok(r, d, t):
    """Bir bölgenin metin satırları; hesap burada yeniden yapılır ve json ile karşılaştırılır."""
    O, H, L, C = (d[c].to_numpy(float) for c in ("Open", "High", "Low", "Close")); e = O[t + 1]; u, a = 1.05 * e, 0.95 * e
    up = np.where(H[t + 1:t + 16] >= u)[0]; dn = np.where(L[t + 1:t + 16] <= a)[0]; iu = up[0] if len(up) else 99; ia = dn[0] if len(dn) else 99
    once = "HICBIRI" if iu == ia == 99 else ("AYNI_MUM" if iu == ia else ("YUKARI" if iu < ia else "ASAGI")); r15 = C[t + 15] / e - 1
    if not (once == r["once"] and abs(r15 - r["R15"]) < 1e-9 and abs(e - r["giris_fiyat"]) < 1e-9 and gun(d.index[t + 1]) == gun(r["giris_tarih"])):
        raise ValueError(f"kontrol dosyasıyla uyuşmuyor: {r['set']} s.{r['sayfa']} {r['sembol']}")
    S = [f"{r['set']} s. {r['sayfa']}   {r['sembol']} (ABD)   işaretin: {ISR[r['cemal']]}" + ("   [gelişigüzel seçilmiş bölge]" if r["kol"] == "RASTGELE" else ""),
         f"Bölge {gun(r['bolge_bas'])} – {gun(r['bolge_son'])} ({r['bolge_mum']} mum).  Giriş = {gun(d.index[t + 1])} AÇILIŞ = {tr(e)}",
         f"+%5 çizgisi = giriş x 1,05 = {tr(u)}      −%5 çizgisi = giriş x 0,95 = {tr(a)}", "",
         f"{'mum':<12}{'tarih':<12}{'açılış':>11}{'yüksek':>11}{'düşük':>11}{'kapanış':>11}   not"]
    for k in range(t, t + 16):
        n = k - t; nt = ""
        if n == 1: nt = "GİRİŞ (açılış fiyatı)"
        if n >= 1 and n - 1 == iu and iu <= ia: nt += ("; " if nt else "") + "★ yüksek +%5'e değdi"
        if n >= 1 and n - 1 == ia and ia <= iu: nt += ("; " if nt else "") + "★ düşük −%5'e değdi"
        if n == 15: nt += ("; " if nt else "") + "15. mum kapanışı"
        S.append(f"{('bölge sonu' if n == 0 else str(n) + '.'):<12}{gun(d.index[k]):<12}{tr(O[k]):>11}{tr(H[k]):>11}{tr(L[k]):>11}{tr(C[k]):>11}   {nt}")
    sn = {"YUKARI": f"önce +%5 ({iu + 1}. mum)", "ASAGI": f"önce −%5 ({ia + 1}. mum)", "AYNI_MUM": f"aynı mumda ikisine de değdi ({iu + 1}. mum): sayılmadı", "HICBIRI": "15 mumda ikisine de değmedi"}[once]
    S += ["", f"SONUÇ: {sn}.   15 mum getirisi = {tr(C[t + 15])} / {tr(e)} − 1 = {yz(r15)}",
          f"Aynı hissenin sıradan günü (2016-22 bütün günler, aynı hesap): {yz(r['T1'])}.   Fark: {yz(r['TF15']).replace('%', '')} puan."]
    vn = [q for q in (r.get("veri_notu") or [])]
    if vn:
        m = "Veri notu: " + "; ".join(vn); S += [m[:112]] + ([("           " + m[112:224])] if len(m) > 112 else [])
    return S
def ana() -> int:
    import MUM_IZI as MI, GOZ_TESPIT as GT
    logging.disable(logging.INFO)
    R = [r for r in json.load(open(os.path.join(G, "isaret_sonrasi_kontrol.json"), encoding="utf-8"))["satirlar"] if r["pazar"] == "ABD"]
    V = MI.mi_veri("ABD", GT.GT_YOL["acik"])["V"]; KEY = {(a, q["sayfa"]): q for a, f in AN.items() for q in json.load(open(os.path.join(G, f), encoding="utf-8"))["sayfalar"]}
    sira = {a: i for i, a in enumerate(AN)}; R.sort(key=lambda r: (sira[r["set"]], r["sayfa"])); B = []
    for r in R:
        q = KEY[(r["set"], r["sayfa"])]; assert q["sembol"] == r["sembol"] and q["pazar"] == "ABD"; B.append(blok(r, V[r["sembol"]], int(q["t"])))
    kapak = ["HESAP DÖKÜMÜ — AMERİKA HİSSELERİ", "", f"İşaretlediğin {len(B)} Amerika bölgesinin sonrası, sayı sayı. Her bölgede: bölgenin son mumu,", "giriş mumu ve sonraki 15 mumun açılış / yüksek / düşük / kapanış fiyatları (kodun kullandığı veri).", "",
             "HESAP NASIL YAPILIYOR", "1. Giriş fiyatı = bölgeden sonraki ilk mumun AÇILIŞI.", "2. +%5 çizgisi = giriş x 1,05;  −%5 çizgisi = giriş x 0,95.",
             "3. Giriş mumu dahil 15 mumda sırayla bakılır: hangi mumun YÜKSEĞİ +%5 çizgisine,", "   hangi mumun DÜŞÜĞÜ −%5 çizgisine önce değdi. Aynı mumda ikisi de olursa sayılmaz.",
             "4. 15 mum getirisi = 15. mumun KAPANIŞI / giriş − 1.", "5. Sıradan gün = aynı hissenin 2016-22 arasındaki her günü için aynı hesabın ortalaması.", "",
             "NASIL KARŞILAŞTIRIRSIN", "TradingView'da hisseyi aç (günlük mum), tablodaki tarihe git, açılış / yüksek / düşük / kapanışı karşılaştır.", "",
             "BİLMEN GEREKEN", "• Fiyatlar bölünme VE temettü düzeltmeli. Temettü veren hissede seviye TradingView'dan biraz düşük", "  görünebilir; oranlar (+%5 / −%5, getiri) çok az değişir.",
             "• Sonradan birleştirme (ters bölünme) yapmış hisselerde eski fiyatlar çok büyük görünür; TradingView da aynısını yapar.", "• Hacmi sıfır ya da yüksek = düşük olan günler veriden atılmıştır; varsa bölgenin altında yazıyor.",
             "• Fark görürsen set ve sayfa numarasını yaz (ör. 'GT10 s. 20').", "", "Sıra: set ve sayfa numarası. BIST sayfaları bu dosyada yok (BIST verisi düzeltilecek)."]
    yol = os.path.join(G, "HESAP_DOKUMU_ABD.pdf"); tmp = yol + ".tmp"
    with PdfPages(tmp) as pdf:
        def sayfa(bloklar, no):
            fig = plt.figure(figsize=(8.3, 14.5)); y = 0.965
            for S in bloklar:
                for i, s in enumerate(S):
                    fig.text(0.045, y, s, family="DejaVu Sans Mono", fontsize=7.4 if i else 9.2, fontweight="bold" if i in (0,) or s.startswith("SONUÇ") else "normal", va="top"); y -= 0.0178
                y -= 0.03
            fig.text(0.5, 0.012, str(no), ha="center", fontsize=7); pdf.savefig(fig); plt.close(fig)
        fig = plt.figure(figsize=(8.3, 14.5))
        for i, s in enumerate(kapak): fig.text(0.06, 0.95 - 0.024 * i, s, family="DejaVu Sans", fontsize=13 if i == 0 else 9.3, fontweight="bold" if s.isupper() or i == 0 else "normal", va="top")
        pdf.savefig(fig); plt.close(fig)
        for i in range(0, len(B), 2): sayfa(B[i:i + 2], i // 2 + 2)
    os.replace(tmp, yol); print("yazıldı", yol, "bölge", len(B), "sayfa", 1 + (len(B) + 1) // 2, "boyut", os.path.getsize(yol)); return 0
if __name__ == "__main__":
    try: sys.exit(ana())
    except Exception as e:
        log.error("hesap dökümü üretilemedi: %r", e); raise
