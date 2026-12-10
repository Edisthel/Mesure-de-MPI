from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Pauvreté multidimensionnelle", layout="wide")
COULEURS = {"Rural": "#F2A541", "Urbain": "#4FB3BF"}
SECTEURS = {"Santé": "#E5707E", "Éducation": "#8C9EFF", "Infrastructures de base": "#7BC67E"}


def style(fig, hauteur=500):
    fig.update_layout(template="plotly_dark", height=hauteur, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=30, b=10), legend_title_text="")
    return fig


@st.cache_data
def charger_national(source):
    brut = pd.read_csv(source)
    brut["Country"] = brut["Country"].replace({"Palestine, State ofa": "Palestine, State of"})
    morceaux = []
    for col, zone in [("Urban", "Urbain"), ("Rural", "Rural")]:
        m = brut[["ISO", "Country", f"MPI {col}", f"Headcount Ratio {col}", f"Intensity of Deprivation {col}"]].copy()
        m.columns = ["ISO", "Pays", "IPM", "Incidence (%)", "Intensité (%)"]
        m["Milieu"] = zone
        morceaux.append(m)
    d = pd.concat(morceaux, ignore_index=True)
    d["Zone"] = d["Pays"] + " (" + d["Milieu"].str.lower() + ")"
    return d


st.title("Où cibler la réduction de la pauvreté ?")
st.caption("Indice de pauvreté multidimensionnelle (IPM). Plus il est élevé, plus la situation est critique.")

fichier = Path(__file__).with_name("MPI_national.csv")
if not fichier.exists():
    fichier = st.sidebar.file_uploader("Fichier MPI_national.csv", type="csv")
    if fichier is None:
        st.info("Chargez MPI_national.csv dans la barre latérale pour commencer.")
        st.stop()
data = charger_national(fichier)

st.sidebar.header("Filtres")
pays = st.sidebar.multiselect("Pays (vide = tous)", sorted(data["Pays"].unique()))
milieux = st.sidebar.multiselect("Milieu", ["Rural", "Urbain"], default=["Rural", "Urbain"])
seuil = st.sidebar.slider("IPM minimal", 0.0, 0.7, 0.0, 0.01)
top = st.sidebar.slider("Nombre de zones classées", 5, 30, 15)

f = data[data["Milieu"].isin(milieux) & (data["IPM"] >= seuil)]
if pays:
    f = f[f["Pays"].isin(pays)]

onglet_vue, onglet_secteurs, onglet_data = st.tabs(["Zones critiques", "Priorités sectorielles", "Données"])

with onglet_vue:
    if f.empty:
        st.warning("Aucune zone ne correspond. Baissez l'IPM minimal ou ajoutez un milieu.")
    else:
        pire = f.loc[f["IPM"].idxmax()]
        k = st.columns(4)
        k[0].metric("Zones analysées", len(f))
        k[1].metric("IPM médian", f"{f['IPM'].median():.3f}")
        k[2].metric("Incidence médiane", f"{f['Incidence (%)'].median():.1f} %")
        k[3].metric("IPM le plus élevé", f"{pire['IPM']:.3f}")
        st.caption(f"Zone la plus critique : **{pire['Zone']}**. Médianes non pondérées par la population.")

        st.subheader("Les zones les plus critiques")
        t = f.nlargest(top, "IPM")
        fig = px.bar(t, x="IPM", y="Zone", color="Milieu", color_discrete_map=COULEURS,
                     hover_data=["Incidence (%)", "Intensité (%)"])
        fig.update_yaxes(categoryorder="total ascending", title="")
        st.plotly_chart(style(fig, max(380, 27 * len(t))), width="stretch")

        st.subheader("Étendue et sévérité de la pauvreté")
        fig = px.scatter(f, x="Incidence (%)", y="Intensité (%)", color="Milieu", size=f["IPM"] + 0.02,
                         color_discrete_map=COULEURS, hover_name="Zone", hover_data={"IPM": ":.3f"})
        fig.add_vline(x=data["Incidence (%)"].median(), line_dash="dot", line_color="#8899A6")
        fig.add_hline(y=data["Intensité (%)"].median(), line_dash="dot", line_color="#8899A6")
        st.plotly_chart(style(fig), width="stretch")
        st.caption("En haut à droite : beaucoup de personnes pauvres, avec de fortes privations. "
                   "Les pointillés sont les médianes de l'ensemble des zones.")

        st.subheader("Écart entre rural et urbain")
        base = data[data["Pays"].isin(f["Pays"])].pivot(index="Pays", columns="Milieu", values="IPM")
        base = base.assign(ecart=base["Rural"] - base["Urbain"]).nlargest(top, "ecart").sort_values("ecart")
        fig = go.Figure()
        for nom, ligne in base.iterrows():
            fig.add_scatter(x=[ligne["Urbain"], ligne["Rural"]], y=[nom, nom], mode="lines",
                            line_color="#566979", showlegend=False, hoverinfo="skip")
        for milieu, couleur in COULEURS.items():
            fig.add_scatter(x=base[milieu], y=base.index, mode="markers", name=milieu,
                            marker=dict(color=couleur, size=11))
        fig.update_xaxes(title="IPM")
        st.plotly_chart(style(fig, max(380, 27 * len(base))), width="stretch")
        st.caption("Ce graphique compare toujours les deux milieux des pays retenus.")

