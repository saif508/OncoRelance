# OncoRelance

Réalisé par : **Saif Eddine Salmi** 

> **Et si une simple relance pouvait faire la différence ?**

Au 1ᵉʳ janvier 2027, **134 personnes sur 500** répondent aux critères de relance de ma simulation. Parmi elles, **8 sont classées en priorité élevée**. Le tableau de bord permet de retrouver leurs identifiants fictifs, de comprendre leur classement et d’exporter la sélection.

[Voir le tableau de bord](#tableau-de-bord) · [Comprendre le score](#calcul-du-score) · [Installer le projet](#installation) · [Consulter les limites](#limites)

## 🚀 Démonstration interactive

[![Accéder au Dashboard](https://img.shields.io/badge/Accéder_au_Dashboard-6345EC?style=for-the-badge&logo=plotly&logoColor=white)](https://saif508.github.io/OncoRelance/)

Explorez les indicateurs de participation, filtrez les données
par ville et par type de dépistage et découvrez le système
de priorisation des relances.

Cette démonstration interactive repose sur 500 profils fictifs
et ne nécessite aucune installation.

## Pourquoi j’ai choisi ce sujet

La prévention du cancer est un sujet qui me tient particulièrement à cœur. À travers ce projet, j’ai voulu mettre ce que j’apprends en data au service d’une cause qui me semble essentielle. Parler du cancer reste parfois tabou. C’est justement pour cela que je voulais mettre en lumière l’importance du dépistage. Pour de nombreux cancers, un diagnostic précoce augmente les chances de guérison et peut permettre des traitements moins lourds.

Mes expériences dans le secteur médical m’ont familiarisé avec les indicateurs de campagne. Ce qui m’intéresse ici, c’est la décision qui vient après la lecture des chiffres. Deux personnes peuvent avoir reçu une invitation il y a plusieurs mois. Si l’une a déjà été relancée quatre fois et l’autre jamais, faut-il leur accorder la même priorité ?

C’est cette question qui m’a conduit à créer **OncoRelance**. J’ai choisi de prendre en compte à la fois le temps écoulé depuis le dernier contact et le nombre de relances déjà effectuées. Je voulais pouvoir expliquer chaque décision de classement, jusqu’à la première ligne du tableau.

Le projet porte sur deux parcours fictifs, le dépistage du cancer du sein et celui du cancer colorectal. **Aucune donnée de patient ni aucune donnée de mon entreprise n’a été utilisée.** L’application ne transmet aucun message.

## Tableau de bord

![OncoRelance en janvier 2027 — indicateurs, graphiques et liste de relance classée par score](docs/dashboard.png)

**Pour retrouver les huit personnes prioritaires**, laisser les filtres de dépistage et de ville sur leur valeur initiale, cliquer sur **Voir les priorités**, puis choisir **Élevée** dans le filtre de priorité. Le bouton **Exporter en CSV** télécharge les huit lignes dans l’ordre du classement.

Les filtres de ville et de dépistage actualisent toute la page. Le filtre de priorité agit sur les deux graphiques du plan de relance, la liste et l’export. Le taux de participation reste ainsi calculé sur l’ensemble des personnes invitées de la sélection géographique et du parcours choisis.

## Ce que montrent les données fictives

Sur les **500 personnes invitées**, 213 ont un dépistage enregistré, soit **42,6 %**. Parmi les 287 autres, 153 ont été contactées il y a moins de 30 jours. Il reste donc **134 personnes** à examiner pour une relance en janvier.

| Parcours | Personnes invitées | Dépistages enregistrés | Participation | À relancer |
|---|---:|---:|---:|---:|
| Sein | 250 | 129 | 51,6 % | 60 |
| Colorectal | 250 | 84 | 33,6 % | 74 |
| **Ensemble** | **500** | **213** | **42,6 %** | **134** |

### Les 7 questions métier explorées en SQL

Avant de construire mon algorithme de scoring et mon tableau de bord,
j’ai cherché à comprendre les comportements de participation et à
identifier les leviers de relance à travers sept questions métier.

| N° | Question métier | Principaux résultats |
|:--:|---|---|
| 1 | Quel est le taux de participation global aux campagnes de dépistage ? | 42,6 % de participation, soit 213 personnes sur 500. |
| 2 | Quel type de dépistage présente le meilleur taux de participation ? | 51,6 % pour le sein contre 33,6 % pour le colorectal. |
| 3 | Quelles sont les cinq villes présentant les taux de participation les plus faibles parmi celles comptant au moins 20 personnes invitées ? | Paris (27,69 %), Strasbourg (28,57 %), Lille (32,43 %), Lyon (36 %) et Marseille (36,07 %). |
| 4 | Quel canal de dernière invitation est associé au meilleur taux de participation ? | E-mail (50,31 %), SMS (44,54 %) et courrier (35,91 %). |
| 5 | Comment évolue le nombre d’invitations au fil des mois ? | 2 000 invitations en 2026, avec un pic en mars (179) et un minimum en avril (150). |
| 6 | Combien de personnes restent sans dépistage malgré au moins deux relances ? | 272 personnes, avec une moyenne de 6,37 relances. |
| 7 | Quelles sont les personnes sans dépistage dont le dernier contact est le plus ancien ? | Jusqu’à 289 jours sans contact pour la première personne du classement. |

Toutes les requêtes SQL sont disponibles dans le fichier
[Consulter les analyses SQL](sql/analyses.sql).

### Comment ces analyses ont guidé mes choix

Parmi ces sept analyses, trois ont particulièrement influencé
la conception du tableau de bord et la construction de mon
algorithme de priorisation.

- **Question 2 — Quel parcours présente le taux de participation le plus élevé ?** À nombre d’invités égal, l’écart atteint 18 points en faveur du parcours sein. J’ai donc intégré un graphique comparatif et un filtre par dépistage.
- **Question 4 — Que constate-t-on selon le canal de la dernière invitation ?** La participation observée atteint 50,31 % pour l’e-mail, 44,54 % pour le SMS et 35,91 % pour le courrier. Comme une personne peut avoir reçu plusieurs invitations, je ne retiens que la dernière pour éviter de la compter dans plusieurs canaux. Cette comparaison ne permet pas d’attribuer la participation au dernier message.
- **Question 6 — Combien de personnes ont déjà été relancées plusieurs fois ?** Parmi les 287 personnes sans dépistage enregistré, 272 ont cumulé au moins deux relances, avec une moyenne de 6,37 relances dans ce groupe. J’ai donc donné davantage de points aux personnes les moins sollicitées.

## Calcul du score

J’ai choisi un **score à règles explicites sur 100**. Il permet de justifier le rang d’une personne et de modifier les pondérations sans entraîner de modèle prédictif.

Le calcul utilise une date fixe, le **1ᵉʳ janvier 2027**, afin que le résultat reste reproductible. Le dernier contact correspond à la date la plus récente parmi les invitations et les relances.

Une personne ayant un dépistage enregistré ou ayant été contactée depuis moins de 30 jours obtient **0 point**. Pour les autres, le score additionne deux composantes.

| Critère | Barème |
|---|---|
| Jours depuis le dernier contact · 70 points maximum | 30 à 59 jours → 10 · 60 à 89 → 25 · 90 à 119 → 40 · 120 à 179 → 55 · 180 ou plus → 70 |
| Relances cumulées · 30 points maximum | Aucune → 30 · 1 à 2 → 20 · 3 à 5 → 10 · 6 ou plus → 0 |

**Pourquoi l’identifiant 97 apparaît-il avant le 187 ?**

| Identifiant fictif | Jours sans contact | Relances | Calcul | Score |
|---|---:|---:|---:|---:|
| 97 · Marseille | 192 | 0 | 70 + 30 | **100** |
| 187 · Strasbourg | 289 | 4 | 70 + 10 | **80** |

Avec un classement fondé uniquement sur l’ancienneté, le 187 serait premier. Les deux personnes dépassent 180 jours sans contact et reçoivent donc les mêmes 70 points. Le nombre de relances les départage. À score égal, le tableau privilégie le contact le plus ancien, puis l’identifiant le plus petit.

| Niveau | Score | Personnes | Score moyen |
|---|---:|---:|---:|
| Priorité élevée | 80 à 100 | 8 | 85,00 |
| Priorité moyenne | 50 à 79 | 37 | 58,65 |
| Priorité faible | 1 à 49 | 89 | 22,30 |
| Hors cible ce mois-ci | 0 | 366 | 0,00 |

## Données et modélisation

J’ai utilisé une IA pour générer le jeu de données fictif et m’assister dans le développement. Les 2 000 invitations couvrent les 12 mois de 2026 et 12 communes françaises. J’ai introduit des écarts de participation selon le parcours, la ville et le canal, ainsi que des historiques de relance variés. Les taux simulés ne sont pas des statistiques nationales.

![Schéma relationnel des tables personnes, campagnes et invitations](docs/schema.png)

[Voir le code DBML du schéma](docs/schema.dbml)

| Table | Lignes | Contenu et rôle |
|---|---:|---|
| `personnes` | 500 | Identifiant fictif, ville et code INSEE de la commune. |
| `campagnes` | 36 | Nom de la campagne, type de dépistage et date de début. |
| `invitations` | 2 000 | Personne et campagne concernées, date d’invitation, canal, nombre de relances, dernière relance et éventuelle date de dépistage. |
| `resultats_scoring` | 500 | Table créée par Python avec 16 colonnes, dont le département, la population communale, le score et le segment de priorité. |

Une campagne peut concerner plusieurs personnes et une personne peut recevoir des invitations à plusieurs campagnes. La table de liaison `invitations` représente cette relation plusieurs-à-plusieurs. Ses deux clés étrangères garantissent que la personne et la campagne existent. Une contrainte d’unicité empêche d’enregistrer deux fois le même couple personne-campagne.

### De MySQL au tableau de bord

1. **MySQL** regroupe les invitations dans la vue `vue_suivi_depistage`, à raison d’une ligne par personne et par type de dépistage. Dans cette simulation, chaque personne est associée à un seul parcours. La procédure `personnes_a_relancer` permet de tester un délai minimal de contact.
2. **Python et pandas** lisent la vue avec `read_sql`. La connexion SQLAlchemy est définie une seule fois dans [config.py](src/config.py).
3. **L’[API Découpage administratif](https://geo.api.gouv.fr/decoupage-administratif/communes)** fournit le département et la population de chaque commune. Seul le code INSEE est envoyé, une fois par commune distincte. Une jointure gauche conserve toutes les lignes. Ces informations contextualisent les territoires et ne modifient pas le score.
4. **Le [pipeline](src/pipeline.py)** calcule le score et le segment, puis écrit le résultat avec `to_sql(if_exists="replace", index=False)`. Chaque exécution remplace la table des résultats.
5. **Le [tableau de bord Dash](src/dashboard.py)** lit cette table au démarrage. Les callbacks mettent à jour les six indicateurs, les quatre graphiques Plotly, la liste et l’export CSV. Ouvrir la page ne relance ni l’API ni le scoring.

## Installation

### 1. Préparer l’environnement

Prérequis : Python avec `pip`, MySQL Server 8 ou supérieur, un client SQL et une connexion Internet pour l’enrichissement géographique. Le projet a été développé sous Windows avec Python 3.15.0. Le compte MySQL doit pouvoir créer la base, les tables, la vue et la procédure, puis remplacer la table de résultats.

Télécharger le dépôt avec **Code → Download ZIP**, le décompresser, puis ouvrir le dossier contenant `requirements.txt` dans VS Code. Dans le terminal PowerShell, exécuter les commandes suivantes depuis ce dossier.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Ces commandes utilisent directement Python dans l’environnement virtuel. Il est donc inutile d’activer l’environnement avec un script PowerShell. Si un fichier `.env` existe déjà, conserver sa configuration et ignorer la commande de copie.

### 2. Configurer MySQL

Compléter le fichier local `.env` avec ses propres identifiants. Exemple de configuration locale à adapter :

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=mon_utilisateur
DB_PASSWORD=mon_mot_de_passe
DB_NAME=oncorelance
```

Conserver `.env` et `.venv/` dans le fichier `.gitignore`. Seul le modèle `.env.example` doit être publié avec le code.

### 3. Créer et alimenter la base

Dans le client MySQL, ouvrir et exécuter les fichiers **dans cet ordre** sur une base de projet vide.

| Ordre | Fichier | Action |
|---|---|---|
| 1 | [sql/schema.sql](sql/schema.sql) | Crée la base, les trois tables et leurs contraintes. |
| 2 | [sql/data.sql](sql/data.sql) | Insère les données fictives. Exécuter une seule fois sur les tables vides. |
| 3 | [sql/vues.sql](sql/vues.sql) | Crée la vue et la procédure stockée. |

Le fichier [sql/analyses.sql](sql/analyses.sql) contient les analyses exploratoires. Son exécution est facultative pour lancer l’application.

Pour vérifier la procédure, exécuter dans le client SQL :

```sql
CALL oncorelance.personnes_a_relancer(30);
```

Résultat attendu : **74** pour le parcours colorectal et **60** pour le parcours sein.

### 4. Exécuter le pipeline puis lancer Dash

Dans PowerShell, à la racine du projet :

```powershell
.\.venv\Scripts\python.exe src/config.py
.\.venv\Scripts\python.exe src/pipeline.py
```

La première commande teste la connexion. La seconde prépare les résultats. Attendre la confirmation des **500 lignes et 16 colonnes**, puis lancer le tableau de bord :

```powershell
.\.venv\Scripts\python.exe src/dashboard.py
```

Ouvrir [http://127.0.0.1:8050](http://127.0.0.1:8050) et laisser le terminal ouvert. Pour arrêter le serveur, utiliser **Ctrl + C**. Après une modification des données ou du barème, relancer le pipeline puis redémarrer Dash.

## Limites

- **Portée des résultats.** Les tendances ont été introduites lors de la génération. Les comparaisons entre villes, parcours ou canaux décrivent cet exercice et ne peuvent pas être généralisées à la population française.
- **Information incomplète.** Une date absente indique qu’aucun examen n’est enregistré dans la simulation. Elle ne permet pas de conclure à un refus ou à une absence réelle de dépistage.
- **Historique simplifié.** Chaque personne suit un seul parcours et un examen éventuel est inscrit sur sa dernière invitation. Le canal associé à cette invitation ne suffit donc pas à établir l’effet causal d’une campagne.
- **Choix du barème.** Le seuil de 30 jours et les pondérations sont des hypothèses pédagogiques. Le score mesure une priorité de contact et ne constitue aucune évaluation du risque médical. Le projet ne démontre pas qu’une relance supplémentaire augmente la participation.
