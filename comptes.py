"""Accounts and saved analyses, stored locally in the data/ folder.

- data/comptes.json: one entry per account (first name, email, salted password hash).
- data/analyses/<id>.json: the analyses saved by each account.
Passwords are never stored in clear: only a PBKDF2 hash with a random salt.
This is enough for a local app. An online version will need a real authentication service.
"""
import hashlib
import json
import secrets
from datetime import datetime
from pathlib import Path

DOSSIER = Path(__file__).parent / "data"
FICHIER_COMPTES = DOSSIER / "comptes.json"
DOSSIER_ANALYSES = DOSSIER / "analyses"


def _lire_comptes() -> dict:
    if FICHIER_COMPTES.exists():
        return json.loads(FICHIER_COMPTES.read_text(encoding="utf-8"))
    return {}


def _ecrire_comptes(comptes: dict) -> None:
    DOSSIER.mkdir(exist_ok=True)
    FICHIER_COMPTES.write_text(json.dumps(comptes, ensure_ascii=False, indent=1), encoding="utf-8")


def _hacher(mot_de_passe: str, sel: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), bytes.fromhex(sel), 200_000).hex()


def _identifiant(email: str) -> str:
    return hashlib.sha256(email.encode()).hexdigest()[:16]


def creer_compte(prenom: str, email: str, mot_de_passe: str) -> dict:
    """Creates the account and returns it. Raises ValueError if something is wrong."""
    prenom, email = prenom.strip(), email.strip().lower()
    if not prenom:
        raise ValueError("Please enter your first name.")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Please enter a valid email address.")
    if len(mot_de_passe) < 8:
        raise ValueError("Your password must be at least 8 characters long.")
    comptes = _lire_comptes()
    if email in comptes:
        raise ValueError("An account already exists with this email address. Please log in.")
    sel = secrets.token_hex(16)
    comptes[email] = {"prenom": prenom, "sel": sel, "hash": _hacher(mot_de_passe, sel),
                      "cree_le": datetime.now().isoformat(timespec="seconds")}
    _ecrire_comptes(comptes)
    return {"prenom": prenom, "email": email}


def se_connecter(email: str, mot_de_passe: str) -> dict:
    """Returns the account if the email and password are right, otherwise raises ValueError."""
    email = email.strip().lower()
    compte = _lire_comptes().get(email)
    if not compte or not secrets.compare_digest(compte["hash"], _hacher(mot_de_passe, compte["sel"])):
        raise ValueError("Wrong email or password.")
    return {"prenom": compte["prenom"], "email": email}


def changer_prenom(email: str, prenom: str) -> None:
    comptes = _lire_comptes()
    comptes[email]["prenom"] = prenom.strip()
    _ecrire_comptes(comptes)


def supprimer_compte(email: str) -> None:
    """Deletes the account and all its saved analyses."""
    comptes = _lire_comptes()
    comptes.pop(email, None)
    _ecrire_comptes(comptes)
    (DOSSIER_ANALYSES / f"{_identifiant(email)}.json").unlink(missing_ok=True)


def lister_analyses(email: str) -> list[dict]:
    """Saved analyses, most recent first."""
    fichier = DOSSIER_ANALYSES / f"{_identifiant(email)}.json"
    if not fichier.exists():
        return []
    return json.loads(fichier.read_text(encoding="utf-8"))


def enregistrer_analyse(email: str, analyse: dict) -> dict:
    """Saves an analysis (score, requirements, questions...) and returns it with its id and date."""
    analyses = lister_analyses(email)
    analyse = {**analyse, "id": secrets.token_hex(4),
               "date": datetime.now().isoformat(timespec="minutes")}
    analyses.insert(0, analyse)
    DOSSIER_ANALYSES.mkdir(parents=True, exist_ok=True)
    (DOSSIER_ANALYSES / f"{_identifiant(email)}.json").write_text(
        json.dumps(analyses, ensure_ascii=False, indent=1), encoding="utf-8")
    return analyse


def supprimer_analyses(email: str) -> None:
    (DOSSIER_ANALYSES / f"{_identifiant(email)}.json").unlink(missing_ok=True)


def mettre_a_jour_analyse(email: str, analyse: dict) -> None:
    """Replaces a saved analysis (same id) with its new version."""
    analyses = [analyse if a["id"] == analyse["id"] else a for a in lister_analyses(email)]
    (DOSSIER_ANALYSES / f"{_identifiant(email)}.json").write_text(
        json.dumps(analyses, ensure_ascii=False, indent=1), encoding="utf-8")
