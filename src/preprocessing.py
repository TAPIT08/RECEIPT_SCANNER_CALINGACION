"""Image reading and preprocessing for OCR."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import cv2
import numpy as np


def read_image(file_path: Path) -> Optional[np.ndarray]:
    """Read image from disk with Windows-safe unicode path handling."""
    try:
        data = np.fromfile(str(file_path), dtype=np.uint8)
        image = cv2.imdecode(data, cv2.IMREAD_COLOR)
        return image
    except Exception:
        return None


def preprocess_image(image: np.ndarray) -> np.ndarray:
    """Apply grayscale, denoise, and thresholding for better OCR quality."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    denoised = cv2.medianBlur(gray, 3)

    # Adaptive threshold keeps text readable under uneven lighting.
    thresh = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        15,
    )

    kernel = np.ones((1, 1), np.uint8)
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
    return cleaned
