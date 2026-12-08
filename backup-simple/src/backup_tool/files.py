"""Tout ce qui concerne les fichiers : parcours, exclusions, hash."""

import fnmatch
import hashlib
import logging
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class FileInfo:
    """Les propriétés d'un fichier, telles qu'enregistrées en base."""

    path: str
    name: str
    extension: str
    size: int
    modified: float
    hash: str


def is_excluded(path: Path, patterns: list[str]) -> bool:
    """Vrai si un morceau du chemin correspond à un motif à ignorer (ex : *.tmp, .git)."""
    return any(fnmatch.fnmatch(part, pattern) for part in path.parts for pattern in patterns)


def list_files(source: Path, exclude: list[str]) -> list[Path]:
    """Renvoie le fichier source, ou tous les fichiers d'un dossier et de ses sous-dossiers.

    Les fichiers exclus sont ignorés.
    """
    if source.is_file():
        return [] if is_excluded(Path(source.name), exclude) else [source]
    if not source.is_dir():
        logger.error("Source introuvable : %s", source)
        return []
    return [
        path
        for path in source.rglob("*")
        if path.is_file() and not is_excluded(path.relative_to(source), exclude)
    ]


def compute_hash(path: Path) -> str:
    """Calcule l'empreinte SHA-256 du contenu (même contenu = même hash)."""
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(65536):  # on lit par morceaux de 64 Ko
            sha.update(block)
    return sha.hexdigest()


def get_info(path: Path) -> FileInfo:
    """Rassemble les propriétés d'un fichier."""
    stat = path.stat()
    return FileInfo(
        path=str(path.resolve()),
        name=path.name,
        extension=path.suffix.lower() or "(aucune)",
        size=stat.st_size,
        modified=stat.st_mtime,
        hash=compute_hash(path),
    )
