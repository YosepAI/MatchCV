"""Log in."""
import streamlit as st

from comptes import se_connecter
from style import entete_public

if st.session_state.get("compte"):
    st.switch_page("pages_site/tableau_de_bord.py")

entete_public()
_, milieu, _ = st.columns([1, 1.1, 1])
with milieu:
    st.title("Welcome back")
    with st.form("connexion"):
        email = st.text_input("Email")
        mot_de_passe = st.text_input("Password", type="password")
        valider = st.form_submit_button("Log in", type="primary", use_container_width=True)
    if valider:
        try:
            st.session_state["compte"] = se_connecter(email, mot_de_passe)
        except ValueError as erreur:
            st.error(str(erreur))
        else:
            st.switch_page("pages_site/tableau_de_bord.py")
    st.page_link("pages_site/inscription.py", label="No account yet? Create one")
