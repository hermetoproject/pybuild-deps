"""utilities module."""

from __future__ import annotations

from collections.abc import Iterable


def dedup(items: Iterable[str]) -> list[str]:
    """Drop repeated items, keeping the first of each in its original order."""
    return list(dict.fromkeys(items))
