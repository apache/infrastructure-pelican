"""Tests for converting roster mappings to names and ASF IDs."""
from plugins.asfdata import asfid_part


def test_roster_single_multiple_and_empty():
    entries = {
        "single": {"roster": {"alice": {"name": "Alice"}}},
        "multiple": {"roster": {"bob": {"name": "Bob"}, "carol": {"name": "Carol"}}},
        "empty": {"roster": {}},
    }
    asfid_part(entries, "roster")
    assert entries["single"] == {"roster": "Alice", "availid": "alice"}
    assert entries["multiple"] == {"roster": ["Bob", "Carol"], "availid": ["bob", "carol"]}
    assert entries["empty"] == {"roster": [], "availid": []}
