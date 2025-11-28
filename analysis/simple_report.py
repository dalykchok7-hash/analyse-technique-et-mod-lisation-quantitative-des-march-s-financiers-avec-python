import pandas as pd
import json
import pandas_ta as ta
from pathlib import Path
from datetime import datetime

# Chemin vers les données Freqtrade
DATA_PATH = Path("C:/Users/MSI/freqtrade-develop/user_data/data/binance")

def load_data(pair, timeframe):
    """Charge les données depuis Freqtrade"""
    filename = f"{pair.replace('/', '_')}-{timeframe}.feather"
    filepath = DATA_PATH / filename
    
    print(f" Lecture du fichier: {filepath}")
    
    df = pd.read_feather(filepath)
    
    return df

def calculate_rsi(df, period=14):
    """Calcule le RSI"""
    print(f"\n Calcul du RSI ({period} périodes)...")
    
    # Calcule les variations de prix
    delta = df['close'].diff()
    
    # Sépare les hausses et les baisses
    gains = delta.where(delta > 0, 0)
    losses = -delta.where(delta < 0, 0)
    
    # Calcule les moyennes
    avg_gains = gains.rolling(window=period).mean()
    avg_losses = losses.rolling(window=period).mean()
    
    # Calcule le RS et RSI
    rs = avg_gains / avg_losses
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def generate_simple_report():
    """Génère un rapport simple avec RSI"""
    
    print("="*60)
    print(" RAPPORT SIMPLE - RSI UNIQUEMENT")
    print("="*60)
    
    # Charge les données
    df = load_data('BTC/USDT', '1h')
    
    # Calcule le RSI
    df['rsi'] = ta.rsi(df['close'], length=14)
    
    # Prend les dernières valeurs
    latest = df.iloc[-1]
    
    # Affiche le rapport
    print("\n" + "="*60)
    print(" RÉSULTATS")
    print("="*60)
    print(f"  Paire: BTC/USDT")
    print(f"  Date: {latest['date']}")
    print(f"  Prix: ${latest['close']:,.2f}")
    print(f"  RSI(14): {latest['rsi']:.2f}")
    
    # Interprétation
    if latest['rsi'] < 30:
        signal = " SURVENTE - Potentiel d'ACHAT"
    elif latest['rsi'] > 70:
        signal = " SURACHAT - Potentiel de VENTE"
    else:
        signal = " NEUTRE"
    
    print(f"  Signal: {signal}")

    report = {
        'date': latest['date'].isoformat(),
        'pair': 'BTC/USDT',
        'price': float(latest['close']),
        'rsi': float(latest['rsi']),
        'signal': signal
    }
    
    output_path = Path("../shared_data/market_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n  Rapport sauvegardé: {output_path.absolute()}")
    
    return report


if __name__ == "__main__":
    try:
      generate_simple_report()
    except FileNotFoundError as e:
        print(f"\n Erreur: Fichier de données introuvable")
        print(f"Vérifie que tu as bien téléchargé les données avec Freqtrade")
        print(f"Commande: docker-compose run --rm freqtrade download-data --pairs BTC/USDT --timeframes 1h --days 30 --exchange binance")
    except Exception as e:
        print(f"\n Erreur: {e}")
    
        
 