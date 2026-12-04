"""Anonymisation : retire du CV ce qui identifie la personne.

Tout se fait en local (rien n'est envoyé à Claude avant anonymisation).
La photo est déjà absente : l'extraction ne garde que le texte.
"""
import re

# Chaque règle : (motif à chercher, texte de remplacement)
REGLES = [
    # Email
    (r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "[EMAIL]"),
    # Liens personnels (LinkedIn, GitHub, site perso)
    (r"(https?://|www\.)\S+|\b(linkedin|github)\.com/\S+", "[LIEN]"),
    # Téléphone français : 06 12 34 56 78, 06.12.34.56.78, +33 6 12 34 56 78
    (r"(\+33\s?|0)[1-9]([\s.-]?\d{2}){4}", "[TÉLÉPHONE]"),
    # Adresse : « 12 rue des Lilas, 69003 Lyon »
    (r"\d{1,4}\s*(bis|ter)?,?\s*(rue|avenue|av\.|boulevard|bd|place|allée|chemin|impasse|route|quai|cours)\b[^\n]*",
     "[ADRESSE]"),
    # Code postal + ville seuls : « 69003 Lyon »
    (r"\b\d{5}\s+[A-ZÉÈ][\w'-]+", "[ADRESSE]"),
    # Date de naissance : « Né(e) le 14/03/1994 », « Date de naissance : ... »
    (r"\b(née?|né\(e\))\s+le\s+[^\n–|,]+", "[NAISSANCE]"),
    (r"date de naissance\s*:?[^\n–|]*", "[NAISSANCE]"),
    # Âge : « Âge : 32 ans », « 32 ans » seul sur sa ligne
    (r"\bâge\s*:?\s*\d{1,2}\s*ans\b", "[ÂGE]"),
    (r"^\s*\d{1,2}\s*ans\s*$", "[ÂGE]"),
    # Nationalité
    (r"nationalité\s*:?\s*[^\n–|,]+", "[NATIONALITÉ]"),
    # Genre et situation familiale
    (r"\b(sexe|genre)\s*:?\s*[^\n–|,]+", "[GENRE]"),
    (r"\b(célibataire|mariée?|pacsée?|divorcée?|veuve|veuf)\b[^\n–|,]*", "[SITUATION]"),
    (r"\b\d+\s+enfants?\b", "[SITUATION]"),

    # --- Same rules for CVs written in English ---
    # International phone: +44 20 7946 0958, +1 415 555 0132
    (r"\+\d{1,3}[\s.-]?\(?\d{1,4}\)?([\s.-]?\d{2,4}){2,4}", "[TÉLÉPHONE]"),
    # Address: « 221 Baker Street », « 10 Main Rd »
    (r"\b\d{1,5},?\s+([A-Z][\w'-]*\s){1,4}(street|st\.|road|rd\.|avenue|ave\.|lane|drive|boulevard|way|square)\b[^\n]*",
     "[ADRESSE]"),
    # Date of birth, age
    (r"\b(date of birth|born on|d\.o\.b\.?)\s*:?[^\n–|,]*", "[NAISSANCE]"),
    (r"\(?\b\d{1,2}\s*(years old|y/o|yo)\b\)?", "[ÂGE]"),
    (r"\bage\s*:\s*\d{1,2}\b", "[ÂGE]"),
    # Nationality, gender, family situation
    (r"\b(nationality|citizenship)\s*:?\s*[^\n–|,]+", "[NATIONALITÉ]"),
    (r"\b(gender|sex)\s*:\s*[^\n–|,]+", "[GENRE]"),
    (r"\bmarital status\s*:?[^\n–|]*", "[SITUATION]"),
    (r"\b(married|divorced|widowed|engaged)\b[^\n–|,]*", "[SITUATION]"),
    (r"\b\d+\s+(child|children|kids?)\b", "[SITUATION]"),
]


def trouver_nom(texte: str) -> str | None:
    """Le nom est souvent la 1re ligne : 2 à 4 mots en majuscule, sans chiffre."""
    premiere_ligne = texte.strip().splitlines()[0].strip()
    premiere_ligne = re.sub(r"^(nom|nom et prénom)\s*:\s*", "", premiere_ligne, flags=re.I)
    mots = premiere_ligne.split()
    if 2 <= len(mots) <= 4 and all(m[0].isupper() and m.replace("-", "").isalpha() for m in mots):
        return premiere_ligne
    return None


def anonymiser(texte: str) -> str:
    # 1. Les données personnelles (email, téléphone, adresse...)
    nom = trouver_nom(texte)
    for motif, remplacement in REGLES:
        texte = re.sub(motif, remplacement, texte, flags=re.I | re.M)

    # 2. Le nom : remplacé partout (nom complet puis chaque mot)
    if nom:
        texte = texte.replace(nom, "[NOM]")
        for mot in nom.split():
            if len(mot) > 2:
                texte = re.sub(rf"\b{re.escape(mot)}\b", "[NOM]", texte, flags=re.I)

    return texte
