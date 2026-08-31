"""Excel export page."""

import os
import tkinter.messagebox as messagebox

import customtkinter as ctk

import config
from excel.exporter import ExcelExporter


class ExportView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.exporter = ExcelExporter()
        self._build_ui()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))
        ctk.CTkLabel(header, text="Excel Export", font=ctk.CTkFont(size=26, weight="bold"), text_color="#1e293b").pack(side="left")

        card = ctk.CTkFrame(self, fg_color="#ffffff", corner_radius=12, border_width=1, border_color=config.THEME["card_border"])
        card.pack(fill="x", padx=32, pady=(0, 16))

        ctk.CTkLabel(card, text="Export registered people and scan history to Excel files.", font=ctk.CTkFont(size=13), text_color="#64748b").pack(anchor="w", padx=20, pady=(20, 12))

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=(0, 12))
        ctk.CTkButton(btns, text="Export People", width=160, command=self._export_people).pack(side="left")
        ctk.CTkButton(btns, text="Export Scan History", width=180, command=self._export_history).pack(side="left", padx=(12, 0))
        ctk.CTkButton(btns, text="Open Exports Folder", width=160, fg_color="#475569", command=self._open_folder).pack(side="left", padx=(12, 0))

        self.result_label = ctk.CTkLabel(card, text=f"Files are saved to: {config.EXPORTS_DIR}", font=ctk.CTkFont(size=12), text_color="#475569", wraplength=800, justify="left")
        self.result_label.pack(anchor="w", padx=20, pady=(0, 20))

    def _export_people(self) -> None:
        path, count = self.exporter.export_people()
        self.result_label.configure(text=f"Exported {count} people to:\n{path}")
        messagebox.showinfo("Export Complete", f"Exported {count} people.")

    def _export_history(self) -> None:
        path, count = self.exporter.export_scan_history()
        self.result_label.configure(text=f"Exported {count} scans to:\n{path}")
        messagebox.showinfo("Export Complete", f"Exported {count} scan records.")

    def _open_folder(self) -> None:
        os.startfile(config.EXPORTS_DIR)
