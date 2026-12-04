"""Analysis page: the full pipeline (same logic as main.py), with a nicer layout."""
import json
import tempfile
from pathlib import Path

import streamlit as st

from anonymisation import anonymiser
from baseline import calculer_score
from cache import avec_cache
from extraction import extraire_texte
from match import comparer
from organisation import organiser
from question import preparer_questions
from schema import verifier_cv
from style import GRIS, ORANGE, ROUGE, VERT, chiffre, pied_de_page
from verify import verifier

FICHIER_DEMO = Path(__file__).parent.parent / "exemples" / "demo.json"
SYMBOLES = {"satisfaite": "✅", "partielle": "🟠", "absente": "❌"}
TYPES = {"ecart": "Gap to address", "approfondissement": "Prove it"}
STATUTS = {"satisfaite": "match", "partielle": "partial", "absente": "missing"}


def lire_fichier(fichier_envoye) -> str:
    """Enregistre le fichier envoyé dans un fichier temporaire, puis en extrait le texte."""
    suffixe = Path(fichier_envoye.name).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffixe, delete=False) as tmp:
        tmp.write(fichier_envoye.getvalue())
        chemin = Path(tmp.name)
    try:
        return extraire_texte(chemin)
    finally:
        chemin.unlink()


def analyser(texte_cv: str, texte_offre: str) -> dict:
    """Le pipeline complet. Renvoie score, exigences, questions, bilan."""
    texte_cv = anonymiser(texte_cv)

    with st.status("Analysis in progress…", expanded=True) as etat:
        st.write("1/3 Claude is organising your CV…")
        cv_organise = avec_cache("organisation", texte_cv, lambda: organiser(texte_cv))
        cv_verifie = verifier_cv(cv_organise).model_dump()

        st.write("2/3 Claude is comparing your CV with the job offer…")
        entree = json.dumps(cv_verifie, ensure_ascii=False) + texte_offre
        exigences = avec_cache("match", entree, lambda: comparer(cv_verifie, texte_offre))
        exigences, bilan = verifier(exigences, cv_verifie)
        score = calculer_score(exigences)

        st.write("3/3 Claude is preparing your interview questions…")
        entree = json.dumps(exigences, ensure_ascii=False)
        questions = avec_cache("questions", entree, lambda: preparer_questions(exigences))
        etat.update(label="Analysis complete", state="complete", expanded=False)

    return {"score": score, "exigences": exigences, "questions": questions, "bilan": bilan}


def couleur_score(score: int) -> str:
    return VERT if score >= 75 else ORANGE if score >= 50 else ROUGE


def message_score(score: int) -> str:
    if score >= 75:
        return "Strong match with the job offer. Get ready to address the few weak points."
    if score >= 50:
        return "A good basis. The questions below help you cover the gaps."
    return "Several requirements are missing. Practise on the gaps, or target a closer job offer."


def afficher(resultat: dict) -> None:
    score, exigences = resultat["score"], resultat["exigences"]
    questions, bilan = resultat["questions"], resultat["bilan"]
    satisfaites = sum(e["statut"] == "satisfaite" for e in exigences)

    st.divider()
    if resultat.get("titre"):
        st.caption(resultat["titre"])
    c1, c2, c3 = st.columns(3)
    with c1:
        chiffre(f"{score}<span style='font-size:1.2rem;color:{GRIS}'> / 100</span>",
                "Match score", couleur_score(score))
    with c2:
        chiffre(f"{satisfaites} / {len(exigences)}", "Requirements met")
    with c3:
        chiffre(f"{bilan['fidelite']} %", f"AI faithfulness ({bilan['rejetees']} rejected quote(s))")
    st.write("")
    st.html(f'<div class="message">{message_score(score)}</div>')

    onglet_preuves, onglet_questions = st.tabs(["Evidence", "Interview questions"])

    with onglet_preuves:
        st.caption("Every quote below was found word for word in your CV.")
        ordre = {"absente": 0, "partielle": 1, "satisfaite": 2}
        for e in sorted(exigences, key=lambda e: (ordre[e["statut"]], e["importance"] != "obligatoire")):
            importance = "required" if e["importance"] == "obligatoire" else "nice to have"
            with st.expander(f"{SYMBOLES[e['statut']]} {e['exigence']} · {importance}, {STATUTS[e['statut']]}"):
                for p in e["preuves"]:
                    st.markdown(f"> « {p['citation']} »  \n*Section: {p['rubrique']}*")
                st.write(e["explication"])

    with onglet_questions:
        st.caption("Practise answering out loud, as in a real interview.")
        for i, q in enumerate(questions, 1):
            with st.container(border=True):
                badge = q.get("type", "approfondissement")
                st.html(f'<span class="badge badge-{badge}">{TYPES.get(badge, badge)}</span>'
                        f'<span class="note">{q["exigence"]}</span>')
                st.markdown(f"**{i}. {q['question']}**")
                st.caption(f"What the recruiter wants to know: {q['pourquoi']}")


st.title("Analyse your application")
st.write("Add your CV and the job offer you're interested in. You will get a match score, "
         "the evidence found in your CV and interview questions to practise.")

col_cv, col_offre = st.columns(2)
cv = col_cv.file_uploader("Your CV (.txt or .pdf)", type=["txt", "pdf"])
offre = col_offre.file_uploader("The job offer (.txt or .pdf)", type=["txt", "pdf"])

b1, b2, _ = st.columns([1, 1.3, 1.2])
lancer = b1.button("Analyse my CV", type="primary", disabled=not (cv and offre), use_container_width=True)
demo = b2.button("Try a sample analysis", use_container_width=True)
st.caption("Your personal details are removed on your computer before anything is sent to Claude. "
           "Details in « Privacy & FAQ ».")

if st.session_state.pop("demo", False):  # "sample" button clicked on the home page
    demo = True

if demo:
    st.session_state["resultat"] = json.loads(FICHIER_DEMO.read_text(encoding="utf-8"))
elif lancer:
    try:
        st.session_state["resultat"] = analyser(lire_fichier(cv), lire_fichier(offre))
    except Exception as erreur:
        st.session_state.pop("resultat", None)
        st.error(f"Error: {erreur}")

if "resultat" in st.session_state:
    afficher(st.session_state["resultat"])

pied_de_page()
