"""QR generator page."""

import os
from pathlib import Path

import customtkinter as ctk
from PIL import Image

import config
from models.person import PersonRepository
from qr.service import QRService


class QRView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.repo = PersonRepository()
        self.qr_service = QRService()
        self._preview_image = None
        self._selected_id = None
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(header, text="QR Generator", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e293b").pack(side="left")
        ctk.CTkButton(header, text="Generate Missing", command=self._gen_missing).pack(side="right")
        ctk.CTkButton(header, text="Regenerate All", command=self._gen_all).pack(side="right", padx=(0, 8))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self.list_frame = ctk.CTkScrollableFrame(body, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        self.list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        preview = ctk.CTkFrame(body, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        preview.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(preview, text="QR Preview", font=ctk.CTkFont(size=16, weight="bold"), text_color="#1e293b").pack(pady=(20, 8))
        self.preview_label = ctk.CTkLabel(preview, text="Select a person", text_color="#94a3b8")
        self.preview_label.pack(pady=20)
        self.detail_label = ctk.CTkLabel(preview, text="", font=ctk.CTkFont(size=12), text_color="#475569", wraplength=260)
        self.detail_label.pack(pady=(0, 12))
        ctk.CTkButton(preview, text="Generate for Selected", command=self._gen_selected).pack(pady=(0, 8))
        ctk.CTkButton(preview, text="Open QR Folder", fg_color="#475569", command=lambda: os.startfile(config.QR_CODES_DIR)).pack(pady=(0, 20))

        self.status_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12), text_color="#475569")
        self.status_label.pack(anchor="w", padx=32, pady=(0, 12))

    def refresh(self) -> None:
        for w in self.list_frame.winfo_children():
            w.destroy()
        people = self.repo.list_all()
        if not people:
            ctk.CTkLabel(self.list_frame, text="No people registered yet. Import Excel or add manually.", text_color="#94a3b8").pack(pady=40)
            return

        hdr = ctk.CTkFrame(self.list_frame, fg_color="#f8fafc")
        hdr.pack(fill="x", padx=8, pady=(8, 4))
        for text, width in [("ID", 90), ("Name", 180), ("QR Status", 120)]:
            ctk.CTkLabel(hdr, text=text, width=width, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b").pack(side="left", padx=4, pady=6)

        for person in people:
            has_qr = person.get("qr_code_path") and Path(person["qr_code_path"]).is_file()
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=2)
            ctk.CTkButton(row, text=person["gate_pass_id"], width=90, height=28, fg_color="#e2e8f0", text_color="#1e293b", hover_color="#cbd5e1", command=lambda p=person: self._select(p)).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=PersonRepository.full_name(person), width=180, anchor="w", font=ctk.CTkFont(size=11)).pack(side="left", padx=4)
            ctk.CTkLabel(row, text="Generated" if has_qr else "Missing", width=120, anchor="w", font=ctk.CTkFont(size=11), text_color=config.THEME["success"] if has_qr else config.THEME["warning"]).pack(side="left", padx=4)

    def _select(self, person: dict) -> None:
        self._selected_id = person["id"]
        self.detail_label.configure(text=f"{PersonRepository.full_name(person)}\n{person['gate_pass_id']}")
        qr_path = person.get("qr_code_path") or config.QR_CODES_DIR / f"{person['gate_pass_id']}.png"
        if Path(qr_path).is_file():
            img = Image.open(qr_path)
            self._preview_image = ctk.CTkImage(light_image=img, dark_image=img, size=(200, 200))
            self.preview_label.configure(image=self._preview_image, text="")
        else:
            self.preview_label.configure(image=None, text="No QR yet")

    def _gen_selected(self) -> None:
        if not self._selected_id:
            self.status_label.configure(text="Select a person first.")
            return
        ok, msg = self.qr_service.generate_for_person(self._selected_id)
        self.status_label.configure(text=msg if ok else f"Error: {msg}")
        self.refresh()
        person = self.repo.get_by_id(self._selected_id)
        if person:
            self._select(person)

    def _gen_missing(self) -> None:
        count, _ = self.qr_service.generate_all_missing()
        self.status_label.configure(text=f"Generated {count} missing QR code(s).")
        self.refresh()

    def _gen_all(self) -> None:
        count, _ = self.qr_service.generate_all()
        self.status_label.configure(text=f"Regenerated {count} QR code(s).")
        self.refresh()

    def activate(self) -> None:
        self.refresh()
