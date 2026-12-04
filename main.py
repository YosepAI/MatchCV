"""Point d'entrée : reçoit un CV et une offre (.txt ou .pdf).

Sortie pour l'utilisateur : score de compatibilité + preuves + questions d'entretien.
"""
import json
import sys
from pathlib import Path

from anonymisation import anonymiser
from ats import controler_ats
from baseline import calculer_score
from cache import avec_cache
from extraction import extraire_texte
from match import comparer
from organisation import organiser
from reorganisation import detecter_langue, en_docx, en_texte, reorganiser
from question import preparer_questions
from schema import verifier_cv
from verify import verifier

FORMATS_ACCEPTES = {".txt", ".pdf"}
SYMBOLES = {"satisfaite": "✔", "partielle": "~", "absente": "✘"}


def verifier_fichier(chemin: str, nom: str) -> Path:
    fichier = Path(chemin)
    if not fichier.is_file():
        sys.exit(f"Erreur : {nom} introuvable ({chemin})")
    if fichier.suffix.lower() not in FORMATS_ACCEPTES:
        sys.exit(f"Erreur : {nom} doit être en .txt ou .pdf ({chemin})")
    return fichier


def afficher_resultat(score: int, exigences: list[dict], questions: list[dict]) -> None:
    print("\n" + "=" * 60)
    print(f"SCORE DE COMPATIBILITÉ : {score} / 100")
    print("=" * 60)

    print("\nPREUVES")
    for e in exigences:
        importance = "obligatoire" if e["importance"] == "obligatoire" else "souhaitée"
        print(f"\n{SYMBOLES[e['statut']]} {e['exigence']} ({importance}, {e['statut']})")
        for p in e["preuves"]:
            print(f"    « {p['citation']} »  [{p['rubrique']}]")
        print(f"    → {e['explication']}")

    print("\nQUESTIONS D'ENTRETIEN")
    for i, q in enumerate(questions, 1):
        print(f"\n{i}. {q['question']}")
        print(f"   ({q['exigence']} : {q['pourquoi']})")


GRAVITE = {"bloquant": "BLOQUANT", "important": "IMPORTANT", "conseil": "CONSEIL"}


def afficher_ats(problemes: list[dict]) -> None:
    print("\n" + "=" * 60)
    print("CONTRÔLE ATS (estimation : comment un logiciel de tri lit votre CV)")
    print("=" * 60)
    if not problemes:
        print("\nAucun obstacle trouvé.")
    for i, p in enumerate(problemes, 1):
        print(f"\n{i}. [{GRAVITE[p['gravite']]}] {p['titre']}")
        print(f"   {p['detail']}")
        print(f"   → {p['conseil']}")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("Utilisation : python main.py <cv> <offre>")

    cv = verifier_fichier(sys.argv[1], "le CV")
    offre = verifier_fichier(sys.argv[2], "l'offre")

    try:
        texte_cv = extraire_texte(cv)
        texte_offre = extraire_texte(offre)
    except ValueError as erreur:
        sys.exit(f"Erreur : {erreur}")

    texte_brut = texte_cv  # gardé pour le contrôle ATS (coordonnées)
    texte_cv = anonymiser(texte_cv)

    print(f"CV reçu     : {cv.name} ({len(texte_cv)} caractères)")
    print(f"Offre reçue : {offre.name} ({len(texte_offre)} caractères)")

    print("\n1/3 Claude organise le CV...")
    try:
        cv_organise = avec_cache("organisation", texte_cv, lambda: organiser(texte_cv))
        cv_verifie = verifier_cv(cv_organise).model_dump()
    except Exception as erreur:
        sys.exit(f"Erreur pendant l'organisation : {erreur}")
    print("Vérification du modèle : OK")

    print("\n2/3 Claude compare le CV à l'offre...")
    entree = json.dumps(cv_verifie, ensure_ascii=False) + texte_offre
    try:
        exigences = avec_cache("match", entree, lambda: comparer(cv_verifie, texte_offre))
    except Exception as erreur:
        sys.exit(f"Erreur pendant la comparaison : {erreur}")

    exigences, bilan = verifier(exigences, cv_verifie)
    print(f"Fidélité de Claude : {bilan['fidelite']} % "
          f"({bilan['rejetees']} preuve(s) rejetée(s) sur {bilan['preuves']}, "
          f"{bilan['statuts_corriges']} statut(s) corrigé(s))")
    for e in exigences:
        for p in e["preuves_rejetees"]:
            print(f"  Rejetée : « {p['citation']} » (introuvable dans le CV)")

    score = calculer_score(exigences)

    print("\n3/3 Claude prépare les questions d'entretien...")
    entree = json.dumps(exigences, ensure_ascii=False)
    try:
        questions = avec_cache("questions", entree, lambda: preparer_questions(exigences))
    except Exception as erreur:
        sys.exit(f"Erreur pendant les questions : {erreur}")

    afficher_resultat(score, exigences, questions)
    if exigences and not any("mots_cles" in e for e in exigences):
        print("\nAttention : pas de mots-clés dans la comparaison. "
              "Vérifie que match.py est à jour, puis supprime le dossier cache/.")
    afficher_ats(controler_ats(texte_brut, exigences))

    cv_range = reorganiser(cv_verifie, exigences)
    langue = detecter_langue(texte_offre)
    print("\n" + "=" * 60)
    print("CV RÉORGANISÉ POUR CETTE OFFRE")
    print("=" * 60 + "\n")
    print(en_texte(cv_range, langue))
    try:
        chemin = en_docx(cv_range, langue, Path("cv_reorganise.docx"))
        print(f"Enregistré en Word : {chemin}")
    except ImportError:
        print("Pour le fichier Word : pip install python-docx")


if __name__ == "__main__":
    main()
