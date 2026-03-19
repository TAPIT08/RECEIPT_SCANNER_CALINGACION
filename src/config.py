"""Application configuration and constants."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
PROCESSED_DIR = BASE_DIR / "processed"
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "receipt_processing.log"
EXCEL_FILE = OUTPUT_DIR / "receipts.xlsx"

SUPPORTED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}

EXCEL_COLUMNS = [
    "Date",
    "Store",
    "Total",
    "VAT",
    "Items",
    "Source File",
    "Currency",
    "Confidence",
]

# If Tesseract is not on PATH, set this to the full executable path.
# Example (Windows): r"C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
