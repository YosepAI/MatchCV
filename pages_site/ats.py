"""ATS check: how an applicant tracking system would read the CV, and what to fix."""
import streamlit as st

from comptes import mettre_a_jour_analyse

from resultats import afficher_ats, choisir_analyse
from style import GRIS, etapes, exiger_connexion

compte = exiger_connexion()

st.title("How an ATS reads your CV")
st.html(f'<p style="color:{GRIS};margin-top:-.6rem">Many companies sort applications with software called '
        "an ATS (Applicant Tracking System). It reads your CV, looks for the exact keywords of the offer, "
        "and can set your application aside before a recruiter sees it. Here is what a typical ATS would "
        "stumble on. Each ATS has its own rules: this is an estimate, not the verdict of a specific tool.</p>")
etapes([
    ("It reads your file", "Your CV is turned into plain text. Columns, tables and icons can scramble it.", ""),
    ("It looks for keywords", "It searches your CV for the exact words of the offer: tools, diplomas, certifications.", ""),
    ("It sorts the applications", "Missing keywords or unreadable sections can push your CV down the list.", ""),
])
st.subheader("What the ATS found in your CV")
analyse = choisir_analyse(compte, "Run an analysis first: the ATS check of your CV will appear here.")
if not analyse.get("vu_ats"):  # for the journey on the dashboard
    analyse = {**analyse, "vu_ats": True}
    mettre_a_jour_analyse(compte["email"], analyse)
afficher_ats(analyse)
st.write("")
st.subheader("An ATS-friendly CV, in short")
g, d = st.columns(2, gap="large")
g.html('<div class="carte"><h4>Do</h4><ul class="liste-ok">'
       "<li>One column, simple layout</li><li>Standard titles: Experience, Education, Skills</li>"
       "<li>The exact words of the offer, when they are true</li><li>Dates and job titles on each line</li>"
       "<li>A Word (.docx) or text-based PDF file</li></ul></div>")
d.html('<div class="carte"><h4>Avoid</h4><ul class="liste-non">'
       "<li>Tables, text boxes, two columns</li><li>Icons and pictures instead of words</li>"
       "<li>Creative section titles</li><li>Contact details only in the header or footer</li>"
       "<li>A scanned CV (an image, not text)</li></ul></div>")
st.write("")
if st.button("See my reorganised CV →", type="primary"):
    st.switch_page("pages_site/cv_reorganise.py")
