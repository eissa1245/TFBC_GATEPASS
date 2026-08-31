"""User model and queries."""

from dataclasses import dataclass
from typing import Optional

from database.connection import db_session


@dataclass
class User:
    id: int
    username: str
    role: str
    full_name: str
    is_active: bool


class UserRepository:
    def get_by_role(self, role: str) -> Optional[dict]:
        with db_session() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE role = ? AND is_active = 1 LIMIT 1",
                (role.strip().lower(),),
            ).fetchone()
            return dict(row) if row else None

    def update_last_login(self, user_id: int) -> None:
        from datetime import datetime

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with db_session() as conn:
            conn.execute(
                "UPDATE users SET last_login = ? WHERE id = ?",
                (now, user_id),
            )

    def to_user(self, row: dict) -> User:
        return User(
            id=row["id"],
            username=row["username"],
            role=row["role"],
            full_name=row["full_name"],
            is_active=bool(row["is_active"]),
        )
