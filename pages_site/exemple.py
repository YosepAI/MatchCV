"""Sample analysis: fixed fictional CVs and job offer, chosen from a list (no upload)."""
import json
from pathlib import Path

import streamlit as st

from resultats import afficher_questions, afficher_resultats
from style import GRIS, entete_public, barre_laterale

DOSSIER = Path(__file__).parent.parent / "exemples"
EXEMPLES = json.loads((DOSSIER / "samples.json").read_text(encoding="utf-8"))

if st.session_state.get("compte"):
    barre_laterale(st.session_state["compte"])
else:
    entete_public()

st.html('<span class="statut st-partielle">Fictional example</span>')
st.title("Sample analysis")
st.html(f'<p style="color:{GRIS}">Choose a fictional candidate. Both apply to the same fictional job offer. '
        "Nothing to upload: the CVs and the offer below were written for this demonstration.</p>")

choix = st.radio("Candidate", [e["profil"] for e in EXEMPLES], horizontal=True)
exemple = next(e for e in EXEMPLES if e["profil"] == choix)

g, d = st.columns(2)
with g.expander("Read the sample CV"):
    st.text((DOSSIER / exemple["cv"]).read_text(encoding="utf-8"))
with d.expander("Read the sample job offer"):
    st.text((DOSSIER / exemple["offre"]).read_text(encoding="utf-8"))

if st.button("Run the sample analysis", type="primary"):
    st.session_state["exemple_lance"] = exemple["id"]

if st.session_state.get("exemple_lance") == exemple["id"]:
    st.divider()
    st.subheader(exemple["titre"])
    afficher_resultats(exemple)
    st.divider()
    st.subheader("Interview questions")
    afficher_questions(exemple["questions"], cle=f"exemple_{exemple['id']}")
    if not st.session_state.get("compte"):
        st.divider()
        if st.button("Create an account to analyse your own CV", type="primary"):
            st.switch_page("pages_site/inscription.py")
