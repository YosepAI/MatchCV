"""Verify : contrôle la fidélité de Claude (sans API, gratuit).

Pour chaque preuve donnée par match.py, on vérifie que la citation
existe vraiment, mot pour mot, dans le CV organisé.
- Citation trouvée : preuve validée.
- Citation introuvable : preuve rejetée (Claude a reformulé ou inventé).
Si une exigence « satisfaite » ou « partielle » n'a plus aucune preuve validée,
son statut est corrigé en « absente ».
"""
import re


def normaliser(texte: str) -> str:
    """Rend la comparaison tolérante aux majuscules, espaces et apostrophes."""
    texte = texte.lower().replace("’", "'").replace("–", "-").replace("—", "-")
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip(" .;,")


def valeurs_du_cv(donnees) -> list[str]:
    """Récupère toutes les valeurs écrites dans le CV (textes et nombres)."""
    if isinstance(donnees, dict):
        return [v for valeur in donnees.values() for v in valeurs_du_cv(valeur)]
    if isinstance(donnees, list):
        return [v for valeur in donnees for v in valeurs_du_cv(valeur)]
    if donnees is None:
        return []
    return [normaliser(str(donnees))]


def verifier(exigences: list[dict], cv: dict) -> tuple[list[dict], dict]:
    """Renvoie les exigences avec les seules preuves validées, et un bilan de fidélité."""
    valeurs = [v for v in valeurs_du_cv(cv) if v]
    verifiees = []
    nb_preuves = nb_rejetees = nb_corrigees = 0

    for exigence in exigences:
        validees, rejetees = [], []
        for preuve in exigence["preuves"]:
            citation = normaliser(preuve["citation"])
            # Citation très courte (ex. « 6 ») : elle doit être une valeur entière du CV.
            # Sinon : elle doit apparaître telle quelle dans une valeur du CV.
            if citation and any(citation == valeur or (len(citation) >= 4 and citation in valeur)
                                for valeur in valeurs):
                validees.append(preuve)
            else:
                rejetees.append(preuve)
        nb_preuves += len(exigence["preuves"])
        nb_rejetees += len(rejetees)

        statut, explication = exigence["statut"], exigence["explication"]
        if statut != "absente" and not validees:
            statut = "absente"
            explication = "Statut corrigé : aucune preuve retrouvée dans le CV."
            nb_corrigees += 1

        verifiees.append({**exigence, "statut": statut, "explication": explication,
                          "preuves": validees, "preuves_rejetees": rejetees})

    fidelite = 100 if nb_preuves == 0 else round(100 * (nb_preuves - nb_rejetees) / nb_preuves)
    bilan = {"preuves": nb_preuves, "rejetees": nb_rejetees,
             "statuts_corriges": nb_corrigees, "fidelite": fidelite}
    return verifiees, bilan
