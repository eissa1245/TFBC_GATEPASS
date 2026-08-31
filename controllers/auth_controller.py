"""Authentication controller."""

import hashlib
from typing import Optional, Tuple

from models.user import User, UserRepository


class AuthController:
    def __init__(self) -> None:
        self._repo = UserRepository()
        self.current_user: Optional[User] = None

    @staticmethod
    def _hash_password(password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def login(self, role: str, password: str) -> Tuple[bool, str]:
        if not role.strip() or not password.strip():
            return False, "Please select a role and enter your password."

        row = self._repo.get_by_role(role)
        if not row:
            return False, "Invalid role or password."

        if row["password_hash"] != self._hash_password(password):
            return False, "Invalid role or password."

        self.current_user = self._repo.to_user(row)
        self._repo.update_last_login(self.current_user.id)
        return True, f"Welcome, {self.current_user.full_name}!"

    def logout(self) -> None:
        self.current_user = None

    @property
    def is_admin(self) -> bool:
        return self.current_user is not None and self.current_user.role == "admin"

    @property
    def is_security(self) -> bool:
        return self.current_user is not None and self.current_user.role == "security"

    @property
    def is_logged_in(self) -> bool:
        return self.current_user is not None
