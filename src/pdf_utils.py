"""PDF conversion utilities."""

from __future__ import annotations

from pathlib import Path
from typing import List

import cv2
import numpy as np
from pdf2image import convert_from_path


def pdf_to_images(pdf_path: Path, dpi: int = 300) -> List[np.ndarray]:
    """Convert each PDF page to OpenCV BGR image arrays."""
    pil_pages = convert_from_path(str(pdf_path), dpi=dpi)
    images: List[np.ndarray] = []

    for page in pil_pages:
        rgb = np.array(page)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        images.append(bgr)

    return images
