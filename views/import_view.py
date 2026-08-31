"""Excel import page."""

import tkinter.filedialog as filedialog

import customtkinter as ctk

import config
from excel.importer import ExcelImporter
from qr.service import QRService


class ImportView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.importer = ExcelImporter()
        self.qr_service = QRService()
        self.records = []
        self.source_file = ""
        self._build_ui()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(header, text="Excel Import", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e293b").pack(side="left")
        ctk.CTkButton(header, text="Browse Excel File", command=self._browse).pack(side="right")
        ctk.CTkButton(header, text="Import Valid Rows", fg_color=config.THEME["success"], command=self._import).pack(side="right", padx=(0, 8))

        self.status_label = ctk.CTkLabel(self, text="Upload a Google Forms Excel export to preview records.", font=ctk.CTkFont(size=13), text_color="#64748b")
        self.status_label.pack(anchor="w", padx=32, pady=(0, 8))

        self.summary_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12), text_color="#475569")
        self.summary_label.pack(anchor="w", padx=32, pady=(0, 8))

        self.table = ctk.CTkScrollableFrame(self, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        self.table.pack(fill="both", expand=True, padx=32, pady=(0, 24))

    def _browse(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Google Forms Excel Export",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
        )
        if not path:
            return
        self.source_file = path
        self.records, message = self.importer.load_excel(path)
        self.status_label.configure(text=f"{message} — {path}")
        self._render_table()

    def _render_table(self) -> None:
        for w in self.table.winfo_children():
            w.destroy()

        if not self.records:
            ctk.CTkLabel(self.table, text="No records to preview.", text_color="#94a3b8").pack(pady=40)
            self.summary_label.configure(text="")
            return

        valid = sum(1 for r in self.records if r.is_valid and not r.is_duplicate)
        invalid = sum(1 for r in self.records if not r.is_valid)
        dupes = sum(1 for r in self.records if r.is_duplicate)
        self.summary_label.configure(
            text=f"Ready to import: {valid}  |  Errors: {invalid}  |  Duplicates/warnings: {dupes}"
        )

        cols = ["Row", "First Name", "Last Name", "Plate", "Tribe Leader", "Status"]
        hdr = ctk.CTkFrame(self.table, fg_color="#f8fafc")
        hdr.pack(fill="x", pady=(8, 4), padx=8)
        for text, width in zip(cols, [50, 120, 120, 100, 140, 200]):
            ctk.CTkLabel(hdr, text=text, width=width, anchor="w", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748b").pack(side="left", padx=4, pady=6)

        for record in self.records:
            if not record.is_valid:
                status = "ERROR: " + "; ".join(record.errors)
                color = config.THEME["danger"]
            elif record.is_duplicate:
                status = "DUPLICATE: " + "; ".join(record.warnings) if record.warnings else "Duplicate"
                color = config.THEME["warning"]
            else:
                status = "Ready"
                color = config.THEME["success"]

            row = ctk.CTkFrame(self.table, fg_color="transparent")
            row.pack(fill="x", padx=8, pady=2)
            values = [record.row_number, record.first_name, record.last_name, record.plate_number, record.tribe_leader, status]
            widths = [50, 120, 120, 100, 140, 200]
            for val, width in zip(values, widths):
                ctk.CTkLabel(row, text=str(val), width=width, anchor="w", font=ctk.CTkFont(size=11), text_color=color if val == status else "#334155", wraplength=width).pack(side="left", padx=4)

    def _import(self) -> None:
        if not self.records or not self.source_file:
            self.status_label.configure(text="Please browse and load an Excel file first.")
            return
        imported, skipped, errors = self.importer.import_records(self.records, self.source_file)
        qr_count, _ = self.qr_service.generate_all_missing()
        msg = f"Import complete: {imported} imported, {skipped} skipped, {qr_count} QR generated."
        if errors:
            msg += " " + " | ".join(errors[:3])
        self.status_label.configure(text=msg)
        self.records, _ = self.importer.load_excel(self.source_file)
        self._render_table()
