"""
Construit les tables de facteurs d'émission du projet CarbonShift
à partir d'extraits de la Base Carbone® ADEME V23.6 (API data.ademe.fr, dataset base-carboner).
Chaque facteur garde son identifiant ADEME pour la traçabilité.
"""
import csv, os

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "facteurs")
os.makedirs(OUT, exist_ok=True)

SOURCE = "Base Carbone ADEME V23.6"

# Ratios monétaires (kgCO2e / k€ HT, France continentale, incertitude 80 %)
# (id_2023, catégorie NAF simplifiée, type, 2019, 2020, 2021, 2022, 2023)
RATIOS = [
    (43515, "Agences de voyage, voyagistes, réservations", "Services", 166, 172, 155, 164, 136),
    (43460, "Arts, spectacles, musées, bibliothèques / Jeux de hasard", "Services", 116, 103, 114, 114, 104),
    (43475, "Assurance, réassurance, retraites (hors sécurité sociale)", "Services", 89, 84, 85, 81, 77),
    (43300, "Autres matériels de transport", "Biens", 283, 281, 288, 258, 239),
    (43365, "Autres produits manufacturés", "Biens", 262, 263, 270, 261, 231),
    (43305, "Autres produits minéraux non métalliques", "Biens", 1150, 1146, 1138, 997, 844),
    (43310, "Autres services personnels", "Services", 172, 180, 176, 172, 157),
    (43315, "Autres services spécialisés, scientifiques et techniques", "Services", 145, 132, 126, 123, 110),
    (43325, "Bois, liège (hors meubles) / Vannerie, sparterie", "Biens", 282, 284, 286, 228, 205),
    (43375, "Cinéma, TV, musique, enregistrement / Programmation, diffusion", "Biens", 172, 164, 171, 175, 156),
    (43330, "Commerce de détail (hors automobiles et motocycles)", "Services", 145, 132, 126, 123, 110),
    (43335, "Commerce de gros (hors automobiles et motocycles)", "Services", 171, 157, 167, 150, 146),
    (43340, "Constructions et travaux de construction", "Services", 296, 286, 296, 276, 245),
    (43345, "Edition", "Services", 106, 97, 99, 104, 96),
    (43350, "Entreposage et services auxiliaires des transports", "Services", 198, 140, 130, 131, 147),
    (43355, "Machines et équipements", "Biens", 326, 317, 330, 302, 273),
    (43360, "Meubles", "Biens", 262, 263, 270, 261, 231),
    (43370, "Papier et carton", "Biens", 475, 462, 477, 405, 357),
    (43380, "Produits chimiques", "Biens", 780, 767, 759, 617, 603),
    (43395, "Produits de l'agriculture et de la chasse", "Biens", 1727, 1717, 1544, 1267, 1208),
    (43405, "Produits textiles, habillement, cuir", "Biens", 354, 320, 312, 317, 271),
    (43385, "Produits de la pêche et de l'aquaculture", "Biens", 688, 760, 757, 720, 693),
    (43410, "Produits des industries alimentaires, boissons, tabac", "Biens", 705, 689, 657, 584, 540),
    (43415, "Produits en caoutchouc et en plastique", "Biens", 396, 395, 405, 382, 312),
    (43420, "Produits informatiques, électroniques et optiques", "Biens", 262, 248, 246, 238, 216),
    (43425, "Produits métalliques (hors machines et équipements)", "Biens", 365, 366, 381, 345, 317),
    (43430, "Produits métallurgiques", "Biens", 1428, 1394, 1295, 934, 990),
    (43435, "Produits pharmaceutiques", "Biens", 219, 215, 211, 208, 194),
    (43440, "Produits sylvicoles et services annexes", "Biens", 273, 289, 260, 211, 205),
    (43445, "Programmation, conseil IT / Services d'information", "Services", 79, 74, 78, 79, 75),
    (43400, "Services annexes à l'agriculture et à la chasse", "Services", 1727, 1717, 1544, 1267, 1208),
    (43455, "Services auxiliaires aux services financiers et assurances", "Services", 89, 83, 82, 78, 73),
    (43465, "Administration publique, défense, sécurité sociale", "Services", 96, 91, 96, 90, 88),
    (43470, "Architecture, ingénierie, contrôle et analyses techniques", "Services", 106, 103, 110, 110, 102),
    (43525, "Hébergement et restauration", "Services", 268, 299, 292, 276, 250),
    (43480, "Enseignement", "Services", 84, 73, 80, 75, 66),
    (43485, "Poste et courrier", "Services", 116, 115, 128, 122, 112),
    (43490, "Publicité et études de marché", "Services", 130, 117, 120, 122, 113),
    (43495, "Recherche et développement scientifique", "Services", 90, 79, 87, 83, 78),
    (43500, "Réparation d'ordinateurs et de biens personnels", "Services", 190, 173, 172, 169, 158),
    (43450, "Réparation et installation de machines et équipements", "Services", 234, 216, 226, 222, 196),
    (43505, "Santé humaine", "Services", 91, 93, 90, 87, 82),
    (43390, "Services de soutien à la pêche", "Services", 688, 760, 757, 720, 693),
    (43510, "Télécommunications", "Services", 125, 124, 131, 140, 136),
    (43520, "Ménages employeurs / biens auto-produits", "Services", 8, 9, 7, 7, 6),
    (43530, "Services financiers (hors assurances)", "Services", 69, 61, 63, 61, 70),
    (43535, "Organisations associatives", "Services", 118, 107, 111, 108, 92),
    (43540, "Services immobiliers", "Services", 32, 29, 31, 29, 21),
    (43545, "Juridique, comptable, sièges sociaux, conseil de gestion", "Services", 72, 66, 68, 72, 67),
    (43550, "Services liés à l'emploi", "Services", 44, 45, 47, 45, 41),
    (43555, "Services sportifs, récréatifs et de loisirs", "Services", 213, 211, 224, 210, 191),
    (43320, "Services vétérinaires", "Services", 145, 132, 126, 123, 110),
    (43560, "Transport par eau", "Services", 2148, 1936, 1038, 748, 1247),
    (43565, "Transports aériens", "Services", 1333, 1312, 1152, 947, 914),
    (43570, "Transports terrestres et par conduites", "Services", 381, 352, 374, 343, 319),
    (43575, "Travaux d'impression et de reproduction", "Services", 252, 264, 266, 256, 210),
]

