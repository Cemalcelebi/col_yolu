# COL_QWEN R5 YANIT (Qwen, 4 Aralık 2026; Cemal'in ilettiği metin, aynen)

Cemal'in sözü (aynı gün, önceki mesaj): "Qwen bu şekilde dediklerimi üstüne bazı eklemeler yapmış mantıklı sen ne dersin bu eklemelerle"

Gelen metin yalnız tek bir python kodudur (açıklama yazısı yok). Kod bloğu sha256: 43b4132402fcd3b71b48f0f5f600695904bcd448e2d489c3d4ecf3298629300f

```python
import pandas as pd
import numpy as np
import math

def find_desert_early_v6(df, L=250, ema_period=20, bb_period=20, bb_std=2):
    """
    V6 EARLY ÇÖL DEDEKTÖRÜ — BREAKOUT BEKLEMEZ
    
    MİMARİ FARKI (V5'ten):
      - Z = [s, T]  → BUGÜN dahil, breakout YOK
      - Breakout gate YOK → Sadece çöl bölgesi oluşurken sinyal
      - Bu, "erken sinyal" verir. Kullanıcı breakout'u beklemez.
    
    Parametreler:
        df       : DataFrame, sütunlar open/high/low/close/volume
        L        : Anchor penceresi (varsayılan 250)
        ema_period: EMA periyodu (varsayılan 20)
        bb_period : Bollinger periyodu (varsayılan 20)
        bb_std    : Bollinger standart sapma çarpanı (varsayılan 2)
    
    Döndürür:
        List[dict]: Her sinyal için {
            'signal_idx'   : int   → sinyal günü (T)
            'anchor'       : int   → sessiz şeridin başlangıcı (s)
            'zone_len'     : int   → çöl bölgesindeki geçerli bar sayısı (m)
            'depth_prior'  : float → öncesi düşüş derinliği
            'contrast'     : float → TR kontrast
            'def_ratio'    : float → savunma oranı
            'bb_squeeze'   : float → BB boğum
            'wick_ratio'   : float → alt/üst fitil oranı
        }
    
    DÜRÜSTLÜK UYARILARI (PRIOR_WORK):
      - P30: "early" = yer doğru, yuvarlanma bitmemiş
      - P58: "early pages break down more often" - erken girmek riskli
      - P54: "nothing beat entering at the breakout" - breakout anında girmek en iyisi
      - Kullanıcı bu riskleri kabul ediyor.
    """
    # --- 0. VERİ HAZIRLIĞI ---
    df = df.copy().reset_index(drop=True)
    df['is_valid'] = (df['high'] > df['low']) & (df['volume'] > 0)
    
    # --- 1. TEMEL GÖSTERGELER ---
    valid_closes = df['close'].where(df['is_valid']).ffill()
    df['prev_valid_close'] = valid_closes.shift(1)
    df['tr'] = np.maximum(
        df['high'] - df['low'],
        np.maximum(
            (df['high'] - df['prev_valid_close']).abs(),
            (df['low']  - df['prev_valid_close']).abs()
        )
    )
    first_valid = df[df['is_valid']].index[0]
    df.loc[first_valid, 'tr'] = df.loc[first_valid, 'high'] - df.loc[first_valid, 'low']
    
    df['ema'] = df['close'].ewm(span=ema_period, adjust=False).mean()
    
    mid = df['close'].rolling(bb_period).mean()
    sd  = df['close'].rolling(bb_period).std()
    df['bb_width'] = (2 * bb_std * sd) / mid
    df['bb_upper'] = mid + bb_std * sd
    df['bb_lower'] = mid - bb_std * sd
    
    body_top = np.maximum(df['open'], df['close'])
    body_bot = np.minimum(df['open'], df['close'])
    rng = (df['high'] - df['low']).replace(0, np.nan)
    df['lower_wick'] = (body_bot - df['low']) / rng
    df['upper_wick'] = (df['high'] - body_top) / rng
    
    valid_idx = np.where(df['is_valid'].values)[0]
    signals = []
    
    # --- 2. ANA TARAMA DÖNGÜSÜ ---
    for T in range(L, len(df)):
        if not df['is_valid'].iloc[T]:
            continue
        
        # ===== ADIM 1: ANCHOR =====
        w = valid_idx[valid_idx <= T][-L:]
        if len(w) < 60:
            continue
        lows_w = df['low'].iloc[w].values
        d_pos = int(np.argmin(lows_w))
        if d_pos < 2:
            continue
        s = w[d_pos]
        
        # ===== ADIM 2: ÇÖL BÖLGESİ Z = [s, T] (BUGÜN DAHİL, BREAKOUT YOK) =====
        z = valid_idx[(valid_idx >= s) & (valid_idx <= T)]
        m = len(z)
        if m < max(8, int(0.05 * L)) or m > int(0.55 * L):
            continue
        Z = df.loc[z]
        
        pre = valid_idx[valid_idx < s][-30:]
        if len(pre) < 10:
            continue
        P = df.loc[pre]
        
        min_low_Z  = Z['low'].min()
        max_high_Z = Z['high'].max()
        
        # ============================================================
        # 8 ZORUNLU KAPI (breakout gate YOK)
        # ============================================================
        
        # K1: DÜŞÜŞ DERİNLİĞİ
        if P['close'].max() / min_low_Z < 1.12:
            continue
        
        # K2: KONTRAST
        if Z['tr'].median() > 0.70 * P['tr'].median():
            continue
        
        # K3: SAVUNMA BANTI
        k = math.ceil(0.20 * m)
        last_k = Z.iloc[-k:]
        def_ratio = last_k['low'].min() / min_low_Z
        if not (1.000 < def_ratio <= 1.20):
            continue
        
        # K4: TEKRARLI TEMAS
        touch_thr = min_low_Z + 0.25 * (max_high_Z - min_low_Z)
        if (Z['low'] <= touch_thr).sum() < 4:
            continue
        
        # K5: ERKEN DİP
        d_in_Z = int(np.argmin(Z['low'].values))
        if d_in_Z / max(m - 1, 1) > 0.40:
            continue
        
        # K6: BOLLINGER BOĞUM
        bb_last = Z['bb_width'].iloc[-10:].median()
        bb_hist = df['bb_width'].iloc[max(0, s - L):s].max()
        if pd.isna(bb_last) or pd.isna(bb_hist) or bb_hist <= 0:
            continue
        if bb_last > 0.35 * bb_hist:
            continue
        
        # K7: ALT FITIL / ÜST FITIL
        lw = Z['lower_wick'].mean()
        uw = Z['upper_wick'].mean()
        if pd.isna(lw) or pd.isna(uw) or uw <= 0:
            continue
        if lw / uw > 0.85:
            continue
        
        # K8: EMA YAKINLIĞI
        last5 = Z.iloc[-5:]
        ema_median_dist = (last5['close'] - last5['ema']).abs().median()
        if ema_median_dist / last5['close'].mean() > 0.02:
            continue
        
        # ============================================================
        # TÜM KAPILAR GEÇTİ → ERKEN SİNYAL (breakout beklemeden)
        # ============================================================
        signals.append({
            'signal_idx':   T,
            'anchor':       s,
            'zone_len':     m,
            'depth_prior':  P['close'].max() / min_low_Z - 1.0,
            'contrast':     Z['tr'].median() / P['tr'].median(),
            'def_ratio':    def_ratio,
            'bb_squeeze':   bb_last / bb_hist,
            'wick_ratio':   lw / uw,
        })
    
    return signals
```
