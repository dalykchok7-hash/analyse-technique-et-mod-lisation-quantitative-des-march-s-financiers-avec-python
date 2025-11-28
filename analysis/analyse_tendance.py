# ============================================================
# MOVING AVERAGES
# ============================================================

def calculate_sma(df, periods=[20, 50, 200]):
    """Calcule les moyennes mobiles simples"""
    for period in periods:
        df[f'sma_{period}'] = df['close'].rolling(window=period).mean()
    return df

def detect_ma_crossovers(df):
    """Détecte les croisements de moyennes mobiles"""
    crossovers = {}
    
    # Golden Cross / Death Cross (SMA 50 vs SMA 200)
    if 'sma_50' in df.columns and 'sma_200' in df.columns:
        current_50 = df['sma_50'].iloc[-1]
        current_200 = df['sma_200'].iloc[-1]
        prev_50 = df['sma_50'].iloc[-2]
        prev_200 = df['sma_200'].iloc[-2]
        
        if prev_50 < prev_200 and current_50 > current_200:
            crossovers['golden_cross'] = True  # Haussier
        elif prev_50 > prev_200 and current_50 < current_200:
            crossovers['death_cross'] = True   # Baissier
        else:
            crossovers['no_major_cross'] = True
    return crossovers
#macd

def calculate_adx(df, period=14):
    """Calcule l'ADX et les DI"""
    
    # True Range
    df['h-l'] = df['high'] - df['low']
    df['h-pc'] = abs(df['high'] - df['close'].shift(1))
    df['l-pc'] = abs(df['low'] - df['close'].shift(1))
    df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
    
    # Directional Movement
    df['h-ph'] = df['high'] - df['high'].shift(1)
    df['pl-l'] = df['low'].shift(1) - df['low']
    
    df['dm_plus'] = df.apply(
        lambda row: row['h-ph'] if row['h-ph'] > row['pl-l'] and row['h-ph'] > 0 else 0, 
        axis=1
    )
    df['dm_minus'] = df.apply(
        lambda row: row['pl-l'] if row['pl-l'] > row['h-ph'] and row['pl-l'] > 0 else 0, 
        axis=1
    )
    
    # Smoothed TR and DM
    df['tr_smooth'] = df['tr'].rolling(window=period).sum()
    df['dm_plus_smooth'] = df['dm_plus'].rolling(window=period).sum()
    df['dm_minus_smooth'] = df['dm_minus'].rolling(window=period).sum()
    
    # DI
    df['di_plus'] = 100 * (df['dm_plus_smooth'] / df['tr_smooth'])
    df['di_minus'] = 100 * (df['dm_minus_smooth'] / df['tr_smooth'])
    
    # DX and ADX
    df['dx'] = 100 * abs(df['di_plus'] - df['di_minus']) / (df['di_plus'] + df['di_minus'])
    df['adx'] = df['dx'].rolling(window=period).mean()
    
    # Nettoyage
    df.drop(['h-l', 'h-pc', 'l-pc', 'tr', 'h-ph', 'pl-l', 
             'dm_plus', 'dm_minus', 'tr_smooth', 'dm_plus_smooth', 
             'dm_minus_smooth', 'dx'], axis=1, inplace=True)
    
    return df

def analyze_adx(df):
    """Analyse l'ADX"""
    latest = df.iloc[-1]
    
    adx_value = latest['adx']
    di_plus = latest['di_plus']
    di_minus = latest['di_minus']
    
    # Force de la tendance
    if adx_value > 25:
        if adx_value > 50:
            strength = "VERY_STRONG"
        else:
            strength = "STRONG"
    elif adx_value > 20:
        strength = "MODERATE"
    else:
        strength = "WEAK"
    
    # Direction
    if di_plus > di_minus:
        direction = "BULLISH"
    else:
        direction = "BEARISH"
    
    return {
        'adx': float(adx_value),
        'di_plus': float(di_plus),
        'di_minus': float(di_minus),
        'strength': strength,
        'direction': direction
    }

# ============================================================
# PARABOLIC SAR
# ============================================================

def calculate_parabolic_sar(df, af_start=0.02, af_increment=0.02, af_max=0.2):
    """Calcule le Parabolic SAR"""
    
    sar = [df['low'].iloc[0]]
    ep = df['high'].iloc[0]
    af = af_start
    trend = 1  # 1 = uptrend, -1 = downtrend
    
    for i in range(1, len(df)):
        # Calcul du SAR
        sar_value = sar[-1] + af * (ep - sar[-1])
        
        if trend == 1:  # Uptrend
            sar_value = min(sar_value, df['low'].iloc[i-1], df['low'].iloc[i-2] if i > 1 else df['low'].iloc[i-1])
            
            if df['low'].iloc[i] < sar_value:
                trend = -1
                sar_value = ep
                ep = df['low'].iloc[i]
                af = af_start
            else:
                if df['high'].iloc[i] > ep:
                    ep = df['high'].iloc[i]
                    af = min(af + af_increment, af_max)
        
        else:  # Downtrend
            sar_value = max(sar_value, df['high'].iloc[i-1], df['high'].iloc[i-2] if i > 1 else df['high'].iloc[i-1])
            
            if df['high'].iloc[i] > sar_value:
                trend = 1
                sar_value = ep
                ep = df['high'].iloc[i]
                af = af_start
            else:
                if df['low'].iloc[i] < ep:
                    ep = df['low'].iloc[i]
                    af = min(af + af_increment, af_max)
        
        sar.append(sar_value)
    
    df['psar'] = sar
    df['psar_trend'] = df.apply(lambda row: 'bullish' if row['close'] > row['psar'] else 'bearish', axis=1)
    
    return df