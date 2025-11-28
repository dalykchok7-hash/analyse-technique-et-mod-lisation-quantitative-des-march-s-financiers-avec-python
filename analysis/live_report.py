import pandas as pd
import ccxt
import json
from analyse_momentum import calculate_rsi,calculate_roc,calculate_mfi, analyze_rsi ,analyze_roc,analyze_mfi
from analyse_tendance import calculate_sma, calculate_adx,calculate_parabolic_sar,detect_ma_crossovers,analyze_adx
from pathlib import Path
from datetime import datetime

# Configuration
EXCHANGE = 'binance'
PAIR = 'BTC/USDT'
TIMEFRAME = '1h'
LIMIT = 500  # Nombre de bougies à récupérer

def load_live_data(exchange_name, pair, timeframe, limit):
    """Récupère les données en temps réel via CCXT"""
    print(f" Connexion à {exchange_name}...")
    
    try:
        # Initialise l'exchange
        exchange_class = getattr(ccxt, exchange_name)
        exchange = exchange_class({
            'enableRateLimit': True,  # Respecte les limites de l'API
            'options': {'defaultType': 'spot'}  # Spot trading
        })
        
        print(f" Connecté à {exchange_name}")
        print(f" Récupération de {limit} bougies pour {pair} ({timeframe})...")
        
        # Récupère les données OHLCV
        ohlcv = exchange.fetch_ohlcv(pair, timeframe, limit=limit)
        # Convertit en DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['date'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        print(f" {len(df)} bougies récupérées")
        print(f" Du {df['date'].iloc[0]} au {df['date'].iloc[-1]}")
        
        return df
        
    except ccxt.NetworkError as e:
        print(f" Erreur réseau: {e}")
        return None
    except ccxt.ExchangeError as e:
        print(f" Erreur exchange: {e}")
        return None
    except Exception as e:
        print(f" Erreur: {e}")
        return None

def get_current_price(exchange_name, pair):
    """Récupère le prix actuel (ticker)"""
    try:
        exchange_class = getattr(ccxt, exchange_name)
        exchange = exchange_class({'enableRateLimit': True})
        
        ticker = exchange.fetch_ticker(pair)
        return ticker
    except Exception as e:
        print(f"  Impossible de récupérer le ticker: {e}")
        return None
# ============================================================
# RAPPORT TREND COMPLET
# ============================================================

