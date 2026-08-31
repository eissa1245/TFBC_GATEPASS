"""QR code generation and batch processing."""

from pathlib import Path
from typing import List, Tuple

from models.person import PersonRepository
from qr.generator import generate_qr_image


class QRService:
    def __init__(self) -> None:
        self._people = PersonRepository()

    def generate_for_person(self, person_id: int) -> Tuple[bool, str]:
        person = self._people.get_by_id(person_id)
        if not person:
            return False, "Person not found."

        gate_pass_id = person["gate_pass_id"]
        qr_path = generate_qr_image(gate_pass_id)
        self._people.update_qr_path(person_id, str(qr_path))
        return True, str(qr_path)

    def generate_all_missing(self) -> Tuple[int, List[str]]:
        people = self._people.list_all()
        generated = 0
        paths: List[str] = []
        for person in people:
            qr_path = person.get("qr_code_path")
            if qr_path and Path(qr_path).is_file():
                continue
            ok, path = self.generate_for_person(person["id"])
            if ok:
                generated += 1
                paths.append(path)
        return generated, paths

    def generate_all(self) -> Tuple[int, List[str]]:
        people = self._people.list_all()
        generated = 0
        paths: List[str] = []
        for person in people:
            ok, path = self.generate_for_person(person["id"])
            if ok:
                generated += 1
                paths.append(path)
        return generated, paths
