"""Person / gate pass holder data access."""

import re
from datetime import datetime
from typing import List, Optional

import config
from database.connection import db_session


class PersonRepository:
    def get_by_id(self, person_id: int) -> Optional[dict]:
        with db_session() as conn:
            row = conn.execute("SELECT * FROM people WHERE id = ?", (person_id,)).fetchone()
            return dict(row) if row else None

    def get_by_gate_pass_id(self, gate_pass_id: str) -> Optional[dict]:
        with db_session() as conn:
            row = conn.execute(
                "SELECT * FROM people WHERE gate_pass_id = ?",
                (gate_pass_id.strip().upper(),),
            ).fetchone()
            return dict(row) if row else None

    def list_all(self, search: str = "") -> List[dict]:
        query = "SELECT * FROM people WHERE 1=1"
        params: list = []
        if search.strip():
            term = f"%{search.strip()}%"
            query += """
                AND (
                    gate_pass_id LIKE ? OR first_name LIKE ? OR last_name LIKE ?
                    OR plate_number LIKE ? OR tribe_leader LIKE ? OR address LIKE ?
                )
            """
            params.extend([term] * 6)
        query += " ORDER BY last_name ASC, first_name ASC"
        with db_session() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def next_gate_pass_id(self) -> str:
        with db_session() as conn:
            rows = conn.execute("SELECT gate_pass_id FROM people").fetchall()
        max_num = 0
        pattern = re.compile(rf"^{config.ID_PREFIX}-(\d+)$", re.IGNORECASE)
        for row in rows:
            match = pattern.match(row["gate_pass_id"])
            if match:
                max_num = max(max_num, int(match.group(1)))
        return f"{config.ID_PREFIX}-{(max_num + 1):0{config.ID_PAD}d}"

    def create(self, data: dict) -> int:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with db_session() as conn:
            cursor = conn.execute(
                """
                INSERT INTO people
                    (gate_pass_id, first_name, last_name, middle_initial,
                     plate_number, tribe_leader, address, photo_path, status,
                     qr_code_path, created_at, updated_at, imported_from)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["gate_pass_id"].upper(),
                    data.get("first_name", "").strip(),
                    data.get("last_name", "").strip(),
                    (data.get("middle_initial") or "").strip(),
                    (data.get("plate_number") or "").strip(),
                    (data.get("tribe_leader") or "").strip(),
                    (data.get("address") or "").strip(),
                    data.get("photo_path"),
                    data.get("status", "active"),
                    data.get("qr_code_path"),
                    now,
                    now,
                    data.get("imported_from"),
                ),
            )
            return cursor.lastrowid

    def update(self, person_id: int, data: dict) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with db_session() as conn:
            conn.execute(
                """
                UPDATE people SET
                    first_name = ?, last_name = ?, middle_initial = ?,
                    plate_number = ?, tribe_leader = ?, address = ?,
                    photo_path = ?, status = ?, qr_code_path = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    data.get("first_name", "").strip(),
                    data.get("last_name", "").strip(),
                    (data.get("middle_initial") or "").strip(),
                    (data.get("plate_number") or "").strip(),
                    (data.get("tribe_leader") or "").strip(),
                    (data.get("address") or "").strip(),
                    data.get("photo_path"),
                    data.get("status", "active"),
                    data.get("qr_code_path"),
                    now,
                    person_id,
                ),
            )

    def update_qr_path(self, person_id: int, qr_path: str) -> None:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with db_session() as conn:
            conn.execute(
                "UPDATE people SET qr_code_path = ?, updated_at = ? WHERE id = ?",
                (qr_path, now, person_id),
            )

    def delete(self, person_id: int) -> None:
        with db_session() as conn:
            conn.execute("DELETE FROM people WHERE id = ?", (person_id,))

    def count(self) -> int:
        with db_session() as conn:
            return conn.execute("SELECT COUNT(*) AS cnt FROM people").fetchone()["cnt"]

    @staticmethod
    def full_name(person: dict) -> str:
        parts = [
            person.get("first_name", ""),
            person.get("middle_initial", ""),
            person.get("last_name", ""),
        ]
        mi = f"{parts[1]}." if parts[1] else ""
        return " ".join(p for p in [parts[0], mi, parts[2]] if p).replace("  ", " ").strip()
