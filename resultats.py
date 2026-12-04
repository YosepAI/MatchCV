"""Display of an analysis: score, strengths, gaps, ATS check, reorganised CV, interview questions."""
import html
from io import BytesIO

import streamlit as st

from reorganisation import TITRES, blocs, en_docx

from style import FORET, GRIS, OR, ORANGE, ROUGE, VERT, chiffre

STATUTS = {"satisfaite": "Match found", "partielle": "Partial match", "absente": "Not shown in your CV"}
TYPES = {"ecart": "Gap to address", "approfondissement": "Prove it"}


def couleur_score(score: int) -> str:
    return VERT if score >= 75 else ORANGE if score >= 50 else ROUGE


def resume_score(score: int) -> tuple[str, str]:
    if score >= 75:
        return "Strong match", "Your CV covers most of the requirements. Get ready to address the few weak points."
    if score >= 50:
        return "Partial match", "A good basis, with real gaps. The interview questions help you prepare your answers."
    return "Weak match", "Several requirements are not shown in your CV. Practise on the gaps, or target a closer offer."


def _exigence(e: dict) -> None:
    importance = "required" if e["importance"] == "obligatoire" else "nice to have"
    preuves = "".join(f'<div class="citation">« {p["citation"]} »<small>From your CV · {p["rubrique"]}</small></div>'
                      for p in e["preuves"])
    st.html(f'<div style="padding:.9rem 0;border-bottom:1px solid #DDE8E0">'
            f'<div style="display:flex;justify-content:space-between;gap:1rem;align-items:center">'
            f'<b style="color:{FORET}">{e["exigence"]}</b>'
            f'<span class="statut st-{e["statut"]}">{STATUTS[e["statut"]]}</span></div>'
            f'<div style="color:{GRIS};font-size:.8rem;margin:.15rem 0 .3rem">{importance}</div>'
            f'{preuves}<div style="font-size:.93rem">{e["explication"]}</div></div>')


def afficher_resultats(resultat: dict) -> None:
    score, exigences, bilan = resultat["score"], resultat["exigences"], resultat["bilan"]
    titre, phrase = resume_score(score)
    satisfaites = sum(e["statut"] == "satisfaite" for e in exigences)

    c1, c2, c3 = st.columns(3)
    with c1:
        chiffre(f"{score}<span style='font-size:1.2rem;color:{GRIS}'> / 100</span>", "Match score",
                couleur_score(score))
    with c2:
        chiffre(f"{satisfaites} / {len(exigences)}", "Requirements met")
    with c3:
        chiffre(f"{bilan['preuves'] - bilan['rejetees']}", "Quotes checked in your CV")
    st.html(f'<div class="message"><b>{titre}.</b> {phrase} '
            f'<span style="color:{GRIS}">This score is an indicator, not a hiring prediction.</span></div>')

    forts = [e for e in exigences if e["statut"] == "satisfaite"]
    ecarts = [e for e in exigences if e["statut"] != "satisfaite"]
    ordre = {"absente": 0, "partielle": 1}
    g, d = st.columns(2, gap="large")
    with g:
        st.subheader("Your strengths")
        for e in forts:
            _exigence(e)
    with d:
        st.subheader("Gaps and missing evidence")
        for e in sorted(ecarts, key=lambda e: (e["importance"] != "obligatoire", ordre[e["statut"]])):
            _exigence(e)
        st.caption("« Not shown in your CV » does not mean you lack the skill. "
                   "If you have it, add it to your CV with a concrete example.")


def afficher_questions(questions: list[dict], cle: str, preparees: set | None = None) -> set:
    """Interview questions with a filter. Returns the set of questions marked as prepared."""
    preparees = set(preparees or [])
    filtres = {"All": None, "Gaps to address": "ecart", "Prove it": "approfondissement"}
    filtre = st.radio("Show", list(filtres), horizontal=True,
                      key=f"filtre_{cle}", label_visibility="collapsed")
    for i, q in enumerate(questions):
        type_q = q.get("type", "approfondissement")
        if filtres[filtre] and type_q != filtres[filtre]:
            continue
        with st.container(border=True):
            st.html(f'<span class="badge badge-{type_q}">{TYPES.get(type_q, type_q)}</span>'
                    f'<span class="note">Linked to: {q["exigence"]}</span>')
            st.markdown(f"**{i + 1}. {q['question']}**")
            st.caption(f"Why a recruiter may ask this: {q['pourquoi']}")
            if st.checkbox("Mark as prepared", value=i in preparees, key=f"prep_{cle}_{i}"):
                preparees.add(i)
            else:
                preparees.discard(i)
    return preparees


GRAVITES = {"bloquant": ("Blocking", "absente"), "important": ("Important", "partielle"),
            "conseil": ("Tip", "satisfaite")}


def choisir_analyse(compte: dict, vide: str) -> dict:
    """Shared by the app pages: picks one of the saved analyses (or stops the page if none)."""
    from comptes import lister_analyses
    analyses = lister_analyses(compte["email"])
    if not analyses:
        st.html(f'<div class="message">{vide}</div>')
        if st.button("Start a new analysis", type="primary"):
            st.switch_page("pages_site/nouvelle_analyse.py")
        st.stop()
    ids = [a["id"] for a in analyses]
    ouverte = st.session_state.get("analyse_ouverte")
    choix = st.selectbox("Job offer", ids, index=ids.index(ouverte) if ouverte in ids else 0,
                         format_func=lambda i: next(a["titre"] for a in analyses if a["id"] == i))
    st.session_state["analyse_ouverte"] = choix
    return next(a for a in analyses if a["id"] == choix)


