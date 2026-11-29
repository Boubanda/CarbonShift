# Note d'aide à la décision : méthode de calcul des émissions liées aux achats

**Projet :** CarbonShift (démonstrateur, données d'achats fictives)  
**Destinataire :** Direction Impact, Division Climat & Ressources naturelles (cas d'usage simulé)  
**Auteur :** Levi Junior Boubanda | **Date :** novembre 2026  
**Périmètre :** achats 2025 d'un groupe énergétique fictif (8 entités, 3 000 lignes, 162 M€ HT après fiabilisation)  
**Facteurs :** Base Carbone® ADEME V23.6

---

## 1. Question posée

Quelle méthode retenir pour le poste « achats » du bilan carbone, et comment anticiper les évolutions des standards ?
Le poste est aujourd'hui calculé avec des **ratios monétaires**, c'est-à-dire des kgCO2e par k€ dépensé.
Des **facteurs physiques**, en kgCO2e par tonne, par unité ou par t.km, sont disponibles pour une partie des achats.

## 2. Résultats clés

| Indicateur | Valeur |
|---|---|
| Émissions des achats, 100 % ratios monétaires | **68 300 tCO2e** |
| Émissions des achats, méthode hybride (physique si la quantité est connue) | **110 500 tCO2e** (+62 %) |
| Part des achats (en €) disposant d'une quantité physique | 27 % |
| Part des émissions hybrides calculées avec des données physiques | 64 % |
| Même bilan monétaire avec les facteurs ADEME 2019 au lieu de 2023 | 90 800 tCO2e (+33 %) |
| Incertitude pondérée du bilan hybride | ± 42 % |
| Lignes d'achats exclues pour anomalie (avoir, catégorie manquante, montant aberrant) | 22 sur 3 000 |

**Constats :**

1. **Le choix de méthode pèse plus que la plupart des actions de réduction.** Sur les achats dont on connaît la quantité, le calcul physique donne 2,5 fois le monétaire pour l'acier, 3 fois pour l'aluminium et 7,5 fois pour le ciment. Le monétaire donne en revanche 2 fois trop pour les câbles cuivre. Les ratios monétaires sont des moyennes sectorielles : ils diluent les produits très carbonés, comme le ciment dans « produits minéraux non métalliques », et surpondèrent les produits chers par tonne, comme le cuivre.
2. **Trois catégories font 65 % des émissions** : l'acier, l'aluminium et le ciment. Fiabiliser ces trois flux suffit à sécuriser l'essentiel du bilan.
3. **La version des facteurs fait bouger le résultat sans que l'activité change.** Passer des ratios 2019 aux ratios 2023 réduit le bilan monétaire de 25 %. Sans traçabilité de la version utilisée, une baisse peut être prise à tort pour un progrès.

## 3. Options comparées

| | **A. 100 % monétaire** | **B. Hybride ADEME** | **C. Hybride + données fournisseurs** |
|---|---|---|---|
| Principe | Montant × ratio sectoriel | Quantité × facteur moyen ADEME si disponible, sinon monétaire | B, puis remplacement progressif des facteurs moyens par des données fournisseurs (FDES, EPD, déclarations) sur les flux principaux |
| Résultat | 68 300 tCO2e | 110 500 tCO2e | À construire (cible : acier, aluminium, ciment) |
| Données requises | Comptabilité fournisseurs seule | Quantités dans le système achats (tonnes, unités, t.km) | B + collecte annuelle auprès des fournisseurs clés |
| Impact outils | Aucun | Champ quantité et unité obligatoire, table de correspondance catégorie → facteur | B + base fournisseurs versionnée, contrôle de cohérence des données reçues |
| Pilotage de la réduction | Faible : les émissions suivent les dépenses | Moyen : on voit l'effet d'un acier recyclé (938 contre 2 211 kgCO2e/t) | Fort : les efforts des fournisseurs sont valorisés |
| Robustesse face aux standards | Faible (voir § 4) | Bonne | Très bonne |

## 4. Évolutions normatives à anticiper

- **Révision du standard Scope 3 du GHG Protocol**, la première refonte depuis 2011. Le *Phase 1 Progress Update* publié en mars 2026 propose de ventiler les émissions de scope 3 par type de données. Concrètement, la part estimée par ratios monétaires deviendrait visible et comparable d'une entreprise à l'autre. Le texte est encore provisoire, mais la direction est claire : une option A deviendrait un signal négatif de qualité de reporting.
- **Mises à jour de la Base Carbone ADEME.** Chaque nouvelle version modifie les ratios monétaires. Il faut figer la version utilisée pour chaque exercice et recalculer l'année de référence quand l'écart est significatif.
- **Reporting européen (CSRD / ESRS E1) et assurance des données.** Les émissions de scope 3 doivent être documentées et vérifiables. La traçabilité ligne par ligne (identifiant ADEME, version, statut qualité) prépare l'audit.

## 5. Recommandation

**Adopter l'option B dès le prochain exercice, avec une trajectoire vers C sur les trois flux principaux.**

1. **Court terme (exercice N) :** rendre les champs quantité et unité obligatoires pour l'acier, l'aluminium, le ciment, le béton et le fret. Calculer en hybride et publier en parallèle le chiffre monétaire pour expliquer la rupture de série.
2. **Moyen terme (N+1) :** collecter des facteurs spécifiques auprès des 10 principaux fournisseurs de métaux et de ciment. Suivre un indicateur « part des émissions en données physiques ou spécifiques », conforme à la ventilation proposée par le GHG Protocol.
3. **En continu :** versionner les facteurs d'émission avec la R&D et documenter chaque changement de méthode ou de facteur dans une note de recalcul.

## 6. Limites du démonstrateur

- Les données d'achats sont **fictives**. Les quantités physiques sont déduites des montants à partir d'**hypothèses de prix unitaires** (par exemple 900 €/t pour l'acier, 130 €/t pour le ciment). Les écarts par catégorie illustrent un mécanisme : ils ne mesurent pas un cas réel.
- Les ratios monétaires sont exprimés en **euros 2023** et appliqués à des achats 2025 sans correction de l'inflation, ce qui surestime légèrement l'option A.
- La règle « montant > 2 M€ » ne détecte pas toutes les erreurs de saisie : une erreur ×100 sur un petit montant reste sous le seuil. Une détection statistique par catégorie (écart à la médiane) serait plus robuste.

---

**Sources**
- ADEME, Base Carbone® V23.6, jeu de données « base-carboner » sur data.ademe.fr (licence Etalab). Chaque facteur utilisé est référencé par son identifiant dans `data/facteurs/`.
- GHG Protocol, *Scope 3 Standard Revision – Phase 1 Progress Update*, mars 2026 (texte provisoire).
- GHG Protocol, *Corporate Value Chain (Scope 3) Accounting and Reporting Standard*, 2011.
