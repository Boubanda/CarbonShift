# CarbonShift : bilan carbone des achats et simulateur d'impact des méthodes

> Outil Power BI qui calcule les émissions liées aux achats d'un groupe énergétique et montre **combien le résultat dépend de la méthode et de la version des facteurs d'émission**.
> Il porte sur le scope 3 (catégorie 1, achats de biens et services) et s'appuie sur les facteurs réels de la Base Carbone® ADEME V23.6. Les données d'achats sont fictives.

![Vue d'ensemble](docs/img/1_vue_ensemble.jpg)

## Pourquoi ce projet

Un bilan carbone ne consiste pas seulement à produire un chiffre. Il faut savoir **d'où il vient**, **à quel point il est fiable**, et **comment il bougera** quand la méthode ou les standards changent.
Ce démonstrateur répond à trois questions qu'une équipe de comptabilité carbone se pose chaque année :

1. **Méthode :** que change le passage des ratios monétaires (kgCO2e/k€) aux facteurs physiques (kgCO2e/t) ?
2. **Facteurs :** quel est l'impact d'une mise à jour de la Base Carbone sur le bilan ?
3. **Qualité :** quelles données d'achats faut-il corriger avant de calculer ?

## Résultats clés

| Indicateur | Valeur |
|---|---|
| Achats analysés après fiabilisation | 162 M€ HT (3 000 lignes, 8 entités) |
| Émissions, 100 % ratios monétaires | 68 300 tCO2e |
| Émissions, méthode hybride (physique si disponible) | **110 500 tCO2e (+62 %)** |
| Même bilan avec les facteurs ADEME 2019 au lieu de 2023 | 90 800 tCO2e (+33 %) |
| Part du bilan portée par l'acier, l'aluminium et le ciment | 65 % |
| Incertitude pondérée | ± 42 % |
| Anomalies détectées et exclues | 22 lignes (99,3 % de lignes fiables) |

Ces résultats sont analysés dans la **[note d'aide à la décision](docs/note_aide_decision.md)** : 3 options comparées, impacts sur les données et les outils, évolutions du GHG Protocol et recommandation.

## Le rapport (4 pages)

| Scénarios de méthode | Qualité des données | Version des facteurs |
|---|---|---|
| ![](docs/img/2_scenarios_methode.jpg) | ![](docs/img/3_qualite_donnees.jpg) | ![](docs/img/4_version_facteurs.jpg) |
| Même périmètre, calcul monétaire ou physique, écart par catégorie | Contrôles automatiques : avoirs, catégories manquantes, montants aberrants | Choix de l'année des ratios ADEME (2019 à 2023) et historique des facteurs |

## Architecture

```
Base Carbone ADEME (API data.ademe.fr)        Données d'achats (fictives, seed fixe)
        │  scripts/build_factors.py                    │  scripts/generate_achats.py
        ▼                                              ▼
data/facteurs/*.csv  ───────────►  Power BI  ◄───────  data/achats/*.csv
                         Power Query (typage, contrôle qualité)
                         Modèle en étoile, 9 tables, 6 relations
                         16 mesures DAX
                                     │  scripts/build_report.py (pages au format PBIR)
                                     ▼
                         powerbi/CarbonShift.pbip / .pbix
```

**Modèle de données**

```
dim_entites ─────────┐
dim_fournisseurs ────┼──► fait_achats
dim_categories_achats┘
        ├──► facteurs_monetaires ──► historique_facteurs_monetaires
        └──► facteurs_physiques
Tables de scénarios (sans relation) : 'Scénario méthode', 'Version facteurs'
```

**Mesures DAX principales** (définitions complètes dans `powerbi/modele_carbonshift.tmdl`)

| Mesure | Logique |
|---|---|
| Émissions monétaires | Σ montant HT / 1000 × facteur kgCO2e/k€ / 1000 |
| Émissions hybrides | Quantité × facteur physique si la quantité est connue, sinon ratio monétaire |
| Écart physique vs monétaire | Comparaison sur les seuls achats dont la quantité est connue |
| Incertitude pondérée | Moyenne des incertitudes ADEME, pondérée par les émissions de chaque ligne |
| Émissions - version facteurs | `LOOKUPVALUE` du ratio de l'année choisie dans l'historique ADEME |

## Traçabilité et contrôle

- Chaque facteur garde son **identifiant ADEME**. Les 298 valeurs utilisées ont été vérifiées une par une contre l'API officielle : aucun écart.
- Les 12 indicateurs DAX ont été **recalculés indépendamment en Python** : résultats identiques.
- Le modèle (TMDL) et les pages (PBIR) sont des fichiers texte versionnés : on peut les relire et les reconstruire.

## Reproduire

```bash
python scripts/build_factors.py      # tables de facteurs ADEME
python scripts/generate_achats.py    # données d'achats fictives (seed 42)
python scripts/build_report.py powerbi/CarbonShift.Report/definition   # pages du rapport
```
Ensuite, ouvrir `powerbi/CarbonShift.pbip` dans Power BI Desktop et actualiser.
Les chemins des fichiers CSV sont définis dans les requêtes Power Query : adapte-les à ton poste.

## Arborescence

```
CarbonShift/
├── data/facteurs/   facteurs ADEME : monétaires 2023, physiques, historique 2019-2023
├── data/achats/     fait_achats + dimensions (entités, fournisseurs, catégories)
├── scripts/         pipeline Python
├── powerbi/         .pbip (projet texte), .pbix, script TMDL du modèle
└── docs/            note d'aide à la décision, captures
```

## Limites

- Les achats sont **fictifs**. Les quantités physiques sont déduites des montants à partir d'**hypothèses de prix unitaires** (table `dim_categories_achats`). Les écarts illustrent un mécanisme, pas un cas réel.
- Les ratios monétaires sont exprimés en euros 2023 et ne sont pas corrigés de l'inflation sur 2025.
- La détection d'anomalies utilise une règle fixe (> 2 M€). Une approche statistique par catégorie serait plus robuste.

## Sources

- ADEME, **Base Carbone® V23.6**, jeu de données `base-carboner` sur data.ademe.fr, licence Etalab.
- GHG Protocol, *Corporate Value Chain (Scope 3) Standard* (2011) et *Scope 3 Standard Revision – Phase 1 Progress Update* (mars 2026, provisoire).

---
**Auteur :** Levi Junior Boubanda, MSc IA & Data Science (Aivancity) · [Portfolio](https://mon-portfolio-nine-lime.vercel.app) · [GitHub](https://github.com/Boubanda)
