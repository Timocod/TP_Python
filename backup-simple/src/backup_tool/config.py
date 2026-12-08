"""Lecture du fichier de configuration (YAML ou JSON)."""

import json
import logging
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

DEFAULTS = {
    "database": "backup.db",
    "log_file": "backup.log",
    "exclude": [".git", "__pycache__", "*.tmp"],
}


class ConfigError(Exception):
    """Erreur dans le fichier de configuration."""


def load_config(path: Path) -> dict:
    """Lit le fichier de config (.yaml, .yml ou .json) et renvoie un dictionnaire."""
    # Style EAFP : on essaie d'ouvrir, et on gère l'erreur si le fichier n'existe pas
    try:
        with open(path, encoding="utf-8") as f:
            if path.suffix == ".json":
                config = json.load(f)
            elif path.suffix in (".yaml", ".yml"):
                config = yaml.safe_load(f)  # safe_load : jamais yaml.load (faille)
            else:
                raise ConfigError("La config doit être un fichier .json, .yaml ou .yml")
    except FileNotFoundError as error:
        raise ConfigError(f"Fichier de config introuvable : {path}") from error
    except (json.JSONDecodeError, yaml.YAMLError) as error:
        raise ConfigError(f"Fichier de config mal écrit : {error}") from error

    if not isinstance(config, dict) or "sources" not in config or "destination" not in config:
        raise ConfigError("La config doit contenir 'sources' et 'destination'")

    # On complète avec les valeurs par défaut
    return {**DEFAULTS, **config}
