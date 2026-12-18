import json
from types import SimpleNamespace

import pytest

from app.services import merchant_resolver as module
from app.services.merchant_resolver import MerchantResolver


@pytest.fixture
def resolver(tmp_path, monkeypatch):
    registry = tmp_path / "merchant_registry.json"
    base = tmp_path / "merchant_profiles.json"
    base.write_text(json.dumps({"profiles": {}}), encoding="utf-8")
    monkeypatch.setattr(module, "get_settings", lambda: SimpleNamespace(
        merchant_registry_file=registry, merchant_profiles_file=base
    ))
    return MerchantResolver()


@pytest.mark.unit
def test_builtin_alias_resolves_to_canonical_profile(resolver):
    profile = resolver.resolve_profile("PaitdoCHAAIDDA")
    assert profile.canonical_name == "Chai Adda"
    assert profile.category == "food"
    assert profile.source == "builtin"
    assert profile.confidence >= 0.9


@pytest.mark.unit
@pytest.mark.parametrize("value", ["", "   ", "-,: "])
def test_empty_merchant_gets_safe_canonical_name(resolver, value):
    assert resolver.resolve_profile(value).canonical_name == "Unknown merchant"


@pytest.mark.unit
def test_unknown_merchant_is_persisted_and_reused(resolver):
    first = resolver.resolve_profile("Local Corner Shop")
    second = resolver.resolve_profile("Local Corner Shop")
    assert first.canonical_name == second.canonical_name == "Local Corner Shop"
    assert second.source == "heuristic"


@pytest.mark.unit
def test_malformed_registry_falls_back_without_crashing(resolver):
    resolver.path.write_text("not json", encoding="utf-8")
    assert resolver.resolve("New merchant") == "New merchant"


@pytest.mark.unit
def test_high_similarity_existing_profile_is_reused(resolver):
    resolver.path.write_text(json.dumps({"profiles": {"coffeeday": {
        "canonical_name": "Coffee Day Global Limited", "category": "food",
        "merchant_type": "business", "confidence": 0.9, "source": "manual",
        "search_summary": None,
    }}}), encoding="utf-8")
    assert resolver.resolve_profile("CoffeeDay").canonical_name == "Coffee Day Global Limited"