def boutons_suite(analyse: dict) -> None:
    """After the results: the next steps, each in its own section."""
    st.session_state["analyse_ouverte"] = analyse["id"]
    c1, c2, c3 = st.columns(3)
    if c1.button("How an ATS reads my CV →", use_container_width=True, key="vers_ats"):
        st.switch_page("pages_site/ats.py")
    if c2.button("Get my reorganised CV →", use_container_width=True, key="vers_cv"):
        st.switch_page("pages_site/cv_reorganise.py")
    if c3.button("Prepare my interview →", type="primary", use_container_width=True, key="vers_prep"):
        st.switch_page("pages_site/preparation.py")


ANCIENNE = ("This analysis was made before this section existed. "
            "Run a new analysis with the same CV and job offer to see it.")


def afficher_ats(resultat: dict) -> None:
    """How an ATS reads the CV: the obstacles found."""
    if "ats" not in resultat:
        st.html(f'<div class="message">{ANCIENNE}</div>')
        return
    problemes = resultat["ats"]
    if not problemes:
        st.html('<div class="message">No obstacle found: your CV is easy for an ATS to read.</div>')
        return
    nb = {g: sum(p["gravite"] == g for p in problemes) for g in GRAVITES}
    c1, c2, c3 = st.columns(3)
    with c1:
        chiffre(str(nb["bloquant"]), "Blocking", ROUGE)
    with c2:
        chiffre(str(nb["important"]), "Important", ORANGE)
    with c3:
        chiffre(str(nb["conseil"]), "Tips", VERT)
    for p in problemes:
        libelle, classe = GRAVITES[p["gravite"]]
        st.html(f'<div style="padding:.8rem 0;border-bottom:1px solid #DDE8E0">'
                f'<div style="display:flex;justify-content:space-between;gap:1rem;align-items:center">'
                f'<b style="color:{FORET}">{p["titre"]}</b>'
                f'<span class="statut st-{classe}">{libelle}</span></div>'
                f'<div style="font-size:.93rem;margin:.3rem 0">{p["detail"]}</div>'
                f'<div style="font-size:.93rem;color:{GRIS}">→ {p["conseil"]}</div></div>')


def afficher_cv_reorganise(resultat: dict) -> None:
    """The CV reorganised for the offer, to read and to download."""
    cv, langue = resultat.get("cv_reorganise"), resultat.get("langue", "en")
    if not cv:
        st.html(f'<div class="message">{ANCIENNE}</div>')
        return
    fichier = BytesIO()
    en_docx(cv, langue, fichier)
    st.download_button("Download my reorganised CV (Word)", fichier.getvalue(),
                       file_name="cv_reorganised.docx", type="primary",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                       key=f"docx_{resultat.get('id', 'demo')}")
    g, d = st.columns([2.2, 1], gap="large")
    with g:
        st.html(feuille(cv, langue))
    with d:
        afficher_changements(cv)


def feuille(cv: dict, langue: str) -> str:
    """The reorganised CV drawn as a sheet of paper."""
    e = html.escape
    contact = "Email | Phone | City" if langue == "en" else "Email | Téléphone | Ville"
    corps = ""
    for titre, lignes in blocs(cv, langue):
        corps += f'<h5>{e(titre)}</h5>'
        puces = ""
        for l in lignes:
            if l.startswith("- "):
                puces += f"<li>{e(l[2:])}</li>"
            else:
                if puces:
                    corps += f"<ul>{puces}</ul>"
                    puces = ""
                classe = "" if titre == TITRES[langue]["profil"] else ' class="ligne-forte"'
                corps += f"<p{classe}>{e(l)}</p>" if l else ""
        if puces:
            corps += f"<ul>{puces}</ul>"
    return (f'<div class="feuille"><div class="nom">[{"NAME" if langue == "en" else "NOM"}]</div><div class="poste">{e(cv["titre"])}</div>'
            f'<div class="contact">[{contact}]</div>{corps}</div>')


def afficher_changements(cv: dict) -> None:
    """« What changed » box, next to the sheet."""
    c = cv.get("changements")
    if not c:
        return
    points = []
    if c["competences_cles"]:
        n = c["competences_cles"]
        points.append(f"<b>{n}</b> skill{'s' if n > 1 else ''} that match{'' if n > 1 else 'es'} the offer moved into a "
                      "<b>Key skills</b> section at the top")
    if c["certifications_remontees"]:
        points.append("Your <b>certifications</b> that matter for this job moved up, right under Key skills")
    if c["experiences_reordonnees"]:
        points.append(f"In <b>{c['experiences_reordonnees']}</b> job(s), the missions that match the offer now come first")
    if c["projets_reordonnes"]:
        points.append("Your most relevant <b>projects</b> come first")
    points.append("Standard <b>section titles</b> and a <b>single column</b>, easy for an ATS to read")
    points.append("<b>Nothing added</b>: every line comes from your own CV")
    st.html('<div class="carte"><h4>What changed</h4><ul class="changements">'
            + "".join(f"<li>{p}</li>" for p in points) + "</ul></div>")
