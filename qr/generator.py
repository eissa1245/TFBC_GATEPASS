"""Generate QR code images for gate pass IDs."""

from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_H

import config


def generate_qr_image(gate_pass_id: str) -> Path:
    """Create a high-resolution QR PNG containing only the gate pass ID."""
    gate_pass_id = gate_pass_id.strip().upper()
    output = config.QR_CODES_DIR / f"{gate_pass_id}.png"
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=12,
        border=2,
    )
    qr.add_data(gate_pass_id)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output)
    return output
