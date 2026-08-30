# Save OCR & AI history
"""
History manager.

Stores OCR and AI results in a JSON file.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import List, Dict

from config import HISTORY_FILE


class HistoryManager:
    """Manage OCR and AI history."""

    def __init__(self, max_entries: int = 100):
        self.max_entries = max_entries

    def load(self) -> List[Dict]:
        """Load history from disk."""

        if not HISTORY_FILE.exists():
            return []

        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []

    def save(self, ocr_text: str, ai_response: str) -> None:
        """Save a new history entry."""

        history = self.load()

        history.insert(
            0,
            {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ocr": ocr_text,
                "ai": ai_response,
            },
        )

        history = history[: self.max_entries]

        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4, ensure_ascii=False)

    def clear(self) -> None:
        """Delete all history."""

        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)