"""Scan history data access."""

from datetime import datetime
from typing import List, Optional

from database.connection import db_session


class ScanHistoryRepository:
    def record(
        self,
        gate_pass_id: Optional[str],
        person_name: Optional[str],
        status: str,
        scanner_type: str = "camera",
        scanned_by: Optional[int] = None,
        notes: Optional[str] = None,
    ) -> int:
        now = datetime.now()
        scan_date = now.strftime("%Y-%m-%d")
        scan_time = now.strftime("%H:%M:%S")
        scan_datetime = now.strftime("%Y-%m-%d %H:%M:%S")

        with db_session() as conn:
            cursor = conn.execute(
                """
                INSERT INTO scan_history
                    (gate_pass_id, person_name, scan_date, scan_time, scan_datetime,
                     status, scanner_type, scanned_by, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    gate_pass_id,
                    person_name,
                    scan_date,
                    scan_time,
                    scan_datetime,
                    status,
                    scanner_type,
                    scanned_by,
                    notes,
                ),
            )
            return cursor.lastrowid

    def list_scans(
        self,
        search: str = "",
        status_filter: str = "all",
        date_from: str = "",
        date_to: str = "",
        limit: int = 500,
    ) -> List[dict]:
        query = "SELECT * FROM scan_history WHERE 1=1"
        params: list = []

        if search.strip():
            term = f"%{search.strip()}%"
            query += " AND (gate_pass_id LIKE ? OR person_name LIKE ?)"
            params.extend([term, term])

        if status_filter and status_filter != "all":
            query += " AND status = ?"
            params.append(status_filter)

        if date_from:
            query += " AND scan_date >= ?"
            params.append(date_from)

        if date_to:
            query += " AND scan_date <= ?"
            params.append(date_to)

        query += " ORDER BY scan_datetime DESC LIMIT ?"
        params.append(limit)

        with db_session() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    def count_today(self) -> int:
        today = datetime.now().strftime("%Y-%m-%d")
        with db_session() as conn:
            return conn.execute(
                "SELECT COUNT(*) AS cnt FROM scan_history WHERE scan_date = ?",
                (today,),
            ).fetchone()["cnt"]
