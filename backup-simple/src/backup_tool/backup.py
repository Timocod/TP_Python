"""La sauvegarde : copie des fichiers nouveaux ou modifiés."""

import logging
import shutil
from contextlib import closing
from pathlib import Path

from tqdm import tqdm

from backup_tool import database
from backup_tool.files import get_info, list_files

logger = logging.getLogger(__name__)


def run_backup(config: dict, dry_run: bool = False) -> tuple[int, int, int]:
    """Copie les fichiers nouveaux ou modifiés. Renvoie (copiés, inchangés, erreurs)."""
    destination = Path(config["destination"]).expanduser()
    copied, unchanged, errors = 0, 0, 0

    # closing() ferme la connexion à la fin du bloc, même en cas d'erreur
    with closing(database.connect(config["database"])) as conn:
        for source_name in config["sources"]:
            source = Path(source_name).expanduser()
            files = list_files(source, config["exclude"])
            logger.info("%d fichiers trouvés dans %s", len(files), source)

            for path in tqdm(files, desc=f"Backup {source.name}", unit="fichier"):
                # Un fichier seul est copié tel quel, un dossier garde son arborescence
                if source.is_file():
                    target = destination / source.name
                else:
                    target = destination / source.name / path.relative_to(source)
                try:
                    info = get_info(path)

                    # Déjà sauvegardé et pas modifié depuis : on passe au suivant
                    if database.get_hash(conn, info.path) == info.hash and target.exists():
                        unchanged += 1
                        continue

                    if not dry_run:
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(path, target)
                        database.save_file(conn, info)
                    copied += 1

                except OSError as error:  # fichier illisible, disque plein, pas les droits...
                    # Une ligne claire dans la console ; la trace complète seulement en DEBUG
                    logger.error("Impossible de sauvegarder %s : %s", path, error.strerror or error)
                    logger.debug("Détail de l'erreur", exc_info=True)
                    errors += 1

    logger.info("Terminé : %d copiés, %d inchangés, %d erreurs", copied, unchanged, errors)
    return copied, unchanged, errors
