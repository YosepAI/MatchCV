"""Question : Claude prépare des questions d'entretien ciblées.

Il part des exigences vérifiées par verify.py :
- exigence absente ou partielle → question qui appuie là où ça fait mal (l'écart)
- exigence satisfaite → question qui creuse la preuve (« prouvez-le »)
Le chercheur d'emploi peut ainsi s'entraîner aux questions difficiles.
"""
import json

import anthropic
from dotenv import load_dotenv

load_dotenv()  # lit la clé ANTHROPIC_API_KEY dans le fichier .env

MODELE = "claude-opus-5-5"

TEXTE = {"type": "string"}

MODELE_QUESTIONS = {
    "type": "object",
    "properties": {
        "questions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": TEXTE,  # telle qu'un recruteur la poserait
                    "exigence": TEXTE,  # l'exigence de l'offre visée
                    "type": {"type": "string", "enum": ["ecart", "approfondissement"]},
                    "pourquoi": TEXTE,  # une phrase : ce que le recruteur cherche à savoir
                },
                "required": ["question", "exigence", "type", "pourquoi"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["questions"],
    "additionalProperties": False,
}

CONSIGNES = """Tu es un recruteur exigeant qui prépare un entretien.
On te donne les exigences d'une offre, comparées au CV du candidat, avec des preuves vérifiées.
Écris entre 6 et 8 questions d'entretien, en anglais, adressées directement au candidat (« you »).
Règles :
- Commence par les écarts : exigences "absente" ou "partielle", surtout les obligatoires.
  Pose des questions directes, un peu provocatrices, qui mettent le doigt sur le manque
  (ex. « L'offre demande 5 ans d'expérience, vous en avez 3 : pourquoi vous plutôt qu'un profil plus senior ? »).
- Puis des questions d'approfondissement sur les exigences "satisfaite" :
  appuie-toi sur les preuves citées et demande des faits concrets (chiffres, rôle exact, difficultés).
- Une question par exigence au maximum. Pas de question sur la vie privée.
- N'invente aucun fait sur le candidat : utilise seulement ce qui est donné.
- pourquoi : une phrase courte."""


def preparer_questions(exigences: list[dict]) -> list[dict]:
    """Renvoie la liste des questions d'entretien."""
    client = anthropic.Anthropic()
    # On n'envoie que l'utile (pas les preuves rejetées) : moins de tokens.
    utile = [{k: e[k] for k in ("exigence", "importance", "statut", "preuves")}
             for e in exigences]
    reponse = client.beta.messages.create(
        model=MODELE,
        max_tokens=5000,  # plafond : on ne paie que ce qui est utilisé
        system=CONSIGNES,
        messages=[{
            "role": "user",
            "content": f"<exigences>\n{json.dumps(utile, ensure_ascii=False, indent=1)}\n</exigences>",
        }],
        output_config={
            "effort": "low",  # pour limiter le coût
            "format": {"type": "json_schema", "schema": MODELE_QUESTIONS},
        },
        # Si Claude refuse par erreur, un autre modèle prend le relais.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )

    entree = reponse.usage.input_tokens
    sortie = reponse.usage.output_tokens
    cout = entree * 4 / 1_000_000 + sortie * 20 / 1_000_000  # prix claude-opus-5-5
    print(f"Tokens : {entree} en entrée, {sortie} en sortie (environ {cout:.3f} $)")

    if reponse.stop_reason == "refusal":
        raise RuntimeError("Claude a refusé de préparer les questions.")
    if reponse.stop_reason == "max_tokens":
        raise RuntimeError("Réponse de Claude coupée.")

    texte = next(bloc.text for bloc in reponse.content if bloc.type == "text")
    return json.loads(texte)["questions"]
