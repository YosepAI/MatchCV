"""My analyses: history of saved analyses, and their results."""
from datetime import datetime

import streamlit as st

from comptes import lister_analyses
from resultats import afficher_resultats, boutons_suite
from style import GRIS, exiger_connexion

compte = exiger_connexion()
analyses = lister_analyses(compte["email"])

st.title("My analyses")
if not analyses:
    st.html('<div class="message">You have no analysis yet.</div>')
    if st.button("Start a new analysis", type="primary"):
        st.switch_page("pages_site/nouvelle_analyse.py")
    st.stop()

libelles = {a["id"]: f'{a["titre"]} · {a["score"]}/100 · '
                     f'{datetime.fromisoformat(a["date"]).strftime("%d %b %Y, %H:%M")}' for a in analyses}
ids = list(libelles)
ouverte = st.session_state.get("analyse_ouverte")
choix = st.selectbox("Analysis", ids, index=ids.index(ouverte) if ouverte in ids else 0,
                     format_func=libelles.get)
st.session_state["analyse_ouverte"] = choix
analyse = next(a for a in analyses if a["id"] == choix)

st.html(f'<p style="color:{GRIS}">{len(analyses)} analysis(es) saved.</p>')
afficher_resultats(analyse)
st.divider()
boutons_suite(analyse)
