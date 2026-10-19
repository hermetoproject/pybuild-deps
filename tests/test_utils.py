"""Test utils module."""

from pybuild_deps.utils import dedup


def test_dedup_keeps_first_occurrence_order():
    """Order decides which option wins, so dedup must not reorder."""
    assert dedup(["-f b", "-f a", "-f b", "--pre"]) == ["-f b", "-f a", "--pre"]
