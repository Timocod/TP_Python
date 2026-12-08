"""Les commandes du terminal (Typer) et l'affichage (Rich)."""

import logging
from contextlib import closing
from pathlib import Path

import typer
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table

from backup_tool import database
from backup_tool.backup import run_backup
from backup_tool.config import ConfigError, load_config

app = typer.Typer(help="Outil de backup : copie, doublons et statistiques.")
console = Console()


def setup_logs(log_file: str) -> None:
    """Envoie les logs à la fois dans la console (Rich) et dans un fichier."""
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        handlers=[RichHandler(show_path=False), file_handler],
        force=True,
    )


def open_config(config_path: Path) -> dict:
    """Charge la config. En cas d'erreur : message clair et arrêt propre."""
    try:
        config = load_config(config_path)
    except ConfigError as error:
        console.print(f"[red]Erreur :[/red] {error}")
        raise typer.Exit(code=1) from error
    setup_logs(config["log_file"])
    return config


def readable_size(size: float) -> str:
    """Convertit une taille en octets en texte lisible : 2048 -> '2.0 Ko'."""
    for unit in ["o", "Ko", "Mo", "Go"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} To"


@app.command()
def backup(config: Path = Path("config.yaml"), dry_run: bool = False) -> None:
    """Lance la sauvegarde (seuls les fichiers nouveaux ou modifiés sont copiés)."""
    settings = open_config(config)
    copied, unchanged, errors = run_backup(settings, dry_run)
    console.print(
        f"[green]{copied} copiés[/green], {unchanged} inchangés, [red]{errors} erreurs[/red]"
    )


@app.command()
def duplicates(config: Path = Path("config.yaml")) -> None:
    """Affiche les fichiers en double (même contenu)."""
    settings = open_config(config)
    with closing(database.connect(settings["database"])) as conn:
        rows = database.find_duplicates(conn)

    if not rows:
        console.print("[green]Aucun doublon trouvé.[/green]")
        return

    table = Table(title="Doublons")
    table.add_column("Hash")
    table.add_column("Nombre", justify="right")
    table.add_column("Fichiers")
    for file_hash, count, paths in rows:
        table.add_row(file_hash[:10], str(count), paths)
    console.print(table)


@app.command()
def stats(config: Path = Path("config.yaml"), top: int = 10) -> None:
    """Affiche le top des plus gros fichiers et la répartition par extension."""
    settings = open_config(config)
    with closing(database.connect(settings["database"])) as conn:
        biggest = database.top_files(conn, top)
        extensions = database.stats_by_extension(conn)

    table = Table(title=f"Top {top} des plus gros fichiers")
    table.add_column("Fichier")
    table.add_column("Taille", justify="right")
    for path, size in biggest:
        table.add_row(path, readable_size(size))
    console.print(table)

    table = Table(title="Répartition par extension")
    table.add_column("Extension")
    table.add_column("Fichiers", justify="right")
    table.add_column("Taille", justify="right")
    for extension, count, total in extensions:
        table.add_row(extension, str(count), readable_size(total))
    console.print(table)


if __name__ == "__main__":
    app()
