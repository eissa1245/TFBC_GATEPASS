"""Database backup and restore."""

import shutil
import zipfile
from datetime import datetime
from pathlib import Path

import config


class BackupManager:
    def create_backup(self) -> tuple[bool, str]:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"gatepass_backup_{timestamp}.zip"
        backup_path = config.BACKUPS_DIR / backup_name

        if not config.DATABASE_PATH.is_file():
            return False, "Database file not found."

        try:
            with zipfile.ZipFile(backup_path, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(config.DATABASE_PATH, "gatepass.db")
                for folder, arc_prefix in [
                    (config.PHOTOS_DIR, "photos"),
                    (config.QR_CODES_DIR, "qr_codes"),
                ]:
                    for file in folder.rglob("*"):
                        if file.is_file():
                            zf.write(file, f"{arc_prefix}/{file.relative_to(folder).as_posix()}")

            return True, str(backup_path)
        except Exception as exc:
            return False, f"Backup failed: {exc}"

    def list_backups(self) -> list[str]:
        files = sorted(config.BACKUPS_DIR.glob("gatepass_backup_*.zip"), reverse=True)
        return [str(f) for f in files]

    def restore_backup(self, backup_path: str) -> tuple[bool, str]:
        path = Path(backup_path)
        if not path.is_file():
            return False, "Backup file not found."

        try:
            # Safety copy of current DB
            if config.DATABASE_PATH.is_file():
                safety = config.BACKUPS_DIR / f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
                shutil.copy2(config.DATABASE_PATH, safety)

            with zipfile.ZipFile(path, "r") as zf:
                if "gatepass.db" not in zf.namelist():
                    return False, "Invalid backup: gatepass.db missing."

                zf.extract("gatepass.db", config.BASE_DIR)
                extracted_db = config.BASE_DIR / "gatepass.db"
                if extracted_db != config.DATABASE_PATH:
                    shutil.move(str(extracted_db), str(config.DATABASE_PATH))

                for arc_prefix, folder in [("photos", config.PHOTOS_DIR), ("qr_codes", config.QR_CODES_DIR)]:
                    for name in zf.namelist():
                        if name.startswith(f"{arc_prefix}/") and not name.endswith("/"):
                            target = folder / Path(name).name
                            with zf.open(name) as src, open(target, "wb") as dst:
                                dst.write(src.read())

            return True, "Database restored successfully. Restart the app if needed."
        except Exception as exc:
            return False, f"Restore failed: {exc}"
