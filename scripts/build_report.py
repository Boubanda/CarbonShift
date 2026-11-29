"""
Génère les pages du rapport Power BI CarbonShift au format PBIR (projet .pbip).
Usage : python build_report.py <dossier CarbonShift.Report/definition>
"""
import json, os, sys, hashlib

DEF = sys.argv[1]
VIS_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
F = "fait_achats"


def uid(*parts):
    return hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:20]


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def measure(name, entity=F):
    return ({"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": name}}, f"{entity}.{name}", name)


def column(entity, name):
    return ({"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": name}}, f"{entity}.{name}", name)


def agg(entity, name, fn=0):
    lab = {0: "Sum", 1: "Avg"}[fn]
    return ({"Aggregation": {"Expression": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": name}}, "Function": fn}},
            f"{lab}({entity}.{name})", f"{lab} of {name}")


def proj(f, active=False):
    p = {"field": f[0], "queryRef": f[1], "nativeQueryRef": f[2]}
    if active:
        p["active"] = True
    return p


def container(page, name, x, y, w, h, z, visual, title=None):
    v = {"$schema": VIS_SCHEMA, "name": name,
         "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
         "visual": visual}
    if title:
        v["visual"].setdefault("visualContainerObjects", {})["title"] = [
            {"properties": {"show": lit("true"), "text": lit("'" + title.replace("'", "''") + "'")}}]
    return v


def chart(vtype, roles, sort_by=None):
    qs = {}
    for role, fields in roles.items():
        qs[role] = {"projections": [proj(f, active=(role in ("Category", "Rows"))) for f in fields]}
    vis = {"visualType": vtype, "query": {"queryState": qs}, "drillFilterOtherVisuals": True}
    if sort_by:
        vis["query"]["sortDefinition"] = {"sort": [{"field": sort_by[0], "direction": "Descending"}], "isDefaultSort": True}
    return vis


def card(m):
    return {"visualType": "card", "query": {"queryState": {"Values": {"projections": [proj(m)]}}}, "drillFilterOtherVisuals": True}


def slicer(c):
    return {"visualType": "slicer", "query": {"queryState": {"Values": {"projections": [proj(c, active=True)]}}},
            "drillFilterOtherVisuals": True}


def textbox(text, size="22pt", sub=None):
    paras = [{"textRuns": [{"value": text, "textStyle": {"fontWeight": "bold", "fontSize": size}}]}]
    if sub:
        paras.append({"textRuns": [{"value": sub, "textStyle": {"fontSize": "11pt"}}]})
    return {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paras}}]}}


# ---------------- Définition des pages ----------------
M = {
    "mont": measure("Montant fiabilisé (€)"),
    "hyb": measure("Émissions hybrides (tCO2e)"),
    "mon": measure("Émissions monétaires (tCO2e)"),
    "int": measure("Intensité carbone (kgCO2e/k€)"),
    "unc": measure("Incertitude pondérée (%)"),
    "fia": measure("Taux de fiabilité des données"),
    "scen": measure("Émissions (scénario)"),
    "phyc": measure("Émissions physiques - périmètre couvert (tCO2e)"),
    "monc": measure("Émissions monétaires - périmètre couvert (tCO2e)"),
    "ecart": measure("Écart physique vs monétaire (%)"),
    "nb": measure("Nb lignes"),
    "nba": measure("Nb anomalies"),
    "pphy": measure("Part des achats en données physiques"),
    "vers": measure("Émissions monétaires - version facteurs (tCO2e)"),
    "ecv": measure("Écart vs facteurs 2023 (%)"),
}
CAT = column("dim_categories_achats", "categorie_achat")
GHG = column("dim_categories_achats", "categorie_ghg")
ENT = column("dim_entites", "entite")
MET = column("dim_entites", "metier")

