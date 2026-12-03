# BK QWEN 2. TUR GÖREVİ (protokol kaydı; fiyat verisi yok)

Üretim: BK_QWEN_PAKET2 v1.0 (2026-12-03), 2026-12-03 15:03:11 UTC; kod sha256 34c6ac415de7d596d7dac7672a59728e7b693bbbcae4de4ff5f9b4095257e466. Eğitim = keşif K1 (giriş <= 2022-12-31; sinyal <= 2022-12-31 kapısı). Sınama K2 (2023-24) verilmedi.

## Dosyalar

| dosya | MB | sha256 |
|---|---|---|
| BK_QWEN_R2_OKU_VE_OLAYLAR.xlsx | 0.99 | 82791e7218595d17a0fdfa0b5c33932a6d9b440d0111f70522ec113802296b34 |
| BK_QWEN_R2_windows_wind.csv.gz | 29.73 | 8445ed0d7548a48c67499676bba9adf55604857c51ee46984a9f75ab4557b6cc |
| BK_QWEN_R2_windows_control.csv.gz | 30.03 | fb4e36a3d48c88df6a07d9ed194b2cf87754bfc18c66b39ab6743d419dc9f713 |

## Sayılar

- Olay: rüzgâr 7600, kontrol 7692; sınıf: rüzgâr {'NONE': 7072, 'BIG_LOSER': 306, 'BIG_WINNER': 222}, kontrol {'NONE': 7121, 'BIG_LOSER': 327, 'BIG_WINNER': 244}.
- Mühürlü setten (ayrı kör set) çıkarılan eğitim olayı: 96 (rüzgâr 96; r60'tan BK 48, BKy 48); K1 rüzgâr gerçek sayılar: BK 270, BKy 354.
- Atılan: {"K1_ruzgar": 7696, "K1_kontrol": 7694, "sinir_disi_atilan": 0, "K1_ruzgar_tum_BK": 270, "K1_ruzgar_tum_BKy": 354, "muhurlu_set_cikarilan": 96, "muhurlu_ruzgar": 96, "muhurlu_BK": 48, "muhurlu_BKy": 48, "r60_yok_atilan": 0, "kontrol_r60_20_ustu_atilan": 2, "kontrol_r60_20_ustu_ornek": "CHRD 2020-11-02 r60=311.25, CHRD 2020-10-09 r60=521.13", "penceresiz_atilan": 0}.
- Pencere satırı: {'wind': 1844513, 'control': 1880015}; EVENTS satırı 15292 = tekil event_id 15292.
- Kapı: en geç sinyal 2022-12-29, en geç giriş 2022-12-30; bar en büyük {'wind': 0, 'control': 0}; bar 0 c == 100 {'wind': True, 'control': True}.
- r60 ham matristen (C[g+59] / O[g] - 1, 20 rastgele olay): 20 / 20 eşit (sınıf aynı, dosyadaki r60_pct ile 0,01 puanda aynı); paket r60'ı ile en büyük mutlak fark 6.9e-08 (matris float32, paket float64; tolerans 1e-5).
- R3 (green20 <= 0,45) sağlaması: {"evren": "K1 rüzgâr, sg60 >= 0,03; mühürlü set iki tarafta da hariç (paket olayları satir.pkl ile aynı olay_id kümesi)", "n": 2836, "paket_R3": 954, "satir_R3": 954, "uyusmayan": 0, "kor48_haric": {"paket": 954, "satir": 954}}.
- Küçük (oynak) sürüm üretildi: HAYIR (pencere dosyaları 45 MB altında).

## OKU sayfası (Qwen'e giden metin, aynısı)

```
ROUND 2: LEARN FROM THE LARGE EVENT SET (training data 2016-2022; test data kept by us)

A. ROUND 1 RESULT
Your five rules were tested with your exact thresholds on 4,666 volatile events (daily volatility >= 3%) you had not seen (the 48 charts excluded). None replicated.
Every comparison was made inside the same entry month (rule vs not-rule), months combined; intervals are month-clustered bootstrap 95%.
rule | definition | n rule / not-rule | P(winner) rule / not-rule | P(loser) rule / not-rule | NET [95%] | winner ratio (MH) [95%]
R1 | amp60 <= 0.065 (mean of (high-low)/close over the last 60 bars) | 2,990 / 1,676 | 5.6% / 13.1% | 6.5% / 14.9% | -0.1 [-4.5; +4.6] points | 0.36 [0.28; 0.46]
R2 | daily volatility (60d) < 7% | 4,149 / 517 | 7.3% / 16.2% | 8.8% / 15.1% | -2.1 [-8.7; +3.8] points | 0.39 [0.27; 0.56]
R3 | green20 <= 0.45 (share of the last 20 bars with close > open) | 1,710 / 2,956 | 10.1% / 7.3% | 9.6% / 9.5% | +2.0 [-0.5; +4.3] points | 1.30 [1.08; 1.58]
R4 | maxup120 <= 0.15 (largest one-day close-to-close gain in the last 120 bars) | 2,013 / 2,542 | 5.6% / 10.5% | 7.4% / 10.9% | -0.4 [-3.2; +2.6] points | 0.52 [0.39; 0.66]
R5 | at least 4 of 5: amp60<=0.065, cnt10_120<=3, green20<=0.50, maxup120<=0.15, updown60<=1.0 | 1,315 / 3,240 | 5.6% / 9.5% | 6.5% / 10.5% | -0.4 [-3.6; +2.8] points | 0.52 [0.40; 0.66]
NET = [P(winner) - P(loser)] among rule events minus the same among not-rule events.
Threshold-free check (AUC for winner vs loser among extreme events; 0.50 = chance; below 0.50 = lower value means winner):
feature | AUC on your 48 charts | AUC on 831 extreme events of the 4,666 [95%]
amp60 | 0.267 | 0.509 [0.463; 0.561]
sg60 | 0.313 | 0.523 [0.473; 0.574]
green20 | 0.369 | 0.460 [0.415; 0.508]
maxup120 | 0.328 | 0.550 [0.496; 0.609]
cnt10_120 | 0.318 | 0.545 [0.496; 0.600]
Volatility bands on the same events (winner share among extremes = winners / (winners + losers)):
daily volatility band | n | P(winner) | P(loser) | winner share among extremes | winners / losers
0.03-0.04 | 1,961 | 5.2% | 6.4% | 44.7% | 101 / 125
0.04-0.05 | 1,147 | 7.8% | 9.2% | 45.6% | 89 / 106
0.05-0.07 | 1,041 | 10.9% | 13.0% | 45.6% | 113 / 135
>=0.07 | 517 | 16.2% | 15.1% | 51.9% | 84 / 78
Conclusion: the 48-chart pattern was chance. On the unseen events the 'calm' rules R1, R2, R4, R5 cut the winner share by about half (winner ratio 0.36-0.52) and lowered the mean excess return by 4-10 points, because they mainly select calm stocks.
R3 (few green candles) is the only weak hint: winners 10.1% vs 7.3%, NET +2.0 [-0.5; +4.3]; it was +3.0 in 2016-2022 and faded to +0.6 in 2023-2024.
Your method was sound; the sample was too small, and that was our task design.

B. ROUND 2 DATA (training set: signals 2016 .. 2022)
File BK_QWEN_R2_OKU_VE_OLAYLAR.xlsx: sheet OKU (this text) and sheet EVENTS, one row per event.
EVENTS columns: event_id (a plain sequence number 1..N, it carries no information), kind ('wind' = sector-wind signal day, 'control' = ordinary stock-day without sector wind), symbol, signal_date (bar 0), entry_date, year and quarter (of signal_date), sector, daily_vol_60d_pct (standard deviation of daily log returns over the 60 bars up to bar 0, in %), r60_pct, excess_r60_pct (r60 minus the mean r60 of matched peer stocks with the same entry day and similar 60-day momentum and liquidity), class, n_bars (number of bars in the window).
Files BK_QWEN_R2_windows_wind.csv.gz and BK_QWEN_R2_windows_control.csv.gz: columns event_id, bar, o, h, l, c, dv. One row per bar; sorted by event_id, bar. Header row, no index.
bar = -249 .. 0; 0 = signal day. Bars are the last 250 trading days with a price (fewer if the stock is younger). No bar after the signal day is included.
o, h, l, c are scaled so that the signal-day close = 100 (5 significant digits), because adjusted price LEVELS leak later stock splits. Ratios (returns, ranges, candle shapes) are unchanged by this scaling. Share volume is not given.
dv = dollar volume of that day in thousand USD, rounded to an integer (close x shares; not affected by splits). dv = 0 can mean a very small amount (< 500 USD) or a day without trades; an empty dv means volume was missing.
Label rule (exact): entry = OPEN of the first trading day after the signal day; r60 = CLOSE of the 60th trading day (entry day = day 1) / entry - 1.
BIG_WINNER: r60 >= +50%. BIG_LOSER: r60 <= -33.3%. NONE otherwise. Closing basis, not an intraday touch.
Control = one ordinary stock-day (same month as a wind event, stock with a known sector, no sector wind that day), sampled once per wind event with a fixed seed; same label rule.
Counts: wind events 7,600 (BIG_WINNER 222, BIG_LOSER 306, NONE 7072); control events 7,692 (BIG_WINNER 244, BIG_LOSER 327, NONE 7121).
Note: 96 extreme wind events (48 winners and 48 losers, chosen at random within their quarter) are withheld for a separate blind test. Winner and loser base rates in these files are therefore slightly lower than the true ones (true counts among all 7,696 training wind events: 270 winners, 354 losers). The withheld events were chosen without looking at any feature.
Volatile subset (daily_vol_60d_pct >= 3): wind 2,836 (winners 186, losers 220); control 2,383.
Rows: wind windows 1,844,513, control windows 1,880,015.
Signal dates: 2015-12-31 .. 2022-12-29. Latest entry date: 2022-12-30.

C. HOW WE WILL TEST
Your rules, with your exact thresholds, on 2023-2024 events you do not have (3,861 wind events).
Every comparison is made INSIDE the same entry month (rule vs not-rule within the month; months combined with weights n1*n0/(n1+n0)). Uncertainty by month-clustered bootstrap. Bonferroni correction for the number of rules.
Primary measure: NET = [P(winner) - P(loser)] rule minus not-rule. Also: winner ratio (Mantel-Haenszel), loser ratio, mean excess return difference.
Why within the month: a pooled comparison carried a month-composition bias of 0.5-1.1 points in round 1 (placebo test).
A rule that passes there is then tested on other markets and on 2025-26, which stay sealed.

D. THE VOLATILITY TRAP
Hot stocks have more winners AND more losers. Training wind events by daily volatility band (from the files you have):
daily_vol_60d_pct band | n | P(winner) | P(loser) | winner share among extremes | mean excess r60
< 2 | 2,808 | 0.3% | 0.9% | 23.5% | -0.2 points
2-3 | 1,956 | 1.4% | 3.1% | 31.8% | -1.7 points
3-4 | 1,223 | 3.8% | 5.2% | 42.3% | -1.5 points
4-5 | 663 | 6.3% | 8.4% | 42.9% | -1.2 points
5-7 | 646 | 8.5% | 10.4% | 45.1% | +0.1 points
>= 7 | 304 | 13.8% | 10.9% | 56.0% | +7.1 points
A useful rule must improve the balance (winners minus losers) or the mean excess return, preferably inside volatility bands; picking calm or hot stocks alone is not a rule.

E. ALREADY TESTED ON THESE EVENTS
About 215 features (370 tests) in 10 families: price position and past returns; volatility and lottery features; size and liquidity; volume behaviour; sector-level wind strength; the stock's place inside its sector; fundamentals (SEC filings); filings and insider buys; market regime; 20-bar structure before the signal.
The 7 best single and combined rules found on 2016-2024 all failed on sealed 2025-26 data.
Do not just re-derive these; if you use one, say what is new.

F. YOUR TASK
Develop on this training set. Do your own internal check: develop on signals 2016-2020, check on 2021-2022, comparisons inside the same entry month; report both.
At most 5 rules. Each rule = a formula computable from o, h, l, c, dv for bars <= 0, with explicit windows and fixed thresholds (absolute thresholds or ratios inside the window; no ranks across stocks).
State the universe it applies to (all events, or e.g. daily_vol_60d_pct >= 3). Coverage between 5% and 40% of that universe.
symbol, dates and sector may be used only for validation splits, never inside a rule.
For each rule give: (1) a python-style definition; (2) the number of training wind events that satisfy it and how many of them are winners / losers (we use these counts to check that our implementation matches yours); (3) NET and mean excess return difference on your 2021-2022 check; (4) whether it also works on control windows.
Be honest about how many features and thresholds you tried.

G. LIMITS
15,292 windows, one market (US). No delisted stocks in the universe, so the loser share is biased down.
A rule found here is a hypothesis until it passes on 2023-24.
Reading tip: each CSV.gz can be read in one pass with pandas.read_csv(path) (columns event_id, bar, o, h, l, c, dv).
```

## TEK DOSYA SÜRÜMÜ

Üretim: BK_QWEN_PAKET2 v1.0 (2026-12-03) / tek, 2026-12-03 15:56:15 UTC; kod sha256 d7ffb3f960f61090fffae79f303e08d36cc886fc4775076cbcd421faf9cd5ca3. Kapsam: eğitim (K1) rüzgâr olayları, ham sg60 >= 0,03; mühürlü set ve KÖR-48 hariç; kontrol yok. Pencere CSV'si xz (preset 6) ile xlsx ZIP kabına ZIP_STORED üye olarak gömülü.

- Sayılar: {"olay": 2836, "BIG_WINNER": 186, "BIG_LOSER": 220, "NONE": 2430, "satir": 678669}.
- Sınama (C) sayısı: K2 oynak rüzgâr, KÖR-48 hariç 1764; mühürlü setin tamamı hariç 1678.

| dosya | MB | sha256 | olay | satır |
|---|---|---|---|---|
| BK_QWEN_R2_TEK.xlsx | 8.816 | 57508e79b59447803e2c44528b16f06001fe66f6b646cf02f4485e3f007377d5 | 2836 | 678669 |
| BK_QWEN_R2_TEK_1of2.xlsx | 4.453 | 831caadd77aa3f2812e21cedebd2e986390fbbbb1b288fd014a6431fd4ad5aaf | 1418 | 342140 |
| BK_QWEN_R2_TEK_2of2.xlsx | 4.382 | 3bb0ad2392c7dc16dad335a6ad9ed49e40c4017a19433b4de272929469aae76e | 1418 | 336529 |
- BK_QWEN_R2_TEK.xlsx: gömülü okuma 0.82 sn; csv.gz ile birebir True; bar en büyük 0; bar 0 c == 100 True; gizli kimlik 0; R3 {'dosya': 954, 'satir': 954, 'uyusmayan': 0}; yasaklı metin yok; LibreOffice rc 0.
- BK_QWEN_R2_TEK_1of2.xlsx: gömülü okuma 0.39 sn; csv.gz ile birebir True; bar en büyük 0; bar 0 c == 100 True; gizli kimlik 0; R3 {'dosya': 475, 'satir': 475, 'uyusmayan': 0}; yasaklı metin yok; LibreOffice rc 0.
- BK_QWEN_R2_TEK_2of2.xlsx: gömülü okuma 0.41 sn; csv.gz ile birebir True; bar en büyük 0; bar 0 c == 100 True; gizli kimlik 0; R3 {'dosya': 479, 'satir': 479, 'uyusmayan': 0}; yasaklı metin yok; LibreOffice rc 0.
- Parçalar ayrık True, birleşim tam True (yedek; gönderilmez).

### OKU sayfası (BK_QWEN_R2_TEK.xlsx; Qwen'e giden metin, aynısı)

```
ROUND 2, SINGLE-FILE VERSION: LEARN FROM THE VOLATILE WIND EVENTS (training data 2016-2022; test data kept by us)

HOW TO READ THIS FILE
This xlsx is also a ZIP archive. Besides the sheets OKU and EVENTS it contains the price windows as an embedded, xz-compressed CSV (member 'data/windows_wind_volatile.csv.xz'). Read it in one pass:
import zipfile, lzma, io, pandas as pd
path = "/home/workspace/BK_QWEN_R2_TEK.xlsx"   # change if the file is elsewhere
with zipfile.ZipFile(path) as z: raw = z.read("data/windows_wind_volatile.csv.xz")
W = pd.read_csv(io.BytesIO(lzma.decompress(raw)))   # 678,669 rows; columns event_id,bar,o,h,l,c,dv
E = pd.read_excel(path, sheet_name="EVENTS")         # 2,836 events, one row each
Measured on our side: reading W takes 0.9 seconds.

SCOPE OF THIS FILE
Only volatile wind events (daily_vol_60d_pct >= 3) of the training period: 2,836 events (186 BIG_WINNER, 220 BIG_LOSER, 2430 NONE).
Reason: upload size limit. This subset holds 186 of the 222 big winners (84%) and 220 of the 306 big losers (72%) among all 7,600 training wind events in our full set. The round-1 test was also on this volatile subset.
The control windows and the full universe (calm stocks included) are available on request, in parts.

A. ROUND 1 RESULT
Your five rules were tested with your exact thresholds on 4,666 volatile events (daily volatility >= 3%) you had not seen (the 48 charts excluded). None replicated.
Every comparison was made inside the same entry month (rule vs not-rule), months combined; intervals are month-clustered bootstrap 95%.
rule | definition | n rule / not-rule | P(winner) rule / not-rule | P(loser) rule / not-rule | NET [95%] | winner ratio (MH) [95%]
R1 | amp60 <= 0.065 (mean of (high-low)/close over the last 60 bars) | 2,990 / 1,676 | 5.6% / 13.1% | 6.5% / 14.9% | -0.1 [-4.5; +4.6] points | 0.36 [0.28; 0.46]
R2 | daily volatility (60d) < 7% | 4,149 / 517 | 7.3% / 16.2% | 8.8% / 15.1% | -2.1 [-8.7; +3.8] points | 0.39 [0.27; 0.56]
R3 | green20 <= 0.45 (share of the last 20 bars with close > open) | 1,710 / 2,956 | 10.1% / 7.3% | 9.6% / 9.5% | +2.0 [-0.5; +4.3] points | 1.30 [1.08; 1.58]
R4 | maxup120 <= 0.15 (largest one-day close-to-close gain in the last 120 bars) | 2,013 / 2,542 | 5.6% / 10.5% | 7.4% / 10.9% | -0.4 [-3.2; +2.6] points | 0.52 [0.39; 0.66]
R5 | at least 4 of 5: amp60<=0.065, cnt10_120<=3, green20<=0.50, maxup120<=0.15, updown60<=1.0 | 1,315 / 3,240 | 5.6% / 9.5% | 6.5% / 10.5% | -0.4 [-3.6; +2.8] points | 0.52 [0.40; 0.66]
NET = [P(winner) - P(loser)] among rule events minus the same among not-rule events.
Threshold-free check (AUC for winner vs loser among extreme events; 0.50 = chance; below 0.50 = lower value means winner):
feature | AUC on your 48 charts | AUC on 831 extreme events of the 4,666 [95%]
amp60 | 0.267 | 0.509 [0.463; 0.561]
sg60 | 0.313 | 0.523 [0.473; 0.574]
green20 | 0.369 | 0.460 [0.415; 0.508]
maxup120 | 0.328 | 0.550 [0.496; 0.609]
cnt10_120 | 0.318 | 0.545 [0.496; 0.600]
Volatility bands on the same events (winner share among extremes = winners / (winners + losers)):
daily volatility band | n | P(winner) | P(loser) | winner share among extremes | winners / losers
0.03-0.04 | 1,961 | 5.2% | 6.4% | 44.7% | 101 / 125
0.04-0.05 | 1,147 | 7.8% | 9.2% | 45.6% | 89 / 106
0.05-0.07 | 1,041 | 10.9% | 13.0% | 45.6% | 113 / 135
>=0.07 | 517 | 16.2% | 15.1% | 51.9% | 84 / 78
Conclusion: the 48-chart pattern was chance. On the unseen events the 'calm' rules R1, R2, R4, R5 cut the winner share by about half (winner ratio 0.36-0.52) and lowered the mean excess return by 4-10 points, because they mainly select calm stocks.
R3 (few green candles) is the only weak hint: winners 10.1% vs 7.3%, NET +2.0 [-0.5; +4.3]; it was +3.0 in 2016-2022 and faded to +0.6 in 2023-2024.
Your method was sound; the sample was too small, and that was our task design.

B. ROUND 2 DATA (training set: signals 2016 .. 2022; volatile wind events only)
Sheet OKU (this text) and sheet EVENTS (one row per event). Embedded member data/windows_wind_volatile.csv.xz: one row per bar, sorted by event_id, bar; header row, no index.
EVENTS columns: event_id (a plain sequence number; it carries no information and is not contiguous in this file), kind (always 'wind' = sector-wind signal day), symbol, signal_date (bar 0), entry_date, year and quarter (of signal_date), sector, daily_vol_60d_pct (standard deviation of daily log returns over the 60 bars up to bar 0, in %), r60_pct, excess_r60_pct (r60 minus the mean r60 of matched peer stocks with the same entry day and similar 60-day momentum and liquidity), class, n_bars (number of bars in the window).
Window columns: event_id, bar, o, h, l, c, dv. bar = -249 .. 0; 0 = signal day. Bars are the last 250 trading days with a price (fewer if the stock is younger). No bar after the signal day is included.
o, h, l, c are scaled so that the signal-day close = 100 (5 significant digits), because adjusted price LEVELS leak later stock splits. Ratios (returns, ranges, candle shapes) are unchanged by this scaling. Share volume is not given.
dv = dollar volume of that day in thousand USD, rounded to an integer (close x shares; not affected by splits). dv = 0 can mean a very small amount (< 500 USD) or a day without trades; an empty dv means volume was missing.
Label rule (exact): entry = OPEN of the first trading day after the signal day; r60 = CLOSE of the 60th trading day (entry day = day 1) / entry - 1.
BIG_WINNER: r60 >= +50%. BIG_LOSER: r60 <= -33.3%. NONE otherwise. Closing basis, not an intraday touch.
Counts in this file: 2,836 events (BIG_WINNER 186, BIG_LOSER 220, NONE 2430); 678,669 window rows.
Note: 96 extreme wind events (48 winners and 48 losers, chosen at random within their quarter) are withheld for a separate blind test. Winner and loser base rates in these files are therefore slightly lower than the true ones (true counts among all 7,696 training wind events: 270 winners, 354 losers). The withheld events were chosen without looking at any feature.
Signal dates: 2015-12-31 .. 2022-12-29. Latest entry date: 2022-12-30.

C. HOW WE WILL TEST
Your rules, with your exact thresholds, on the 2023-2024 VOLATILE wind events you do not have (same definition; about 1,760 events; exact n fixed in our pre-registration).
Every comparison is made INSIDE the same entry month (rule vs not-rule within the month; months combined with weights n1*n0/(n1+n0)). Uncertainty by month-clustered bootstrap. Bonferroni correction for the number of rules.
Primary measure: NET = [P(winner) - P(loser)] rule minus not-rule. Also: winner ratio (Mantel-Haenszel), loser ratio, mean excess return difference.
Why within the month: a pooled comparison carried a month-composition bias of 0.5-1.1 points in round 1 (placebo test).
A rule that passes there is then tested on other markets and on new data as it arrives; 2025-26 stays sealed.

D. THE VOLATILITY TRAP
Hot stocks have more winners AND more losers. Training wind events by daily volatility band (all 7,600 training wind events of our full set; this file holds only the bands >= 3):
daily_vol_60d_pct band | n | P(winner) | P(loser) | winner share among extremes | mean excess r60
< 2 | 2,808 | 0.3% | 0.9% | 23.5% | -0.2 points
2-3 | 1,956 | 1.4% | 3.1% | 31.8% | -1.7 points
3-4 | 1,223 | 3.8% | 5.2% | 42.3% | -1.5 points
4-5 | 663 | 6.3% | 8.4% | 42.9% | -1.2 points
5-7 | 646 | 8.5% | 10.4% | 45.1% | +0.1 points
>= 7 | 304 | 13.8% | 10.9% | 56.0% | +7.1 points
A useful rule must improve the balance (winners minus losers) or the mean excess return, preferably inside volatility bands; picking calm or hot stocks alone is not a rule.

E. ALREADY TESTED ON THESE EVENTS
About 215 features (370 tests) in 10 families: price position and past returns; volatility and lottery features; size and liquidity; volume behaviour; sector-level wind strength; the stock's place inside its sector; fundamentals (SEC filings); filings and insider buys; market regime; 20-bar structure before the signal.
The 7 best single and combined rules found on 2016-2024 all failed on sealed 2025-26 data.
Do not just re-derive these; if you use one, say what is new.

F. YOUR TASK
Develop on this training set. Do your own internal check: develop on signals 2016-2020, check on 2021-2022, comparisons inside the same entry month; report both.
At most 5 rules. Each rule = a formula computable from o, h, l, c, dv for bars <= 0, with explicit windows and fixed thresholds (absolute thresholds or ratios inside the window; no ranks across stocks).
Each rule applies to these volatile events (you may narrow it further, e.g. daily_vol_60d_pct >= 5; say so). Coverage between 5% and 40% of these volatile events.
symbol, dates and sector may be used only for validation splits, never inside a rule.
For each rule give: (1) a python-style definition; (2) the number of training events in this file that satisfy it and how many of them are winners / losers (we use these counts to check that our implementation matches yours); (3) NET and mean excess return difference on your 2021-2022 check.
Be honest about how many features and thresholds you tried.

G. LIMITS
2,836 windows, one market (US), volatile stocks only. No delisted stocks in the universe, so the loser share is biased down.
A rule found here is a hypothesis until it passes on 2023-24.
```
