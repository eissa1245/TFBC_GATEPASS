"""Login screen."""

import customtkinter as ctk

import config
from controllers.auth_controller import AuthController

ROLE_OPTIONS = {
    "Administrator": "admin",
    "Security Guard": "security",
}


class LoginView(ctk.CTkFrame):
    def __init__(self, master, auth: AuthController, on_success, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.auth = auth
        self.on_success = on_success
        self._build_ui()

    def _build_ui(self) -> None:
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.place(relx=0.5, rely=0.5, anchor="center")

        card = ctk.CTkFrame(
            container,
            width=420,
            height=460,
            corner_radius=16,
            fg_color="#ffffff",
            border_width=1,
            border_color=config.THEME["card_border"],
        )
        card.pack()
        card.pack_propagate(False)

        # Header
        ctk.CTkLabel(card, text="⛪", font=ctk.CTkFont(size=48)).pack(pady=(36, 4))
        ctk.CTkLabel(
            card,
            text=config.CHURCH_NAME,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#1e293b",
            wraplength=360,
        ).pack()
        ctk.CTkLabel(
            card,
            text=config.APP_NAME,
            font=ctk.CTkFont(size=13),
            text_color="#64748b",
        ).pack(pady=(4, 24))

        ctk.CTkLabel(
            card,
            text="Sign in to continue",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#334155",
        ).pack(anchor="w", padx=40)

        # Role
        ctk.CTkLabel(
            card, text="Role", font=ctk.CTkFont(size=12), text_color="#64748b"
        ).pack(anchor="w", padx=40, pady=(20, 4))
        self.role_var = ctk.StringVar(value="Administrator")
        self.role_menu = ctk.CTkOptionMenu(
            card,
            values=list(ROLE_OPTIONS.keys()),
            variable=self.role_var,
            height=42,
            width=340,
        )
        self.role_menu.pack(padx=40)

        # Password
        ctk.CTkLabel(
            card, text="Password", font=ctk.CTkFont(size=12), text_color="#64748b"
        ).pack(anchor="w", padx=40, pady=(16, 4))
        self.password_entry = ctk.CTkEntry(
            card, placeholder_text="Enter password", show="•", height=42, width=340
        )
        self.password_entry.pack(padx=40)
        self.password_entry.bind("<Return>", lambda _e: self._attempt_login())

        # Error message
        self.error_label = ctk.CTkLabel(
            card, text="", font=ctk.CTkFont(size=12), text_color=config.THEME["danger"]
        )
        self.error_label.pack(pady=(12, 0))

        # Login button
        ctk.CTkButton(
            card,
            text="Sign In",
            height=44,
            width=340,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._attempt_login,
        ).pack(pady=(8, 16))

        # Demo credentials hint
        hint_frame = ctk.CTkFrame(card, fg_color="#f8fafc", corner_radius=8)
        hint_frame.pack(fill="x", padx=40, pady=(0, 24))

        ctk.CTkLabel(
            hint_frame,
            text="Demo Passwords (Phase 1)",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#475569",
        ).pack(anchor="w", padx=12, pady=(10, 4))

        ctk.CTkLabel(
            hint_frame,
            text="Administrator password: admin123\nSecurity Guard password: guard123",
            font=ctk.CTkFont(size=11),
            text_color="#64748b",
            justify="left",
        ).pack(anchor="w", padx=12, pady=(0, 10))

    def _attempt_login(self) -> None:
        role_label = self.role_var.get()
        role = ROLE_OPTIONS.get(role_label, "admin")
        password = self.password_entry.get()
        success, message = self.auth.login(role, password)

        if success:
            self.error_label.configure(text="")
            self.on_success()
        else:
            self.error_label.configure(text=message)

    def reset(self) -> None:
        self.role_var.set("Administrator")
        self.password_entry.delete(0, "end")
        self.error_label.configure(text="")
        self.password_entry.focus()
