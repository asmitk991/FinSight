from types import SimpleNamespace

import pytest

from app.services import transaction_store as module


@pytest.mark.integration
def test_prepare_transaction_normalizes_and_fingerprints(sample_transaction, monkeypatch):
    class FakeResolver:
        def resolve_profile(self, merchant, **kwargs):
            return SimpleNamespace(canonical_name="Chai Adda", category="food", confidence=0.95)

    class FakeLlm:
        def generate_embedding(self, text):
            return [0.1, 0.2, 0.3]

    monkeypatch.setattr(module, "MerchantResolver", FakeResolver)
    monkeypatch.setattr(module, "LlmService", FakeLlm)
    repository = module.TransactionRepository.__new__(module.TransactionRepository)
    repository.merchant_resolver = FakeResolver()
    repository.llm_service = FakeLlm()
    prepared = repository._prepare_transaction("user-a", sample_transaction(merchant="PaitdoCHAAIDDA"))
    assert prepared.user_id == "user-a"
    assert prepared.merchant == "Chai Adda"
    assert prepared.category == "food"
    assert prepared.embedding == [0.1, 0.2, 0.3]
    assert len(prepared.transaction_fingerprint) == 64


@pytest.mark.integration
def test_fingerprint_changes_for_user_or_transaction_identity(sample_transaction, monkeypatch):
    class FakeResolver:
        def resolve_profile(self, merchant, **kwargs):
            return SimpleNamespace(canonical_name=merchant, category=None, confidence=0)

    class FakeLlm:
        def generate_embedding(self, text): return []

    monkeypatch.setattr(module, "MerchantResolver", FakeResolver)
    monkeypatch.setattr(module, "LlmService", FakeLlm)
    repository = module.TransactionRepository.__new__(module.TransactionRepository)
    repository.merchant_resolver = FakeResolver(); repository.llm_service = FakeLlm()
    first = repository._prepare_transaction("user-a", sample_transaction())
    second = repository._prepare_transaction("user-b", sample_transaction())
    third = repository._prepare_transaction("user-a", sample_transaction(amount=111))
    assert first.transaction_fingerprint != second.transaction_fingerprint
    assert first.transaction_fingerprint != third.transaction_fingerprint
