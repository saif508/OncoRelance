# Question 1 : Quel est le taux de participation
# global au dépistage ?

SELECT
    COUNT(DISTINCT id_personne) AS total_personnes,

    COUNT(DISTINCT CASE
        WHEN date_depistage IS NOT NULL
        THEN id_personne
    END) AS personnes_depistees,

    ROUND(
        COUNT(DISTINCT CASE
            WHEN date_depistage IS NOT NULL
            THEN id_personne
        END) * 100.0
        / COUNT(DISTINCT id_personne),
    2) AS taux_participation

FROM oncorelance.invitations;

-- Question 2 : Quel type de dépistage présente
-- le meilleur taux de participation ?

SELECT
    c.type_depistage,

    COUNT(DISTINCT i.id_personne) AS total_personnes,

    COUNT(DISTINCT CASE
        WHEN i.date_depistage IS NOT NULL
        THEN i.id_personne
    END) AS personnes_depistees,

    ROUND(
        COUNT(DISTINCT CASE
            WHEN i.date_depistage IS NOT NULL
            THEN i.id_personne
        END) * 100.0
        / COUNT(DISTINCT i.id_personne),
    2) AS taux_participation

FROM oncorelance.invitations i

INNER JOIN oncorelance.campagnes c
    ON i.id_campagne = c.id_campagne

GROUP BY c.type_depistage

ORDER BY taux_participation DESC;

-- Question 3 : Quelles sont les 5 villes
-- présentant les taux de participation les plus faibles
-- parmi celles ayant au moins 20 personnes invitées ?

SELECT
    p.ville,

    COUNT(DISTINCT p.id_personne) AS total_personnes,

    COUNT(DISTINCT CASE
        WHEN i.date_depistage IS NOT NULL
        THEN p.id_personne
    END) AS personnes_depistees,

    ROUND(
        COUNT(DISTINCT CASE
            WHEN i.date_depistage IS NOT NULL
            THEN p.id_personne
        END) * 100.0
        / COUNT(DISTINCT p.id_personne),
    2) AS taux_participation

FROM oncorelance.personnes p

INNER JOIN oncorelance.invitations i
    ON p.id_personne = i.id_personne

GROUP BY p.code_commune, p.ville

HAVING COUNT(DISTINCT p.id_personne) >= 20

ORDER BY taux_participation ASC, p.ville ASC

LIMIT 5;

-- Question 4 : Quel canal de communication est associé
-- au meilleur taux de participation lors de la
-- dernière invitation de chaque personne ?

WITH dernieres_invitations AS (
    SELECT
        id_personne,
        canal,
        date_depistage,
        ROW_NUMBER() OVER (
            PARTITION BY id_personne
            ORDER BY date_invitation DESC, id_invitation DESC
        ) AS rang
    FROM oncorelance.invitations
)

SELECT
    canal,
    COUNT(*) AS total_personnes,
    COUNT(date_depistage) AS personnes_depistees,

    ROUND(
        COUNT(date_depistage) * 100.0 / COUNT(*),
        2
    ) AS taux_participation

FROM dernieres_invitations

WHERE rang = 1

GROUP BY canal

ORDER BY taux_participation DESC;

-- Question 5 : Comment évolue le nombre
-- d'invitations au fil des mois ?

SELECT
    DATE_FORMAT(date_invitation, '%Y-%m') AS mois,

    COUNT(*) AS nombre_invitations,

    COUNT(DISTINCT id_personne) AS personnes_invitees

FROM oncorelance.invitations

GROUP BY DATE_FORMAT(date_invitation, '%Y-%m')

ORDER BY mois ASC;

-- Question 6 : Combien de personnes restent
-- sans dépistage malgré au moins deux relances ?

WITH suivi_personnes AS (

    SELECT
        id_personne,

        SUM(nombre_relances) AS total_relances,

        MAX(date_depistage) AS dernier_depistage

    FROM oncorelance.invitations

    GROUP BY id_personne
)

SELECT
    COUNT(*) AS personnes_a_reexaminer,

    ROUND(
        AVG(total_relances), 2
    ) AS moyenne_relances

FROM suivi_personnes

WHERE dernier_depistage IS NULL
AND total_relances >= 2;

-- Question 7 : Quelles sont les 20 personnes
-- à examiner en priorité pour une relance ?

WITH historique AS (

    SELECT
        p.id_personne,
        p.ville,
        c.type_depistage,

        MAX(i.date_invitation) AS derniere_invitation,

        MAX(i.date_derniere_relance) AS derniere_relance,

        SUM(i.nombre_relances) AS total_relances,

        MAX(i.date_depistage) AS dernier_depistage,

        MAX(
            COALESCE(
                i.date_derniere_relance,
                i.date_invitation
            )
        ) AS dernier_contact

    FROM oncorelance.personnes p

    INNER JOIN oncorelance.invitations i
        ON p.id_personne = i.id_personne

    INNER JOIN oncorelance.campagnes c
        ON i.id_campagne = c.id_campagne

    GROUP BY
        p.id_personne,
        p.ville,
        c.type_depistage
)

SELECT
    id_personne,
    ville,
    type_depistage,
    derniere_invitation,
    derniere_relance,
    total_relances,
    dernier_contact,

    DATEDIFF(
        '2027-01-01',
        dernier_contact
    ) AS jours_sans_contact

FROM historique

WHERE dernier_depistage IS NULL

AND DATEDIFF(
    '2027-01-01',
    dernier_contact
) >= 30

ORDER BY jours_sans_contact DESC,
         total_relances ASC,
         id_personne ASC

LIMIT 20;

