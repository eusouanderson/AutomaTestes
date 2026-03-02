from __future__ import annotations

from abc import ABC, abstractmethod


class LLMService(ABC):
    """Abstraction for any LLM provider used by the platform."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate text output based on the provided prompt."""
