"""Regex-based extraction for receipt fields."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


DATE_PATTERNS = [
    r"\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b",
    r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",
    r"\b([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})\b",
]

TOTAL_PATTERNS = [
    r"(?:grand\s*total|amount\s*due|total)\s*[:\-]?\s*(?:php|usd|eur|gbp|cad|aud|inr|\$|€|£)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})|[0-9]+(?:\.[0-9]{2}))",
]

VAT_PATTERNS = [
    r"(?:vat|tax)\s*[:\-]?\s*(?:php|usd|eur|gbp|cad|aud|inr|\$|€|£)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})|[0-9]+(?:\.[0-9]{2}))",
]

CURRENCY_PATTERNS = {
    "PHP": r"\bphp\b|₱",
    "USD": r"\busd\b|\$",
    "EUR": r"\beur\b|€",
    "GBP": r"\bgbp\b|£",
    "JPY": r"\bjpy\b|¥",
}


@dataclass
class ReceiptData:
    date: str
    store: str
    total: Optional[float]
    vat: Optional[float]
    items: str
    source_file: str
    currency: str
    confidence: float


def normalize_date(date_text: str) -> str:
    """Try common date formats and return ISO date string."""
    formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%m/%d/%Y",
        "%m-%d-%Y",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%m/%d/%y",
        "%m-%d-%y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%B %d, %Y",
        "%b %d, %Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_text, fmt).date().isoformat()
        except ValueError:
            continue
    return date_text


def extract_first_amount(patterns: list[str], text: str) -> Optional[float]:
    """Extract first matching amount from text."""
    lower = text.lower()
    for pattern in patterns:
        matches = re.findall(pattern, lower, flags=re.IGNORECASE)
        if matches:
            try:
                amount = matches[-1].replace(",", "")
                return float(amount)
            except ValueError:
                continue
    return None


def detect_date(text: str) -> str:
    """Find and normalize receipt date."""
    for pattern in DATE_PATTERNS:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return normalize_date(m.group(1))
    return ""


def detect_store_name(text: str) -> str:
    """Use the first likely line as store name."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    blacklist = re.compile(r"(receipt|invoice|date|time|cashier|tel|phone|tin)", re.IGNORECASE)
    for line in lines[:10]:
        if len(line) < 3:
            continue
        if blacklist.search(line):
            continue
        if re.search(r"\d", line) and len(line.split()) <= 2:
            continue
        return line[:100]

    return lines[0][:100] if lines else ""


def detect_items(text: str) -> str:
    """Extract probable line items ending with amount."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    item_candidates: list[str] = []

    stop_words = re.compile(r"(total|subtotal|vat|tax|change|cash|amount|balance)", re.IGNORECASE)
    price_at_end = re.compile(r".+\s([0-9]+(?:\.[0-9]{2})?)$")

    for line in lines:
        if stop_words.search(line):
            continue
        if price_at_end.match(line):
            item_candidates.append(line)

    return " | ".join(item_candidates[:15])


def detect_currency(text: str) -> str:
    """Detect likely currency from symbols or tags."""
    lower = text.lower()
    for code, pattern in CURRENCY_PATTERNS.items():
        if re.search(pattern, lower, flags=re.IGNORECASE):
            return code
    return ""


def extract_receipt_data(text: str, confidence: float, source_file: str) -> ReceiptData:
    """Extract structured receipt data from OCR text."""
    date = detect_date(text)
    store = detect_store_name(text)
    total = extract_first_amount(TOTAL_PATTERNS, text)
    vat = extract_first_amount(VAT_PATTERNS, text)
    items = detect_items(text)
    currency = detect_currency(text)

    return ReceiptData(
        date=date,
        store=store,
        total=total,
        vat=vat,
        items=items,
        source_file=source_file,
        currency=currency,
        confidence=confidence,
    )
