"""Process QR scans and return display-ready results."""

from dataclasses import dataclass
from typing import Optional

from models.person import PersonRepository
from models.scan_history import ScanHistoryRepository
from scanner.qr_decoder import normalize_gate_pass_id


@dataclass
class ScanResult:
    gate_pass_id: str
    person_name: str
    status: str  # valid | invalid | expired | suspended
    title: str
    message: str
    person: Optional[dict] = None


class ScanController:
    STATUS_DISPLAY = {
        "valid": ("VALID GATE PASS", "ACCESS ALLOWED"),
        "invalid": ("INVALID QR CODE", "ACCESS DENIED"),
        "expired": ("EXPIRED GATE PASS", "ACCESS DENIED"),
        "suspended": ("SUSPENDED GATE PASS", "ACCESS DENIED"),
    }

    def __init__(self) -> None:
        self._people = PersonRepository()
        self._history = ScanHistoryRepository()

    def process_scan(
        self,
        raw_qr_text: str,
        scanned_by: Optional[int] = None,
        scanner_type: str = "camera",
    ) -> ScanResult:
        gate_pass_id = normalize_gate_pass_id(raw_qr_text)
        person = self._people.get_by_gate_pass_id(gate_pass_id) if gate_pass_id else None

        if not gate_pass_id or not person:
            status = "invalid"
            person_name = "Unknown"
            notes = f"Raw scan: {raw_qr_text[:120]}" if raw_qr_text else "Empty scan"
        elif person["status"] == "expired":
            status = "expired"
            person_name = PersonRepository.full_name(person)
            notes = None
        elif person["status"] == "suspended":
            status = "suspended"
            person_name = PersonRepository.full_name(person)
            notes = None
        else:
            status = "valid"
            person_name = PersonRepository.full_name(person)
            notes = None

        title, message = self.STATUS_DISPLAY[status]

        self._history.record(
            gate_pass_id=gate_pass_id or None,
            person_name=person_name,
            status=status,
            scanner_type=scanner_type,
            scanned_by=scanned_by,
            notes=notes,
        )

        return ScanResult(
            gate_pass_id=gate_pass_id or "—",
            person_name=person_name,
            status=status,
            title=title,
            message=message,
            person=person,
        )
