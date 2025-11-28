# Analyse Technique et Modélisation Quantitative des Marchés Financiers avec Python

Ce projet contient des scripts Python pour l'analyse technique et la modélisation quantitative des marchés financiers. Il inclut des modules pour l'analyse de momentum, de tendance et de volatilité, ainsi que des outils de reporting.

## Installation

```bash
pip install -r analysis/requirements.txt
```

## Utilisation

Les scripts peuvent être exécutés individuellement. Par exemple, pour générer un rapport simple :

```bash
python analysis/simple_report.py
```

## Structure du Projet

* **`analysis/`**: Contient les scripts d'analyse et de reporting.
  * `analyse_momentum.py`: Analyse du momentum.
  * `analyse_tendance.py`: Analyse de tendance.
  * `analyse_volatility.py`: Analyse de volatilité.
  * `live_report.py`: Génération de rapports en temps réel.
  * `requirements.txt`: Dépendances Python.
  * `simple_report.py`: Génération de rapports simples.
  * `test.py`: Scripts de test.
* **`logs/`**: Fichiers de log.
* **`shared_data/`**: Données partagées entre les modules.
  * `market_report.json`: Exemple de rapport de marché.
  * `trend_report.json`: Exemple de rapport de tendance.
