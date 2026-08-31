"""Webcam capture for QR scanning."""

from typing import Optional, Tuple

import cv2


class CameraScanner:
    """Opens the system webcam and reads frames for QR detection."""

    def __init__(self, camera_index: int = 0) -> None:
        self.camera_index = camera_index
        self._capture: Optional[cv2.VideoCapture] = None

    @property
    def is_open(self) -> bool:
        return self._capture is not None and self._capture.isOpened()

    def open(self) -> Tuple[bool, str]:
        self.release()
        self._capture = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not self._capture.isOpened():
            self._capture = cv2.VideoCapture(self.camera_index)
        if not self._capture.isOpened():
            self.release()
            return False, f"Could not open camera {self.camera_index}. Check webcam connection and permissions."

        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        return True, "Camera opened."

    def read_frame(self):
        if not self.is_open:
            return False, None
        ok, frame = self._capture.read()
        return ok, frame if ok else None

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None
