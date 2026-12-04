"""The full analysis pipeline, shared by the web pages (same steps as main.py)."""
import json
import tempfile
from pathlib import Path

import streamlit as st

from anonymisation import anonymiser
from ats import controler_ats
from baseline import calculer_score
from cache import avec_cache
from extraction import extraire_texte
from match import comparer
from organisation import organiser
from question import preparer_questions
from reorganisation import detecter_langue, reorganiser
from schema import verifier_cv
from verify import verifier


def lire_fichier(fichier_envoye) -> str:
    """Saves the uploaded file to a temporary file, extracts its text, then deletes the file."""
    suffixe = Path(fichier_envoye.name).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffixe, delete=False) as tmp:
        tmp.write(fichier_envoye.getvalue())
        chemin = Path(tmp.name)
    try:
        return extraire_texte(chemin)
    finally:
        chemin.unlink()


def analyser(texte_cv: str, texte_offre: str) -> dict:
    """Runs the analysis. Returns score, requirements, questions and the evidence check."""
    texte_brut = texte_cv  # kept for the ATS check (contact details)
    texte_cv = anonymiser(texte_cv)

    with st.status("Analysing your application…", expanded=True) as etat:
      try:
        st.write("Reading your CV…")
        cv_organise = avec_cache("organisation", texte_cv, lambda: organiser(texte_cv))
        cv_verifie = verifier_cv(cv_organise).model_dump()

        st.write("Comparing it with the job offer…")
        entree = json.dumps(cv_verifie, ensure_ascii=False) + texte_offre
        exigences = avec_cache("match", entree, lambda: comparer(cv_verifie, texte_offre))
        exigences, bilan = verifier(exigences, cv_verifie)
        score = calculer_score(exigences)

        st.write("Preparing your interview questions…")
        entree = json.dumps(exigences, ensure_ascii=False)
        questions = avec_cache("questions", entree, lambda: preparer_questions(exigences))
        etat.update(label="Your analysis is ready", state="complete", expanded=False)
      except Exception:
        etat.update(label="The analysis could not be completed", state="error", expanded=False)
        raise

    return {"score": score, "exigences": exigences, "questions": questions, "bilan": bilan,
            "ats": controler_ats(texte_brut, exigences),
            "cv_reorganise": reorganiser(cv_verifie, exigences), "langue": detecter_langue(texte_offre)}
