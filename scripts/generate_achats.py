"""
Génère les données d'achats fictives d'un groupe énergétique (exercice 2025)
et la table de correspondance catégorie d'achat -> facteurs ADEME.
Seed fixe pour des résultats reproductibles.
"""
import csv, os, random
from datetime import date, timedelta

random.seed(42)
ROOT = os.path.join(os.path.dirname(__file__), "..", "data")
OUT = os.path.join(ROOT, "achats")
os.makedirs(OUT, exist_ok=True)

# --- Entités du groupe (fictif) ---
ENTITES = [
    ("E01", "Siège & services partagés", "France", "Corporate"),
    ("E02", "Production nucléaire", "France", "Production"),
    ("E03", "Production hydraulique", "France", "Production"),
    ("E04", "Énergies renouvelables", "France", "Production"),
    ("E05", "Réseaux de distribution", "France", "Réseaux"),
    ("E06", "Commercialisation", "France", "Commerce"),
    ("E07", "Filiale Royaume-Uni", "Royaume-Uni", "International"),
    ("E08", "Filiale Italie", "Italie", "International"),
]

# --- Catégories d'achats internes ---
# (code, libellé, id facteur monétaire, id facteur physique ou None, prix unitaire € HT hypothèse,
#  scope, catégorie GHG, poids relatif, entités privilégiées)
CATEGORIES = [
    ("C01", "Acier de structure", "M027", "P001", 900, "Scope 3", "3.1 Achats de biens et services", 10, ["E02", "E04", "E05"]),
    ("C02", "Aluminium (lignes, profilés)", "M027", "P003", 2600, "Scope 3", "3.1 Achats de biens et services", 5, ["E05", "E04"]),
    ("C03", "Câbles et conducteurs cuivre", "M026", "P005", 9500, "Scope 3", "3.1 Achats de biens et services", 8, ["E05", "E04"]),
    ("C04", "Béton prêt à l'emploi", "M006", "P007", 110, "Scope 3", "3.1 Achats de biens et services", 6, ["E02", "E03", "E04"]),
    ("C05", "Ciment", "M006", "P009", 130, "Scope 3", "3.1 Achats de biens et services", 3, ["E03", "E02"]),
    ("C06", "Gaines et tubes PVC", "M024", "P010", 1600, "Scope 3", "3.1 Achats de biens et services", 3, ["E05"]),
    ("C07", "Postes informatiques", "M025", "P012", 1200, "Scope 3", "3.2 Biens immobilisés", 4, ["E01", "E06", "E07", "E08"]),
    ("C08", "Machines et équipements industriels", "M016", None, None, "Scope 3", "3.1 Achats de biens et services", 9, ["E02", "E03", "E04"]),
    ("C09", "Travaux de construction et génie civil", "M013", None, None, "Scope 3", "3.1 Achats de biens et services", 10, ["E02", "E03", "E04", "E05"]),
    ("C10", "Maintenance et réparation d'équipements", "M041", None, None, "Scope 3", "3.1 Achats de biens et services", 9, ["E02", "E03", "E05"]),
    ("C11", "Ingénierie et contrôle technique", "M034", None, None, "Scope 3", "3.1 Achats de biens et services", 7, None),
    ("C12", "Prestations informatiques et conseil IT", "M030", None, None, "Scope 3", "3.1 Achats de biens et services", 6, ["E01", "E06"]),
    ("C13", "Conseil, juridique, audit", "M049", None, None, "Scope 3", "3.1 Achats de biens et services", 3, ["E01"]),
    ("C14", "Produits chimiques industriels", "M019", None, None, "Scope 3", "3.1 Achats de biens et services", 2, ["E02"]),
    ("C15", "Fret routier", "M055", "P017", 0.12, "Scope 3", "3.4 Transport amont", 3, None),
    ("C16", "Fret aérien", "M054", "P018", 2.4, "Scope 3", "3.4 Transport amont", 1, ["E02", "E07"]),
    ("C17", "Restauration et hébergement", "M035", None, None, "Scope 3", "3.1 Achats de biens et services", 2, None),
    ("C18", "Télécommunications", "M044", None, None, "Scope 3", "3.1 Achats de biens et services", 2, ["E01", "E06"]),
    ("C19", "Papier et fournitures imprimées", "M018", "P011", 1100, "Scope 3", "3.1 Achats de biens et services", 1, ["E01", "E06"]),
]

