"""Reorganised CV: the same content, ordered for the job offer and easy for an ATS to read."""
import streamlit as st

from comptes import mettre_a_jour_analyse

from resultats import afficher_cv_reorganise, choisir_analyse
from style import GRIS, exiger_connexion

compte = exiger_connexion()

st.title("Your CV, reorganised for this offer")
st.html(f'<p style="color:{GRIS};margin-top:-.6rem">Same content as your CV, nothing added: what matches '
        "the offer comes first, with standard section titles and a single-column layout. "
        "Fill in your name and contact details, then check every line before sending it.</p>")
analyse = choisir_analyse(compte, "Run an analysis first: your reorganised CV will appear here.")
if not analyse.get("vu_cv"):  # for the journey on the dashboard
    analyse = {**analyse, "vu_cv": True}
    mettre_a_jour_analyse(compte["email"], analyse)
afficher_cv_reorganise(analyse)
