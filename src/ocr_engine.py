"""OCR routines using pytesseract."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np
import pytesseract
from pytesseract import Output

from .config import TESSERACT_CMD

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


@dataclass
class OCRResult:
    text: str
    confidence: float
    boxes: List[Tuple[int, int, int, int, str, float]]


def extract_text_with_boxes(image: np.ndarray) -> OCRResult:
    """Run OCR and return full text, average confidence, and word boxes."""
    data = pytesseract.image_to_data(image, output_type=Output.DICT)

    words = []
    confidences = []
    boxes = []

    n = len(data.get("text", []))
    for i in range(n):
        word = (data["text"][i] or "").strip()
        conf_raw = data["conf"][i]

        try:
            conf = float(conf_raw)
        except (TypeError, ValueError):
            conf = -1.0

        if word:
            words.append(word)
            if conf >= 0:
                confidences.append(conf)
            x = int(data["left"][i])
            y = int(data["top"][i])
            w = int(data["width"][i])
            h = int(data["height"][i])
            boxes.append((x, y, w, h, word, conf))

    confidence = round(sum(confidences) / len(confidences), 2) if confidences else 0.0
    text = " ".join(words)
    return OCRResult(text=text, confidence=confidence, boxes=boxes)


def draw_bounding_boxes(image: np.ndarray, boxes: List[Tuple[int, int, int, int, str, float]]) -> np.ndarray:
    """Return image copy with OCR word bounding boxes."""
    rendered = image.copy()
    for x, y, w, h, _, _ in boxes:
        cv2.rectangle(rendered, (x, y), (x + w, y + h), (0, 255, 0), 1)
    return rendered
