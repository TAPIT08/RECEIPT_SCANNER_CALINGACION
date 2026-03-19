"""End-to-end receipt processing orchestrator."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable, List

from .config import EXCEL_FILE, LOG_FILE
from .exporter import append_to_excel
from .extractor import extract_receipt_data
from .file_handler import ensure_runtime_dirs, move_to_processed
from .ocr_engine import extract_text_with_boxes
from .pdf_utils import pdf_to_images
from .preprocessing import preprocess_image, read_image


class ReceiptProcessor:
    """Coordinates OCR, extraction, exporting, and processed-file management."""

    def __init__(self) -> None:
        ensure_runtime_dirs()
        self.logger = self._build_logger()

    @staticmethod
    def _build_logger() -> logging.Logger:
        logger = logging.getLogger("receipt_scanner")
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
            fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
            handler.setFormatter(fmt)
            logger.addHandler(handler)

        return logger

    def _ocr_from_image(self, file_path: Path) -> tuple[str, float]:
        image = read_image(file_path)
        if image is None:
            raise ValueError("Could not read image file")

        preprocessed = preprocess_image(image)
        ocr = extract_text_with_boxes(preprocessed)
        return ocr.text, ocr.confidence

    def _ocr_from_pdf(self, file_path: Path) -> tuple[str, float]:
        pages = pdf_to_images(file_path)
        if not pages:
            raise ValueError("No pages found in PDF")

        all_text: list[str] = []
        confidences: list[float] = []

        for page in pages:
            preprocessed = preprocess_image(page)
            ocr = extract_text_with_boxes(preprocessed)
            all_text.append(ocr.text)
            confidences.append(ocr.confidence)

        text = "\n".join(all_text)
        confidence = round(sum(confidences) / len(confidences), 2) if confidences else 0.0
        return text, confidence

    def process_files(
        self,
        files: List[Path],
        progress_callback: Callable[[int, int], None] | None = None,
        status_callback: Callable[[str], None] | None = None,
    ) -> dict:
        """Process all input files and append extracted rows to Excel."""
        records: list[dict] = []
        total = len(files)
        success = 0
        failed = 0

        for idx, file_path in enumerate(files, start=1):
            if status_callback:
                status_callback(f"Processing {file_path.name} ({idx}/{total})")

            try:
                ext = file_path.suffix.lower()
                if ext == ".pdf":
                    text, confidence = self._ocr_from_pdf(file_path)
                else:
                    text, confidence = self._ocr_from_image(file_path)

                receipt = extract_receipt_data(text, confidence, file_path.name)
                records.append(
                    {
                        "Date": receipt.date,
                        "Store": receipt.store,
                        "Total": receipt.total,
                        "VAT": receipt.vat,
                        "Items": receipt.items,
                        "Source File": receipt.source_file,
                        "Currency": receipt.currency,
                        "Confidence": receipt.confidence,
                    }
                )

                moved_to = move_to_processed(file_path)
                self.logger.info("Processed: %s -> %s", file_path.name, moved_to.name)
                success += 1
            except Exception as exc:
                failed += 1
                self.logger.exception("Failed processing %s: %s", file_path.name, exc)

            if progress_callback:
                progress_callback(idx, total)

        appended = append_to_excel(records, EXCEL_FILE)

        if status_callback:
            status_callback(f"Done. Success: {success}, Failed: {failed}, Excel rows added: {appended}")

        return {
            "success": success,
            "failed": failed,
            "appended": appended,
            "excel_file": str(EXCEL_FILE),
            "log_file": str(LOG_FILE),
        }
