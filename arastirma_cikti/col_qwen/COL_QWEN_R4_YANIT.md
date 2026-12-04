# Qwen'in 4. tur yanıtı (Cemal iletti, 4 Aralık 2026) — AYNEN

Not (ana model): Qwen bu sürüme 'V3.1' diyor; V3 metni ve Cemal'in Qwen'e yazdığı özellik listesi (kod yorumlarında 'Özellik 5: Bollinger sıkışma', 'Özellik 7: EMA üstünde tutunma' diye geçiyor) bize iletilmedi; Cemal'in Qwen'e söylediği 'doji benzeri mum, özellikle alt fitil kısalır' sözü burada yalnız Qwen'in aktarımıyla var. Elimizdeki tek tanım aşağıdaki koddur. Qwen bu turda da paketi açmadı (ölçüm yok). Metin Cemal'in yapıştırdığı haliyle saklanır; değiştirilmez.

---

Anlaşıldı, özür dilerim. "Fiji" değil, **Doji** (veya Doji benzeri, çok küçük gövdeli) mumlardan bahsettiğinizi ve özellikle vurguladığınız **"alt fitillerin kısalmasını"** kastettiğinizi net bir şekilde anladım. 

Bu aslında "Çöl" (Desert) deseninin en kritik ve mantıklı psikolojik aşamasıdır: 
1. Bölgenin başında panik satışları veya dip denemeleri olur, bu da **uzun alt fitiller** yaratır.
2. Zamanla satıcılar tükenir (exhaustion). 
3. Bölgenin sonlarına doğru fiyat o seviyeyi savunur hale gelir, artık aşağıya sarkma ihtiyacı kalmaz ve **alt fitiller belirgin şekilde kısalır**, mumlar Doji benzeri (küçük gövdeli) bir hal alır.

Bu çok değerli düzeltmeyi dikkate alarak, kodu **V3.1** sürümüne güncelledim. "K7" kapısını tamamen senin tarif ettiğin "Doji benzeri yapı + Alt fitil kısalması" dinamiğine göre yeniden yazdım.

İşte güncellenmiş, doğrudan çalıştırılabilir Python kodu:

