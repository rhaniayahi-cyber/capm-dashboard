# CAPM Asset Management Dashboard

**Les rendements observés des actions correspondent-ils à ceux prédits par le CAPM ?**

Projet de finance quantitative réalisé en équipe : analyse risque-rendement de 10 actions, simulation de stratégies de portefeuille par Monte-Carlo, et restitution des résultats dans un tableau de bord web.

🔗 **Démo en ligne :** https://rhaniayahi-cyber.github.io/capm-dashboard/

![Security Market Line](security_market_line.png)

## Démarche

1. **Données** : séries de prix de 10 actions (Apple, Microsoft, Tesla, Airbus, LVMH, TotalEnergies, Air Products, Alibaba, Meta Platforms, Pharmagest), avec le SPY (S&P 500) comme référence de marché.
2. **Traitement (Python, Pandas, NumPy)** : nettoyage des séries temporelles, calcul des rendements journaliers.
3. **CAPM** : estimation des bêtas, construction de la Security Market Line, comparaison des rendements théoriques et observés.
4. **Simulation Monte-Carlo (1 000 tirages)** : comparaison de trois stratégies (passive, active, mixte) à partir d'un capital initial.

## Principaux résultats

| Stratégie | Fortune moyenne finale | Probabilité de hausse | Lecture |
|---|---|---|---|
| Passive | 2 613,99 € | 95,4 % | La plus régulière, la moins performante |
| Active | 4 636,94 € | 98,4 % | La plus performante, la plus exposée au risque |
| Mixte | 3 473,08 € | 99,8 % | Le meilleur équilibre rendement / sécurité |

Le tableau de bord mesure aussi la probabilité d'atteindre +5 %, +10 % et +15 %, et le temps moyen pour y parvenir.

**À retenir :** la performance moyenne ne suffit pas pour juger une stratégie. Le bon choix dépend du risque que l'investisseur est prêt à accepter.

## Limites

Les simulations reposent sur des données historiques. Elles ne capturent pas entièrement les événements extrêmes (crises, chocs géopolitiques) et ne constituent pas une prévision de performance.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `index.html` | Accueil : problématique et présentation |
| `simulation.html` | Simulation de stratégies selon un capital initial |
| `resultats.html` | Comparaison des stratégies et objectifs de rendement |
| `graphiques.html` | Bêta / rendement, Security Market Line, frontière efficiente |
| `*.png` | Graphiques produits en Python |

## Auteure

**Rhania Yahi** · Master 2 Finance, parcours Modélisation Financière (AMSE / Centrale Méditerranée)
