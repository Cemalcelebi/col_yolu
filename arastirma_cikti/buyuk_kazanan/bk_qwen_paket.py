"""BK QWEN PAKETİ: kapanmış KÖR-48 setinin anahtarı + etiket kuralı + 48 hissenin sinyal öncesi / sonrası günlük fiyatları, tek .xlsx.

Cemal (3 Aralık 2026): Qwen üç şey istedi (ham panel, 48'lik setin anahtarı, etiket kuralı); 'ona da görev verelim'.
KÖR-48 dört okuyucuyla (sonnet, opus, Cemal, Qwen) puanlandı ve KAPANDI; anahtarı açmak artık sızıntı değildir. Anahtarın öteki
bölümleri (tek grafik 200'lük set) AÇILMAZ: bu dosya yalnız 'kor' bölümünü okur.

Komut:
  python arastirma_cikti/buyuk_kazanan/bk_qwen_paket.py <cikti.xlsx>
Veri: /root/.kasa/ham/bk/kesif (O/H/L/C/V, tarih, olaylar) ve /root/.kasa/ham/bk/gorsel/anahtar.json. Çıktı ham fiyat içerdiği için
repoya KONMAZ (yol repo içindeyse durur). Colab'da kod değişirse çalışma zamanını yeniden başlat (exec önbelleği).
"""
from __future__ import annotations

import os
import sys

_CK_ONCE_BKQ = {k: id(v) for k, v in globals().items()}

import json  # noqa: E402
import logging  # noqa: E402
from typing import Any, Dict, List  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BKQ_AYAR: Dict[str, Any] = {
    "surum": "BK_QWEN_PAKET v1.0 (2026-12-03)",
    "kesif": "/root/.kasa/ham/bk/kesif",
    "anahtar": "/root/.kasa/ham/bk/gorsel/anahtar.json",
    "once": 249,     # sinyal gününden önceki bar sayısı (bar -249 .. 0)
    "sonra": 60,     # sinyal sonrası bar sayısı (bar +1 = giriş günü, +60 = çıkış günü)
    "bk": 0.50, "bky": -1.0 / 3.0,
}
_BKQ_DIZIN = os.path.dirname(os.path.abspath(__file__))
_BKQ_REPO = os.path.abspath(os.path.join(_BKQ_DIZIN, "..", ".."))
_bkq_log = logging.getLogger("bk_qwen_paket")

BKQ_OKU: List[str] = [
    "ANSWER KEY AND DATA FOR THE 48-CHART BLIND TEST (set is now closed)",
    "",
    "1. WHAT THIS FILE IS",
    "Sheet KEY_48: the answer key for the 48 blind charts you scored earlier. chart_no matches the number printed on each chart in the PDF.",
    "Sheet PRICES_48: daily OHLCV for the same 48 stocks: 250 bars up to the signal day (bar -249 .. 0) and 60 bars after it (bar +1 .. +60).",
    "The charts you saw showed bars -119 .. 0. Bar 0 is the signal day (the last bar on the chart). Prices are split/dividend adjusted.",
    "",
    "2. LABEL RULE (exact)",
    "Entry = OPEN of the first trading day after the signal day (bar +1).",
    "r60 = CLOSE of bar +60 / entry - 1. Bar +60 is the 60th trading day counting the entry day as day 1.",
    "BIG_WINNER: r60 >= +50%.  BIG_LOSER: r60 <= -33.3%.",
    "It is the 60th-day CLOSE. It is NOT an intraday or any-day touch of +50% / -33% within the 60 days.",
    "Events with r60 between -33.3% and +50% were not included in the set.",
    "",
    "3. HOW THE SET WAS BUILT",
    "Universe: US-listed stocks. Event: a 'sector wind' signal day (the stock's own sector basket was rising strongly). Signal dates 2017-2024.",
    "Only volatile stocks: standard deviation of daily returns over the previous 60 days >= 3%.",
    "24 winners and 24 losers, each winner paired with a loser from the same calendar quarter. Chart numbers were shuffled.",
    "",
    "4. RESULTS OF THE BLIND TEST (AUC; chance = 0.50)",
    "Your scores: AUC 0.46 (charts scored 4-5: 9 of 21 were winners; charts scored 1-2: 10 of 21 were losers).",
    "Two other vision models: 0.44 and 0.47. A human chart reader: 23 ticks, 11 winners. Nobody separated the classes.",
    "Your score per chart is in column qwen_score_1to5 of KEY_48, so you can see where you were right and wrong.",
    "",
    "5. ALREADY TESTED ON 11,557 EVENTS (2016-2024) AND DID NOT SEPARATE WINNERS FROM LOSERS",
    "Please do not just repeat these. In every case the feature either did nothing or raised BOTH tails (more winners AND more losers):",
    "- higher volatility (raises both tails; 87-89% of big winners come from stocks with daily volatility >= 3%, and so do the big losers)",
    "- price above the 200-day average (winner share 9.0% vs 7.9%; no difference in 2023-24)",
    "- gap up on high volume that holds (two definitions), flag after a run-up, vertical run-up, crash, high-volume sharp drop before the signal",
    "- Bollinger squeeze plus breakout; fundamentals of a 'tight story' (revenue growth, no dilution)",
    "- 7 rules that looked good in 2016-2024 all failed on held-out 2025-26 data",
    "",
    "6. YOUR TASK",
    "Using the key and the prices, look for what distinguishes winners from losers BEFORE the signal (bars <= 0 only).",
    "Give at most 5 ideas, ranked. State each one as a precise rule that can be computed from daily OHLCV, with explicit windows and thresholds.",
    "For each rule say which of the 48 charts satisfy it and how many of those are winners.",
    "Never use bars > 0 in a rule. With 48 examples a pattern can easily be chance: prefer rules with a mechanical reason.",
    "We will test every rule you send on 11,557 events from 2016-2024 and on held-out 2025-26 data, against matched control stocks.",
    "",
    "7. ABOUT THE FULL RAW PANEL YOU ASKED FOR",
    "The full panel (about 2,900 US stocks, daily OHLCV, 2015-2026) is a 145 MB Python pickle. It cannot be attached to a chat and is not a format you can read.",
    "If you can really load and compute on a data file, tell us exactly what you can take: file format (CSV / Parquet), maximum size, fields, date range, number of stocks.",
    "We will then produce a single file to that specification. We will keep 2025-26 out of it, so that your rules can be tested on data you have not seen.",
]


