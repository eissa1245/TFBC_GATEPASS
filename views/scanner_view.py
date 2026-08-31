"""QR Scanner page with live webcam preview."""

from pathlib import Path
from typing import Optional

import customtkinter as ctk
import cv2
from PIL import Image, ImageOps

import config
from controllers.scan_controller import ScanController, ScanResult
from scanner.camera_scanner import CameraScanner
from scanner.qr_decoder import decode_qr_from_frame


class ScannerView(ctk.CTkFrame):
    PREVIEW_WIDTH = 640
    PREVIEW_HEIGHT = 480
    SCAN_COOLDOWN_MS = 2500

    def __init__(self, master, auth, **kwargs):
        super().__init__(master, fg_color="#f1f5f9", **kwargs)
        self.auth = auth
        self.scan_controller = ScanController()
        self.camera = CameraScanner()
        self._running = False
        self._after_id: Optional[str] = None
        self._last_scan_id = ""
        self._last_scan_time = 0
        self._preview_image = None
        self._profile_image = None
        self._build_ui()

    def _build_ui(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=32, pady=(28, 12))

        ctk.CTkLabel(
            header,
            text="QR Scanner",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#1e293b",
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="Camera scanner — point QR code at webcam",
            font=ctk.CTkFont(size=13),
            text_color="#64748b",
        ).pack(side="left", padx=(16, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=(0, 24))
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        # Left — camera panel
        camera_panel = ctk.CTkFrame(
            body,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=config.THEME["card_border"],
        )
        camera_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        controls = ctk.CTkFrame(camera_panel, fg_color="transparent")
        controls.pack(fill="x", padx=16, pady=(16, 8))

        self.start_btn = ctk.CTkButton(
            controls,
            text="▶  Start Camera",
            width=140,
            height=36,
            fg_color=config.THEME["success"],
            command=self.start_camera,
        )
        self.start_btn.pack(side="left")

        self.stop_btn = ctk.CTkButton(
            controls,
            text="⏹  Stop Camera",
            width=140,
            height=36,
            fg_color=config.THEME["danger"],
            state="disabled",
            command=self.stop_camera,
        )
        self.stop_btn.pack(side="left", padx=(8, 0))

        ctk.CTkLabel(
            controls,
            text="Camera:",
            font=ctk.CTkFont(size=12),
            text_color="#64748b",
        ).pack(side="left", padx=(20, 6))

        self.camera_var = ctk.StringVar(value="0")
        self.camera_menu = ctk.CTkOptionMenu(
            controls,
            values=["0", "1", "2"],
            variable=self.camera_var,
            width=70,
            height=32,
        )
        self.camera_menu.pack(side="left")

        self.camera_status = ctk.CTkLabel(
            controls,
            text="Camera off",
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8",
        )
        self.camera_status.pack(side="right")

        preview_wrap = ctk.CTkFrame(camera_panel, fg_color="#0f172a", corner_radius=8)
        preview_wrap.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self.preview_label = ctk.CTkLabel(
            preview_wrap,
            text="Click  Start Camera  to open your webcam",
            font=ctk.CTkFont(size=14),
            text_color="#94a3b8",
            width=self.PREVIEW_WIDTH,
            height=self.PREVIEW_HEIGHT,
        )
        self.preview_label.pack(padx=8, pady=8)

        manual = ctk.CTkFrame(camera_panel, fg_color="#f8fafc", corner_radius=8)
        manual.pack(fill="x", padx=16, pady=(0, 16))

        ctk.CTkLabel(
            manual,
            text="Manual lookup (for testing without camera):",
            font=ctk.CTkFont(size=12),
            text_color="#475569",
        ).pack(side="left", padx=(12, 8), pady=12)

        self.manual_entry = ctk.CTkEntry(
            manual,
            placeholder_text="Enter ID e.g. GP-0001",
            width=160,
            height=32,
        )
        self.manual_entry.pack(side="left", pady=12)
        self.manual_entry.bind("<Return>", lambda _e: self._manual_lookup())

        ctk.CTkButton(
            manual,
            text="Lookup",
            width=80,
            height=32,
            command=self._manual_lookup,
        ).pack(side="left", padx=(8, 12), pady=12)

        # Right — result panel
        result_panel = ctk.CTkFrame(
            body,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=config.THEME["card_border"],
        )
        result_panel.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(
            result_panel,
            text="Scan Result",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#1e293b",
        ).pack(anchor="w", padx=20, pady=(20, 12))

        self.result_banner = ctk.CTkFrame(result_panel, fg_color="#f1f5f9", corner_radius=10)
        self.result_banner.pack(fill="x", padx=20, pady=(0, 16))

        self.result_title = ctk.CTkLabel(
            self.result_banner,
            text="Waiting for scan…",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#64748b",
            wraplength=320,
        )
        self.result_title.pack(padx=16, pady=(16, 4))

        self.result_message = ctk.CTkLabel(
            self.result_banner,
            text="Start the camera and show a QR code",
            font=ctk.CTkFont(size=14),
            text_color="#94a3b8",
            wraplength=320,
        )
        self.result_message.pack(padx=16, pady=(0, 16))

        self.photo_label = ctk.CTkLabel(result_panel, text="")
        self.photo_label.pack(pady=(0, 8))

        self.detail_frame = ctk.CTkFrame(result_panel, fg_color="#f8fafc", corner_radius=8)
        self.detail_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.detail_labels = {}
        for key, label in [
            ("id", "ID Number"),
            ("name", "Name"),
            ("plate", "Plate Number"),
            ("tribe", "Tribe Leader"),
            ("address", "Address"),
            ("status", "Pass Status"),
        ]:
            row = ctk.CTkFrame(self.detail_frame, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=4)
            ctk.CTkLabel(
                row,
                text=f"{label}:",
                width=110,
                anchor="w",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#64748b",
            ).pack(side="left")
            value = ctk.CTkLabel(
                row,
                text="—",
                anchor="w",
                font=ctk.CTkFont(size=12),
                text_color="#334155",
                wraplength=220,
                justify="left",
            )
            value.pack(side="left", fill="x", expand=True)
            self.detail_labels[key] = value

    def activate(self) -> None:
        """Called when user opens this page."""
        pass

    def deactivate(self) -> None:
        """Stop camera when leaving this page."""
        self.stop_camera()

    def start_camera(self) -> None:
        if self._running:
            return

        index = int(self.camera_var.get())
        self.camera = CameraScanner(camera_index=index)
        ok, message = self.camera.open()
        if not ok:
            self.camera_status.configure(text=message, text_color=config.THEME["danger"])
            return

        self._running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.camera_menu.configure(state="disabled")
        self.camera_status.configure(text="Camera live", text_color=config.THEME["success"])
        self._update_frame()

    def stop_camera(self) -> None:
        self._running = False
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self.camera.release()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.camera_menu.configure(state="normal")
        self.camera_status.configure(text="Camera off", text_color="#94a3b8")
        self.preview_label.configure(
            image=None,
            text="Click  Start Camera  to open your webcam",
        )
        self._preview_image = None

    def _update_frame(self) -> None:
        if not self._running:
            return

        ok, frame = self.camera.read_frame()
        if ok and frame is not None:
            self._show_frame(frame)
            qr_text = decode_qr_from_frame(frame)
            if qr_text:
                self._handle_qr(qr_text)
        elif self._running:
            self.camera_status.configure(
                text="Camera lost — retrying…",
                text_color=config.THEME["warning"],
            )

        self._after_id = self.after(30, self._update_frame)

    def _show_frame(self, frame) -> None:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, _ = rgb.shape
        scale = min(self.PREVIEW_WIDTH / w, self.PREVIEW_HEIGHT / h)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))
        resized = cv2.resize(rgb, (new_w, new_h))

        image = Image.fromarray(resized)
        self._preview_image = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=(new_w, new_h),
        )
        self.preview_label.configure(image=self._preview_image, text="")

    def _handle_qr(self, qr_text: str) -> None:
        import time

        now = time.time() * 1000
        normalized = qr_text.strip().upper()
        if normalized == self._last_scan_id and (now - self._last_scan_time) < self.SCAN_COOLDOWN_MS:
            return

        self._last_scan_id = normalized
        self._last_scan_time = now

        user_id = self.auth.current_user.id if self.auth.current_user else None
        result = self.scan_controller.process_scan(
            qr_text,
            scanned_by=user_id,
            scanner_type="camera",
        )
        self._show_result(result)

    def _manual_lookup(self) -> None:
        gate_pass_id = self.manual_entry.get().strip()
        if not gate_pass_id:
            return
        user_id = self.auth.current_user.id if self.auth.current_user else None
        result = self.scan_controller.process_scan(
            gate_pass_id,
            scanned_by=user_id,
            scanner_type="manual",
        )
        self._show_result(result)

    def _show_result(self, result: ScanResult) -> None:
        colors = {
            "valid": ("#dcfce7", config.THEME["success"]),
            "invalid": ("#fee2e2", config.THEME["danger"]),
            "expired": ("#ffedd5", config.THEME["warning"]),
            "suspended": ("#fee2e2", config.THEME["danger"]),
        }
        bg, fg = colors.get(result.status, ("#f1f5f9", "#64748b"))

        self.result_banner.configure(fg_color=bg)
        self.result_title.configure(text=result.title, text_color=fg)
        self.result_message.configure(text=result.message, text_color=fg)

        person = result.person
        self.detail_labels["id"].configure(text=result.gate_pass_id)
        self.detail_labels["name"].configure(text=result.person_name)
        self.detail_labels["plate"].configure(text=(person or {}).get("plate_number") or "—")
        self.detail_labels["tribe"].configure(text=(person or {}).get("tribe_leader") or "—")
        self.detail_labels["address"].configure(text=(person or {}).get("address") or "—")
        self.detail_labels["status"].configure(
            text=(person or {}).get("status", "—").upper() if person else "—"
        )

        self._load_profile_photo((person or {}).get("photo_path"))

    def _load_profile_photo(self, photo_path: Optional[str]) -> None:
        self._profile_image = None
        if not photo_path:
            self.photo_label.configure(image=None, text="")
            return

        path = Path(photo_path)
        if not path.is_file():
            self.photo_label.configure(image=None, text="")
            return

        try:
            img = Image.open(path).convert("RGB")
            img = ImageOps.fit(img, (120, 120), method=Image.Resampling.LANCZOS)
            self._profile_image = ctk.CTkImage(light_image=img, dark_image=img, size=(120, 120))
            self.photo_label.configure(image=self._profile_image, text="")
        except OSError:
            self.photo_label.configure(image=None, text="")
