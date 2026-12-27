USE oncorelance;

-- Création de la vue de suivi du dépistage
-- Préparation des données pour le pipeline Python

CREATE OR REPLACE VIEW oncorelance.vue_suivi_depistage AS

SELECT
    p.id_personne,
    p.ville,
    p.code_commune,
    c.type_depistage,

    COUNT(i.id_invitation) AS nombre_invitations,

    MAX(i.date_invitation) AS derniere_invitation,

    MAX(i.date_derniere_relance) AS derniere_relance,

    SUM(i.nombre_relances) AS total_relances,

    MAX(i.date_depistage) AS dernier_depistage,

    MAX(
        COALESCE(
            i.date_derniere_relance,
            i.date_invitation
        )
    ) AS dernier_contact,

    DATEDIFF(
        '2027-01-01',
        MAX(
            COALESCE(
                i.date_derniere_relance,
                i.date_invitation
            )
        )
    ) AS jours_sans_contact,

    CASE
        WHEN MAX(i.date_depistage) IS NOT NULL
            THEN 'Realise'
        ELSE 'Non realise'
    END AS statut_depistage

FROM oncorelance.personnes p

INNER JOIN oncorelance.invitations i
    ON p.id_personne = i.id_personne

INNER JOIN oncorelance.campagnes c
    ON i.id_campagne = c.id_campagne

GROUP BY
    p.id_personne,
    p.ville,
    p.code_commune,
    c.type_depistage;


SELECT
    statut_depistage,
    COUNT(*) AS nombre_personnes
FROM oncorelance.vue_suivi_depistage
GROUP BY statut_depistage;

-- Création d'une procédure stockée pour identifier
-- les personnes à relancer selon le délai choisi

CREATE PROCEDURE oncorelance.personnes_a_relancer(
    IN delai_jours INT
)

SELECT
    type_depistage,
    COUNT(*) AS nombre_personnes

FROM oncorelance.vue_suivi_depistage

WHERE dernier_depistage IS NULL
AND jours_sans_contact >= delai_jours

GROUP BY type_depistage

ORDER BY nombre_personnes DESC;

CALL oncorelance.personnes_a_relancer(30);