# Gate Pass Management System

**Tarlac First Baptist Church** — Local desktop app for managing gate passes, QR codes, and scan history.

## Phase 1 Status

- Project structure and configuration
- SQLite database with `users`, `people`, and `scan_history` tables
- Login screen (Admin + Security Guard demo accounts)
- Main window with sidebar navigation
- Dashboard with stat cards and recent activity table

## Requirements

- Python 3.10 or newer
- Windows 10/11

## Installation

Open **PowerShell** or **Command Prompt** in the project folder:

```powershell
cd C:\Users\eissa\Desktop\Gatepass

# Create a virtual environment (recommended)
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

If PowerShell blocks activation, run once:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Run the App

```powershell
python main.py
```

## Demo Login Accounts

| Role            | Username | Password  |
|-----------------|----------|-----------|
| Administrator   | admin    | admin123  |
| Security Guard  | guard    | guard123  |

## Phase 1 Testing Checklist

1. Run `python main.py` — login screen should appear
2. Log in as **admin** / **admin123** — dashboard opens with sidebar
3. Confirm four stat cards show **0** (empty database)
4. Click each sidebar item — Dashboard works; others show "Coming Soon"
5. Click **Refresh** on the dashboard — no errors
6. Click **Logout** — returns to login screen
7. Log in as **guard** / **guard123** — same access for Phase 1
8. Close and reopen the app — login still works (database persists)

## Project Structure

```
Gatepass/
├── main.py                 # Entry point
├── config.py               # Paths, theme, settings
├── requirements.txt
├── gatepass.db             # Created on first run
├── database/               # SQLite connection & schema
├── models/                 # Data access layer
├── controllers/            # Business logic
├── views/                  # CustomTkinter UI
├── qr/ excel/ gatepass/ scanner/   # Future phases
├── photos/ qr_codes/ exports/ backups/
└── assets/                 # Church logo (Phase 6)
```

## Next Phase

**Phase 2 — Excel Import:** Upload Google Forms Excel, preview, validate, import into SQLite.
