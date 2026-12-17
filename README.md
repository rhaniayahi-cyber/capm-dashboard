# CAPM Asset Management Dashboard

**Les rendements observés des actions correspondent-ils à ceux prédits par le CAPM ?**

Projet de finance quantitative réalisé en équipe : analyse risque-rendement de 10 actions, optimisation de portefeuille (Markowitz), simulation Monte-Carlo de stratégies d'investissement, et restitution dans un tableau de bord web.

🔗 **Démo en ligne :** https://rhaniayahi-cyber.github.io/capm-dashboard/

![Security Market Line](security_market_line.png)

## Démarche

1. **Données** : cours quotidiens de 10 actions (Apple, Microsoft, Tesla, Meta, Alibaba, Airbus, LVMH, TotalEnergies, Air Products, Pharmagest) de 2020 à 2025, avec le SPY (S&P 500) comme référence de marché.
2. **CAPM** : rendements journaliers, bêtas (covariance avec le marché / variance du marché), rendements attendus selon le CAPM, comparaison avec les rendements observés (Security Market Line).
3. **Markowitz** : 1 000 portefeuilles aléatoires, frontière efficiente, portefeuille au ratio de Sharpe maximal et Capital Market Line.
4. **Monte-Carlo** : 1 000 simulations par tirage des rendements historiques pour comparer quatre stratégies (passive, active, mixte, optimale) : fortune finale, probabilité de gain, probabilité et délai pour atteindre +5 %, +10 % et +15 %.

## Code

```bash
pip install -r requirements.txt
python capm_analysis.py --capital 1000 --strategy mixed
```

Le script `capm_analysis.py` affiche les tableaux de résultats et enregistre les graphiques dans `figures/`. Les données ne sont pas incluses : voir [`data/README.md`](data/README.md) pour les télécharger.

## Principaux résultats

Résultats du script (capital initial de 1 000 €, 1 000 simulations, graine fixée à 42) :

| Stratégie | Fortune moyenne finale | Probabilité de gain | Délai moyen pour +10 % |
|---|---|---|---|
| Passive (marché) | 2 671 € | 94,6 % | 169 jours |
| Active (actions équipondérées) | 3 228 € | 97,1 % | 132 jours |
| Mixte (50 / 50) | 2 909 € | 99,0 % | 135 jours |
| Optimale (Markowitz) | 6 272 € | 98,1 % | 103 jours |

**À retenir :**
- Tesla, Apple, Meta et Microsoft ont fait mieux que ce que prédit le CAPM sur la période ; Alibaba a fait moins bien.
- La stratégie mixte offre la meilleure probabilité de gain ; le portefeuille optimal, la meilleure performance moyenne, mais il est concentré sur quelques titres (Tesla, Apple, Airbus, Meta).
- La performance moyenne ne suffit pas pour juger une stratégie : le bon choix dépend du risque que l'investisseur est prêt à accepter.

*Le tableau de bord en ligne présente les résultats d'une version antérieure du calcul ; les chiffres ci-dessus sont reproductibles avec le script.*

## Limites

Les simulations reposent sur les rendements passés (2020-2025, une période très favorable à la tech américaine). Elles ne capturent pas entièrement les événements extrêmes et ne constituent pas une prévision de performance. Le portefeuille « optimal » est optimisé sur ces mêmes données, ce qui surestime sa performance.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `capm_analysis.py` | Analyse complète : CAPM, Markowitz, Monte-Carlo |
| `index.html`, `simulation.html`, `resultats.html`, `graphiques.html` | Tableau de bord web |
| `*.png` | Graphiques |
| `data/README.md` | Source et format des données |

## Auteure

**Rhania Yahi** · Master 2 Finance, parcours Modélisation Financière (AMSE / Centrale Méditerranée)
