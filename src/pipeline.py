# Importation des bibliothèques nécessaires
import requests
import pandas as pd
from config import engine


# Étape 1 : récupération des données depuis MySQL

def charger_donnees(connexion):
    """Récupère les données de la vue SQL."""

    requete = """
        SELECT *
        FROM vue_suivi_depistage
        ORDER BY id_personne
    """

    df = pd.read_sql(requete, connexion)

    return df


# Exécution du pipeline

if __name__ == "__main__":

    df = charger_donnees(engine)

    print("Données récupérées avec succès !")

    print("\nNombre de lignes :", len(df))

    print("\nNombre de colonnes :", len(df.columns))

    print("\nAperçu des 5 premières lignes :")

    print(df.head())

    print("\nRépartition des statuts de dépistage :")

    print(df["statut_depistage"].value_counts())

    # Étape 2 : test de l'API géographique

def infos_commune(code_commune):

    url = f"https://geo.api.gouv.fr/communes/{code_commune}"

    reponse = requests.get(
        url,
        params={
            "fields": "nom,codeDepartement,population"
        },
        timeout=10
    )

    reponse.raise_for_status()

    return reponse.json()


# Étape 3 : enrichissement des données géographiques

def enrichir_donnees(df):

    # Création d'une liste vide
    infos_villes = []

    # Récupération des codes communes uniques
    codes_uniques = df["code_commune"].unique()

    # Un seul appel API par commune
    for code in codes_uniques:

        commune = infos_commune(code)

        infos_villes.append({
            "code_commune": code,
            "departement": commune["codeDepartement"],
            "population": commune["population"]
        })

    # Transformation de la liste en DataFrame
    villes = pd.DataFrame(infos_villes)

    # Fusion des données géographiques
    df_enrichi = df.merge(
        villes,
        on="code_commune",
        how="left",
        validate="many_to_one"
    )

    return df_enrichi


# Exécution de l'enrichissement géographique

if __name__ == "__main__":

    df_enrichi = enrichir_donnees(df)

    print("\nEnrichissement terminé !")

    print("Nombre de lignes :", len(df_enrichi))

    print("Nombre de colonnes :", len(df_enrichi.columns))

    print("Nombre de villes :", df_enrichi["ville"].nunique())

    print("\nInformations géographiques :")

    print(
        df_enrichi[
            ["ville", "departement", "population"]
        ].drop_duplicates()
    )

    print("\nValeurs manquantes :")

    print(
        df_enrichi[
            ["departement", "population"]
        ].isnull().sum()
    )

    # Étape 4 : algorithme de scoring marketing

# Nous avons choisi un scoring multicritère pour
# prioriser les relances selon l'ancienneté du dernier
# contact et limiter la pression marketing.

def calculer_score(ligne):

    score = 0

    # Exclusion des personnes déjà dépistées
    if ligne["statut_depistage"] == "Realise":
        return 0

    jours = ligne["jours_sans_contact"]
    relances = ligne["total_relances"]

    # Exclusion des personnes récemment contactées
    if jours < 30:
        return 0

    # Critère 1 : ancienneté du dernier contact
    if jours >= 180:
        score += 70
    elif jours >= 120:
        score += 55
    elif jours >= 90:
        score += 40
    elif jours >= 60:
        score += 25
    else:
        score += 10

    # Critère 2 : nombre de relances précédentes
    if relances == 0:
        score += 30
    elif relances <= 2:
        score += 20
    elif relances <= 5:
        score += 10

    return score


# Fonction de segmentation marketing

def segmenter_priorite(score):

    if score >= 80:
        return "Priorite elevee"

    elif score >= 50:
        return "Priorite moyenne"

    elif score > 0:
        return "Priorite faible"

    else:
        return "Hors cible"


# Application de l'algorithme

if __name__ == "__main__":

    df_enrichi["score_priorite"] = df_enrichi.apply(
        calculer_score, axis=1
    )

    df_enrichi["segment_priorite"] = (
        df_enrichi["score_priorite"].apply(segmenter_priorite)
    )

    print("\nCalcul des scores terminé !")

    print("\nRépartition des priorités :")

    print(
        df_enrichi["segment_priorite"].value_counts()
    )

    print("\nTop 10 des personnes prioritaires :")

    classement = df_enrichi.sort_values(
        by=["score_priorite", "jours_sans_contact"],
        ascending=[False, False]
    )

    print(
        classement[
            [
                "id_personne",
                "ville",
                "score_priorite",
                "segment_priorite"
            ]
        ].head(10).to_string(index=False)
    )

    # Étape 5 : enregistrement des résultats dans MySQL

def enregistrer_resultats(df, connexion):

    # Vérification des données avant enregistrement
    if df.empty:
        raise ValueError("Le tableau est vide.")

    if df["id_personne"].duplicated().any():
        raise ValueError("Des personnes apparaissent en double.")

    # Enregistrement dans une nouvelle table MySQL
    df.to_sql(
        name="resultats_scoring",
        con=connexion,
        if_exists="replace",
        index=False
    )

    print("\nEnregistrement MySQL réussi !")


# Exécution de l'enregistrement

if __name__ == "__main__":

    enregistrer_resultats(df_enrichi, engine)

    print("Table créée : resultats_scoring")

    print("Nombre de lignes :", len(df_enrichi))

    print("Nombre de colonnes :", len(df_enrichi.columns))

    print("\nRépartition finale des priorités :")

    print(
        df_enrichi["segment_priorite"].value_counts()
    )

    print("\nPipeline terminé avec succès !")