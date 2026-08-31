"""
Gate Pass Management System — Tarlac First Baptist Church
Phase 1: Foundation, Database, Login, Dashboard
"""

import sys
from pathlib import Path

# Ensure project root is on the path
ROOT = Path(__file__).parent.resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import customtkinter as ctk

import config
from controllers.auth_controller import AuthController
from database.schema import initialize_database
from views.main_window import MainWindow


def main() -> None:
    # Initialize database (creates tables + default users on first run)
    initialize_database()

    auth = AuthController()
    app = MainWindow(auth)
    app.mainloop()


if __name__ == "__main__":
    main()
