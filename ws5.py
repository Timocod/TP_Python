import json
import shutil
from datetime import datetime
from pathlib import Path


def charger_config(chemin):
    try:
        with open(chemin, encoding="utf-8") as fichier:
            return json.load(fichier)
    except FileNotFoundError:
        print(f"Erreur : le fichier {chemin} est introuvable.")
    except PermissionError:
        print(f"Erreur : pas la permission de lire {chemin}.")
    except json.JSONDecodeError as erreur:
        print(f"Erreur : {chemin} n'est pas un JSON valide ({erreur}).")
    return None


def sauvegarder(source, dossier_backup):
    source = Path(source)
    cible = dossier_backup / source.name

    try:
        if source.is_dir():
            shutil.copytree(source, cible)
        else:
            shutil.copy2(source, cible)
        print(f"[OK]     {source}")
        return True
    except FileNotFoundError:
        print(f"[ABSENT] {source} n'existe pas.")
    except PermissionError:
        print(f"[REFUS]  {source} : permission refusée.")
    except shutil.Error as erreur:
        print(f"[PARTIEL] {source} : {len(erreur.args[0])} élément(s) non copié(s).")
    except OSError as erreur:
        print(f"[ERREUR] {source} : {erreur}")
    return False


config = charger_config("config.json")

if config is not None:
    horodatage = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    dossier_backup = Path(config.get("destination", "backups")) / horodatage

    try:
        dossier_backup.mkdir(parents=True)
    except OSError as erreur:
        print(f"Impossible de créer {dossier_backup} : {erreur}")
    else:
        sources = config.get("sources", [])
        reussis = sum(sauvegarder(source, dossier_backup) for source in sources)
        print(f"\nBackup terminé : {reussis}/{len(sources)} élément(s) dans {dossier_backup}")