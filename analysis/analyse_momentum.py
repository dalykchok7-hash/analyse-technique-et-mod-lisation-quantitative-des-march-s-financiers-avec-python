# Les indicateurs de momentum répondent à : "À quelle vitesse le marché bouge ?"

def calculate_rsi(df, period=14):
    """Calcule le RSI"""
    delta = df['close'].diff()
    gains = delta.where(delta > 0, 0)
    losses = -delta.where(delta < 0, 0)
    
    avg_gains = gains.rolling(window=period).mean()
    avg_losses = losses.rolling(window=period).mean()
    
    rs = avg_gains / avg_losses
    df['rsi'] = 100 - (100 / (1 + rs))
    
    return df

def analyze_rsi(df):
    """Analyse le RSI"""
    latest = df['rsi'].iloc[-1]
    
    if latest < 30:
        zone = "OVERSOLD"
        signal = "BULLISH"
        strength = "STRONG" if latest < 20 else "MODERATE"
    elif latest > 70:
        zone = "OVERBOUGHT"
        signal = "BEARISH"
        strength = "STRONG" if latest > 80 else "MODERATE"
    else:
        zone = "NEUTRAL"
        signal = "NEUTRAL"
        strength = "WEAK"
    
    return {
        'value': float(latest),
        'zone': zone,
        'signal': signal,
        'strength': strength
    }
def calculate_mfi(df, period=14):
    """Calcule le Money Flow Index"""
    
    # Typical Price
    df['tp'] = (df['high'] + df['low'] + df['close']) / 3
    
    # Raw Money Flow
    df['rmf'] = df['tp'] * df['volume']
    
    # Positive and Negative Money Flow
    df['rmf_pos'] = df['rmf'].where(df['tp'] > df['tp'].shift(1), 0)
    df['rmf_neg'] = df['rmf'].where(df['tp'] < df['tp'].shift(1), 0)
    
    # Money Flow Ratio
    mf_pos_sum = df['rmf_pos'].rolling(window=period).sum()
    mf_neg_sum = df['rmf_neg'].rolling(window=period).sum()
    
    mfr = mf_pos_sum / mf_neg_sum
    
    # MFI
    df['mfi'] = 100 - (100 / (1 + mfr))
    
    # Nettoyage
    df.drop(['tp', 'rmf', 'rmf_pos', 'rmf_neg'], axis=1, inplace=True)
    
    return df

def analyze_mfi(df):
    """Analyse le MFI"""
    latest = df['mfi'].iloc[-1]
    
    if latest > 80:
        zone = "OVERBOUGHT"
        signal = "BEARISH"
        pressure = "SELLING_PRESSURE"
    elif latest < 20:
        zone = "OVERSOLD"
        signal = "BULLISH"
        pressure = "BUYING_PRESSURE"
    else:
        zone = "NEUTRAL"
        signal = "NEUTRAL"
        pressure = "BALANCED"
    
    return {
        'value': float(latest),
        'zone': zone,
        'signal': signal,
        'pressure': pressure
    }
def calculate_roc(df, period=12):
    """Calcule le Rate of Change"""
    df['roc'] = ((df['close'] - df['close'].shift(period)) / df['close'].shift(period)) * 100
    return df

def analyze_roc(df):
    """Analyse le ROC"""
    latest = df['roc'].iloc[-1]
    prev = df['roc'].iloc[-2]
    
    # Tendance
    if latest > 0:
        trend = "BULLISH"
    elif latest < 0:
        trend = "BEARISH"
    else:
        trend = "NEUTRAL"
    
    # Momentum
    if abs(latest) > 10:
        momentum = "STRONG"
    elif abs(latest) > 5:
        momentum = "MODERATE"
    else:
        momentum = "WEAK"
    
    # Changement
    if latest > prev:
        direction = "ACCELERATING"
    else:
        direction = "DECELERATING"
    
    return {
        'value': float(latest),
        'trend': trend,
        'momentum': momentum,
        'direction': direction
    }
