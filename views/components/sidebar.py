"""Sidebar navigation component."""

from typing import Callable, Dict, List, Optional

import customtkinter as ctk

import config


class Sidebar(ctk.CTkFrame):
    """Left sidebar with navigation buttons."""

    NAV_ITEMS: List[dict] = [
        {"id": "dashboard", "label": "Dashboard", "icon": "📊"},
        {"id": "import", "label": "Excel Import", "icon": "📥", "phase": 2},
        {"id": "people", "label": "People Database", "icon": "👥", "phase": 3},
        {"id": "qr", "label": "QR Generator", "icon": "🔲", "phase": 4},
        {"id": "scanner", "label": "QR Scanner", "icon": "📷", "phase": 5},
        {"id": "gatepass", "label": "Gate Pass", "icon": "🪪", "phase": 6},
        {"id": "history", "label": "Scan History", "icon": "📋", "phase": 7},
        {"id": "export", "label": "Excel Export", "icon": "📤", "phase": 8},
        {"id": "backup", "label": "Backup / Restore", "icon": "💾", "phase": 10},
    ]

    def __init__(
        self,
        master,
        on_navigate: Callable[[str], None],
        on_logout: Callable[[], None],
        user_display: str = "",
        user_role: str = "",
        **kwargs,
    ):
        super().__init__(master, width=240, corner_radius=0, fg_color=config.THEME["sidebar_bg"], **kwargs)
        self.pack_propagate(False)
        self.on_navigate = on_navigate
        self.on_logout = on_logout
        self._buttons: Dict[str, ctk.CTkButton] = {}
        self._active_id = "dashboard"

        self._build_header()
        self._build_user_info(user_display, user_role)
        self._build_nav()
        self._build_footer()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(24, 8))

        ctk.CTkLabel(
            header,
            text="⛪",
            font=ctk.CTkFont(size=36),
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=config.CHURCH_NAME,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=config.THEME["sidebar_text"],
            wraplength=200,
            justify="left",
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkLabel(
            header,
            text="Gate Pass System",
            font=ctk.CTkFont(size=11),
            text_color=config.THEME["sidebar_muted"],
        ).pack(anchor="w")

    def _build_user_info(self, display: str, role: str) -> None:
        box = ctk.CTkFrame(self, fg_color=config.THEME["sidebar_hover"], corner_radius=8)
        box.pack(fill="x", padx=16, pady=(12, 16))

        ctk.CTkLabel(
            box,
            text=f"👤 {display}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.THEME["sidebar_text"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(10, 2))

        role_label = "Administrator" if role == "admin" else "Security Guard"
        ctk.CTkLabel(
            box,
            text=role_label,
            font=ctk.CTkFont(size=11),
            text_color=config.THEME["sidebar_muted"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 10))

    def _build_nav(self) -> None:
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, padx=12, pady=4)

        ctk.CTkLabel(
            nav_frame,
            text="NAVIGATION",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=config.THEME["sidebar_muted"],
            anchor="w",
        ).pack(fill="x", padx=8, pady=(0, 8))

        for item in self.NAV_ITEMS:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {item['icon']}  {item['label']}",
                anchor="w",
                height=38,
                corner_radius=8,
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                text_color=config.THEME["sidebar_text"],
                hover_color=config.THEME["sidebar_hover"],
                command=lambda nav_id=item["id"]: self._handle_click(nav_id),
            )
            btn.pack(fill="x", pady=2)
            self._buttons[item["id"]] = btn

        self.set_active("dashboard")

    def _build_footer(self) -> None:
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=16)

        ctk.CTkButton(
            footer,
            text="  🚪  Logout",
            anchor="w",
            height=38,
            corner_radius=8,
            font=ctk.CTkFont(size=13),
            fg_color="#991b1b",
            hover_color="#7f1d1d",
            command=self.on_logout,
        ).pack(fill="x")

        ctk.CTkLabel(
            footer,
            text=config.APP_VERSION,
            font=ctk.CTkFont(size=10),
            text_color=config.THEME["sidebar_muted"],
        ).pack(pady=(8, 0))

    def _handle_click(self, nav_id: str) -> None:
        self.set_active(nav_id)
        self.on_navigate(nav_id)

    def set_active(self, nav_id: str) -> None:
        self._active_id = nav_id
        for item_id, btn in self._buttons.items():
            if item_id == nav_id:
                btn.configure(fg_color=config.THEME["sidebar_active"])
            else:
                btn.configure(fg_color="transparent")

    def set_enabled_items(self, enabled_ids: Optional[List[str]] = None) -> None:
        """Disable nav items not in enabled_ids (for role-based access later)."""
        enabled = set(enabled_ids or [item["id"] for item in self.NAV_ITEMS])
        for item_id, btn in self._buttons.items():
            if item_id in enabled:
                btn.configure(state="normal")
            else:
                btn.configure(state="disabled")
