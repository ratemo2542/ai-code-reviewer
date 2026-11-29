"""Optional AI provider contract; no network provider is enabled by default."""

from typing import Protocol


class ReviewProvider(Protocol):
    def review(self, source: str, *, language: str = "python") -> str:
        """Return advisory review notes for supplied source."""