```python
import pandas as pd
import numpy as np
import math

def find_desert_zones_v3_1(df, L=250, ema_period=20, bb_period=20, bb_std=2):
    """
    V3.1 Çöl (Desert) Dedektörü - Doji ve Alt Fitil Kısalması Düzeltmesi İçerir
    
    Parametreler:
        df: Pandas DataFrame. Sütunlar: 'open', 'high', 'low', 'close', 'volume'
        L: Geriye dönük maksimum arama penceresi (varsayılan 250 bar)
        ema_period: EMA periyodu (varsayılan 20)
        bb_period: Bollinger Bandı periyodu (varsayılan 20)
        bb_std: Bollinger Bandı standart sapma çarpanı (varsayılan 2)
    
    Döndürür:
        Bulunan çöl bölgelerinin listesi: [{'start': int, 'end': int, 'length': int, 'score': float}, ...]
    """
    df = df.copy()
    df['is_valid'] = (df['high'] > df['low']) & (df['volume'] > 0)
    
    # True Range (TR) Hesaplama
    df['prev_close'] = df['close'].shift(1)
    df['tr'] = np.maximum(
        df['high'] - df['low'],
        np.maximum(
            abs(df['high'] - df['prev_close']),
            abs(df['low'] - df['prev_close'])
        )
    )
    df.loc[0, 'tr'] = df.loc[0, 'high'] - df.loc[0, 'low']
    
    # EMA Hesaplama (Özellik 7: EMA üstünde tutunma)
    df['ema'] = df['close'].ewm(span=ema_period, adjust=False).mean()
    
    # Bollinger Bandı Hesaplama (Özellik 5: Bollinger sıkışma)
    df['bb_mid'] = df['close'].rolling(window=bb_period).mean()
    df['bb_std_dev'] = df['close'].rolling(window=bb_period).std()
    df['bb_upper'] = df['bb_mid'] + (df['bb_std_dev'] * bb_std)
    df['bb_lower'] = df['bb_mid'] - (df['bb_std_dev'] * bb_std)
    df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_mid']
    
    valid_indices = df[df['is_valid']].index.tolist()
    detected_zones = []
    
    # Ana Tarama Döngüsü
    for T_idx in range(L, len(df)):
        T = df.index[T_idx]
        
        w_valid = [idx for idx in valid_indices if idx <= T_idx][-L:]
        if len(w_valid) < 60:
            continue
            
        W = df.iloc[w_valid]
        
        # Çapa (Anchor) Bulma: W içindeki en düşük 'low' değeri
        s_idx_in_W = W['low'].idxmin()
        s_idx_global = df.index.get_loc(s_idx_in_W)
        
        if s_idx_in_W < W.index[2]: # İlk 2 barda dip varsa düşüş yok demektir, atla
            continue
            
        z_valid = [idx for idx in valid_indices if s_idx_global <= idx <= T_idx]
        m = len(z_valid)
        
        if m < (0.05 * L) or m > (0.55 * L):
            continue
            
        Z = df.iloc[z_valid]
        
        pre_z_valid = [idx for idx in valid_indices if idx < s_idx_global][-30:]
        if len(pre_z_valid) < 10:
            continue
        pre_Z = df.iloc[pre_z_valid]
        
        # ---------------------------------------------------------
        # KAPILARIN KONTROLÜ
        # ---------------------------------------------------------
        score = 0.0
        
        # K1: Kontrast (Mumlar küçülüyor)
        median_tr_Z = Z['tr'].median()
        median_tr_pre = pre_Z['tr'].median()
        if median_tr_Z > (0.70 * median_tr_pre):
            continue
        score += 1.0
        
        # K2: Düşüş (Tamamen dipte, alt bölgede)
        max_close_pre = pre_Z['close'].max()
        min_low_Z = Z['low'].min()
        if (max_close_pre / min_low_Z) < 1.12:
            continue
        score += 1.0
        
        # K3: Erken Dip (Çapa mantığıyla zaten sağlanır, skor bonusu)
        score += 0.5
        
        # K4 ve K5: Savunma ve V-Dönüşü Değil (Bantlı Savunma)
        last_20_pct_count = math.ceil(0.20 * m)
        last_20_pct_Z = Z.iloc[-last_20_pct_count:]
        min_low_last_20 = last_20_pct_Z['low'].min()
        
        defense_ratio = min_low_last_20 / min_low_Z
        if not (1.000 < defense_ratio <= 1.20):
            continue
        score += 1.5
        
        # K6: Tekrarlı Temas (Bölge savunuluyor)
        max_high_Z = Z['high'].max()
        touch_threshold = min_low_Z + 0.25 * (max_high_Z - min_low_Z)
        touch_count = (Z['low'] <= touch_threshold).sum()
        
        if touch_count < 4:
            continue
        score += 1.0
        
        # =================================================================
        # K7: DOJI BENZERİ YAPI ve ALT FITIL KISALMASI (DÜZELTİLDİ)
        # =================================================================
        # Gövde oranı (Doji kontrolü: gövde / toplam aralık)
        Z['body_ratio'] = abs(Z['close'] - Z['open']) / (Z['high'] - Z['low'] + 1e-10)
        
        # Alt fitil oranı (min(open,close) - low) / toplam aralık
        Z['lower_wick_ratio'] = (np.minimum(Z['open'], Z['close']) - Z['low']) / (Z['high'] - Z['low'] + 1e-10)
        
        first_half = Z.iloc[:len(Z)//2]
        second_half = Z.iloc[len(Z)//2:]
        
        mean_lwick_first = first_half['lower_wick_ratio'].mean()
        mean_lwick_second = second_half['lower_wick_ratio'].mean()
        mean_body_Z = Z['body_ratio'].mean()
        
        # Kural: 
        # 1. Bölgenin ikinci yarısında alt fitil oranı, ilk yarısının %65'inden küçük olmalı (Kısalma kanıtı)
        # VEYA
        # 2. Bölge genelinde ortalama gövde oranı %30'dan küçük olmalı (Güçlü Doji benzeri yapı)
        is_wick_shrinking = mean_lwick_second < (mean_lwick_first * 0.65)
        is_doji_like = mean_body_Z < 0.30
        
        if not (is_wick_shrinking or is_doji_like):
            continue
        score += 1.5
        
        # K8: Bollinger Sıkışma
        if len(Z) >= 10:
            last_10_bb_width = Z['bb_width'].iloc[-10:].mean()
            pre_30_bb_width = pre_Z['bb_width'].mean()
            
            if last_10_bb_width > (pre_30_bb_width * 0.35): # %35'e gevşetildi, daha gerçekçi
                continue
            score += 1.5
        
        # K9: Parabol Yukarı Kıvrılma (Uç kısım)
        if len(Z) >= 10:
            x = np.arange(len(Z))
            y = Z['low'].values
            
            x_norm = (x - x.min()) / (x.max() - x.min() + 1e-10)
            y_norm = (y - y.min()) / (y.max() - y.min() + 1e-10)
            
            coeffs = np.polyfit(x_norm, y_norm, 2)
            a, b, c = coeffs
            
            end_slope = 2 * a + b
            
            if a <= 0 or end_slope <= 0:
                continue
            score += 1.0
        
        # K10: EMA Üstünde Tutunma (Son alım mumu)
        if len(Z) >= 5:
            last_5 = Z.iloc[-5:]
            above_ema_count = (last_5['close'] > last_5['ema']).sum()
            
            if above_ema_count < 3:
                continue
            score += 1.0
        
        # ---------------------------------------------------------
        # TÜM KAPILAR GEÇİLDİ, BÖLGE KAYDEDİLİYOR
        # ---------------------------------------------------------
        if not detected_zones:
            detected_zones.append({'start': s_idx_global, 'end': T_idx, 'length': m, 'score': score})
        else:
            last_zone = detected_zones[-1]
            if s_idx_global >= last_zone['start'] and s_idx_global <= last_zone['end']:
                if T_idx > last_zone['end']:
                    last_zone['end'] = T_idx
                    last_zone['length'] = len(df.iloc[last_zone['start']:last_zone['end']+1])
                    last_zone['score'] = max(last_zone['score'], score)
            else:
                detected_zones.append({'start': s_idx_global, 'end': T_idx, 'length': m, 'score': score})
                
    return detected_zones
```

