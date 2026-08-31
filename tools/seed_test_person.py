"""
Create one test person (GP-0001) and a QR code for camera testing.
Run once:  py tools/seed_test_person.py
"""

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from database.schema import initialize_database
from database.connection import db_session
from qr.generator import generate_qr_image


def main() -> None:
    initialize_database()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    gate_pass_id = "GP-0001"

    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM people WHERE gate_pass_id = ?", (gate_pass_id,)
        ).fetchone()
        if not existing:
            conn.execute(
                """
                INSERT INTO people
                    (gate_pass_id, first_name, last_name, middle_initial,
                     plate_number, tribe_leader, address, status,
                     created_at, updated_at, imported_from)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    gate_pass_id,
                    "Juan",
                    "Dela Cruz",
                    "M",
                    "ABC 1234",
                    "Bro. Pedro Santos",
                    "Tarlac City, Tarlac",
                    "active",
                    now,
                    now,
                    "test_seed",
                ),
            )

    qr_path = generate_qr_image(gate_pass_id)
    print(f"Test person ready: {gate_pass_id}")
    print(f"QR code saved to: {qr_path}")
    print("Open that PNG on your phone and scan it with the app camera.")


if __name__ == "__main__":
    main()
