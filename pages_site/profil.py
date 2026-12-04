"""My profile: first name, email, delete the account."""
import streamlit as st

from comptes import changer_prenom, supprimer_compte
from style import exiger_connexion

compte = exiger_connexion()
st.title("My profile")

with st.form("profil"):
    prenom = st.text_input("First name", value=compte["prenom"])
    st.text_input("Email", value=compte["email"], disabled=True)
    if st.form_submit_button("Save", type="primary"):
        changer_prenom(compte["email"], prenom)
        st.session_state["compte"] = {**compte, "prenom": prenom.strip()}
        st.success("Your profile has been updated.")

st.write("")
with st.expander("Delete my account"):
    st.write("This deletes your account and all your saved analyses. It cannot be undone.")
    if st.checkbox("I understand") and st.button("Delete my account"):
        supprimer_compte(compte["email"])
        st.session_state.clear()
        st.switch_page("pages_site/accueil.py")
