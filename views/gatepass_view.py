"""Gate Pass Word / PDF generator page."""

import os
import tkinter.messagebox as messagebox

import customtkinter as ctk
from PIL import Image

import config
from gatepass.card_spec import CARD_HEIGHT_MM, CARD_WIDTH_MM
from gatepass.docx_generator import GatePassDocxGenerator
from models.person import PersonRepository
from qr.service import QRService


class GatePassView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.repo = PersonRepository()
        self.generator = GatePassDocxGenerator()
        self.qr_service = QRService()
        self._selected_id = None
        self._preview_image = None
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(
            header,
            text="Gate Pass Generator",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#1e293b",
        ).pack(side="left")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self.list_frame = ctk.CTkScrollableFrame(
            body,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=config.THEME["card_border"],
        )
        self.list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        panel = ctk.CTkFrame(
            body,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=config.THEME["card_border"],
        )
        panel.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            panel,
            text="Print-ready ID Card",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#1e293b",
        ).pack(pady=(20, 4))
        ctk.CTkLabel(
            panel,
            text=f"ISO ID-1 size  {CARD_WIDTH_MM:.2f} mm × {CARD_HEIGHT_MM:.2f} mm\nPortrait · 300 DPI · print at 100%",
            font=ctk.CTkFont(size=12),
            text_color="#64748b",
            justify="center",
        ).pack(pady=(0, 8))

        self.preview_label = ctk.CTkLabel(panel, text="Select a person", text_color="#94a3b8")
        self.preview_label.pack(pady=(4, 8))

        self.detail_label = ctk.CTkLabel(
            panel,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#475569",
            wraplength=280,
            justify="left",
        )
        self.detail_label.pack(padx=20, pady=(0, 12))

        ctk.CTkButton(panel, text="Generate Word + PDF", command=self._generate).pack(pady=(0, 8))
        ctk.CTkButton(
            panel,
            text="Open Exports Folder",
            fg_color="#475569",
            command=lambda: os.startfile(config.EXPORTS_DIR),
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            panel,
            text="In Word/PDF: File → Print → Scale: 100% or Actual Size.\nDo not choose Fit to Page.",
            font=ctk.CTkFont(size=11),
            text_color="#64748b",
            wraplength=260,
            justify="center",
        ).pack(padx=16, pady=(0, 8))

        self.status_label = ctk.CTkLabel(
            panel,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#475569",
            wraplength=260,
        )
        self.status_label.pack(padx=20, pady=(0, 20))

    def refresh(self) -> None:
        for w in self.list_frame.winfo_children():
            w.destroy()
        people = self.repo.list_all()
        if not people:
            ctk.CTkLabel(self.list_frame, text="No people registered yet.", text_color="#94a3b8").pack(pady=40)
            return
        for person in people:
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=2)
            ctk.CTkButton(
                row,
                text=f"{person['gate_pass_id']} — {PersonRepository.full_name(person)}",
                anchor="w",
                fg_color="#f8fafc",
                text_color="#1e293b",
                hover_color="#e2e8f0",
                command=lambda p=person: self._select(p),
            ).pack(fill="x")

    def _select(self, person: dict) -> None:
        self._selected_id = person["id"]
        self.detail_label.configure(
            text=(
                f"ID: {person['gate_pass_id']}\n"
                f"Name: {PersonRepository.full_name(person)}\n"
                f"Plate: {person.get('plate_number') or '—'}\n"
                f"Leader: {person.get('tribe_leader') or '—'}"
            )
        )
        self.qr_service.generate_for_person(person["id"])
        preview = self.generator.render_preview(person["id"])
        if preview is None:
            return
        preview = preview.copy()
        preview.thumbnail((220, 350), Image.Resampling.LANCZOS)
        self._preview_image = ctk.CTkImage(
            light_image=preview,
            dark_image=preview,
            size=preview.size,
        )
        self.preview_label.configure(image=self._preview_image, text="")

    def _generate(self) -> None:
        if not self._selected_id:
            messagebox.showwarning("Select Person", "Please select a person first.")
            return
        self.qr_service.generate_for_person(self._selected_id)
        ok, message = self.generator.generate(self._selected_id)
        self.status_label.configure(
            text=message,
            text_color=config.THEME["success"] if ok else config.THEME["danger"],
        )
        if ok:
            messagebox.showinfo("Gate Pass Created", message)
            person = self.repo.get_by_id(self._selected_id)
            if person:
                self._select(person)

    def activate(self) -> None:
        self.refresh()
