"""Dashboard statistics queries."""

from datetime import date

from database.connection import db_session


class DashboardRepository:
    def get_stats(self) -> dict:
        today = date.today().isoformat()

        with db_session() as conn:
            total_people = conn.execute(
                "SELECT COUNT(*) AS cnt FROM people"
            ).fetchone()["cnt"]

            active_passes = conn.execute(
                "SELECT COUNT(*) AS cnt FROM people WHERE status = 'active'"
            ).fetchone()["cnt"]

            today_scans = conn.execute(
                "SELECT COUNT(*) AS cnt FROM scan_history WHERE scan_date = ?",
                (today,),
            ).fetchone()["cnt"]

            invalid_scans = conn.execute(
                """
                SELECT COUNT(*) AS cnt FROM scan_history
                WHERE scan_date = ? AND status IN ('invalid', 'expired', 'suspended')
                """,
                (today,),
            ).fetchone()["cnt"]

            recent_scans = conn.execute(
                """
                SELECT gate_pass_id, person_name, scan_date, scan_time, status, scanner_type
                FROM scan_history
                ORDER BY scan_datetime DESC
                LIMIT 10
                """
            ).fetchall()

        return {
            "total_people": total_people,
            "active_passes": active_passes,
            "today_scans": today_scans,
            "invalid_scans": invalid_scans,
            "recent_scans": [dict(row) for row in recent_scans],
        }