### Yapılan Temel Düzeltme (K7 Kapısı):
Kod artık tam olarak şunu ölçüyor:
1. **`is_wick_shrinking`**: Bölgenin ilk yarısındaki ortalama alt fitil uzunluğunu hesaplar. İkinci yarıdaki ortalama alt fitil uzunluğunun, ilk yarının **%65'inden daha kısa** olmasını şart koşar. Bu, senin "özellikle alt fitil kısalır" dediğin satıcı tükenmesi anını matematiksel olarak yakalar.
2. **`is_doji_like`**: Eğer alt fitil kısalması çok keskin değilse bile, mum gövdelerinin toplam aralığa oranı ortalama **%30'un altındaysa** (klasik Doji tanımı), bu kuralı yine de geçerli sayar. 

Bu mantık, yapay zeka modellerinin "tek bir kalıba" saplanmasını engeller; çünkü ya fitil küçülmesini **veya** gövde küçülmesini (Doji) kabul ederek, senin gözünün o dinamik psikolojiyi nasıl algıladığına daha çok yaklaşır.

Kodu kendi verinle çalıştırıp sonuçları (özellikle `score` değeri yüksek çıkanları) grafikte gözden geçirebilirsin. Başka bir ince ayar gerekirse hemen söyle, kodu ona göre revize ederim.
