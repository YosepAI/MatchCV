"""Réorganisation : propose une version du CV rangée pour l'offre (sans API, gratuit).

C'est la « solution » qui suit les obstacles trouvés par ats.py.
Règle d'or : on ne crée AUCUN texte nouveau. On reprend uniquement le contenu
du CV organisé, et on change seulement :
- l'ordre (ce qui correspond à l'offre passe en premier) ;
- une rubrique « Key skills » en haut, faite des compétences du CV qui servent de preuves ;
- les certifications utiles à l'offre remontent juste sous « Key skills » ;
- des titres de rubriques standard, qu'un ATS reconnaît ;
- une mise en page simple, sur une seule colonne.
Rien ne peut donc être inventé.
"""
from ats import simplifier

POIDS = {"obligatoire": 2, "souhaitee": 1}
MAX_COMPETENCES_CLES = 10

TITRES = {
    "fr": {"profil": "PROFIL", "cles": "COMPÉTENCES CLÉS", "experience": "EXPÉRIENCE PROFESSIONNELLE",
           "certifications": "CERTIFICATIONS", "formation": "FORMATION", "competences": "COMPÉTENCES",
           "projets": "PROJETS", "langues": "LANGUES", "infos": "INFORMATIONS COMPLÉMENTAIRES",
           "realisations": "Réalisations", "outils": "Outils", "permis": "Permis",
           "mobilite": "Mobilité", "disponibilite": "Disponibilité", "comportement": "Qualités",
           "contact": "Email | Téléphone | Ville"},
    "en": {"profil": "PROFILE", "cles": "KEY SKILLS", "experience": "EXPERIENCE",
           "certifications": "CERTIFICATIONS", "formation": "EDUCATION", "competences": "SKILLS",
           "projets": "PROJECTS", "langues": "LANGUAGES", "infos": "ADDITIONAL INFORMATION",
           "realisations": "Achievements", "outils": "Tools", "permis": "Driving licence",
           "mobilite": "Mobility", "disponibilite": "Availability", "comportement": "Soft skills",
           "contact": "Email | Phone | City"},
}


def detecter_langue(texte: str) -> str:
    """« fr » ou « en » : on compte quelques petits mots très courants."""
    mots = simplifier(texte).split()
    fr = sum(m in {"le", "la", "les", "des", "et", "du", "une", "pour", "avec"} for m in mots)
    en = sum(m in {"the", "and", "of", "to", "with", "for", "you", "our", "a"} for m in mots)
    return "fr" if fr >= en else "en"


def citations_utiles(exigences: list[dict]) -> list[tuple[str, int]]:
    """Les preuves validées, avec un poids : exigence obligatoire 2, souhaitée 1."""
    return [(simplifier(p["citation"]), POIDS[e["importance"]])
            for e in exigences if e["statut"] != "absente" for p in e["preuves"]]


def pertinence(texte: str, citations: list[tuple[str, int]]) -> int:
    """Plus le texte sert de preuve à des exigences importantes, plus il est pertinent."""
    t = simplifier(texte)
    return sum(poids for c, poids in citations if c and (c in t or (len(t) >= 4 and t in c)))


def trier(elements: list, citations, texte=lambda x: x) -> list:
    """Met d'abord ce qui est pertinent ; garde l'ordre d'origine en cas d'égalité."""
    return sorted(elements, key=lambda x: -pertinence(texte(x), citations))


def reorganiser(cv: dict, exigences: list[dict]) -> dict:
    """Renvoie le CV réorganisé (même contenu, autre ordre) et l'ordre des rubriques."""
    citations = citations_utiles(exigences)

    competences = trier(cv["competences_techniques"], citations)
    cles = [c for c in competences if pertinence(c, citations)][:MAX_COMPETENCES_CLES]

    experiences = [{**x,
                    "missions": trier(x["missions"], citations),
                    "realisations": trier(x["realisations"], citations),
                    "outils": trier(x["outils"], citations)}
                   for x in cv["experiences"]]  # ordre chronologique conservé (standard ATS)

    certifications = trier(cv["certifications"], citations)
    projets = trier(cv["projets"], citations, lambda p: " ".join([p["nom"], p["description"], *p["outils"]]))

    ordre = ["profil", "cles"]
    if any(pertinence(c, citations) for c in certifications):
        ordre.append("certifications")  # certification utile à l'offre : elle remonte
    ordre += ["experience", "formation", "competences", "projets", "langues"]
    if "certifications" not in ordre:
        ordre.insert(ordre.index("formation") + 1, "certifications")
    ordre.append("infos")

    changements = {
        "competences_cles": len(cles),
        "certifications_remontees": "certifications" in ordre[:3],
        "experiences_reordonnees": sum(x["missions"] != y["missions"] or x["realisations"] != y["realisations"]
                                       for x, y in zip(experiences, cv["experiences"])),
        "projets_reordonnes": projets != cv["projets"],
    }
    return {**cv, "competences_cles": cles, "competences_techniques": competences,
            "experiences": experiences, "certifications": certifications,
            "projets": projets, "ordre": ordre, "changements": changements}


