# Receipt Scanner Prototype

A modular Python desktop app to scan receipts in PDF/PNG/JPG/JPEG, run OCR, extract structured fields, and append results to an Excel report.

## Features

- File upload and folder batch processing (Tkinter GUI)
- PDF page-to-image conversion
- Image preprocessing for OCR quality improvement
- OCR with confidence scoring and optional bounding box rendering support
- Field extraction using regex and heuristics:
  - Date
  - Store
  - Total
  - VAT/Tax
  - Items (best effort)
  - Currency detection
- Excel output with append behavior (no overwrite)
- Processed file move with duplicate-safe handling
- Error logging for unreadable/failed files

## Project Structure

- `main.py` - app entry point
- `src/gui.py` - Tkinter interface
- `src/processor.py` - end-to-end pipeline orchestration
- `src/preprocessing.py` - image preprocessing
- `src/ocr_engine.py` - OCR and confidence extraction
- `src/pdf_utils.py` - PDF to image conversion
- `src/extractor.py` - field detection logic
- `src/exporter.py` - Excel append logic
- `src/file_handler.py` - input and processed-file handling
- `src/config.py` - paths/constants
- `requirements.txt` - Python dependencies

## Install

1. Install system OCR and PDF dependencies:
   - Tesseract OCR: https://github.com/tesseract-ocr/tesseract
   - Poppler (required by `pdf2image`): https://github.com/oschwartz10612/poppler-windows

2. Install Python packages:

```bash
pip install -r requirements.txt
```

3. If Tesseract is not in your system PATH, set `TESSERACT_CMD` in `src/config.py`.

## Run

```bash
python main.py
```

## Output

- Excel file: `output/receipts.xlsx`
- Processed files folder: `processed/`
- Log file: `logs/receipt_processing.log`

## Notes

- Extraction accuracy depends on image quality and receipt layout.
- The `Items` field uses heuristic parsing and may require tuning for specific receipt formats.
- PDF conversion quality can be adjusted via DPI in `src/pdf_utils.py`.
