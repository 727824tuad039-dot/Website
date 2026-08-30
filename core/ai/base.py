# AI base classes
"""
Abstract base class for AI providers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class AIBase(ABC):
    """Base class for all AI providers."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
    ) -> str:
        """
        Generate a response from the AI model.

        Args:
            prompt:
                User prompt.

            system_prompt:
                Optional system instruction.

        Returns:
            AI response.
        """
        pass