"""Excel export for people and scan history."""

from datetime import datetime
from pathlib import Path

import pandas as pd

import config
from models.person import PersonRepository
from models.scan_history import ScanHistoryRepository


class ExcelExporter:
    def __init__(self) -> None:
        self._people = PersonRepository()
        self._history = ScanHistoryRepository()

    def _timestamp(self) -> str:
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    def export_people(self, search: str = "") -> tuple[str, int]:
        rows = self._people.list_all(search)
        data = []
        for p in rows:
            data.append(
                {
                    "Gate Pass ID": p["gate_pass_id"],
                    "First Name": p["first_name"],
                    "Last Name": p["last_name"],
                    "MI": p.get("middle_initial", ""),
                    "Plate Number": p.get("plate_number", ""),
                    "Tribe Leader": p.get("tribe_leader", ""),
                    "Address": p.get("address", ""),
                    "Status": p.get("status", ""),
                    "Photo Path": p.get("photo_path", ""),
                    "QR Code Path": p.get("qr_code_path", ""),
                    "Created At": p.get("created_at", ""),
                }
            )

        output = config.EXPORTS_DIR / f"people_export_{self._timestamp()}.xlsx"
        pd.DataFrame(data).to_excel(output, index=False)
        return str(output), len(data)

    def export_scan_history(
        self,
        search: str = "",
        status_filter: str = "all",
        date_from: str = "",
        date_to: str = "",
    ) -> tuple[str, int]:
        rows = self._history.list_scans(search, status_filter, date_from, date_to, limit=10000)
        data = []
        for s in rows:
            data.append(
                {
                    "Gate Pass ID": s.get("gate_pass_id", ""),
                    "Name": s.get("person_name", ""),
                    "Date": s.get("scan_date", ""),
                    "Time": s.get("scan_time", ""),
                    "Status": s.get("status", ""),
                    "Scanner Type": s.get("scanner_type", ""),
                    "Notes": s.get("notes", ""),
                }
            )

        output = config.EXPORTS_DIR / f"scan_history_{self._timestamp()}.xlsx"
        pd.DataFrame(data).to_excel(output, index=False)
        return str(output), len(data)
