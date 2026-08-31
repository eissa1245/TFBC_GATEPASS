"""Scan history page."""

import customtkinter as ctk

import config
from models.scan_history import ScanHistoryRepository


class HistoryView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.repo = ScanHistoryRepository()
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(header, text="Scan History", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e293b").pack(side="left")

        filters = ctk.CTkFrame(self, fg_color="transparent")
        filters.pack(fill="x", padx=32, pady=(0, 8))

        self.search_entry = ctk.CTkEntry(filters, placeholder_text="Search ID or name", width=180)
        self.search_entry.pack(side="left")
        self.status_var = ctk.StringVar(value="all")
        ctk.CTkOptionMenu(filters, values=["all", "valid", "invalid", "expired", "suspended"], variable=self.status_var, width=120).pack(side="left", padx=(8, 0))
        self.date_from = ctk.CTkEntry(filters, placeholder_text="From YYYY-MM-DD", width=130)
        self.date_from.pack(side="left", padx=(8, 0))
        self.date_to = ctk.CTkEntry(filters, placeholder_text="To YYYY-MM-DD", width=130)
        self.date_to.pack(side="left", padx=(8, 0))
        ctk.CTkButton(filters, text="Filter", width=80, command=self.refresh).pack(side="left", padx=(8, 0))
        ctk.CTkButton(filters, text="Refresh", width=80, command=self.refresh).pack(side="left", padx=(8, 0))

        self.table = ctk.CTkScrollableFrame(self, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        self.table.pack(fill="both", expand=True, padx=32, pady=(0, 24))

    def refresh(self) -> None:
        scans = self.repo.list_scans(
            self.search_entry.get(),
            self.status_var.get(),
            self.date_from.get().strip(),
            self.date_to.get().strip(),
        )
        for w in self.table.winfo_children():
            w.destroy()

        if not scans:
            ctk.CTkLabel(self.table, text="No scan records found.", text_color="#94a3b8").pack(pady=40)
            return

        hdr = ctk.CTkFrame(self.table, fg_color="#f8fafc")
        hdr.pack(fill="x", padx=8, pady=(8, 4))
        for text, width in [("ID", 100), ("Name", 160), ("Date", 100), ("Time", 80), ("Status", 90), ("Scanner", 80)]:
            ctk.CTkLabel(hdr, text=text, width=width, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b").pack(side="left", padx=4, pady=6)

        colors = {"valid": config.THEME["success"], "invalid": config.THEME["danger"], "expired": config.THEME["warning"], "suspended": config.THEME["danger"]}
        for scan in scans:
            row = ctk.CTkFrame(self.table, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=2)
            status = scan.get("status", "").upper()
            values = [scan.get("gate_pass_id") or "—", scan.get("person_name") or "—", scan.get("scan_date"), scan.get("scan_time"), status, scan.get("scanner_type", "").upper()]
            widths = [100, 160, 100, 80, 90, 80]
            for val, width in zip(values, widths):
                color = colors.get(scan.get("status", ""), "#334155") if val == status else "#334155"
                ctk.CTkLabel(row, text=str(val), width=width, anchor="w", font=ctk.CTkFont(size=11), text_color=color).pack(side="left", padx=4)

    def activate(self) -> None:
        self.refresh()
