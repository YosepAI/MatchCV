"""MatchCV website (Streamlit): entry point.

Run with: streamlit run app.py
Public pages: home, sign up, log in, sample analysis.
App pages (after logging in): the 8 sections of the left sidebar.
"""
import streamlit as st

from style import NOM_SITE, appliquer_style

st.set_page_config(page_title=NOM_SITE, page_icon="🟢", layout="wide")
appliquer_style()

pages = st.navigation([
    # Public pages
    st.Page("pages_site/accueil.py", title="Home", default=True),
    st.Page("pages_site/inscription.py", title="Create an account"),
    st.Page("pages_site/connexion.py", title="Log in"),
    st.Page("pages_site/exemple.py", title="Sample analysis"),
    # App pages (login required)
    st.Page("pages_site/tableau_de_bord.py", title="Dashboard"),
    st.Page("pages_site/nouvelle_analyse.py", title="New analysis"),
    st.Page("pages_site/mes_analyses.py", title="My analyses"),
    st.Page("pages_site/ats.py", title="ATS check"),
    st.Page("pages_site/cv_reorganise.py", title="Reorganised CV"),
    st.Page("pages_site/preparation.py", title="Interview preparation"),
    st.Page("pages_site/profil.py", title="My profile"),
    st.Page("pages_site/parametres.py", title="Settings"),
], position="hidden")  # the menu is drawn by style.barre_laterale()
pages.run()
