# Importation des bibliothèques nécessaires

import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Chargement des identifiants depuis le fichier .env

racine = Path(__file__).resolve().parent.parent
load_dotenv(racine / ".env")

# Création de l'adresse de connexion à MySQL

url = URL.create(
    drivername="mysql+pymysql",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    database=os.environ["DB_NAME"]
)

# Création du moteur de connexion

engine = create_engine(url)

# Test de connexion à la base de données

if __name__ == "__main__":

    with engine.connect() as connexion:

        resultat = connexion.execute(
            text("SELECT DATABASE()")
        )

        print("Connexion à MySQL réussie !")
        print("Base de données :", resultat.scalar())