# Facteurs physiques (Valide générique)
# (id, libellé, attribut, unité ADEME, valeur kgCO2e/unité, incertitude %, unité d'activité)
PHYSIQUES = [
    (26729, "Acier ou fer blanc", "neuf", "kgCO2e/tonne", 2211, 10, "tonne"),
    (26730, "Acier ou fer blanc", "recyclé", "kgCO2e/tonne", 938, 10, "tonne"),
    (26731, "Aluminium", "neuf", "kgCO2e/tonne", 7803, 30, "tonne"),
    (26732, "Aluminium", "recyclé", "kgCO2e/tonne", 562, 30, "tonne"),
    (26733, "Cuivre", "neuf", "kgCO2e/tonne", 1445, 50, "tonne"),
    (26734, "Cuivre", "recyclé", "kgCO2e/tonne", 1304, 50, "tonne"),
    (20719, "Béton", "C25/30 CEM II", "kgCO2e/tonne", 88, 20, "tonne"),
    (20722, "Béton armé", "", "kgCO2e/tonne", 155, 20, "tonne"),
    (20723, "Ciment Portland", "", "kgCO2e/tonne", 866, 20, "tonne"),
    (20834, "Plastique PVC", "neuf", "kgCO2e/tonne", 1870, 20, "tonne"),
    (26739, "Pâte à papier", "neuf", "kgCO2e/tonne", 297, 20, "tonne"),
    (27002, "Ordinateur portable", "", "kgCO2e/unité", 156, 50, "unité"),
    (25774, "Gazole B30", "", "kgCO2e/litre", 2.64, 10, "litre"),
    (15312, "Gaz naturel", "", "kgCO2e/kWh PCS", 0.213, 5, "kWh PCS"),
    (43642, "Electricité France continentale", "2024 - mix moyen", "kgCO2e/kWh", 0.0519, 10, "kWh"),
    (43273, "Electricité France continentale", "2023 - mix moyen", "kgCO2e/kWh", 0.058, 10, "kWh"),
    (43643, "Fret routier articulé 34-40 t", "Diesel B7", "kgCO2e/t.km", 0.0875, 70, "t.km"),
    (43669, "Fret aérien cargo >100 t", "1000-2000 km, sans traînées", "kgCO2e/t.km", 1.58, 10, "t.km"),
]


def main():
    # 1) Facteurs monétaires (version courante 2023)
    with open(os.path.join(OUT, "facteurs_monetaires.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id_facteur", "id_ademe", "categorie_naf", "type_achat", "unite",
                    "fe_kgco2e_par_keur", "incertitude_pct", "annee_ref_euro", "source"])
        for i, r in enumerate(RATIOS, 1):
            w.writerow([f"M{i:03d}", r[0], r[1], r[2], "kgCO2e/k€ HT", r[7], 80, 2023, SOURCE])

    # 2) Historique des ratios (versionnage des facteurs : suivi R&D)
    with open(os.path.join(OUT, "historique_facteurs_monetaires.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id_facteur", "categorie_naf", "annee_ref_euro", "fe_kgco2e_par_keur"])
        for i, r in enumerate(RATIOS, 1):
            for annee, val in zip(range(2019, 2024), r[3:8]):
                w.writerow([f"M{i:03d}", r[1], annee, val])

    # 3) Facteurs physiques
    with open(os.path.join(OUT, "facteurs_physiques.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id_facteur", "id_ademe", "libelle", "attribut", "unite_ademe",
                    "fe_kgco2e_par_unite", "incertitude_pct", "unite_activite", "source"])
        for i, r in enumerate(PHYSIQUES, 1):
            w.writerow([f"P{i:03d}", *r[:6], r[6], SOURCE])

    print(len(RATIOS), "ratios monétaires |", len(RATIOS) * 5, "lignes d'historique |", len(PHYSIQUES), "facteurs physiques")


if __name__ == "__main__":
    main()
