"""Application configuration for Gate Pass Management System."""

from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.resolve()
DATABASE_PATH = BASE_DIR / "gatepass.db"
ASSETS_DIR = BASE_DIR / "assets"
PHOTOS_DIR = BASE_DIR / "photos"
QR_CODES_DIR = BASE_DIR / "qr_codes"
EXPORTS_DIR = BASE_DIR / "exports"
BACKUPS_DIR = BASE_DIR / "backups"

# Ensure runtime folders exist
for folder in (PHOTOS_DIR, QR_CODES_DIR, EXPORTS_DIR, BACKUPS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# Application branding
APP_NAME = "Gate Pass Management System"
CHURCH_NAME = "Tarlac First Baptist Church"
APP_VERSION = "1.0.0 — Full Release"

# UI theme — blue/white church & security style
THEME = {
    "appearance_mode": "light",
    "color_theme": "blue",
    "sidebar_bg": "#1e3a5f",
    "sidebar_hover": "#2a5080",
    "sidebar_active": "#2563eb",
    "sidebar_text": "#ffffff",
    "sidebar_muted": "#94a3b8",
    "card_bg": "#ffffff",
    "card_border": "#e2e8f0",
    "success": "#16a34a",
    "danger": "#dc2626",
    "warning": "#d97706",
    "info": "#2563eb",
}

# Window defaults
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 780
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 640

# ID format (used in later phases)
ID_PREFIX = "GP"
ID_PAD = 4
