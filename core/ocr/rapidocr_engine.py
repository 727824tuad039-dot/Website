# RapidOCR engine implementation
"""
RapidOCR implementation.
"""

from __future__ import annotations

from typing import List

import numpy as np
from rapidocr_onnxruntime import RapidOCR

from .base import OCRBase


class RapidOCREngine(OCRBase):
    """RapidOCR implementation."""

    def __init__(self):
        self.engine = RapidOCR()

    def extract_text(self, image: np.ndarray) -> str:
        """
        Extract text from an image.

        Args:
            image: OpenCV image.

        Returns:
            Extracted text.
        """

        try:
            result, _ = self.engine(image)

            if result is None:
                return ""

            lines: List[str] = []

            for item in result:
                # item format:
                # [box, text, confidence]

                if len(item) < 3:
                    continue

                text = item[1].strip()

                if text:
                    lines.append(text)

            return "\n".join(lines)

        except Exception as e:
            print(f"OCR Error: {e}")
            return ""