PAGES = [
    ("9a72f8588d6ca23643c1", "1. Vue d'ensemble", [
        ("t", 30, 20, 1300, 90, textbox("CarbonShift : bilan carbone des achats 2025",
                                        sub="Groupe énergétique fictif · facteurs d'émission Base Carbone® ADEME V23.6 · méthode hybride (physique si disponible, sinon ratio monétaire)")),
        ("s", 1400, 20, 490, 90, slicer(MET), "Métier"),
        ("c1", 30, 130, 360, 150, card(M["mont"]), "Achats fiabilisés (€ HT)"),
        ("c2", 405, 130, 360, 150, card(M["hyb"]), "Émissions achats (tCO2e)"),
        ("c3", 780, 130, 360, 150, card(M["int"]), "Intensité carbone (kgCO2e/k€)"),
        ("c4", 1155, 130, 360, 150, card(M["unc"]), "Incertitude pondérée"),
        ("c5", 1530, 130, 360, 150, card(M["fia"]), "Fiabilité des données"),
        ("b1", 30, 300, 940, 760, chart("clusteredBarChart", {"Category": [CAT], "Y": [M["hyb"]]}, sort_by=M["hyb"]), "Émissions par catégorie d'achat (tCO2e)"),
        ("b2", 990, 300, 900, 370, chart("clusteredColumnChart", {"Category": [ENT], "Y": [M["hyb"]]}, sort_by=M["hyb"]), "Émissions par entité (tCO2e)"),
        ("b3", 990, 690, 900, 370, chart("donutChart", {"Category": [GHG], "Y": [M["hyb"]]}), "Répartition par catégorie GHG Protocol"),
    ]),
    ("p2scenarios0000000001", "2. Scénarios de méthode", [
        ("t", 30, 20, 1300, 90, textbox("Simulateur : le même périmètre, deux méthodes de calcul",
                                        sub="Le ratio monétaire (kgCO2e/k€) dépend du prix payé ; le facteur physique (kgCO2e/t) dépend de la quantité réelle. L'écart montre le risque de méthode.")),
        ("s", 1400, 20, 490, 140, slicer(column("Scénario méthode", "Méthode")), "Méthode de calcul"),
        ("c1", 30, 180, 450, 150, card(M["scen"]), "Émissions selon la méthode choisie (tCO2e)"),
        ("c2", 500, 180, 450, 150, card(M["mon"]), "100 % ratios monétaires (tCO2e)"),
        ("c3", 970, 180, 450, 150, card(M["hyb"]), "Hybride (tCO2e)"),
        ("c4", 1440, 180, 450, 150, card(M["ecart"]), "Écart physique vs monétaire"),
        ("b1", 30, 350, 1100, 710, chart("clusteredBarChart", {"Category": [CAT], "Y": [M["monc"], M["phyc"]]}, sort_by=M["phyc"]),
         "Achats avec quantités connues : monétaire vs physique (tCO2e)"),
        ("tb", 1150, 350, 740, 710, chart("tableEx", {"Values": [CAT, column("dim_categories_achats", "prix_unitaire_hyp_eur"), M["monc"], M["phyc"], M["ecart"]]}),
         "Détail par catégorie"),
    ]),
    ("p3qualite00000000001", "3. Qualité des données", [
        ("t", 30, 20, 1860, 90, textbox("Fiabilisation des données d'achats",
                                        sub="Contrôles automatiques dans Power Query : catégorie manquante, montant négatif (avoir), montant aberrant > 2 M€. Les lignes en anomalie sont exclues du bilan.")),
        ("c1", 30, 130, 450, 150, card(M["nb"]), "Lignes d'achats"),
        ("c2", 500, 130, 450, 150, card(M["nba"]), "Anomalies détectées"),
        ("c3", 970, 130, 450, 150, card(M["fia"]), "Taux de fiabilité"),
        ("c4", 1440, 130, 450, 150, card(M["pphy"]), "Part des achats en données physiques"),
        ("b1", 30, 300, 700, 380, chart("clusteredBarChart", {"Category": [column(F, "statut_qualite")], "Y": [M["nb"]]}, sort_by=M["nb"]), "Lignes par statut qualité"),
        ("s", 30, 700, 700, 360, slicer(column(F, "statut_qualite")), "Filtrer un statut"),
        ("tb", 750, 300, 1140, 760, chart("tableEx", {"Values": [column(F, "id_achat"), column(F, "date_commande"), ENT, CAT, column(F, "montant_eur_ht"), column(F, "statut_qualite")]}),
         "Registre des achats"),
    ]),
    ("p4versions0000000001", "4. Version des facteurs", [
        ("t", 30, 20, 1300, 90, textbox("Impact d'une mise à jour des facteurs d'émission",
                                        sub="Mêmes achats, ratios monétaires ADEME de l'année choisie (2019 à 2023). Illustre le suivi des facteurs de référence avec la R&D.")),
        ("s", 1400, 20, 490, 140, slicer(column("Version facteurs", "Année")), "Version des facteurs ADEME"),
        ("c1", 30, 180, 600, 150, card(M["vers"]), "Émissions monétaires avec la version choisie (tCO2e)"),
        ("c2", 650, 180, 600, 150, card(M["mon"]), "Référence : facteurs 2023 (tCO2e)"),
        ("c3", 1270, 180, 620, 150, card(M["ecv"]), "Écart vs facteurs 2023"),
        ("b1", 30, 350, 900, 710, chart("clusteredBarChart", {"Category": [CAT], "Y": [M["vers"]]}, sort_by=M["vers"]), "Émissions par catégorie selon la version (tCO2e)"),
        ("mx", 950, 350, 940, 710, chart("pivotTable", {"Rows": [column("historique_facteurs_monetaires", "categorie_naf")],
                                                       "Columns": [column("historique_facteurs_monetaires", "annee_ref_euro")],
                                                       "Values": [agg("historique_facteurs_monetaires", "fe_kgco2e_par_keur")]}),
         "Historique des ratios ADEME (kgCO2e/k€)"),
    ]),
]


def main():
    pages_dir = os.path.join(DEF, "pages")
    order = []
    written = []
    for pid, pname, visuals in PAGES:
        order.append(pid)
        pdir = os.path.join(pages_dir, pid)
        os.makedirs(os.path.join(pdir, "visuals"), exist_ok=True)
        with open(os.path.join(pdir, "page.json"), "w", encoding="utf-8") as f:
            json.dump({"$schema": PAGE_SCHEMA, "name": pid, "displayName": pname, "displayOption": "FitToPage",
                       "height": 1080, "width": 1920}, f, ensure_ascii=False, indent=2)
        for z, item in enumerate(visuals):
            key, x, y, w, h, vis = item[:6]
            title = item[6] if len(item) > 6 else None
            # le visuel existant de la page 1 est réutilisé pour éviter un dossier orphelin
            vid = "7216f222a0808d53eaed" if (pid == "9a72f8588d6ca23643c1" and key == "b1") else uid(pid, key)
            vdir = os.path.join(pdir, "visuals", vid)
            os.makedirs(vdir, exist_ok=True)
            with open(os.path.join(vdir, "visual.json"), "w", encoding="utf-8") as f:
                json.dump(container(pid, vid, x, y, w, h, z * 1000, vis, title), f, ensure_ascii=False, indent=2)
            written.append(vid)
    with open(os.path.join(pages_dir, "pages.json"), "w", encoding="utf-8") as f:
        json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
                   "pageOrder": order, "activePageName": order[0]}, f, ensure_ascii=False, indent=2)
    print(len(order), "pages,", len(written), "visuels")


if __name__ == "__main__":
    main()
