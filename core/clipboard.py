# Clipboard functions
"""
Clipboard utility.

Provides a simple interface for copying to and reading from
the system clipboard.
"""

from typing import Optional

import pyperclip


class ClipboardManager:
    """Handles clipboard operations."""

    @staticmethod
    def copy(text: str) -> bool:
        """
        Copy text to the system clipboard.

        Args:
            text: Text to copy.

        Returns:
            True if successful, False otherwise.
        """
        try:
            pyperclip.copy(text)
            return True
        except Exception:
            return False

    @staticmethod
    def paste() -> str:
        """
        Read text from the system clipboard.

        Returns:
            Clipboard contents or an empty string.
        """
        try:
            return pyperclip.paste()
        except Exception:
            return ""

    @staticmethod
    def clear() -> bool:
        """
        Clear the clipboard.

        Returns:
            True if successful.
        """
        return ClipboardManager.copy("")

    @staticmethod
    def has_text() -> bool:
        """
        Check whether the clipboard currently contains text.

        Returns:
            True if clipboard contains non-empty text.
        """
        text = ClipboardManager.paste()
        return bool(text.strip())