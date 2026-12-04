"""Baseline : calcule le score de compatibilité (sans API, gratuit).

Le score vient uniquement des exigences vérifiées par verify.py,
pas d'une note donnée par Claude. Règle simple et transparente :
- exigence obligatoire = 2 points, souhaitée = 1 point
- satisfaite = tous les points, partielle = la moitié, absente = 0
Score = points obtenus / points possibles, sur 100.
"""
POIDS = {"obligatoire": 2, "souhaitee": 1}
TAUX = {"satisfaite": 1.0, "partielle": 0.5, "absente": 0.0}


def calculer_score(exigences: list[dict]) -> int:
    possibles = sum(POIDS[e["importance"]] for e in exigences)
    if possibles == 0:
        return 0
    obtenus = sum(POIDS[e["importance"]] * TAUX[e["statut"]] for e in exigences)
    return round(100 * obtenus / possibles)
