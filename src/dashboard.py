"""OncoRelance • Lecture seule de la table produite par pipeline.py."""

from flask import Response
from base64 import b64decode
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dcc, html
from sqlalchemy import text
from config import engine

app = Dash(
    __name__,
    title="OncoRelance | Janvier 2027",
    include_assets_files=False,
    update_title=None,
)
# Un seul chargement au démarrage. Relancer le dashboard après un nouveau pipeline.
with engine.connect() as connexion:
    donnees = pd.read_sql(
        text("""
        SELECT id_personne, ville, type_depistage, dernier_depistage,
               dernier_contact, jours_sans_contact, total_relances,
               score_priorite, segment_priorite
        FROM resultats_scoring
    """),
        connexion,
    )

priorites = {
    "Priorite elevee": "Élevée",
    "Priorite moyenne": "Moyenne",
    "Priorite faible": "Faible",
}
couleurs = ["#ec438e", "#864bfa", "#376afa"]
types = {"Sein": "Sein", "Colorectal": "Colorectal"}
villes = sorted(donnees.ville.unique())
inca = "https://www.cancer.fr/toute-l-information-sur-les-cancers/se-faire-depister/detecter-tot-pour-mieux-soigner"

# Ruban bicolore dessiné pour le bandeau, sans ressource graphique externe.
ruban = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 190">
<defs><linearGradient id="a" x2="0.8" y2="1"><stop stop-color="#ffe2ed"/><stop offset=".45" stop-color="#fc8ab8"/><stop offset="1" stop-color="#bf396e"/></linearGradient>
<linearGradient id="b" x2="0.25" y2="1"><stop stop-color="#6b85fa"/><stop offset=".55" stop-color="#957bff"/><stop offset="1" stop-color="#394bff"/></linearGradient></defs>
<path d="M47 48Q84 15 123 48Q108 -8 66 13Q53 19 47 48" fill="#9469ac"/>
<path d="M67 12C26 40 122 121 152 156L122 178C72 107 3 55 67 12" fill="url(#a)"/>
<path d="M101 12C148 43 47 121 15 156L45 178C94 108 168 52 101 12" fill="url(#b)"/>
</svg>"""
image = "data:image/svg+xml," + quote(ruban)


# Les icônes sont embarquées pour garder un seul fichier à installer.
def icone(trait, couleur):
    dessin = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{couleur}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{trait}"/></svg>'
    return html.Img(src="data:image/svg+xml," + quote(dessin), alt="")


# Le thème est indépendant de l’ancien dossier assets.
app.index_string = """<!DOCTYPE html>
<html lang="fr"><head>{%metas%}<title>{%title%}</title>{%css%}
<style>
*{box-sizing:border-box}
:root{--ink:#131a41;--muted:#606b8c;--violet:#6345ec;--edge:#e5e7f6}
body{margin:0;color:var(--ink);background:radial-gradient(ellipse at 87% 1%,#f9e9fa,transparent 34%),radial-gradient(ellipse at 5% 15%,#e6edff,transparent 35%),#f6f7fd;font:15px/1.48 "Segoe UI",Arial,sans-serif}
main{width:min(1450px,93%);margin:auto;padding-bottom:48px}
header,.ligne,.filtres,.marque,.date,nav,.heading,.cta,.carte>div{display:flex;align-items:center;gap:14px}
header,.ligne,.carte>div{justify-content:space-between}
header{height:82px}
.marque,nav a,.cta{text-decoration:none;color:inherit}
.marque{gap:7px;font-size:26px;letter-spacing:-1.35px}
.marque img{width:37px}.marque span,h1 span{background:linear-gradient(100deg,#365af5,#9041e4 63%,#dd3a97);background-clip:text;color:transparent}
nav{gap:32px;color:#44496a;font-size:14px;font-weight:600}
nav a:hover,nav a:focus-visible{color:var(--violet);text-decoration:underline;text-underline-offset:7px}
.date{font-weight:600;font-size:14px;gap:9px;color:#393974}.date img,.cta img,#reset img{width:19px}
.hero{background:radial-gradient(ellipse at 63% 110%,#462799,transparent 56%),linear-gradient(120deg,#0b0c31,#191754 54%,#12114b);border-radius:29px;position:relative;overflow:hidden;color:white;box-shadow:0 16px 36px #30218d21;isolation:isolate}
.art{position:absolute;height:100%;width:51%;right:0;top:0;object-fit:fill;mask-image:linear-gradient(90deg,transparent,#000 27%);z-index:-1}
.intro{width:61%;padding:clamp(28px,2.7vw,44px) 0 clamp(28px,2.7vw,44px) 4%}
small{display:flex;align-items:center;color:#d4cbff;font-size:11px;text-transform:uppercase;letter-spacing:2.1px;font-weight:700;gap:10px}
small:before{content:"";width:31px;height:3px;border-radius:4px;background:linear-gradient(90deg,#6dabff,#f27abd)}
h1,h2,h3,p{margin:0}
h1{font-size:clamp(32px,3.15vw,50px);margin:14px 0 17px;line-height:1.07;letter-spacing:-.043em;text-wrap:balance}
h1 span{background-image:linear-gradient(95deg,#9ebaff,#d2acff,#ff92cc)}
.intro p{color:#e0e2ff;max-width:680px;font-size:clamp(15px,1.1vw,17px);line-height:1.56}
.intro strong{font-size:clamp(16px,1.22vw,19px);display:block;margin:10px 0 20px;letter-spacing:-.2px}
.cta{width:fit-content;font-weight:700;font-size:14px;background:white;color:#211956;padding:11px 20px;border-radius:30px}
.cta:hover{background:#ffdeef}
.ligne{margin:30px 0 18px;scroll-margin-top:20px}
h2{font-size:clamp(24px,2vw,30px);letter-spacing:-1.1px;line-height:1.25}
.mention{font-size:12px;padding:5px 10px;background:#eeeaff;color:#5843a8;border-radius:8px;font-weight:600}
.filtres{gap:10px}.filtres>div:first-child{width:218px}.filtres>div:nth-child(2){width:180px}
.filtres>div>label{position:absolute;clip-path:inset(100%);height:1px;width:1px;overflow:hidden}
.ligne>div:not(.heading):not(.filtres):last-child{width:225px}
label{display:block;color:#465577;font-size:13px;font-weight:600;margin-bottom:5px}
button{font:inherit;cursor:pointer}
.dash-dropdown{border-radius:12px!important;border-color:#dbdff2!important;min-height:42px;font-size:14px!important}
#reset,#export{background:#fff;border:1px solid #dbdff2;color:white;border-radius:12px;padding:10px 17px;font-weight:600;font-size:14px}
#reset{display:grid;place-items:center;width:42px;height:42px;padding:0}
#export{background:linear-gradient(125deg,#435def,#773be8);border:none}
#reset:hover{background:#e8e4ff}#export:hover{filter:brightness(.9)}#export:disabled{opacity:.5;cursor:default}
.kpis,.grille{display:grid;gap:16px;margin-bottom:18px}
.kpis{grid-template-columns:repeat(6,1fr);gap:13px}
.carte,.panel{background:white;border:1px solid var(--edge);border-radius:20px;box-shadow:0 6px 21px #24306607;min-width:0}
.carte{padding:16px 9%;display:flex;flex-direction:column;justify-content:space-between;gap:6px}
.carte>div{gap:3px}
.carte img{width:32px;padding:6px;border-radius:10px;background:#eaf1ff}
.carte span{color:#525f82;font-size:14px;font-weight:600;line-height:1.2}
.carte strong{font-size:clamp(30px,2.5vw,39px);line-height:1.2;letter-spacing:-1.4px}
.carte:nth-child(4){background:linear-gradient(115deg,#344ff2,#783aef);color:white;box-shadow:0 5px 16px #563cd933;border-color:transparent}
.carte:nth-child(4) span{color:white}.carte:nth-child(4) img{background:#ffffff33}
.carte:nth-child(5) strong{color:#d62977}.carte:nth-child(5) img{background:#ffebf5}
.carte:nth-child(6) strong{color:#7643de}.carte:nth-child(6) img,.carte:nth-child(2) img{background:#f1ebff}
.grille{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.panel{padding:24px}
h3{font-size:19px;letter-spacing:-.55px;margin-bottom:10px}
.ligne p,details,.tableau p{font-size:14px;color:#525c78;margin-top:8px}
.tableau .ligne{margin:0 0 16px}.tableau h3{margin:0}
#plan,#liste-cibles{scroll-margin-top:20px}
.scroll{overflow:auto;max-height:465px}
table{width:100%;border-collapse:collapse;white-space:nowrap;text-align:left;font-size:14px}
th,td{padding:14px;border-bottom:1px solid #edeefa}
th{position:sticky;top:0;background:#f1f3fe;font-size:13px;color:#475578}
td:nth-last-child(2){font-weight:700}tr:hover{background:#f7f8ff}
.niveau{font-size:13px;font-weight:600;padding:5px 12px;border-radius:16px}
.n0{background:#ffedf3;color:#b11e53}.n1{background:#f0eafa;color:#70419e}.n2{background:#e9f1ff;color:#214db3}
details{margin:22px 4px}summary{cursor:pointer;font-weight:600}details p{margin:10px 0}
@media(max-width:1150px){.kpis{grid-template-columns:repeat(3,1fr)}.carte{padding:16px 22px}.art{width:52%;object-fit:cover;mask-image:linear-gradient(90deg,transparent 2%,black 40%)}.intro{width:60%}.intro p{font-size:14px}nav{gap:18px}}
@media(max-width:930px){#bilan{align-items:flex-start;flex-direction:column}nav{display:none}.art{width:49%;object-fit:contain;mask-image:radial-gradient(ellipse closest-side,black 65%,transparent 100%)}.intro{width:59%}}
@media(max-width:760px){.grille{grid-template-columns:1fr}.hero{border-radius:20px}.intro{width:100%;padding:24px}.art{object-fit:cover;position:relative;display:block;margin:0 auto -25px;width:100%;height:210px;object-fit:contain;mask-image:radial-gradient(ellipse 52% 56% at 50% 46%,black 64%,transparent 100%)}.ligne{align-items:stretch;flex-direction:column;gap:10px}.heading{flex-wrap:wrap;gap:8px}.ligne>div:last-child{width:100%!important}.filtres{display:grid;grid-template-columns:1fr 44px}.filtres>div{width:100%!important;grid-column:1}.filtres #reset{grid-column:2;grid-row:2}.kpis{grid-template-columns:1fr 1fr;gap:9px}.carte{padding:14px}.carte img{width:27px}.carte span{font-size:13px}.panel{padding:16px}header{height:68px}.marque{font-size:21px}.marque img{width:29px}.date{font-size:12px;gap:5px}h1{font-size:29px}}
.tableau .scroll{max-height:451px}.filtres{position:relative;z-index:5}

</style></head>
<body>{%app_entry%}<footer>{%config%}{%scripts%}{%renderer%}</footer></body></html>"""


def filtre(titre, identifiant, options, tous):
    choix = [{"label": tous, "value": "*"}] + [
        {"label": v, "value": k} for k, v in options.items()
    ]
    return html.Div(
        [
            html.Label(titre, htmlFor=identifiant),
            dcc.Dropdown(id=identifiant, options=choix, value="*", clearable=False),
        ]
    )


def graphique(titre, identifiant):
    return html.Section(
        [
            html.H3(titre),
            dcc.Graph(
                id=identifiant,
                responsive=True,
                config={"displayModeBar": False, "scrollZoom": False},
                style={"height": "260px"},
            ),
        ],
        className="panel",
    )


app.layout = html.Main(
    [
        html.Header(
            [
                html.A(
                    [
                        html.Img(src=image, alt=""),
                        html.B(["Onco", html.Span("Relance")]),
                    ],
                    className="marque",
                    href="#accueil",
                ),
                html.Nav(
                    [
                        html.A("Vue d’ensemble", href="#bilan"),
                        html.A("Plan de relance", href="#plan"),
                        html.A("Liste priorisée", href="#liste-cibles"),
                    ]
                ),
                html.Div(
                    [
                        icone(
                            "M4 5H20V21H4Z M8 3V7 M16 3V7 M4 10H20 M8 14H10 M14 14H16 M8 17H10",
                            "#5b45e5",
                        ),
                        "Janvier 2027",
                    ],
                    className="date",
                ),
            ],
            id="accueil",
        ),
        html.Section(
            [
                html.Img(src="/ruban.webp", alt="", className="art"),
                html.Div(
                    [
                        html.Small("Dépistage des cancers"),
                        html.H1(
                            [
                                "Le cancer avance ",
                                html.Span("en silence,"),
                                " sans douleur et sans signe visible.",
                            ]
                        ),
                        html.P(
                            "Le dépistage permet de le trouver avant qu'il ne soit trop tard, quand les traitements sont plus simples et les chances de guérison bien plus grandes. Pourtant, trop de personnes invitées ne font jamais leur examen."
                        ),
                        html.Strong(
                            "Et si une simple relance pouvait faire la différence ?"
                        ),
                        html.A(
                            [
                                "Voir les priorités",
                                icone("M12 4V20 M5 13L12 20L19 13", "#302271"),
                            ],
                            href="#plan",
                            className="cta",
                        ),
                    ],
                    className="intro",
                ),
            ],
            className="hero",
        ),
        html.Div(
            [
                html.Div(
                    [
                        html.H2("Vue d’ensemble"),
                        html.Span("Données fictives", className="mention"),
                    ],
                    className="heading",
                ),
                html.Div(
                    [
                        filtre("Dépistage", "type", types, "Tous les dépistages"),
                        filtre(
                            "Ville",
                            "ville",
                            {v: v for v in villes},
                            "Toutes les villes",
                        ),
                        html.Button(
                            icone("M4 10A8.3 8.3 0 1 1 5 17 M4 4V10H10", "#503ac9"),
                            id="reset",
                            title="Réinitialiser tous les filtres",
                            **{"aria-label": "Réinitialiser tous les filtres"},
                        ),
                    ],
                    className="filtres",
                ),
            ],
            className="ligne",
            id="bilan",
        ),
        html.Div(id="kpis", className="kpis"),
        html.Div(
            [
                graphique("Participation par dépistage", "participation"),
                graphique("Répartition des priorités", "repartition"),
            ],
            className="grille",
        ),
        html.Div(
            [
                html.Div(
                    [
                        html.H2("Plan de relance", id="plan"),
                        html.P(
                            "Le niveau de priorité filtre les deux graphiques ci-dessous, la liste et l’export."
                        ),
                    ]
                ),
                filtre(
                    "Niveau de priorité", "niveau", priorites, "Toutes les priorités"
                ),
            ],
            className="ligne",
        ),
        html.Div(
            [
                graphique("Relances par ville", "territoires"),
                graphique("Distribution des scores sur 100", "scores"),
            ],
            className="grille",
        ),
        html.Section(
            [
                html.Div(
                    [
                        html.H3(id="titre-liste"),
                        html.Button("Exporter en CSV", id="export"),
                        dcc.Download(id="csv"),
                    ],
                    className="ligne",
                ),
                html.Div(id="liste", className="scroll"),
            ],
            className="panel tableau",
            id="liste-cibles",
        ),
        html.Details(
            [
                html.Summary("Comment lire les chiffres et le score ?"),
                html.P(
                    "Situation au 1ᵉʳ janvier 2027. La participation correspond aux personnes ayant un dépistage enregistré parmi les personnes invitées de la sélection."
                ),
                html.P(
                    "Une personne entre dans la liste si aucun dépistage n’est enregistré et si son dernier contact remonte à au moins 30 jours. L’ancienneté apporte jusqu’à 70 points et un faible nombre de relances jusqu’à 30 points."
                ),
                html.P(
                    "Priorité élevée à partir de 80, moyenne de 50 à 79 et faible de 1 à 49. Le score de 0 exclut la personne de la liste. Ces règles fictives servent à organiser les relances et ne mesurent aucun risque médical."
                ),
                html.P(
                    [
                        "Certains cancers peuvent évoluer sans symptômes. Les possibilités de dépistage dépendent du type de cancer et de la situation de chaque personne. ",
                        html.A(
                            "En savoir plus auprès de l’Institut national du cancer",
                            href=inca,
                            target="_blank",
                        ),
                    ]
                ),
            ]
        ),
    ]
)


@app.callback(
    Output("type", "value"),
    Output("ville", "value"),
    Output("niveau", "value"),
    Input("reset", "n_clicks"),
    prevent_initial_call=True,
)
def reinitialiser(_):
    return "*", "*", "*"


def selection(depistage, ville, niveau):
    base = donnees
    if depistage != "*":
        base = base[base.type_depistage == depistage]
    if ville != "*":
        base = base[base.ville == ville]
    cible = base[base.score_priorite > 0]
    if niveau != "*":
        cible = cible[cible.segment_priorite == niveau]
    return base, cible.sort_values(
        ["score_priorite", "jours_sans_contact", "id_personne"],
        ascending=[False, False, True],
    )


illustrations = {
    "Personnes invitées": (
        "M14 8a4 4 0 1 1-8 0a4 4 0 1 1 8 0 M3 21v-2a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v2 M17 5a4 4 0 0 1 0 7 M19 15q3 1 3 6",
        "#3267ef",
    ),
    "Participation": (
        "M4 20L20 4 M9 6A3 3 0 1 1 3 6A3 3 0 1 1 9 6 M21 18A3 3 0 1 1 15 18A3 3 0 1 1 21 18",
        "#824ae3",
    ),
    "Dépistages réalisés": (
        "M21 12a9 9 0 1 1-18 0a9 9 0 1 1 18 0 M8 12l3 3 5-6",
        "#3b64df",
    ),
    "À relancer": ("M5 10a7 7 0 1 1 14 0q0 5 2 7H3q2-2 2-7 M10 20q2 3 4 0", "#ffffff"),
    "Priorité élevée": ("M4 13L12 5L20 13 M4 20L12 12L20 20", "#d32972"),
    "Priorité moyenne": ("M4 16L12 8L20 16", "#7544dc"),
}


def carte(titre, valeur):
    return html.Div(
        [
            html.Div([html.Span(titre), icone(*illustrations[titre])]),
            html.Strong(str(valeur)),
        ],
        className="carte",
    )


def figure():
    fig = go.Figure()
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        showlegend=False,
        margin=dict(l=8, r=22, t=18, b=12),
        font=dict(family="Arial", color="#536282", size=13),
    )
    fig.update_layout(barcornerradius=6)
    fig.update_xaxes(automargin=True, showgrid=False)
    fig.update_yaxes(automargin=True, gridcolor="#edf2f6", zeroline=False)
    return fig


def vide():
    fig = figure()
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.add_annotation(
        text="Aucune personne dans cette sélection",
        showarrow=False,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
    )
    return fig


# La table et l’export partagent les mêmes lignes, le même ordre et les mêmes libellés.
def lignes(cible):
    return pd.DataFrame(
        {
            "ID": cible.id_personne,
            "Ville": cible.ville,
            "Dépistage": cible.type_depistage,
            "Dernier contact": pd.to_datetime(cible.dernier_contact).dt.strftime(
                "%d/%m/%Y"
            ),
            "Jours sans contact": cible.jours_sans_contact,
            "Relances": cible.total_relances.astype(int),
            "Score / 100": cible.score_priorite,
            "Priorité": cible.segment_priorite.map(priorites),
        }
    )


def tableau(cible):
    if cible.empty:
        return html.P("Aucune personne à relancer avec ces filtres.")
    data = lignes(cible)
    corps = []
    for *champs, niveau in data.itertuples(index=False, name=None):
        badge = html.Span(
            niveau, className="niveau n" + str(list(priorites.values()).index(niveau))
        )
        corps.append(html.Tr([html.Td(x) for x in champs] + [html.Td(badge)]))
    return html.Table(
        [html.Thead(html.Tr([html.Th(x) for x in data.columns])), html.Tbody(corps)]
    )


@app.callback(
    Output("kpis", "children"),
    Output("participation", "figure"),
    Output("repartition", "figure"),
    Output("territoires", "figure"),
    Output("scores", "figure"),
    Output("titre-liste", "children"),
    Output("liste", "children"),
    Output("export", "disabled"),
    Input("type", "value"),
    Input("ville", "value"),
    Input("niveau", "value"),
)
def actualiser(depistage, ville, niveau):
    base, cible = selection(depistage, ville, niveau)
    n = len(base)
    realises = base.dernier_depistage.notna().sum()
    taux = f"{100*realises/n:.1f} %".replace(".", ",") if n else "—"
    nombres = base.segment_priorite.value_counts().reindex(
        list(priorites), fill_value=0
    )
    total = int(nombres.sum())
    kpis = [
        carte("Personnes invitées", n),
        carte("Participation", taux),
        carte("Dépistages réalisés", realises),
        carte("À relancer", total),
        carte("Priorité élevée", nombres.iloc[0]),
        carte("Priorité moyenne", nombres.iloc[1]),
    ]
    participation, donut, geo, scores = [vide() for _ in range(4)]
    if n:
        taux_par_type = (
            base.dernier_depistage.notna().groupby(base.type_depistage).mean() * 100
        )
        participation = figure()
        participation.add_bar(
            x=taux_par_type.index.tolist(),
            y=taux_par_type.tolist(),
            marker_color=[
                "#376afa" if t == "Colorectal" else "#ec438e"
                for t in taux_par_type.index
            ],
            width=0.42,
            text=[f"{t:.1f} %".replace(".", ",") for t in taux_par_type],
            textposition="outside",
            hovertemplate="%{x} · %{text}<extra></extra>",
        )
        participation.update_yaxes(
            range=[0, min(117, max(65, taux_par_type.max() + 16))],
            ticksuffix=" %",
            dtick=25,
        )
    if total:
        donut = figure()
        donut.add_pie(
            labels=[
                f"{label} · {int(nbr)}"
                for label, nbr in zip(priorites.values(), nombres)
            ],
            values=nombres.tolist(),
            hole=0.76,
            marker_line_width=3,
            marker_line_color="white",
            marker_colors=couleurs,
            sort=False,
            textinfo="none",
            showlegend=True,
            hovertemplate="%{label} · %{value} personnes<extra></extra>",
        )
        donut.update_layout(
            showlegend=True,
            legend=dict(orientation="h", y=-0.04, x=0.5, xanchor="center"),
        )
        donut.add_annotation(
            text=f"<b>{total}</b>",
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            font_size=30,
            showarrow=False,
        )
    if not cible.empty:
        comptes = cible.ville.value_counts().sort_values()
        geo = figure()
        geo.add_bar(
            y=comptes.index.tolist(),
            x=comptes.tolist(),
            orientation="h",
            marker_color="#5865f5",
            text=comptes.tolist(),
            textposition="outside",
            hovertemplate="%{y} · %{x}<extra></extra>",
            width=0.62,
        )
        geo.update_xaxes(visible=False, range=[0, comptes.max() * 1.23])
        geo.update_yaxes(showgrid=False, tickfont_size=12)
        scores = figure()
        bornes = [0, 19, 39, 49, 59, 69, 79, 89, 100]
        labels = [
            "1–19",
            "20–39",
            "40–49",
            "50–59",
            "60–69",
            "70–79",
            "80–89",
            "90–100",
        ]
        effectifs = pd.cut(
            cible.score_priorite, bins=bornes, labels=labels
        ).value_counts(sort=False)
        scores.add_bar(
            x=labels,
            y=effectifs.tolist(),
            marker_color=[couleurs[2]] * 3 + [couleurs[1]] * 3 + [couleurs[0]] * 2,
            text=effectifs.tolist(),
            textposition="outside",
            hovertemplate="Score %{x} · %{y}<extra></extra>",
        )
        scores.update_yaxes(
            range=[0, max(effectifs) * 1.25],
            tickformat="d",
            nticks=min(6, int(max(effectifs)) + 1),
        )
    return (
        kpis,
        participation,
        donut,
        geo,
        scores,
        f"Liste de relance ({len(cible)})",
        tableau(cible),
        cible.empty,
    )


@app.callback(
    Output("csv", "data"),
    Input("export", "n_clicks"),
    State("type", "value"),
    State("ville", "value"),
    State("niveau", "value"),
    prevent_initial_call=True,
)
def exporter(_, depistage, ville, niveau):
    _, cible = selection(depistage, ville, niveau)
    contenu = lignes(cible).to_csv(index=False, sep=";").encode("utf-8-sig")
    return dcc.send_bytes(contenu, "OncoRelance_janvier_2027.csv")


# Servir l’illustration localement. Aucune requête externe au démarrage.
@app.server.route("/ruban.webp")
def illustration():
    return Response(b64decode(RUBAN_WEBP), mimetype="image/webp")


# Image au format WebP, encodée en base64. Ne pas modifier.
RUBAN_WEBP = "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"

if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)
