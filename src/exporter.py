"""Export extracted receipt data into Excel."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd

from .config import EXCEL_COLUMNS


def append_to_excel(records: Iterable[dict], excel_path: Path) -> int:
    """Append records to an existing Excel file, or create it if missing."""
    new_df = pd.DataFrame(list(records))
    if new_df.empty:
        return 0

    for col in EXCEL_COLUMNS:
        if col not in new_df.columns:
            new_df[col] = None

    new_df = new_df[EXCEL_COLUMNS]

    if excel_path.exists():
        current_df = pd.read_excel(excel_path)
        for col in EXCEL_COLUMNS:
            if col not in current_df.columns:
                current_df[col] = None
        combined = pd.concat([current_df[EXCEL_COLUMNS], new_df], ignore_index=True)
    else:
        combined = new_df

    combined.to_excel(excel_path, index=False, engine="openpyxl")
    return len(new_df)