def _bkq_yanit(yol: str) -> Dict[int, int]:
    cik: Dict[int, int] = {}
    if not os.path.isfile(yol):
        return cik
    with open(yol, encoding="utf-8") as f:
        for s in f:
            p = [x.strip() for x in s.split("|")]
            if len(p) >= 2 and p[0].isdigit() and p[1].isdigit():
                cik[int(p[0])] = int(p[1])
    return cik


def bkq_tablolar() -> Dict[str, pd.DataFrame]:
    """KEY_48 ve PRICES_48 tablolarını kurar; r60'ı fiyatlardan yeniden hesaplayıp anahtarla karşılaştırır (assert)."""
    K = BKQ_AYAR["kesif"]
    try:
        R = pd.read_pickle(os.path.join(K, "olaylar.pkl"))
        D = {a: np.load(os.path.join(K, a + ".npy")) for a in ("O", "H", "L", "C", "V")}
        T = pd.to_datetime(np.load(os.path.join(K, "tarih.npy"), allow_pickle=True))
        with open(BKQ_AYAR["anahtar"], encoding="utf-8") as f:
            A = json.load(f)["kor"]            # yalnız kapanmış KÖR-48 bölümü
    except Exception as e:
        _bkq_log.error("veri okunamadı: %s", e)
        raise RuntimeError(f"veri okunamadı: {e}") from e
    R = R[R["tur"] == "ruzgar"].drop_duplicates("olay_id").set_index("olay_id")
    qwen = _bkq_yanit(os.path.join(_BKQ_DIZIN, "gorsel", "yanit_qwen_kor.txt"))
    cemal = _bkq_yanit(os.path.join(_BKQ_DIZIN, "gorsel", "yanit_cemal_kor.txt"))
    anahtar, fiyat = [], []
    for no in sorted(A, key=int):
        v = A[no]
        r = R.loc[v["olay_id"]]
        j, t, g = int(r["j"]), int(r["t_i"]), int(r["g_i"])
        if g != t + 1:
            raise RuntimeError(f"grafik {no}: giriş günü sinyalin ertesi günü değil (g_i - t_i = {g - t})")
        c = g + BKQ_AYAR["sonra"] - 1
        r60 = float(D["C"][c, j] / D["O"][g, j] - 1.0)
        if abs(r60 - float(v["r60"])) > 1e-6:
            raise RuntimeError(f"grafik {no}: r60 fiyatlardan yeniden üretilemedi ({r60} / {v['r60']})")
        sinif = "BIG_WINNER" if r60 >= BKQ_AYAR["bk"] else ("BIG_LOSER" if r60 <= BKQ_AYAR["bky"] else "?")
        if sinif == "?" or (sinif == "BIG_WINNER") != (v["sinif"] == "BK"):
            raise RuntimeError(f"grafik {no}: sınıf anahtarla uyuşmuyor")
        anahtar.append({"chart_no": int(no), "symbol": v["sembol"], "signal_date": T[t].date().isoformat(),
                        "entry_date": T[g].date().isoformat(), "exit_date": T[c].date().isoformat(), "class": sinif,
                        "r60_pct": round(100 * r60, 1), "daily_vol_60d_pct": round(100 * float(v["sg60"]), 2),
                        "qwen_score_1to5": qwen.get(int(no)), "human_tick_will_rise": (1 if cemal.get(int(no), 0) >= 4 else 0) if cemal else None})
        for i in range(max(0, t - BKQ_AYAR["once"]), c + 1):
            o, h, lo, cl, vo = (float(D[a][i, j]) for a in ("O", "H", "L", "C", "V"))
            if not all(np.isfinite(x) for x in (o, h, lo, cl)):
                continue                        # işlem olmayan gün
            fiyat.append({"chart_no": int(no), "bar": i - t, "date": T[i].date().isoformat(), "open": round(o, 4), "high": round(h, 4),
                          "low": round(lo, 4), "close": round(cl, 4), "volume": int(vo) if np.isfinite(vo) else None})
    KEY, PR = pd.DataFrame(anahtar), pd.DataFrame(fiyat)
    if len(KEY) != 48 or int((KEY["class"] == "BIG_WINNER").sum()) != 24:
        raise RuntimeError("anahtar 48 satır / 24 kazanan değil")
    return {"KEY_48": KEY, "PRICES_48": PR}


