"""Match : Claude compare le CV organisé à l'offre, exigence par exigence.

Pour chaque exigence de l'offre, Claude dit si le CV y répond et donne
des preuves : des citations recopiées mot pour mot du CV.
Pas de score ici : verify.py contrôlera d'abord les preuves,
puis baseline.py calculera le score avec les seules preuves validées.
"""
import json

import anthropic
from dotenv import load_dotenv

load_dotenv()  # lit la clé ANTHROPIC_API_KEY dans le fichier .env

MODELE = "claude-sonnet-5-5"

TEXTE = {"type": "string"}

MODELE_MATCH = {
    "type": "object",
    "properties": {
        "exigences": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "exigence": TEXTE,  # recopiée de l'offre
                    "importance": {"type": "string", "enum": ["obligatoire", "souhaitee"]},
                    "statut": {"type": "string", "enum": ["satisfaite", "partielle", "absente"]},
                    "preuves": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "citation": TEXTE,  # mot pour mot, tirée du CV
                                "rubrique": TEXTE,  # où elle se trouve (ex. experiences > missions)
                            },
                            "required": ["citation", "rubrique"],
                            "additionalProperties": False,
                        },
                    },
                    "explication": TEXTE,  # une phrase : pourquoi ce statut
                    # mots exacts de l'offre qu'un ATS chercherait (pour ats.py)
                    "mots_cles": {"type": "array", "items": TEXTE},
                },
                "required": ["exigence", "importance", "statut", "preuves", "explication",
                             "mots_cles"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["exigences"],
    "additionalProperties": False,
}

CONSIGNES = """Tu compares un CV (en JSON) à une offre d'emploi.
Règles :
- Liste chaque exigence de l'offre (compétences, expérience, diplôme, langues, outils...).
  Ignore le salaire, l'adresse et la présentation de l'entreprise.
- importance : "obligatoire" sauf si l'offre dit appréciée, souhaitée, un plus, idéalement... → "souhaitee".
- statut : "satisfaite" si le CV le prouve clairement, "partielle" si en partie, "absente" sinon.
- preuves : citations recopiées MOT POUR MOT depuis une valeur du CV (pas de reformulation,
  pas de mélange de deux valeurs). Indique la rubrique d'où vient chaque citation.
  Aucune preuve si statut "absente". Au moins une preuve sinon.
- mots_cles : 1 à 3 mots-clés courts qu'un logiciel de tri (ATS) chercherait pour cette
  exigence (outil, certification, diplôme, niveau de langue...), recopiés MOT POUR MOT
  depuis l'offre (ex. "CATIA V5", "EN 9100", "B2"). Jamais de phrase,
  jamais de durée d'expérience (ex. pas "5 ans d'expérience"). Si l'offre propose
  plusieurs choix (« Enovia, Windchill ou SAP PLM »), ne garde que celui du CV s'il y est.
- N'invente rien et ne déduis rien qui n'est pas écrit dans le CV.
- Écris en anglais : le nom de chaque exigence et l'explication (une phrase courte).
  Les citations restent mot pour mot, dans la langue du CV."""


def comparer(cv: dict, texte_offre: str) -> list[dict]:
    """Renvoie la liste des exigences de l'offre avec statut et preuves."""
    client = anthropic.Anthropic()
    cv_json = json.dumps(cv, ensure_ascii=False, indent=1)
    reponse = client.beta.messages.create(
        model=MODELE,
        max_tokens=5000,  # plafond : on ne paie que ce qui est utilisé
        system=CONSIGNES,
        messages=[{
            "role": "user",
            "content": f"<cv>\n{cv_json}\n</cv>\n\n<offre>\n{texte_offre}\n</offre>",
        }],
        output_config={
            "effort": "low",  # pour limiter le coût
            "format": {"type": "json_schema", "schema": MODELE_MATCH},
        },
        # Si Claude refuse par erreur, un autre modèle prend le relais.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )

    entree = reponse.usage.input_tokens
    sortie = reponse.usage.output_tokens
    cout = entree * 2 / 1_000_000 + sortie * 10 / 1_000_000  # prix claude-sonnet-5-5
    print("Modèle utilisé :", reponse.model)
    print(f"Tokens : {entree} en entrée, {sortie} en sortie (environ {cout:.3f} $)")

    if reponse.stop_reason == "refusal":
        raise RuntimeError("Claude a refusé de faire la comparaison.")
    if reponse.stop_reason == "max_tokens":
        raise RuntimeError("Réponse de Claude coupée (offre trop longue ?).")

    texte = next(bloc.text for bloc in reponse.content if bloc.type == "text")
    return json.loads(texte)["exigences"]
