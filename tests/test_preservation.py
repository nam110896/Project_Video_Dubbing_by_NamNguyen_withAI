from scripts.check_preservation import catalog, compare, cases
import pytest


def test_incremental_contract():
    old = {"FEAT-001": ("REQ-001", "VERIFIED", "WORKING")}
    compare(old, dict(old, **{"FEAT-035": ("REQ-035", "VERIFIED", "WORKING")}))
    for replacement in ({}, {"FEAT-001": ("REQ-002", "VERIFIED", "WORKING")},
                        {"FEAT-001": ("REQ-001", "INFERRED", "WORKING")}):
        with pytest.raises(ValueError):
            compare(old, replacement)


def test_new_feature_requires_tests():
    docs = {"docs/PROJECT_REQUIREMENTS.md": "| REQ-035 | FEAT-035 | VERIFIED | test |",
            "docs/FEATURE_INVENTORY.md": "| FEAT-035 | X | REQ-035 | a | b | c | d | WORKING |",
            "docs/TEST_MATRIX.md": "| FEAT-036 | REQ-035 | test |"}
    with pytest.raises(ValueError, match="mapping"):
        catalog(docs.__getitem__)


def test_class_and_function_cases():
    assert cases("class Suite:\n def test_old(self): pass\nasync def test_new(): pass") == {
        "Suite.test_old", ".test_new"}
