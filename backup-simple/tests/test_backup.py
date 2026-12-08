"""Tests unitaires : lancer avec `uv run pytest`."""

from contextlib import closing
from pathlib import Path

import pytest

from backup_tool import database
from backup_tool.backup import run_backup
from backup_tool.config import ConfigError, load_config
from backup_tool.files import compute_hash, is_excluded, list_files
from backup_tool.main import readable_size


@pytest.fixture
def config(tmp_path: Path) -> dict:
    """Crée un petit dossier de test et la config qui va avec."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.txt").write_text("bonjour")
    (docs / "b.txt").write_text("bonjour")  # même contenu que a.txt -> doublon
    (docs / "photo.jpg").write_bytes(b"x" * 1000)
    (docs / "brouillon.tmp").write_text("à ignorer")
    return {
        "sources": [str(docs)],
        "destination": str(tmp_path / "backup"),
        "database": str(tmp_path / "test.db"),
        "exclude": ["*.tmp"],
    }


def test_exclusion() -> None:
    assert is_excluded(Path("projet/.git/config"), [".git"])
    assert not is_excluded(Path("rapport.txt"), ["*.tmp"])


def test_list_files_ignore_tmp(config: dict) -> None:
    names = [f.name for f in list_files(Path(config["sources"][0]), config["exclude"])]
    assert sorted(names) == ["a.txt", "b.txt", "photo.jpg"]


def test_source_fichier_seul(tmp_path: Path) -> None:
    (tmp_path / "notes.txt").write_text("mes notes")
    config = {
        "sources": [str(tmp_path / "notes.txt")],
        "destination": str(tmp_path / "backup"),
        "database": str(tmp_path / "test.db"),
        "exclude": [],
    }
    assert run_backup(config) == (1, 0, 0)
    assert (tmp_path / "backup" / "notes.txt").read_text() == "mes notes"


def test_source_absente_ne_plante_pas(config: dict) -> None:
    config["sources"].append("/chemin/qui/n/existe/pas")
    copied, _, errors = run_backup(config)
    assert copied == 3
    assert errors == 0


def test_meme_contenu_meme_hash(tmp_path: Path) -> None:
    (tmp_path / "x").write_text("abc")
    (tmp_path / "y").write_text("abc")
    assert compute_hash(tmp_path / "x") == compute_hash(tmp_path / "y")


def test_backup_copie_les_fichiers(config: dict) -> None:
    copied, unchanged, errors = run_backup(config)
    assert (copied, unchanged, errors) == (3, 0, 0)
    assert (Path(config["destination"]) / "docs" / "photo.jpg").exists()


def test_deuxieme_backup_ne_copie_rien(config: dict) -> None:
    run_backup(config)
    copied, unchanged, _ = run_backup(config)
    assert copied == 0
    assert unchanged == 3


def test_dry_run_ne_copie_rien(config: dict) -> None:
    run_backup(config, dry_run=True)
    assert not Path(config["destination"]).exists()


def test_doublons_et_stats(config: dict) -> None:
    run_backup(config)
    with closing(database.connect(config["database"])) as conn:
        assert len(database.find_duplicates(conn)) == 1
        assert database.top_files(conn, 1)[0][1] == 1000


def test_config_yaml(tmp_path: Path) -> None:
    fichier = tmp_path / "config.yaml"
    fichier.write_text("sources: [./docs]\ndestination: ./backup\n")
    assert load_config(fichier)["database"] == "backup.db"  # valeur par défaut


def test_config_absente(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        load_config(tmp_path / "absente.yaml")


def test_readable_size() -> None:
    assert readable_size(2048) == "2.0 Ko"
