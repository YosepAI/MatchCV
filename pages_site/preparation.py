"""Interview preparation: the likely questions of an analysis, with progress tracking."""
import streamlit as st

from comptes import lister_analyses, mettre_a_jour_analyse
from resultats import afficher_questions
from style import GRIS, exiger_connexion

compte = exiger_connexion()
analyses = lister_analyses(compte["email"])

st.title("Let's prepare your interview")
st.html(f'<p style="color:{GRIS};margin-top:-.6rem">The questions a recruiter could ask you, and why.</p>')
if not analyses:
    st.html('<div class="message">Run an analysis first: your interview questions will appear here.</div>')
    if st.button("Start a new analysis", type="primary"):
        st.switch_page("pages_site/nouvelle_analyse.py")
    st.stop()

ids = [a["id"] for a in analyses]
ouverte = st.session_state.get("analyse_ouverte")
choix = st.selectbox("Job offer", ids, index=ids.index(ouverte) if ouverte in ids else 0,
                     format_func=lambda i: next(a["titre"] for a in analyses if a["id"] == i))
st.session_state["analyse_ouverte"] = choix
analyse = next(a for a in analyses if a["id"] == choix)

total = len(analyse["questions"])
avant = set(analyse.get("preparees", []))
st.progress(len(avant) / total if total else 0, text=f"{len(avant)} of {total} questions prepared")
preparees = afficher_questions(analyse["questions"], cle=choix, preparees=avant)
if preparees != avant:
    mettre_a_jour_analyse(compte["email"], {**analyse, "preparees": sorted(preparees)})
    st.rerun()
