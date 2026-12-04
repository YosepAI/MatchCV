"""Schéma : vérifie que le CV organisé par Claude a bien la forme attendue.

C'est un filet de sécurité : si une rubrique manque, est en trop ou n'a pas
le bon type, on s'arrête ici plutôt que d'envoyer des données fausses
à la suite du programme (match.py, etc.).
"""
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Rubrique(BaseModel):
    # strict : pas de conversion silencieuse ("5" n'est pas accepté comme 5)
    # forbid : une rubrique inconnue est refusée
    model_config = ConfigDict(strict=True, extra="forbid")


class Langue(Rubrique):
    langue: str
    niveau: str


class Experience(Rubrique):
    poste: str
    entreprise: str
    type_contrat: str
    debut: str
    fin: str
    missions: list[str]
    realisations: list[str]
    outils: list[str]


class Formation(Rubrique):
    diplome: str
    etablissement: str
    annee: str


class Projet(Rubrique):
    nom: str
    description: str
    outils: list[str]


class CV(Rubrique):
    titre: str
    resume: str
    annees_experience: int | None = Field(ge=0, le=60)  # bon sens : entre 0 et 60
    competences_techniques: list[str]
    competences_comportementales: list[str]
    langues: list[Langue]
    experiences: list[Experience]
    formations: list[Formation]
    certifications: list[str]
    projets: list[Projet]
    permis: str
    mobilite: str
    disponibilite: str


def verifier_cv(donnees: dict) -> CV:
    """Renvoie le CV vérifié, ou lève ValueError avec la liste des problèmes."""
    try:
        return CV.model_validate(donnees)
    except ValidationError as erreur:
        problemes = []
        for e in erreur.errors():
            chemin = " > ".join(str(p) for p in e["loc"])
            problemes.append(f"  - {chemin} : {e['msg']}")
        raise ValueError("Le CV organisé ne respecte pas le modèle :\n"
                         + "\n".join(problemes)) from None
