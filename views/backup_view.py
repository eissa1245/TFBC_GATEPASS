"""Backup and restore page."""

import os
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox

import customtkinter as ctk

import config
from database.backup import BackupManager


class BackupView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.manager = BackupManager()
        self._build_ui()
        self.refresh_list()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(header, text="Backup / Restore", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e293b").pack(side="left")

        card = ctk.CTkFrame(self, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        card.pack(fill="x", padx=32, pady=(0, 16))

        ctk.CTkLabel(card, text="Create a backup of the database, photos, and QR codes.", font=ctk.CTkFont(size=13), text_color="#64748b").pack(anchor="w", padx=20, pady=(20, 12))

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=(0, 12))
        ctk.CTkButton(btns, text="Create Backup", fg_color=config.THEME["success"], command=self._create).pack(side="left")
        ctk.CTkButton(btns, text="Restore Backup", fg_color=config.THEME["danger"], command=self._restore).pack(side="left", padx=(12, 0))
        ctk.CTkButton(btns, text="Open Backups Folder", fg_color="#475569", command=lambda: os.startfile(config.BACKUPS_DIR)).pack(side="left", padx=(12, 0))

        self.status_label = ctk.CTkLabel(card, text="", font=ctk.CTkFont(size=12), text_color="#475569", wraplength=800, justify="left")
        self.status_label.pack(anchor="w", padx=20, pady=(0, 12))

        ctk.CTkLabel(card, text="Recent backups:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#334155").pack(anchor="w", padx=20)
        self.list_frame = ctk.CTkScrollableFrame(card, height=180, fg_color="#f8fafc")
        self.list_frame.pack(fill="x", padx=20, pady=(8, 20))

    def refresh_list(self) -> None:
        for w in self.list_frame.winfo_children():
            w.destroy()
        backups = self.manager.list_backups()
        if not backups:
            ctk.CTkLabel(self.list_frame, text="No backups yet.", text_color="#94a3b8").pack(pady=20)
            return
        for path in backups[:10]:
            ctk.CTkLabel(self.list_frame, text=path, anchor="w", font=ctk.CTkFont(size=11), text_color="#475569").pack(fill="x", padx=8, pady=2)

    def _create(self) -> None:
        ok, message = self.manager.create_backup()
        self.status_label.configure(text=message, text_color=config.THEME["success"] if ok else config.THEME["danger"])
        if ok:
            messagebox.showinfo("Backup Created", message)
        self.refresh_list()

    def _restore(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Backup File",
            initialdir=str(config.BACKUPS_DIR),
            filetypes=[("Zip backups", "*.zip"), ("All files", "*.*")],
        )
        if not path:
            return
        if not messagebox.askyesno("Confirm Restore", "This will replace the current database. Continue?"):
            return
        ok, message = self.manager.restore_backup(path)
        self.status_label.configure(text=message, text_color=config.THEME["success"] if ok else config.THEME["danger"])
        if ok:
            messagebox.showinfo("Restore Complete", message)
