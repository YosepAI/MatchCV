"""Settings: appearance, data, privacy & FAQ."""
import streamlit as st

from comptes import supprimer_analyses
from faq import afficher_faq
from style import exiger_connexion

compte = exiger_connexion()
st.title("Settings")

onglet_pref, onglet_donnees, onglet_faq = st.tabs(["Preferences", "My data", "Privacy & FAQ"])
with onglet_pref:
    st.radio("Theme", ["Light", "Dark (coming soon)"], index=0, disabled=True)
    st.radio("Language", ["English", "Français (coming soon)"], index=0, disabled=True)
with onglet_donnees:
    st.write("Your analyses are saved so you can find them again. You can delete them at any time.")
    if st.checkbox("I want to delete all my analyses") and st.button("Delete all my analyses"):
        supprimer_analyses(compte["email"])
        st.session_state.pop("derniere_analyse", None)
        st.success("All your analyses have been deleted.")
with onglet_faq:
    afficher_faq()
