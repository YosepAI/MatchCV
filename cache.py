"""Cache : garde en mémoire les réponses de Claude dans le dossier cache/.

Si on relance avec exactement le même CV et la même offre, la réponse
est relue depuis le disque : 0 token, 0 €.
Pour forcer de nouveaux appels à Claude, il suffit de supprimer le dossier cache/.
"""
import hashlib
import json
from pathlib import Path

DOSSIER = Path(__file__).parent / "cache"


def avec_cache(nom: str, entree: str, calcul):
    """Renvoie la réponse déjà gardée pour cette entrée, sinon appelle calcul() et la garde."""
    cle = hashlib.sha256(entree.encode("utf-8")).hexdigest()[:16]
    fichier = DOSSIER / f"{nom}_{cle}.json"

    if fichier.exists():
        print("Réponse reprise du cache : 0 token")
        return json.loads(fichier.read_text(encoding="utf-8"))

    resultat = calcul()
    DOSSIER.mkdir(exist_ok=True)
    fichier.write_text(json.dumps(resultat, ensure_ascii=False, indent=1), encoding="utf-8")
    return resultat
