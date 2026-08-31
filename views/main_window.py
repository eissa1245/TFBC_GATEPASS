"""Main application window with sidebar and page routing."""

import customtkinter as ctk

import config
from controllers.auth_controller import AuthController
from views.backup_view import BackupView
from views.components.sidebar import Sidebar
from views.dashboard_view import DashboardView
from views.export_view import ExportView
from views.gatepass_view import GatePassView
from views.history_view import HistoryView
from views.import_view import ImportView
from views.login_view import LoginView
from views.people_view import PeopleView
from views.qr_view import QRView
from views.scanner_view import ScannerView

# Security guard: view + scan only (no modify/export/backup)
ADMIN_PAGES = [
    "dashboard", "import", "people", "qr", "scanner",
    "gatepass", "history", "export", "backup",
]
SECURITY_PAGES = ["dashboard", "people", "scanner", "history"]


class MainWindow(ctk.CTk):
    def __init__(self, auth: AuthController):
        super().__init__()
        self.auth = auth
        self._pages: dict = {}
        self._current_page_id: str | None = None

        self.title(f"{config.APP_NAME} — {config.CHURCH_NAME}")
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.minsize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)

        ctk.set_appearance_mode(config.THEME["appearance_mode"])
        ctk.set_default_color_theme(config.THEME["color_theme"])

        self._container = ctk.CTkFrame(self, fg_color="#f1f5f9", corner_radius=0)
        self._container.pack(fill="both", expand=True)

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._show_login()

    def _clear_container(self) -> None:
        for widget in self._container.winfo_children():
            widget.destroy()
        self._pages.clear()
        self._current_page_id = None

    def _show_login(self) -> None:
        self._clear_container()
        login = LoginView(self._container, self.auth, on_success=self._show_main_app)
        login.pack(fill="both", expand=True)
        login.reset()

    def _show_main_app(self) -> None:
        self._clear_container()

        user = self.auth.current_user
        if not user:
            self._show_login()
            return

        is_admin = self.auth.is_admin
        allowed = ADMIN_PAGES if is_admin else SECURITY_PAGES

        self.sidebar = Sidebar(
            self._container,
            on_navigate=self._navigate,
            on_logout=self._logout,
            user_display=user.full_name,
            user_role=user.role,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.set_enabled_items(allowed)

        self.content = ctk.CTkFrame(self._container, fg_color="#f1f5f9", corner_radius=0)
        self.content.pack(side="left", fill="both", expand=True)

        readonly_people = not is_admin

        self._pages["dashboard"] = DashboardView(self.content)
        self._pages["import"] = ImportView(self.content)
        self._pages["people"] = PeopleView(self.content, self.auth, readonly=readonly_people)
        self._pages["qr"] = QRView(self.content)
        self._pages["scanner"] = ScannerView(self.content, self.auth)
        self._pages["gatepass"] = GatePassView(self.content)
        self._pages["history"] = HistoryView(self.content)
        self._pages["export"] = ExportView(self.content)
        self._pages["backup"] = BackupView(self.content)

        self._navigate("dashboard")

    def _navigate(self, page_id: str) -> None:
        allowed = ADMIN_PAGES if self.auth.is_admin else SECURITY_PAGES
        if page_id not in allowed:
            return

        if self._current_page_id:
            current = self._pages.get(self._current_page_id)
            if current and hasattr(current, "deactivate"):
                current.deactivate()

        for page in self._pages.values():
            page.pack_forget()

        page = self._pages.get(page_id)
        if page:
            page.pack(fill="both", expand=True)
            if hasattr(page, "activate"):
                page.activate()
            if page_id == "dashboard" and hasattr(page, "refresh"):
                page.refresh()

        self._current_page_id = page_id
        self.sidebar.set_active(page_id)

    def _on_close(self) -> None:
        if self._current_page_id:
            page = self._pages.get(self._current_page_id)
            if page and hasattr(page, "deactivate"):
                page.deactivate()
        self.destroy()

    def _logout(self) -> None:
        if self._current_page_id:
            page = self._pages.get(self._current_page_id)
            if page and hasattr(page, "deactivate"):
                page.deactivate()
        self.auth.logout()
        self._show_login()
