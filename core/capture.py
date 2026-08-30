# Screen capture
"""
Screen capture utilities.
"""

from __future__ import annotations

from typing import Optional

import cv2
import mss
import numpy as np


class ScreenCapture:
    """Handles screen capture."""

    def __init__(self):
        self.sct = mss.mss()

    def capture_monitor(self, monitor: int = 1) -> np.ndarray:
        """
        Capture an entire monitor.

        Args:
            monitor: Monitor index (1 = primary).

        Returns:
            OpenCV BGR image.
        """

        monitor_info = self.sct.monitors[monitor]

        screenshot = self.sct.grab(monitor_info)

        image = np.array(screenshot)

        return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

    def capture_region(
        self,
        left: int,
        top: int,
        width: int,
        height: int,
    ) -> np.ndarray:
        """
        Capture a rectangular screen region.

        Args:
            left: X position.
            top: Y position.
            width: Width.
            height: Height.

        Returns:
            OpenCV BGR image.
        """

        region = {
            "left": left,
            "top": top,
            "width": width,
            "height": height,
        }

        screenshot = self.sct.grab(region)

        image = np.array(screenshot)

        return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

    def save(self, image: np.ndarray, path: str) -> bool:
        """
        Save an image.

        Args:
            image: OpenCV image.
            path: Destination path.

        Returns:
            True if successful.
        """

        return cv2.imwrite(path, image)