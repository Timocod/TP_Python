"""Base SQLite : on y range les propriétés de chaque fichier sauvegardé."""

import sqlite3

from backup_tool.files import FileInfo


def connect(db_path: str) -> sqlite3.Connection:
    """Ouvre la base (un simple fichier) et crée la table si besoin."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS files (
            path      TEXT PRIMARY KEY,
            name      TEXT,
            extension TEXT,
            size      INTEGER,
            modified  REAL,
            hash      TEXT
        )
        """
    )
    return conn


def save_file(conn: sqlite3.Connection, info: FileInfo) -> None:
    """Ajoute un fichier dans la base, ou le met à jour s'il existe déjà."""
    # Les ? protègent contre l'injection SQL : jamais de f-string dans une requête
    conn.execute(
        "INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?, ?, ?)",
        (info.path, info.name, info.extension, info.size, info.modified, info.hash),
    )
    conn.commit()


def get_hash(conn: sqlite3.Connection, path: str) -> str | None:
    """Renvoie le hash connu d'un fichier, ou None s'il n'a jamais été sauvegardé."""
    row = conn.execute("SELECT hash FROM files WHERE path = ?", (path,)).fetchone()
    return row[0] if row else None


def find_duplicates(conn: sqlite3.Connection) -> list[tuple[str, int, str]]:
    """Doublons = plusieurs fichiers avec le même hash. Renvoie (hash, nombre, chemins)."""
    return conn.execute(
        """
        SELECT hash, COUNT(*), GROUP_CONCAT(path, char(10))
        FROM files
        GROUP BY hash
        HAVING COUNT(*) > 1
        """
    ).fetchall()


def top_files(conn: sqlite3.Connection, limit: int = 10) -> list[tuple[str, int]]:
    """Les plus gros fichiers : (chemin, taille)."""
    return conn.execute(
        "SELECT path, size FROM files ORDER BY size DESC LIMIT ?", (limit,)
    ).fetchall()


def stats_by_extension(conn: sqlite3.Connection) -> list[tuple[str, int, int]]:
    """Par extension : (extension, nombre de fichiers, taille totale)."""
    return conn.execute(
        """
        SELECT extension, COUNT(*), SUM(size)
        FROM files
        GROUP BY extension
        ORDER BY SUM(size) DESC
        """
    ).fetchall()