# Taux de couverture en données physiques (le reste n'a que le montant)
TAUX_PHYSIQUE = 0.55
N_LIGNES = 3000


def main():
    # Fournisseurs fictifs : 4 par catégorie
    fournisseurs = []
    pays_fourn = ["France", "France", "France", "Allemagne", "Italie", "Espagne", "Chine", "Royaume-Uni"]
    for c in CATEGORIES:
        for k in range(1, 5):
            fournisseurs.append((f"F{len(fournisseurs)+1:03d}", f"Fournisseur {c[0]}-{k}", random.choice(pays_fourn), c[0]))

    with open(os.path.join(OUT, "dim_entites.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id_entite", "entite", "pays", "metier"])
        w.writerows(ENTITES)

    with open(os.path.join(OUT, "dim_fournisseurs.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id_fournisseur", "fournisseur", "pays_fournisseur", "code_categorie"])
        w.writerows(fournisseurs)

    with open(os.path.join(OUT, "dim_categories_achats.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["code_categorie", "categorie_achat", "id_facteur_monetaire", "id_facteur_physique",
                    "prix_unitaire_hyp_eur", "scope", "categorie_ghg"])
        for c in CATEGORIES:
            w.writerow([c[0], c[1], c[2], c[3] or "", c[4] if c[4] is not None else "", c[5], c[6]])

    poids = [c[7] for c in CATEGORIES]
    start = date(2025, 1, 1)
    lignes = []
    for i in range(1, N_LIGNES + 1):
        c = random.choices(CATEGORIES, weights=poids)[0]
        entite = random.choice(c[8]) if c[8] else random.choice(ENTITES)[0]
        fourn = random.choice([fo for fo in fournisseurs if fo[3] == c[0]])
        d = start + timedelta(days=random.randint(0, 364))
        montant = round(random.lognormvariate(10.3, 1.1), 2)  # médiane ~30 k€
        qte, unite = "", ""
        if c[3] and random.random() < TAUX_PHYSIQUE:
            prix = c[4] * random.uniform(0.8, 1.25)  # dispersion de prix réaliste
            qte = round(montant / prix, 3)
            unite = {"P001": "tonne", "P003": "tonne", "P005": "tonne", "P007": "tonne", "P009": "tonne",
                     "P010": "tonne", "P012": "unité", "P017": "t.km", "P018": "t.km", "P011": "tonne"}[c[3]]
        lignes.append([f"A{i:05d}", d.isoformat(), entite, fourn[0], c[0], montant, qte, unite])

    # Anomalies volontaires pour l'étape de fiabilisation (contrôle qualité)
    for idx in random.sample(range(N_LIGNES), 12):
        lignes[idx][5] = -abs(lignes[idx][5])            # avoirs / montants négatifs
    for idx in random.sample(range(N_LIGNES), 6):
        lignes[idx][4] = ""                              # catégorie manquante
    for idx in random.sample(range(N_LIGNES), 5):
        lignes[idx][5] = round(lignes[idx][5] * 100, 2)  # erreur de saisie x100

    with open(os.path.join(OUT, "fait_achats.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id_achat", "date_commande", "id_entite", "id_fournisseur", "code_categorie",
                    "montant_eur_ht", "quantite", "unite"])
        w.writerows(lignes)

    print(f"{N_LIGNES} lignes d'achats, {len(fournisseurs)} fournisseurs, {len(CATEGORIES)} catégories, {len(ENTITES)} entités")


if __name__ == "__main__":
    main()
