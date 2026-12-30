"""Tests for asfdata's where filters."""
import pytest

from plugins.asfdata import where_parts


def test_single_condition_remains_strict():
    entries = {"a": {"status": "active"}, "b": {"status": "retired"}}
    where_parts(entries, "status eq active")
    assert list(entries) == ["a"]
    with pytest.raises(KeyError):
        where_parts({"a": {}}, "status eq active")


def test_multiple_conditions_and_optional_keys():
    entries = {
        "a": {"status": "active", "homepage": ""},
        "b": {"status": "active"},
        "c": {"status": "retired", "homepage": "example.org"},
    }
    where_parts(entries, ["status eq active", "homepage?"])
    assert list(entries) == ["a"]


def test_invalid_condition_does_not_modify_entries():
    entries = {"a": {"status": "active"}}
    with pytest.raises(ValueError):
        where_parts(entries, ["status eq active", "homepage? extra"])
    assert list(entries) == ["a"]
