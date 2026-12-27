#Création de la base de données
CREATE DATABASE IF NOT EXISTS oncorelance
CHARACTER SET utf8mb4;

USE oncorelance;

-- Création de la table personnes
CREATE TABLE IF NOT EXISTS personnes (
    id_personne INT AUTO_INCREMENT PRIMARY KEY,
    ville VARCHAR(100) NOT NULL,
    code_commune VARCHAR(5) NOT NULL
);

-- Création de la table campagnes
CREATE TABLE IF NOT EXISTS campagnes (
    id_campagne INT AUTO_INCREMENT PRIMARY KEY,
    nom_campagne VARCHAR(150) NOT NULL,
    type_depistage VARCHAR(50) NOT NULL,
    date_debut DATE NOT NULL
);

-- Création de la table invitations
CREATE TABLE IF NOT EXISTS invitations (
    id_invitation INT AUTO_INCREMENT PRIMARY KEY,
    id_personne INT NOT NULL,
    id_campagne INT NOT NULL,
    date_invitation DATE NOT NULL,
    date_derniere_relance DATE,
    nombre_relances INT NOT NULL DEFAULT 0,
    date_depistage DATE,
    canal VARCHAR(50) NOT NULL,

    FOREIGN KEY (id_personne)
        REFERENCES personnes(id_personne),

    FOREIGN KEY (id_campagne)
        REFERENCES campagnes(id_campagne),

    UNIQUE (id_personne, id_campagne)
);

SHOW TABLES FROM oncorelance;