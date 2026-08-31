"""Excel import from Google Forms export."""

import re
import shutil
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import pandas as pd

import config
from models.person import PersonRepository


@dataclass
class ImportRecord:
    row_number: int
    first_name: str
    last_name: str
    middle_initial: str = ""
    plate_number: str = ""
    tribe_leader: str = ""
    address: str = ""
    photo_source: str = ""
    photo_path: Optional[str] = None
    gate_pass_id: str = ""
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    is_duplicate: bool = False

    @property
    def is_valid(self) -> bool:
        return not self.errors


COLUMN_ALIASES = {
    "first_name": ["first name", "firstname", "given name", "name (first name"],
    "last_name": ["last name", "lastname", "surname", "name (last name"],
    "middle_initial": ["mi", "mi.", "middle initial", "middle name"],
    "plate_number": ["plate number", "plate no", "plate", "vehicle plate"],
    "tribe_leader": ["tribe leader", "leader", "tribe"],
    "address": ["address", "home address", "complete address"],
    "photo": ["profile picture", "photo", "picture", "image", "upload photo"],
}


def _normalize_col(name: str) -> str:
    return re.sub(r"\s+", " ", str(name).strip().lower())


def _find_column(columns: List[str], field_key: str) -> Optional[str]:
    normalized = {_normalize_col(c): c for c in columns}
    for alias in COLUMN_ALIASES[field_key]:
        for col_norm, col_orig in normalized.items():
            if alias in col_norm:
                return col_orig
    return None


def _safe_str(value) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


def _download_photo(url: str, dest: Path) -> bool:
    try:
        urllib.request.urlretrieve(url, dest)
        return dest.is_file() and dest.stat().st_size > 0
    except Exception:
        return False


def _copy_local_photo(source: str, dest: Path) -> bool:
    src = Path(source)
    if src.is_file():
        shutil.copy2(src, dest)
        return True
    return False


class ExcelImporter:
    def __init__(self) -> None:
        self._people = PersonRepository()

    def load_excel(self, file_path: str) -> tuple[List[ImportRecord], str]:
        path = Path(file_path)
        if not path.is_file():
            return [], "File not found."

        try:
            df = pd.read_excel(path)
        except Exception as exc:
            return [], f"Could not read Excel file: {exc}"

        if df.empty:
            return [], "Excel file is empty."

        columns = list(df.columns)
        col_map = {key: _find_column(columns, key) for key in COLUMN_ALIASES}

        if not col_map["first_name"] or not col_map["last_name"]:
            return [], "Could not find First Name and Last Name columns in the Excel file."

        records: List[ImportRecord] = []
        seen_keys = set()

        for idx, row in df.iterrows():
            record = ImportRecord(
                row_number=int(idx) + 2,
                first_name=_safe_str(row.get(col_map["first_name"])),
                last_name=_safe_str(row.get(col_map["last_name"])),
                middle_initial=_safe_str(row.get(col_map["middle_initial"])) if col_map["middle_initial"] else "",
                plate_number=_safe_str(row.get(col_map["plate_number"])) if col_map["plate_number"] else "",
                tribe_leader=_safe_str(row.get(col_map["tribe_leader"])) if col_map["tribe_leader"] else "",
                address=_safe_str(row.get(col_map["address"])) if col_map["address"] else "",
                photo_source=_safe_str(row.get(col_map["photo"])) if col_map["photo"] else "",
            )

            if not record.first_name:
                record.errors.append("Missing first name")
            if not record.last_name:
                record.errors.append("Missing last name")

            dup_key = (
                record.first_name.lower(),
                record.last_name.lower(),
                record.plate_number.lower(),
            )
            if dup_key in seen_keys:
                record.warnings.append("Duplicate row in Excel file")
                record.is_duplicate = True
            seen_keys.add(dup_key)

            existing = self._people.list_all(
                f"{record.first_name} {record.last_name}"
            )
            for person in existing:
                if (
                    person["first_name"].lower() == record.first_name.lower()
                    and person["last_name"].lower() == record.last_name.lower()
                ):
                    record.warnings.append(f"Already in database as {person['gate_pass_id']}")
                    record.is_duplicate = True
                    break

            records.append(record)

        return records, f"Loaded {len(records)} row(s) from Excel."

    def import_records(self, records: List[ImportRecord], source_file: str) -> tuple[int, int, List[str]]:
        imported = 0
        skipped = 0
        messages: List[str] = []

        for record in records:
            if not record.is_valid or record.is_duplicate:
                skipped += 1
                continue

            gate_pass_id = self._people.next_gate_pass_id()
            photo_path = self._resolve_photo(record, gate_pass_id)

            try:
                self._people.create(
                    {
                        "gate_pass_id": gate_pass_id,
                        "first_name": record.first_name,
                        "last_name": record.last_name,
                        "middle_initial": record.middle_initial,
                        "plate_number": record.plate_number,
                        "tribe_leader": record.tribe_leader,
                        "address": record.address,
                        "photo_path": photo_path,
                        "status": "active",
                        "imported_from": Path(source_file).name,
                    }
                )
                record.gate_pass_id = gate_pass_id
                imported += 1
            except Exception as exc:
                skipped += 1
                messages.append(f"Row {record.row_number}: {exc}")

        return imported, skipped, messages

    def _resolve_photo(self, record: ImportRecord, gate_pass_id: str) -> Optional[str]:
        if not record.photo_source:
            return None

        ext = ".jpg"
        if "." in record.photo_source.split("/")[-1]:
            ext = "." + record.photo_source.split(".")[-1].split("?")[0][:4]

        dest = config.PHOTOS_DIR / f"{gate_pass_id}{ext}"

        if record.photo_source.startswith("http"):
            if _download_photo(record.photo_source, dest):
                return str(dest)
            record.warnings.append("Could not download profile photo URL")
            return None

        if _copy_local_photo(record.photo_source, dest):
            return str(dest)

        record.warnings.append("Profile photo path not found locally")
        return None
