"""Dashboard page with statistics cards and recent activity."""

import customtkinter as ctk

import config
from models.dashboard import DashboardRepository


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.repo = DashboardRepository()
        self._stat_labels = {}
        self._activity_frame = None
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        # Page header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 16))

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#1e293b",
        ).pack(side="left")

        self.refresh_btn = ctk.CTkButton(
            header,
            text="↻  Refresh",
            width=100,
            height=34,
            fg_color=config.THEME["info"],
            command=self.refresh,
        )
        self.refresh_btn.pack(side="right")

        # Stat cards row
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", padx=32, pady=(0, 20))
        cards_frame.columnconfigure((0, 1, 2, 3), weight=1)

        card_defs = [
            ("total_people", "Total Registered", "👥", config.THEME["info"]),
            ("active_passes", "Active Passes", "✅", config.THEME["success"]),
            ("today_scans", "Today's Scans", "📷", "#7c3aed"),
            ("invalid_scans", "Invalid Scans Today", "⚠️", config.THEME["danger"]),
        ]

        for col, (key, title, icon, color) in enumerate(card_defs):
            card = self._create_stat_card(cards_frame, title, icon, color)
            card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 8, 0))
            self._stat_labels[key] = card.value_label

        # Recent activity section
        activity_section = ctk.CTkFrame(
            self,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=config.THEME["card_border"],
        )
        activity_section.pack(fill="both", expand=True, padx=32, pady=(0, 24))

        act_header = ctk.CTkFrame(activity_section, fg_color="transparent")
        act_header.pack(fill="x", padx=20, pady=(16, 8))

        ctk.CTkLabel(
            act_header,
            text="Recent Scan Activity",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#1e293b",
        ).pack(side="left")

        self._activity_frame = ctk.CTkFrame(activity_section, fg_color="transparent")
        self._activity_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        # Phase notice
        notice = ctk.CTkFrame(self, fg_color="#eff6ff", corner_radius=8)
        notice.pack(fill="x", padx=32, pady=(0, 24))

        ctk.CTkLabel(
            notice,
            text="ℹ️  All modules are active. Import people from Excel, generate QR codes and Gate Pass IDs, scan at the gate, and export or backup your data.",
            font=ctk.CTkFont(size=12),
            text_color="#1d4ed8",
            wraplength=900,
            justify="left",
        ).pack(padx=16, pady=12, anchor="w")

    def _create_stat_card(self, parent, title: str, icon: str, accent: str):
        card = ctk.CTkFrame(
            parent,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=config.THEME["card_border"],
        )

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(16, 4))

        ctk.CTkLabel(top, text=icon, font=ctk.CTkFont(size=22)).pack(side="left")
        ctk.CTkLabel(
            top,
            text=title,
            font=ctk.CTkFont(size=12),
            text_color="#64748b",
        ).pack(side="left", padx=(8, 0))

        value_label = ctk.CTkLabel(
            card,
            text="0",
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color=accent,
        )
        value_label.pack(anchor="w", padx=16, pady=(4, 16))

        card.value_label = value_label
        return card

    def refresh(self) -> None:
        stats = self.repo.get_stats()

        self._stat_labels["total_people"].configure(text=str(stats["total_people"]))
        self._stat_labels["active_passes"].configure(text=str(stats["active_passes"]))
        self._stat_labels["today_scans"].configure(text=str(stats["today_scans"]))
        self._stat_labels["invalid_scans"].configure(text=str(stats["invalid_scans"]))

        self._render_activity(stats["recent_scans"])

    def _render_activity(self, scans: list) -> None:
        for widget in self._activity_frame.winfo_children():
            widget.destroy()

        if not scans:
            ctk.CTkLabel(
                self._activity_frame,
                text="No scan activity yet. Scans will appear here after Phase 5.",
                font=ctk.CTkFont(size=13),
                text_color="#94a3b8",
            ).pack(pady=40)
            return

        # Table header
        header = ctk.CTkFrame(self._activity_frame, fg_color="#f8fafc", corner_radius=6)
        header.pack(fill="x", pady=(0, 4))
        cols = [("ID", 120), ("Name", 180), ("Date", 100), ("Time", 80), ("Status", 100), ("Scanner", 80)]
        for text, width in cols:
            ctk.CTkLabel(
                header,
                text=text,
                width=width,
                anchor="w",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#64748b",
            ).pack(side="left", padx=8, pady=8)

        status_colors = {
            "valid": config.THEME["success"],
            "invalid": config.THEME["danger"],
            "expired": config.THEME["warning"],
            "suspended": config.THEME["danger"],
        }

        for scan in scans:
            row = ctk.CTkFrame(self._activity_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)

            values = [
                (scan.get("gate_pass_id") or "—", 120),
                (scan.get("person_name") or "—", 180),
                (scan.get("scan_date") or "—", 100),
                (scan.get("scan_time") or "—", 80),
                (scan.get("status", "").upper(), 100),
                (scan.get("scanner_type", "").upper(), 80),
            ]

            for text, width in values:
                color = "#334155"
                if text in ("VALID", "INVALID", "EXPIRED", "SUSPENDED"):
                    color = status_colors.get(text.lower(), "#334155")
                ctk.CTkLabel(
                    row,
                    text=text,
                    width=width,
                    anchor="w",
                    font=ctk.CTkFont(size=12),
                    text_color=color,
                ).pack(side="left", padx=8, pady=6)
