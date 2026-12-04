"""Extraction : lit le texte d'un fichier .txt ou .pdf."""
from pathlib import Path

from pypdf import PdfReader


def extraire_texte(fichier: Path) -> str:
    if fichier.suffix.lower() == ".pdf":
        lecteur = PdfReader(fichier)
        texte = "\n".join(page.extract_text() or "" for page in lecteur.pages)
    else:
        texte = fichier.read_text(encoding="utf-8", errors="replace")

    texte = texte.strip()
    if not texte:
        raise ValueError(f"Aucun texte trouvé dans {fichier.name} (PDF scanné ?)")
    return texte