def bkq_yaz(yol: str) -> Dict[str, Any]:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    yol = os.path.abspath(yol)
    if yol.startswith(_BKQ_REPO + os.sep):
        raise RuntimeError("çıktı ham fiyat içerir; repo içine yazılmaz")
    tb = bkq_tablolar()
    wb = Workbook()
    ws = wb.active
    ws.title = "OKU"
    ws.column_dimensions["A"].width = 150
    for i, s in enumerate(BKQ_OKU, 1):
        h = ws.cell(row=i, column=1, value=s)
        baslik = i == 1 or (len(s) > 2 and s[0].isdigit() and s[1] == ".")
        h.font = Font(name="Arial", size=12 if i == 1 else 10, bold=baslik)
        h.alignment = Alignment(wrap_text=True, vertical="top")
    for ad, df in tb.items():
        w = wb.create_sheet(ad)
        for k, kol in enumerate(df.columns, 1):
            h = w.cell(row=1, column=k, value=kol)
            h.font = Font(name="Arial", size=10, bold=True)
            w.column_dimensions[h.column_letter].width = max(12, len(kol) + 2)
        for satir in df.itertuples(index=False):
            w.append([None if (isinstance(x, float) and np.isnan(x)) else x for x in satir])
        for row in w.iter_rows(min_row=2):
            for h in row:
                h.font = Font(name="Arial", size=10)
        w.freeze_panes = "A2"
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    wb.save(yol)
    _bkq_log.info("yazıldı: %s", yol)
    return {"yol": yol, "bayt": os.path.getsize(yol), "anahtar_satir": int(len(tb["KEY_48"])), "fiyat_satir": int(len(tb["PRICES_48"]))}


def _cakisma_kontrol_bkq(_once=_CK_ONCE_BKQ, _dosya="bk_qwen_paket.py"):
    g = globals()
    atla = ("_CK_ONCE_BKQ", "_cakisma_kontrol_bkq", "In", "Out", "_", "get_ipython", "exit", "quit")
    std = ("os", "sys", "np", "pd", "json", "logging", "annotations", "Any", "Dict", "List")
    ezilen = sorted(k for k, i in _once.items() if k in g and id(g[k]) != i and not k.startswith("__") and k not in atla and k not in std)
    if ezilen:
        raise RuntimeError(f"{_dosya}: bellekteki şu adları EZDİ -> {ezilen} (çalışma zamanını yeniden başlat)")


_cakisma_kontrol_bkq()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if len(sys.argv) != 2:
        print("kullanım: python bk_qwen_paket.py <cikti.xlsx>")
        sys.exit(2)
    try:
        print(json.dumps(bkq_yaz(sys.argv[1]), ensure_ascii=False))
    except Exception as _e:
        _bkq_log.error("%s", _e)
        sys.exit(1)
