"""New analysis: upload the CV and the job offer, run the analysis, save it."""
import streamlit as st

from comptes import enregistrer_analyse
from pipeline import analyser, lire_fichier
from resultats import afficher_resultats, boutons_suite
from style import GRIS, exiger_connexion

compte = exiger_connexion()

st.title("New analysis")
st.html(f'<p style="color:{GRIS};margin-top:-.6rem">Add your CV and the job offer you\'re interested in.</p>')

g, d = st.columns(2, gap="large")
with g:
    st.markdown("**Your CV**")
    cv = st.file_uploader("Your CV (PDF or .txt)", type=["pdf", "txt"], label_visibility="collapsed")
with d:
    st.markdown("**The job offer**")
    onglet_fichier, onglet_texte = st.tabs(["Upload a file", "Paste the text"])
    with onglet_fichier:
        offre_fichier = st.file_uploader("The job offer (PDF or .txt)", type=["pdf", "txt"],
                                         label_visibility="collapsed")
    with onglet_texte:
        offre_texte = st.text_area("The job offer text", height=150, label_visibility="collapsed",
                                   placeholder="Paste the job offer here")

titre = st.text_input("Job title, to find this analysis later", placeholder="e.g. Data Analyst at Helios")
pret = cv is not None and (offre_fichier is not None or offre_texte.strip())
st.caption("Your personal details (name, contact details, age, nationality…) are removed "
           "on your computer before the analysis.")

if st.button("Analyse my CV", type="primary", disabled=not pret):
    try:
        texte_offre = lire_fichier(offre_fichier) if offre_fichier else offre_texte
        resultat = analyser(lire_fichier(cv), texte_offre)
    except Exception as erreur:
        print("Analysis error:", erreur)  # details in the terminal only
        st.error("Sorry, the analysis could not be completed. Please check your files and try again.")
    else:
        nom = titre.strip() or (offre_fichier.name.rsplit(".", 1)[0] if offre_fichier else "Job offer")
        st.session_state["derniere_analyse"] = enregistrer_analyse(compte["email"], {**resultat, "titre": nom})

analyse = st.session_state.get("derniere_analyse")
if analyse:
    st.divider()
    st.subheader(f"Here are the strengths of your application · {analyse['titre']}")
    afficher_resultats(analyse)
    st.divider()
    boutons_suite(analyse)
