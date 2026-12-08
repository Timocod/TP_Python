# backup-tool

Outil de backup en ligne de commande (Typer, Rich, TQDM), géré avec uv.

## Installation

```bash
uv add typer rich tqdm pyyaml
uv add --dev pytest ruff
```

Dans `pyproject.toml` :

```toml
[project.scripts]
backup-tool = "backup_tool.main:app"
```

## Utilisation

```bash
uv run backup-tool backup                 # sauvegarde
uv run backup-tool backup --dry-run       # simulation, rien n'est copié
uv run backup-tool backup --config autre.json
uv run backup-tool duplicates             # fichiers en double
uv run backup-tool stats --top 5          # top 5 + répartition par extension
uv run backup-tool --help
```

## Qualité

```bash
uv run pytest
uv run ruff check .
```

## Organisation du code

| Fichier       | Rôle                                                        |
|---------------|-------------------------------------------------------------|
| `config.py`   | Lit la config YAML/JSON, valeurs par défaut, erreurs claires |
| `files.py`    | Parcours des dossiers, exclusions, hash SHA-256, `@dataclass` |
| `database.py` | Table SQLite, doublons, top fichiers, stats par extension     |
| `backup.py`   | Copie incrémentale avec barre de progression TQDM            |
| `main.py`     | Commandes Typer, tableaux Rich, logs console + fichier       |

## Choix techniques

- **Backup incrémental** : on compare le hash SHA-256 avec celui en base ; un fichier inchangé n'est pas recopié.
- **Doublons par hash** : deux fichiers au contenu identique ont le même hash, même avec des noms différents.
- **SQLite** : base dans un simple fichier, sans serveur ; requêtes paramétrées (`?`) contre l'injection SQL.
- **`yaml.safe_load`** plutôt que `yaml.load`, qui peut exécuter du code.
- **Style EAFP** pour la config : on tente d'ouvrir le fichier et on gère `FileNotFoundError`.
- **Exceptions ciblées** (`OSError`, `ConfigError`), jamais de `except:` générique ; une erreur sur un fichier n'arrête pas tout le backup.
- **`with` / `closing()`** pour fermer fichiers et connexions même en cas d'erreur.
- **Un logger par module**, messages avec `%s`, `logger.exception()` dans les `except`.
- Fonctions **typées** et **documentées** (docstrings), code vérifié par **ruff**.