def generate_trend_report():
    """Génère un rapport complet des indicateurs de tendance"""
    
    print("="*60)
    print(" RAPPORT TREND INDICATORS")
    print("="*60)
    
    # Charge les données
    df = load_live_data(EXCHANGE,PAIR, TIMEFRAME, LIMIT)
    
    print("\n Calcul des indicateurs de tendance...")
    
    # Calcul des indicateurs
    df = calculate_sma(df, [20, 50, 200])
    df = calculate_adx(df)
    df = calculate_parabolic_sar(df)
    df = calculate_rsi(df)
    df = calculate_mfi(df)
    df = calculate_roc(df)
    
    # Dernière ligne
    latest = df.iloc[-1]
    price = latest['close']
    
    # Récupère le ticker
    exchange = ccxt.binance({'enableRateLimit': True})
    ticker = exchange.fetch_ticker('BTC/USDT')
    
    # Analyses
    crossovers = detect_ma_crossovers(df)
    adx_analysis = analyze_adx(df)

    rsi_analysis = analyze_rsi(df)
    roc_analysis = analyze_roc(df)
    mfi_analysis = analyze_mfi(df)

    
    
    # ============================================================
    # AFFICHAGE DU RAPPORT
    # ============================================================
    
    print("\n" + "="*60)
    print(" RÉSULTATS - TREND INDICATORS")
    print("="*60)
    
    print(f"\n Prix actuel: ${price:,.2f}")
    print(f"Date: {latest['date']}")
    
    # MOVING AVERAGES
    print("\n" + "-"*60)
    print(" MOVING AVERAGES")
    print("-"*60)
    
    print(f"\nSMA:")
    for period in [20, 50, 200]:
        sma_val = latest[f'sma_{period}']
        position = "au-dessus" if price > sma_val else "en-dessous"
        diff_pct = ((price - sma_val) / sma_val * 100)
        print(f"  SMA {period}: ${sma_val:,.2f} - Prix {position} ({diff_pct:+.2f}%)")
    
    print(f"\n Croisements:")
    for key, value in crossovers.items():
        if value:
            symbol = "🟢" if "golden" in key or "bullish" in key else "🔴" if "death" in key or "bearish" in key else "🟡"
            print(f"  {symbol} {key.replace('_', ' ').title()}")
    
    # ADX
    print("\n" + "-"*60)
    print(" ADX (Force de la tendance)")
    print("-"*60)
    print(f"  ADX: {adx_analysis['adx']:.2f}")
    print(f"  +DI: {adx_analysis['di_plus']:.2f}")
    print(f"  -DI: {adx_analysis['di_minus']:.2f}")
    print(f"  Force: {adx_analysis['strength']}")
    print(f"  Direction: {adx_analysis['direction']}")
    
    # PARABOLIC SAR
    print("\n" + "-"*60)
    print(" PARABOLIC SAR")
    print("-"*60)
    print(f"  SAR: ${latest['psar']:,.2f}")
    print(f"  Tendance: {latest['psar_trend'].upper()}")
    
    # SYNTHÈSE
    print("\n" + "="*60)
    print(" SYNTHÈSE DE LA TENDANCE")
    print("="*60)
    
    # Compte les signaux haussiers/baissiers
    bullish_signals = 0
    bearish_signals = 0
    
    # MA signals
    if price > latest['sma_20']:
        bullish_signals += 1
    else:
        bearish_signals += 1
    
    if price > latest['sma_50']:
        bullish_signals += 1
    else:
        bearish_signals += 1
    
    if latest['sma_50'] > latest['sma_200']:
        bullish_signals += 1
    else:
        bearish_signals += 1
    
    
    # ADX direction
    if adx_analysis['direction'] == 'BULLISH':
        bullish_signals += 1
    else:
        bearish_signals += 1
    
    # PSAR
    if latest['psar_trend'] == 'bullish':
        bullish_signals += 1
    else:
        bearish_signals += 1
    
    total_signals = bullish_signals + bearish_signals
    bullish_pct = (bullish_signals / total_signals * 100)
    
    print(f"\n Signaux haussiers: {bullish_signals}/{total_signals} ({bullish_pct:.1f}%)")
    print(f" Signaux baissiers: {bearish_signals}/{total_signals} ({100-bullish_pct:.1f}%)")
    
    if bullish_pct >= 70:
        trend_conclusion = "🟢 TENDANCE HAUSSIÈRE FORTE"
    elif bullish_pct >= 60:
        trend_conclusion = "🟢 TENDANCE HAUSSIÈRE MODÉRÉE"
    elif bullish_pct >= 40:
        trend_conclusion = "🟡 TENDANCE NEUTRE / CONSOLIDATION"
    elif bullish_pct >= 30:
        trend_conclusion = "🔴 TENDANCE BAISSIÈRE MODÉRÉE"
    else:
        trend_conclusion = "🔴 TENDANCE BAISSIÈRE FORTE"
    
    print(f"\n{trend_conclusion}")
    print(f"Force de la tendance (ADX): {adx_analysis['strength']}")
    
    # RSI
    print("\n" + "-"*60)
    print(" RSI (Relative Strength Index)")
    print("-"*60)
    print(f"  Valeur: {rsi_analysis['value']:.2f}")
    print(f"  Zone: {rsi_analysis['zone']}")
    print(f"  Signal: {rsi_analysis['signal']}")
    print(f"  Force: {rsi_analysis['strength']}")
    
    # ROC
    print("\n" + "-"*60)
    print("⚡ ROC (Rate of Change)")
    print("-"*60)
    print(f"  Valeur: {roc_analysis['value']:.2f}%")
    print(f"  Tendance: {roc_analysis['trend']}")
    print(f"  Momentum: {roc_analysis['momentum']}")
    print(f"  Direction: {roc_analysis['direction']}")
    
    # MFI
    print("\n" + "-"*60)
    print("💰 MFI (Money Flow Index)")
    print("-"*60)
    print(f"  Valeur: {mfi_analysis['value']:.2f}")
    print(f"  Zone: {mfi_analysis['zone']}")
    print(f"  Signal: {mfi_analysis['signal']}")
    print(f"  Pression: {mfi_analysis['pressure']}")
    
    # SYNTHÈSE
    print("\n" + "="*60)
    print(" SYNTHÈSE MOMENTUM")
    print("="*60)
    
    # Compte les signaux
    bullish_signals = 0
    bearish_signals = 0
    
    for analysis in [rsi_analysis, mfi_analysis, roc_analysis, 
                     ]:
        signal = analysis.get('signal', 'NEUTRAL')
        if 'BULLISH' in signal or 'BUY' in signal:
            bullish_signals += 1
        elif 'BEARISH' in signal or 'SELL' in signal:
            bearish_signals += 1
    
    total_signals = bullish_signals + bearish_signals
    if total_signals > 0:
        bullish_pct = (bullish_signals / 3) * 100
        
        print(f"\n Signaux haussiers: {bullish_signals}/3 ({bullish_pct:.1f}%)")
        print(f" Signaux baissiers: {bearish_signals}/3 ({(bearish_signals/3)*100:.1f}%)")
        
        if bullish_pct >= 66:
            momentum_conclusion = "🟢 MOMENTUM HAUSSIER FORT"
        elif bullish_pct >= 50:
            momentum_conclusion = "🟢 MOMENTUM HAUSSIER MODÉRÉ"
        elif bullish_pct >= 33:
            momentum_conclusion = "🟡 MOMENTUM NEUTRE"
        else:
            momentum_conclusion = "🔴 MOMENTUM BAISSIER"
        
        print(f"\n{momentum_conclusion}")
    else:
        # ✅ Cas où tous les signaux sont NEUTRAL
        print(f"\n🟡 TOUS LES SIGNAUX SONT NEUTRES - AUCUNE DIRECTION CLAIRE")
        momentum_conclusion = "NEUTRAL"
    # ============================================================
    # SAUVEGARDE JSON
    # ============================================================
    
    report = {
        'generated_at': datetime.now().isoformat(),
        'pair': 'BTC/USDT',
        'price': float(price),
        'category': 'TREND_INDICATORS',
        'moving_averages': {
            'sma_20': float(latest['sma_20']),
            'sma_50': float(latest['sma_50']),
            'sma_200': float(latest['sma_200']),
            'crossovers': crossovers
        },
        'adx': adx_analysis,
        'parabolic_sar': {
            'value': float(latest['psar']),
            'trend': latest['psar_trend']
        },
        'trend_summary': {
            'bullish_signals': bullish_signals,
            'bearish_signals': bearish_signals,
            'bullish_percentage': bullish_pct,
            'conclusion': trend_conclusion,
            'strength': adx_analysis['strength']
        }
    }
    
    output_path = Path("../shared_data/trend_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n Rapport sauvegardé: {output_path.absolute()}")
    print("="*60)
    
    return report

if __name__ == "__main__":
    try:
        generate_trend_report()
        print("\n Rapport Trend Indicators généré avec succès !")
    except Exception as e:
        print(f"\n Erreur: {e}")
        import traceback
        traceback.print_exc()