# OCR base classes
"""
Base class for OCR engines.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
import numpy as np


class OCRBase(ABC):
    """Abstract base class for OCR engines."""

    @abstractmethod
    def extract_text(self, image: np.ndarray) -> str:
        """
        Extract text from an image.

        Args:
            image: OpenCV image.

        Returns:
            Extracted text.
        """
        pass