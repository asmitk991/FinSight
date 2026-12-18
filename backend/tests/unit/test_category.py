import pytest

from app.services.category import (
    infer_question_category,
    normalize_category,
    normalize_category_with_context,
    normalize_merchant_name,
)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("PaitdoCHAAIDDA", "Chai Adda"),
        ("PaitdoAmiktumar", "Amit Kumar"),
        ("PaitdoUBEIRNDISAYSTEPMRSIVALTIEMITED", "Uber India Systems Private Limited"),
        ("ReceifvreodMmanojkumar", "Manoj Kumar"),
    ],
)
def test_normalize_merchant_name_repairs_statement_variants(raw, expected):
    assert normalize_merchant_name(raw) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    ("merchant", "expected"),
    [("Swiggy", "food"), ("Uber India Systems Private Limited", "transport"),
     ("BESCOM Electricity", "utilities"), ("Acme 42", "other")],
)
def test_normalize_category_uses_known_mappings_and_safe_default(merchant, expected):
    assert normalize_category(merchant) == expected


@pytest.mark.unit
def test_normalize_category_uses_line_items_when_merchant_is_ambiguous():
    assert normalize_category("Local Market", line_items=["apple", "milk", "bread"]) == "groceries"
    assert normalize_category("Cafe", line_items=["chicken", "naan", "coffee"]) == "food"


@pytest.mark.unit
def test_context_overrides_person_and_self_transfer_semantics():
    assert normalize_category_with_context("Amit Kumar", transfer_kind="person") == "transfer"
    assert normalize_category_with_context("My savings", transfer_kind="self_transfer") == "self_transfer"


@pytest.mark.unit
def test_question_category_is_case_insensitive_and_unknown_is_none():
    assert infer_question_category("How much did I spend on FOOD?") == "food"
    assert infer_question_category("Show me everything") is None
