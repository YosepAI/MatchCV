"""ATS : lit le CV comme le ferait un logiciel de tri des candidatures (sans API, gratuit).

Ce n'est pas un ATS précis : c'est une estimation des contrôles les plus courants.
Pas de score : on liste seulement les obstacles trouvés, du plus grave au moins grave,
avec ce qu'il faut corriger pour « gagner des points ».

Contrôles :
1. Coordonnées : un ATS a besoin d'un email et d'un téléphone (lus dans le CV d'origine).
2. Rubriques : titres standard (Experience, Education, Skills...) que l'ATS reconnaît.
3. Mise en page : colonnes ou tableaux qui mélangent le texte à la lecture.
4. Mots-clés : les mots exacts de l'offre doivent apparaître tels quels dans le CV.
5. Emplacement : un atout qui correspond à l'offre ne doit pas être caché en bas du CV.
6. Longueur du CV.
"""
import re
import unicodedata

from verify import normaliser

GRAVITES = {"bloquant": 0, "important": 1, "conseil": 2}

# Titres de rubriques qu'un ATS reconnaît (français et anglais).
RUBRIQUES = {
    "Experience": ["experience", "experiences", "experience professionnelle",
                   "experiences professionnelles", "work experience", "professional experience",
                   "employment history", "work history"],
    "Education": ["formation", "formations", "education", "diplomes"],
    "Skills": ["competences", "skills", "key skills", "competences cles", "technical skills"],
}


def simplifier(texte: str) -> str:
    """Minuscules, sans accents ni espaces en trop : « Compétences » → « competences »."""
    texte = unicodedata.normalize("NFKD", normaliser(texte))
    return "".join(c for c in texte if not unicodedata.combining(c))


def probleme(gravite: str, titre: str, detail: str, conseil: str) -> dict:
    return {"gravite": gravite, "titre": titre, "detail": detail, "conseil": conseil}


def controler_coordonnees(texte_brut: str) -> list[dict]:
    problemes = []
    if not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", texte_brut):
        problemes.append(probleme(
            "bloquant", "No email address found",
            "An ATS reads your contact details to create your candidate file.",
            "Write your email address as plain text at the top of your CV."))
    if not re.search(r"(\+?\d[\d .-]{8,}\d)", texte_brut):
        problemes.append(probleme(
            "important", "No phone number found",
            "Recruiters filter candidates they cannot call.",
            "Write your phone number as plain text at the top of your CV."))
    return problemes


def controler_rubriques(lignes: list[str]) -> list[dict]:
    titres = {simplifier(l).strip(" :") for l in lignes if len(l.split()) <= 4}
    problemes = []
    for nom, variantes in RUBRIQUES.items():
        if not titres & set(variantes):
            problemes.append(probleme(
                "important", f"No standard “{nom}” section",
                f"An ATS looks for a section titled “{nom}” (or its usual equivalent). "
                "Creative titles are often not recognised.",
                f"Name this section “{nom}”."))
    return problemes


def controler_mise_en_page(lignes: list[str]) -> list[dict]:
    if not lignes:
        return []
    courtes = sum(len(l.split()) <= 3 for l in lignes) / len(lignes)
    problemes = []
    if courtes > 0.5:
        problemes.append(probleme(
            "bloquant", "Layout in columns or tables",
            "Your CV reads as many short, broken lines: an ATS may mix up the columns "
            "and lose information.",
            "Use a single-column layout, without tables or text boxes."))
    if re.search(r"[-★●◆■▪➤✓✔]", "\n".join(lignes)):
        problemes.append(probleme(
            "conseil", "Icons or special symbols",
            "Some symbols are read as unknown characters by an ATS.",
            "Replace icons with words (e.g. “Phone:”) and use simple bullet points (-)."))
    return problemes


def controler_mots_cles(exigences: list[dict], texte: str) -> list[dict]:
    problemes = []
    for e in exigences:
        manquants = [m for m in e.get("mots_cles", []) if simplifier(m) not in texte]
        if not manquants:
            continue
        mots = ", ".join(f"“{m}”" for m in manquants)
        if e["statut"] == "satisfaite":
            # Le CV prouve l'exigence, mais avec d'autres mots : il suffit de reprendre ceux de l'offre.
            citation = e["preuves"][0]["citation"] if e["preuves"] else ""
            problemes.append(probleme(
                "important" if e["importance"] == "obligatoire" else "conseil",
                f"Use the exact words of the offer: {mots}",
                f"Your CV shows it (“{citation}”), but not with the words an ATS searches for.",
                f"Add {mots} to your CV, for example in a “Key skills” section at the top."))
        else:
            # Partielle ou absente : on ne pousse JAMAIS à écrire ce qui n'est pas vrai.
            problemes.append(probleme(
                "important" if e["importance"] == "obligatoire" else "conseil",
                f"Keyword not found: {mots}",
                f"The offer asks for: {e['exigence']}. An ATS will look for {mots} "
                "and will not find it in your CV.",
                f"Only if it is true, add {mots} with these exact words. "
                "If not, do not write it: prepare to talk about this gap in the interview."))
    return problemes


def controler_emplacement(exigences: list[dict], texte: str) -> list[dict]:
    problemes = []
    for e in exigences:
        # seulement les vrais atouts : exigence obligatoire et satisfaite
        if e["statut"] != "satisfaite" or e["importance"] != "obligatoire":
            continue
        # Les diplômes en bas du CV, c'est normal : on ne les signale pas.
        preuves = [p for p in e["preuves"] if "formation" not in p["rubrique"].lower()]
        positions = [texte.find(simplifier(p["citation"])) for p in preuves]
        positions = [p for p in positions if p >= 0]
        if positions and min(positions) / len(texte) > 0.6:
            preuve = preuves[0]
            problemes.append(probleme(
                "conseil", f"A strong point is hidden at the bottom: “{preuve['citation']}”",
                f"It matches a requirement of the offer ({e['exigence']}), but it only appears "
                "in the last part of your CV, where a recruiter reads less.",
                "Move it to the top, in your profile or in a “Key skills” section."))
    return problemes


def controler_longueur(texte_brut: str) -> list[dict]:
    mots = len(texte_brut.split())
    if mots > 1100:
        return [probleme("conseil", "CV too long",
                         f"Your CV has about {mots} words; one or two pages are usually enough.",
                         "Keep what matches the offer and shorten the rest.")]
    if mots < 150:
        return [probleme("important", "CV too short",
                         f"Your CV has only about {mots} words: an ATS finds few keywords.",
                         "Describe your missions and results in more detail.")]
    return []


def controler_ats(texte_brut: str, exigences: list[dict]) -> list[dict]:
    """Renvoie la liste des obstacles ATS, du plus grave au moins grave.

    texte_brut : le texte du CV AVANT anonymisation (pour voir les coordonnées).
    exigences : le résultat de match.py après verify.py.
    """
    lignes = [l.strip() for l in texte_brut.splitlines() if l.strip()]
    texte = simplifier(texte_brut)
    problemes = (controler_coordonnees(texte_brut) + controler_mise_en_page(lignes)
                 + controler_rubriques(lignes) + controler_mots_cles(exigences, texte)
                 + controler_emplacement(exigences, texte) + controler_longueur(texte_brut))
    return sorted(problemes, key=lambda p: GRAVITES[p["gravite"]])