def blocs(cv: dict, langue: str) -> list[tuple[str, list[str]]]:
    """Le CV réorganisé sous forme de rubriques : (titre, lignes). Les lignes « - » sont des puces."""
    t = TITRES[langue]
    contenu = {
        "profil": [cv["resume"]] if cv["resume"] else [],
        "cles": [f"- {c}" for c in cv["competences_cles"]],
        "certifications": [f"- {c}" for c in cv["certifications"]],
        "formation": [f"- {f['diplome']} – {f['etablissement']} – {f['annee']}".rstrip(" –")
                      for f in cv["formations"]],
        # les compétences déjà dans « Key skills » ne sont pas répétées
        "competences": [f"- {c}" for c in cv["competences_techniques"] if c not in cv["competences_cles"]]
                       + ([f"- {t['comportement']} : " + ", ".join(cv["competences_comportementales"])]
                          if cv["competences_comportementales"] else []),
        "projets": [f"- {p['nom']} : {p['description']}"
                    + (f" ({', '.join(p['outils'])})" if p["outils"] else "") for p in cv["projets"]],
        "langues": [f"- {l['langue']} : {l['niveau']}" for l in cv["langues"]],
        # « Permis : Permis B » → « Permis B » (pas de mot répété)
        "infos": [f"- {cv[cle]}" if simplifier(cv[cle]).startswith(simplifier(t[cle]))
                  else f"- {t[cle]} : {cv[cle]}"
                  for cle in ("permis", "mobilite", "disponibilite") if cv[cle]],
        "experience": [],
    }
    for x in cv["experiences"]:
        entete = " – ".join(v for v in (x["poste"], x["entreprise"], x["type_contrat"]) if v)
        dates = " – ".join(v for v in (x["debut"], x["fin"]) if v)
        contenu["experience"] += [f"{entete} ({dates})" if dates else entete]
        contenu["experience"] += [f"- {m}" for m in x["missions"]]
        contenu["experience"] += [f"- {t['realisations']} : {r}" for r in x["realisations"]]
        if x["outils"]:
            contenu["experience"].append(f"- {t['outils']} : {', '.join(x['outils'])}")
        contenu["experience"].append("")
    contenu["experience"] = contenu["experience"][:-1]  # pas de ligne vide à la fin
    return [(t[r], contenu[r]) for r in cv["ordre"] if any(contenu[r])]


def en_texte(cv: dict, langue: str) -> str:
    """Le CV réorganisé en texte simple, sur une seule colonne."""
    lignes = ["[NOM]", cv["titre"], f"[{TITRES[langue]['contact']}]"]
    for titre, contenu in blocs(cv, langue):
        lignes += ["", titre, *contenu]
    return "\n".join(lignes).strip() + "\n"


def en_docx(cv: dict, langue: str, chemin):
    """Enregistre le CV réorganisé en Word (.docx) : le format que les ATS lisent le mieux.

    chemin : un nom de fichier, ou un BytesIO (pour le bouton de téléchargement du site).
    """
    from docx import Document  # pip install python-docx
    from docx.shared import Pt

    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10.5)
    doc.add_heading("[NOM]", level=0)
    if cv["titre"]:
        doc.add_paragraph(cv["titre"]).runs[0].bold = True
    doc.add_paragraph(f"[{TITRES[langue]['contact']}]")
    for titre, contenu in blocs(cv, langue):
        doc.add_heading(titre, level=1)
        for ligne in contenu:
            if ligne.startswith("- "):
                doc.add_paragraph(ligne[2:], style="List Bullet")
            elif ligne:
                doc.add_paragraph(ligne).runs[0].bold = True
    doc.save(chemin)
    return chemin
