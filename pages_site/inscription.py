"""Create an account."""
import streamlit as st

from comptes import creer_compte
from style import GRIS, entete_public

if st.session_state.get("compte"):
    st.switch_page("pages_site/tableau_de_bord.py")

entete_public()
_, milieu, _ = st.columns([1, 1.1, 1])
with milieu:
    st.title("Create your account")
    st.html(f'<p style="color:{GRIS}">Save your analyses and prepare your interviews, offer after offer.</p>')
    with st.form("inscription"):
        prenom = st.text_input("First name")
        email = st.text_input("Email")
        mot_de_passe = st.text_input("Password (at least 8 characters)", type="password")
        confirmation = st.text_input("Confirm your password", type="password")
        valider = st.form_submit_button("Create my account", type="primary", use_container_width=True)
    if valider:
        if mot_de_passe != confirmation:
            st.error("The two passwords are different.")
        else:
            try:
                st.session_state["compte"] = creer_compte(prenom, email, mot_de_passe)
            except ValueError as erreur:
                st.error(str(erreur))
            else:
                st.switch_page("pages_site/tableau_de_bord.py")
    st.page_link("pages_site/connexion.py", label="Already have an account? Log in")
