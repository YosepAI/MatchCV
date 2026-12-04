"""Organisation : Claude range le CV anonymisé dans un modèle unique.

Tous les CV ressortent avec la même forme (mêmes rubriques), ce qui
permettra ensuite de les vérifier (schema.py) et de les comparer à l'offre.
"""
import json

import anthropic
from dotenv import load_dotenv

load_dotenv()  # lit la clé ANTHROPIC_API_KEY dans le fichier .env

MODELE = "claude-opus-5-5"

# Le modèle unique : chaque CV doit être rangé exactement dans ces rubriques.
TEXTE = {"type": "string"}
LISTE = {"type": "array", "items": {"type": "string"}}

MODELE_CV = {
    "type": "object",
    "properties": {
        "titre": TEXTE,
        "resume": TEXTE,  # phrase de profil ou d'objectif
        "annees_experience": {"type": ["integer", "null"]},
        "competences_techniques": LISTE,
        "competences_comportementales": LISTE,
        "langues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"langue": TEXTE, "niveau": TEXTE},
                "required": ["langue", "niveau"],
                "additionalProperties": False,
            },
        },
        "experiences": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "poste": TEXTE,
                    "entreprise": TEXTE,
                    "type_contrat": TEXTE,  # CDI, CDD, stage, alternance, freelance...
                    "debut": TEXTE,
                    "fin": TEXTE,
                    "missions": LISTE,  # ce que la personne faisait
                    "realisations": LISTE,  # résultats obtenus, si possible chiffrés
                    "outils": LISTE,  # technologies et logiciels utilisés dans ce poste
                },
                "required": ["poste", "entreprise", "type_contrat", "debut", "fin",
                             "missions", "realisations", "outils"],
                "additionalProperties": False,
            },
        },
        "formations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"diplome": TEXTE, "etablissement": TEXTE, "annee": TEXTE},
                "required": ["diplome", "etablissement", "annee"],
                "additionalProperties": False,
            },
        },
        "certifications": LISTE,
        "projets": {  # projets personnels, bénévolat, associations
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"nom": TEXTE, "description": TEXTE, "outils": LISTE},
                "required": ["nom", "description", "outils"],
                "additionalProperties": False,
            },
        },
        "permis": TEXTE,
        "mobilite": TEXTE,
        "disponibilite": TEXTE,
    },
    "required": [
        "titre", "resume", "annees_experience", "competences_techniques",
        "competences_comportementales", "langues", "experiences", "formations",
        "certifications", "projets", "permis", "mobilite", "disponibilite",
    ],
    "additionalProperties": False,
}

CONSIGNES = """Tu ranges un CV anonymisé dans le modèle demandé.
Règles :
- Recopie uniquement ce qui est écrit dans le CV. N'invente rien, ne déduis rien.
- Si une information manque : chaîne vide "", liste vide [] ou null.
- missions = ce que la personne faisait ; realisations = résultats obtenus (chiffres, réussites).
- type_contrat : seulement s'il est écrit dans le CV, sinon "".
- outils d'une expérience : seulement ceux cités pour ce poste.
- Garde les marqueurs d'anonymisation ([NOM], [EMAIL]...) tels quels.
- Garde la langue du CV, avec des formulations courtes."""


def organiser(texte_cv: str) -> dict:
    client = anthropic.Anthropic()
    reponse = client.beta.messages.create(
        model=MODELE,
        max_tokens=5000,  # plafond : on ne paie que ce qui est utilisé
        system=CONSIGNES,
        messages=[{"role": "user", "content": f"Voici le CV :\n\n{texte_cv}"}],
        output_config={
            "effort": "low",  # tâche simple : rapide et peu coûteux
            "format": {"type": "json_schema", "schema": MODELE_CV},
        },
        # Si Claude refuse par erreur, un autre modèle prend le relais.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )

    # Tokens consommés (affichés même si la réponse est coupée : on les paie quand même)
    entree = reponse.usage.input_tokens
    sortie = reponse.usage.output_tokens
    cout = entree * 4 / 1_000_000 + sortie * 20 / 1_000_000  # prix claude-opus-5-5
    print(f"Tokens : {entree} en entrée, {sortie} en sortie (environ {cout:.3f} $)")

    if reponse.stop_reason == "refusal":
        raise RuntimeError("Claude a refusé de traiter ce CV.")
    if reponse.stop_reason == "max_tokens":
        raise RuntimeError("Réponse de Claude coupée (CV trop long ?).")

    texte = next(bloc.text for bloc in reponse.content if bloc.type == "text")
    return json.loads(texte)
