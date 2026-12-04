"""Dashboard: welcome, quick access to a new analysis, latest results."""
from datetime import date, datetime

import streamlit as st

from comptes import lister_analyses
from resultats import couleur_score, resume_score
from style import FORET, GRIS, IVOIRE, OR, SAUGE, chiffre, etapes, exiger_connexion

compte = exiger_connexion()
analyses = lister_analyses(compte["email"])

st.title(f"Hello {compte['prenom']}.")
st.html(f'<p style="color:{GRIS};margin-top:-.6rem">Your next opportunity starts with better preparation.</p>')

g, d = st.columns([1.6, 1], gap="medium")
with g:
    st.html(f"""
    <div style="background:{FORET};color:{IVOIRE};border-radius:28px;padding:2.2rem;position:relative;overflow:hidden;min-height:210px">
      <div style="position:absolute;width:240px;height:240px;border-radius:55% 45% 40% 60%/50% 60% 40% 50%;
                  background:{SAUGE};opacity:.22;right:-60px;top:-60px"></div>
      <div style="position:absolute;width:80px;height:80px;border-radius:50%;background:{OR};right:40px;bottom:-20px"></div>
      <div style="position:relative;font-family:Bricolage Grotesque,sans-serif;font-size:2.1rem;font-weight:800;letter-spacing:-.04em;line-height:1.05;max-width:420px">
        Got a new job offer in mind?</div>
      <p style="position:relative;opacity:.85;margin-top:.7rem;max-width:400px">
        Add your CV and the offer you're interested in. It takes about a minute.</p>
    </div>""")
    if st.button("Analyse my CV", type="primary"):
        st.switch_page("pages_site/nouvelle_analyse.py")
with d:
    preparees = sum(len(a.get("preparees", [])) for a in analyses)
    chiffre(str(len(analyses)), "Analyses done")
    chiffre(str(analyses[0]["score"]) if analyses else "–", "Latest score")
    chiffre(str(preparees), "Questions prepared")

ASTUCES = [
    "Start each line of your experience with an action verb: designed, led, reduced, delivered.",
    "Numbers convince: write “reduced costs by 18 %” rather than “reduced costs”.",
    "Use the exact words of the job offer, as long as they are true for you.",
    "Keep your CV to one or two pages: recruiters read the top first.",
    "Prepare one short story for each key skill: the situation, what you did, the result.",
    "Before the interview, read the company's latest news: it makes great questions to ask.",
    "A clear file name helps: firstname-lastname-cv.pdf.",
    "Practise your answers out loud: it is the best way to sound natural.",
]

st.write("")
st.subheader("Your journey")
derniere = analyses[0] if analyses else None
total = len(derniere["questions"]) if derniere else 0
fait = len(derniere.get("preparees", [])) if derniere else 0
etats = ["fait" if derniere else "actuelle",
         "fait" if derniere and derniere.get("vu_ats") else "",
         "fait" if derniere and derniere.get("vu_cv") else "",
         "fait" if derniere and total and fait == total else ""]
if "actuelle" not in etats and "" in etats:
    etats[etats.index("")] = "actuelle"
etapes([
    ("Analyse", "Compare your CV with a job offer.", etats[0]),
    ("ATS check", "See how sorting software reads your CV.", etats[1]),
    ("Reorganised CV", "Download your CV, ordered for the offer.", etats[2]),
    ("Interview", f"{fait} of {total} questions prepared." if derniere else "Practise the likely questions.", etats[3]),
])
st.html(f'<div class="astuce"><small>TIP OF THE DAY</small><p>{ASTUCES[date.today().toordinal() % len(ASTUCES)]}</p></div>')

st.write("")
if not analyses:
    st.html('<div class="message">No analysis yet. Start with your first one, or look at a sample analysis first.</div>')
    if st.button("See a sample analysis"):
        st.switch_page("pages_site/exemple.py")
else:
    g, d = st.columns([1.6, 1], gap="medium")
    derniere = analyses[0]
    titre, phrase = resume_score(derniere["score"])
    with g:
        with st.container(border=True):
            st.caption("LATEST ANALYSIS")
            st.html(f'<div style="display:flex;gap:1.5rem;align-items:center">'
                    f'<div style="font-size:3.2rem;font-weight:900;color:{couleur_score(derniere["score"])}">'
                    f'{derniere["score"]}<span style="font-size:1rem;color:{GRIS}">/100</span></div>'
                    f'<div><b style="color:{FORET};font-size:1.2rem">{derniere["titre"]}</b>'
                    f'<div style="color:{GRIS}">{titre}. {phrase}</div></div></div>')
            b1, b2 = st.columns(2)
            if b1.button("See the results", use_container_width=True):
                st.session_state["analyse_ouverte"] = derniere["id"]
                st.switch_page("pages_site/mes_analyses.py")
            if b2.button("Prepare my interview", type="primary", use_container_width=True):
                st.session_state["analyse_ouverte"] = derniere["id"]
                st.switch_page("pages_site/preparation.py")
    with d:
        with st.container(border=True):
            st.markdown("**Recent analyses**")
            for a in analyses[:4]:
                date = datetime.fromisoformat(a["date"]).strftime("%d %b")
                st.html(f'<div style="display:flex;justify-content:space-between;padding:.45rem 0;'
                        f'gap:1rem;border-bottom:1px solid #DDE8E0"><span style="overflow-wrap:anywhere">{a["titre"]}<br>'
                        f'<small style="color:{GRIS}">{date}</small></span><b>{a["score"]}</b></div>')
