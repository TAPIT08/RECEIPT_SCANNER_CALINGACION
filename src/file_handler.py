"""Utilities for collecting and moving receipt files."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import Iterable, List

from .config import LOG_DIR, OUTPUT_DIR, PROCESSED_DIR, SUPPORTED_EXTENSIONS


def ensure_runtime_dirs() -> None:
    """Ensure output/log/processed directories exist."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def list_receipt_files(folder: Path) -> List[Path]:
    """Return supported receipt files inside a folder (non-recursive)."""
    if not folder.exists() or not folder.is_dir():
        return []
    return sorted(
        [
            f
            for f in folder.iterdir()
            if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
    )


def collect_input_files(selected_files: Iterable[str], selected_folder: str | None) -> List[Path]:
    """Merge file uploads and folder files into one deduplicated list."""
    files = {Path(f).resolve() for f in selected_files if Path(f).exists()}

    if selected_folder:
        folder_files = list_receipt_files(Path(selected_folder).resolve())
        files.update(folder_files)

    return sorted(files)


def file_sha1(file_path: Path) -> str:
    """Compute SHA1 hash for duplicate detection."""
    h = hashlib.sha1()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def move_to_processed(source_file: Path) -> Path:
    """Move file into processed folder and avoid name collisions."""
    destination = PROCESSED_DIR / source_file.name

    if destination.exists():
        src_hash = file_sha1(source_file)
        dst_hash = file_sha1(destination)
        if src_hash == dst_hash:
            destination = PROCESSED_DIR / f"{source_file.stem}_dup{source_file.suffix.lower()}"
        else:
            counter = 1
            while destination.exists():
                destination = PROCESSED_DIR / f"{source_file.stem}_{counter}{source_file.suffix.lower()}"
                counter += 1

    shutil.move(str(source_file), str(destination))
    return destination
