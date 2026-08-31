"""Placeholder pages for upcoming phases."""

import customtkinter as ctk

import config

PHASE_INFO = {
    "import": ("Excel Import", 2, "Upload Google Forms Excel exports, preview records, validate, and import into the database."),
    "people": ("People Database", 3, "Search, view, add, edit, delete, and manage registered people."),
    "qr": ("QR Generator", 4, "Automatically generate unique GP-XXXX IDs and QR codes."),
    "scanner": ("QR Scanner", 5, "Scan QR codes using webcam or USB scanner and display person information."),
    "gatepass": ("Gate Pass Generator", 6, "Generate printable Word (.docx) gate pass IDs with front and back layouts."),
    "history": ("Scan History", 7, "View and filter all recorded scan events."),
    "export": ("Excel Export", 8, "Export registered people and scan history to Excel."),
    "backup": ("Backup / Restore", 10, "Create and restore database backups."),
}


class PlaceholderView(ctk.CTkFrame):
    def __init__(self, master, page_id: str, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        title, phase, description = PHASE_INFO.get(
            page_id, ("Coming Soon", "?", "This feature is under development.")
        )
        self._build(title, phase, description)

    def _build(self, title: str, phase, description: str) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.place(relx=0.5, rely=0.45, anchor="center")

        ctk.CTkLabel(container, text="🚧", font=ctk.CTkFont(size=64)).pack()
        ctk.CTkLabel(
            container,
            text=title,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#1e293b",
        ).pack(pady=(12, 4))

        ctk.CTkLabel(
            container,
            text=f"Phase {phase} — Coming Soon",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=config.THEME["info"],
        ).pack(pady=(0, 12))

        ctk.CTkLabel(
            container,
            text=description,
            font=ctk.CTkFont(size=13),
            text_color="#64748b",
            wraplength=500,
            justify="center",
        ).pack()
