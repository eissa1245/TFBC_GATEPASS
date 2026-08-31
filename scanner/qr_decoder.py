"""QR code decoding from camera frames."""

import re
from typing import Optional

import cv2

import config

_detector = cv2.QRCodeDetector()
_ID_PATTERN = re.compile(rf"{config.ID_PREFIX}-\d+", re.IGNORECASE)


def normalize_gate_pass_id(raw: str) -> str:
    """Extract a gate pass ID (e.g. GP-0001) from scanned QR text."""
    text = (raw or "").strip().upper()
    if not text:
        return ""
    match = _ID_PATTERN.search(text)
    return match.group(0).upper() if match else text


def decode_qr_from_frame(frame) -> Optional[str]:
    """Return decoded QR text from a BGR OpenCV frame, or None."""
    if frame is None:
        return None

    data, _, _ = _detector.detectAndDecode(frame)
    if data:
        return data.strip()

    # Try grayscale for better detection in low light
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    data, _, _ = _detector.detectAndDecode(gray)
    return data.strip() if data else None
