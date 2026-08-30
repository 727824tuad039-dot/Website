# Image enhancement
"""
Image preprocessing for OCR.

Provides configurable image enhancement to improve OCR accuracy.
"""

from __future__ import annotations

import cv2
import numpy as np


class ImageProcessor:
    """Image preprocessing pipeline."""

    def __init__(
        self,
        scale: float = 2.0,
        use_grayscale: bool = False,
        use_clahe: bool = False,
        use_denoise: bool = False,
        use_threshold: bool = False,
        use_sharpen: bool = False,
    ):
        self.scale = scale
        self.use_grayscale = use_grayscale
        self.use_clahe = use_clahe
        self.use_denoise = use_denoise
        self.use_threshold = use_threshold
        self.use_sharpen = use_sharpen

    def preprocess(self, image: np.ndarray) -> np.ndarray:
        """
        Apply OCR preprocessing.

        Args:
            image: OpenCV image (BGR)

        Returns:
            Processed image.
        """

        if image is None:
            raise ValueError("Input image is None.")

        # -----------------------------
        # Resize
        # -----------------------------
        if self.scale != 1.0:
            image = cv2.resize(
                image,
                None,
                fx=self.scale,
                fy=self.scale,
                interpolation=cv2.INTER_CUBIC,
            )

        # -----------------------------
        # Convert to grayscale
        # -----------------------------
        if self.use_grayscale:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # -----------------------------
        # Contrast Enhancement
        # -----------------------------
        if self.use_clahe:
            clahe = cv2.createCLAHE(
                clipLimit=2.0,
                tileGridSize=(8, 8),
            )
            image = clahe.apply(image)

        # -----------------------------
        # Noise Reduction
        # -----------------------------
        if self.use_denoise:
            image = cv2.fastNlMeansDenoising(
                image,
                None,
                h=10,
            )

        # -----------------------------
        # Adaptive Threshold
        # -----------------------------
        if self.use_threshold:
            image = cv2.adaptiveThreshold(
                image,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                31,
                11,
            )

        # -----------------------------
        # Sharpen
        # -----------------------------
        if self.use_sharpen:
            kernel = np.array([
                [0, -1, 0],
                [-1, 5, -1],
                [0, -1, 0],
            ])

            image = cv2.filter2D(
                image,
                -1,
                kernel,
            )

        return image