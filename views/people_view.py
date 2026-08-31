"""People database page with CRUD."""

import os
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageOps

import config
from gatepass.docx_generator import GatePassDocxGenerator
from models.person import PersonRepository
from qr.service import QRService


class PersonFormDialog(ctk.CTkToplevel):
    def __init__(self, master, title: str, on_save, person: dict | None = None):
        super().__init__(master)
        self.title(title)
        self.geometry("460x560")
        self.resizable(False, False)
        self.on_save = on_save
        self.person = person or {}
        self.transient(master)
        self.grab_set()

        fields = [
            ("first_name", "First Name *"),
            ("last_name", "Last Name *"),
            ("middle_initial", "Middle Initial"),
            ("plate_number", "Plate Number"),
            ("tribe_leader", "Tribe Leader"),
            ("address", "Address"),
        ]
        self.entries = {}
        for key, label in fields:
            ctk.CTkLabel(self, text=label, anchor="w").pack(fill="x", padx=24, pady=(10, 2))
            entry = ctk.CTkEntry(self, height=36)
            entry.pack(fill="x", padx=24)
            entry.insert(0, self.person.get(key, "") or "")
            self.entries[key] = entry

        ctk.CTkLabel(self, text="Status", anchor="w").pack(fill="x", padx=24, pady=(10, 2))
        self.status_var = ctk.StringVar(value=self.person.get("status", "active"))
        ctk.CTkOptionMenu(self, values=["active", "expired", "suspended"], variable=self.status_var).pack(fill="x", padx=24)

        self.photo_path = self.person.get("photo_path")
        photo_row = ctk.CTkFrame(self, fg_color="transparent")
        photo_row.pack(fill="x", padx=24, pady=(10, 0))
        ctk.CTkButton(photo_row, text="Choose Photo", width=120, command=self._choose_photo).pack(side="left")
        self.photo_label = ctk.CTkLabel(photo_row, text=Path(self.photo_path).name if self.photo_path else "No photo", font=ctk.CTkFont(size=11), text_color="#64748b")
        self.photo_label.pack(side="left", padx=(8, 0))

        ctk.CTkButton(self, text="Save", height=40, command=self._save).pack(fill="x", padx=24, pady=(20, 24))

    def _choose_photo(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp"), ("All", "*.*")])
        if path:
            self.photo_path = path
            self.photo_label.configure(text=Path(path).name)

    def _save(self) -> None:
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        data["status"] = self.status_var.get()
        data["photo_path"] = self.photo_path
        if not data["first_name"] or not data["last_name"]:
            messagebox.showerror("Validation", "First name and last name are required.")
            return
        self.on_save(data)
        self.destroy()


class PeopleView(ctk.CTkFrame):
    def __init__(self, master, auth, readonly: bool = False, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.auth = auth
        self.readonly = readonly
        self.repo = PersonRepository()
        self.qr_service = QRService()
        self.docx_gen = GatePassDocxGenerator()
        self._selected = None
        self._profile_image = None
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(header, text="People Database", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e293b").pack(side="left")

        if not self.readonly:
            ctk.CTkButton(header, text="Add Person", fg_color=config.THEME["success"], command=self._add).pack(side="right")
            ctk.CTkButton(header, text="Delete", fg_color=config.THEME["danger"], command=self._delete).pack(side="right", padx=(0, 8))
            ctk.CTkButton(header, text="Edit", command=self._edit).pack(side="right", padx=(0, 8))

        search_row = ctk.CTkFrame(self, fg_color="transparent")
        search_row.pack(fill="x", padx=32, pady=(0, 8))
        self.search_entry = ctk.CTkEntry(search_row, placeholder_text="Search by name, ID, plate, tribe leader...", width=320)
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", lambda _e: self.refresh())
        ctk.CTkButton(search_row, text="Search", width=80, command=self.refresh).pack(side="left", padx=(8, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self.table = ctk.CTkScrollableFrame(body, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        self.table.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        profile = ctk.CTkFrame(body, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        profile.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(profile, text="Person Profile", font=ctk.CTkFont(size=16, weight="bold"), text_color="#1e293b").pack(pady=(20, 8))
        self.photo_label = ctk.CTkLabel(profile, text="Select a person")
        self.photo_label.pack(pady=8)
        self.profile_text = ctk.CTkLabel(profile, text="", font=ctk.CTkFont(size=12), text_color="#475569", wraplength=280, justify="left")
        self.profile_text.pack(padx=20, pady=(0, 12))

        actions = ctk.CTkFrame(profile, fg_color="transparent")
        actions.pack(fill="x", padx=20, pady=(0, 20))
        ctk.CTkButton(actions, text="View QR", command=self._view_qr).pack(fill="x", pady=2)
        if not self.readonly:
            ctk.CTkButton(actions, text="Generate Gate Pass", command=self._gen_gatepass).pack(fill="x", pady=2)

    def refresh(self) -> None:
        for w in self.table.winfo_children():
            w.destroy()
        people = self.repo.list_all(self.search_entry.get())
        if not people:
            ctk.CTkLabel(self.table, text="No people found.", text_color="#94a3b8").pack(pady=40)
            return

        hdr = ctk.CTkFrame(self.table, fg_color="#f8fafc")
        hdr.pack(fill="x", padx=8, pady=(8, 4))
        for text, width in [("ID", 90), ("Name", 180), ("Plate", 90), ("Leader", 120), ("Status", 80)]:
            ctk.CTkLabel(hdr, text=text, width=width, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b").pack(side="left", padx=4, pady=6)

        for person in people:
            row = ctk.CTkFrame(self.table, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=2)
            ctk.CTkButton(row, text=person["gate_pass_id"], width=90, height=28, fg_color="#e2e8f0", text_color="#1e293b", hover_color="#cbd5e1", command=lambda p=person: self._select(p)).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=PersonRepository.full_name(person), width=180, anchor="w", font=ctk.CTkFont(size=11)).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=person.get("plate_number") or "—", width=90, anchor="w", font=ctk.CTkFont(size=11)).pack(side="left", padx=4)
            ctk.CTkLabel(row, text=person.get("tribe_leader") or "—", width=120, anchor="w", font=ctk.CTkFont(size=11)).pack(side="left", padx=4)
            status = person.get("status", "active").upper()
            color = config.THEME["success"] if status == "ACTIVE" else config.THEME["warning"]
            ctk.CTkLabel(row, text=status, width=80, anchor="w", font=ctk.CTkFont(size=11), text_color=color).pack(side="left", padx=4)

    def _select(self, person: dict) -> None:
        self._selected = person
        text = (
            f"ID: {person['gate_pass_id']}\n"
            f"Name: {PersonRepository.full_name(person)}\n"
            f"Plate: {person.get('plate_number') or '—'}\n"
            f"Leader: {person.get('tribe_leader') or '—'}\n"
            f"Address: {person.get('address') or '—'}\n"
            f"Status: {person.get('status', 'active').upper()}"
        )
        self.profile_text.configure(text=text)
        photo_path = person.get("photo_path")
        if photo_path and Path(photo_path).is_file():
            img = Image.open(photo_path).convert("RGB")
            img = ImageOps.fit(img, (120, 120), method=Image.Resampling.LANCZOS)
            self._profile_image = ctk.CTkImage(light_image=img, dark_image=img, size=(120, 120))
            self.photo_label.configure(image=self._profile_image, text="")
        else:
            self.photo_label.configure(image=None, text="No photo")

    def _add(self) -> None:
        PersonFormDialog(self.winfo_toplevel(), "Add Person", self._save_new)

    def _save_new(self, data: dict) -> None:
        gate_pass_id = self.repo.next_gate_pass_id()
        data["gate_pass_id"] = gate_pass_id
        if data.get("photo_path"):
            dest = self._copy_photo(data["photo_path"], gate_pass_id)
            data["photo_path"] = dest
        person_id = self.repo.create(data)
        self.qr_service.generate_for_person(person_id)
        self.refresh()

    def _edit(self) -> None:
        if not self._selected:
            messagebox.showwarning("Select Person", "Select a person to edit.")
            return
        PersonFormDialog(self.winfo_toplevel(), "Edit Person", self._save_edit, self._selected)

    def _save_edit(self, data: dict) -> None:
        if not self._selected:
            return
        if data.get("photo_path") and data["photo_path"] != self._selected.get("photo_path"):
            data["photo_path"] = self._copy_photo(data["photo_path"], self._selected["gate_pass_id"])
        self.repo.update(self._selected["id"], data)
        self._selected = self.repo.get_by_id(self._selected["id"])
        self.refresh()
        if self._selected:
            self._select(self._selected)

    def _delete(self) -> None:
        if not self._selected:
            messagebox.showwarning("Select Person", "Select a person to delete.")
            return
        if messagebox.askyesno("Confirm Delete", f"Delete {PersonRepository.full_name(self._selected)}?"):
            self.repo.delete(self._selected["id"])
            self._selected = None
            self.profile_text.configure(text="")
            self.photo_label.configure(image=None, text="Select a person")
            self.refresh()

    def _copy_photo(self, source: str, gate_pass_id: str) -> str:
        src = Path(source)
        dest = config.PHOTOS_DIR / f"{gate_pass_id}{src.suffix.lower() or '.jpg'}"
        if src.is_file():
            dest.write_bytes(src.read_bytes())
            return str(dest)
        return source

    def _view_qr(self) -> None:
        if not self._selected:
            messagebox.showwarning("Select Person", "Select a person first.")
            return
        self.qr_service.generate_for_person(self._selected["id"])
        os.startfile(config.QR_CODES_DIR)

    def _gen_gatepass(self) -> None:
        if not self._selected:
            messagebox.showwarning("Select Person", "Select a person first.")
            return
        self.qr_service.generate_for_person(self._selected["id"])
        ok, msg = self.docx_gen.generate(self._selected["id"])
        if ok:
            messagebox.showinfo("Gate Pass Created", msg)
        else:
            messagebox.showerror("Error", msg)

    def activate(self) -> None:
        self.refresh()
