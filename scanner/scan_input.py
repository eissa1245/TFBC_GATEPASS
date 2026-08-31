"""Scanner input abstraction — camera today, USB keyboard wedge later."""

from abc import ABC, abstractmethod
from typing import Callable, Optional


class ScanInput(ABC):
    """Common interface for all scanner types."""

    @abstractmethod
    def start(self, on_scan: Callable[[str], None]) -> tuple[bool, str]:
        """Begin listening for scans."""

    @abstractmethod
    def stop(self) -> None:
        """Stop listening and release resources."""

    @property
    @abstractmethod
    def scanner_type(self) -> str:
        """Return 'camera' or 'usb'."""


class USBScanInput(ScanInput):
    """Placeholder for future USB QR scanner (keyboard wedge mode)."""

    def __init__(self) -> None:
        self._on_scan: Optional[Callable[[str], None]] = None

    @property
    def scanner_type(self) -> str:
        return "usb"

    def start(self, on_scan: Callable[[str], None]) -> tuple[bool, str]:
        self._on_scan = on_scan
        return True, "USB scanner ready (Phase 5+). Plug in scanner and scan — wiring coming soon."

    def stop(self) -> None:
        self._on_scan = None

    def feed_text(self, text: str) -> None:
        """Call when USB scanner sends text (future hook)."""
        if self._on_scan and text.strip():
            self._on_scan(text.strip())