with onglet_secteurs:
    st.subheader("Quel secteur prioriser dans chaque région ?")
    st.write("Le fichier national ne permet pas de répondre. Importez un CSV régional avec les colonnes "
             "`Pays`, `Région`, `IPM`, `Santé`, `Éducation`, `Infrastructures de base`. "
             "Les trois secteurs sont leurs contributions à l'IPM, en % (total : 100). "
             "« Infrastructures de base » correspond à la dimension « niveau de vie » de l'IPM mondial.")
    envoi = st.file_uploader("CSV régional", type="csv")
    if envoi:
        r = pd.read_csv(envoi, sep=None, engine="python", encoding="utf-8-sig")
        requis = ["Pays", "Région", "IPM", *SECTEURS]
        manque = [c for c in requis if c not in r.columns]
        if manque:
            st.error("Colonnes manquantes : " + ", ".join(manque))
        else:
            r[requis[2:]] = r[requis[2:]].apply(pd.to_numeric, errors="coerce")
            valide = r[requis].notna().all(axis=1) & r[list(SECTEURS)].sum(axis=1).between(99, 101)
            if (~valide).any():
                st.warning(f"{(~valide).sum()} ligne(s) écartée(s) : valeur manquante ou total différent de 100.")
            r = r[valide]
            if pays:
                r = r[r["Pays"].isin(pays)]
            if r.empty:
                st.warning("Aucune région à afficher. Vérifiez le fichier et le filtre Pays.")
            else:
                r = r.assign(Zone=r["Région"].astype(str) + " (" + r["Pays"] + ")",
                             Priorité=r[list(SECTEURS)].idxmax(axis=1))
                r = r.sort_values("IPM", ascending=False)
                fig = px.bar(r.head(top), x=list(SECTEURS), y="Zone", color_discrete_map=SECTEURS)
                fig.update_yaxes(autorange="reversed", title="")
                fig.update_xaxes(title="Contribution à l'IPM (%)")
                st.plotly_chart(style(fig, max(380, 30 * min(top, len(r)))), width="stretch")
                st.dataframe(r[["Pays", "Région", "IPM", "Priorité", *SECTEURS]], hide_index=True)

with onglet_data:
    st.subheader("Données filtrées")
    vue = f[["ISO", "Pays", "Milieu", "IPM", "Incidence (%)", "Intensité (%)"]].sort_values("IPM", ascending=False)
    st.dataframe(vue, hide_index=True, width="stretch")
    st.download_button("Télécharger en CSV", vue.to_csv(index=False).encode("utf-8-sig"), "ipm_filtre.csv", "text/csv")
