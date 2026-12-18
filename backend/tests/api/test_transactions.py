import pytest

from app.services import transaction_store as transaction_module


@pytest.mark.api
def test_list_transactions_passes_query_filters_to_repository(client, monkeypatch, sample_transaction):
    from app.routers import transactions

    captured = {}

    class FakeRepository:
        def list_transactions(self, **kwargs):
            captured.update(kwargs)
            return [sample_transaction()]

    monkeypatch.setattr(transactions, "TransactionRepository", FakeRepository)
    response = client.get("/api/transactions?start_date=2026-03-01&end_date=2026-03-31&category=food&source=pdf")
    assert response.status_code == 200
    assert response.json()[0]["merchant"] == "Coffee Day Global Limited"
    assert captured["user_id"]
    assert captured["start_date"].isoformat() == "2026-03-01"
    assert captured["end_date"].isoformat() == "2026-03-31"
    assert captured["category"] == "food"


@pytest.mark.api
def test_list_transactions_rejects_invalid_date(client):
    response = client.get("/api/transactions?start_date=not-a-date")
    assert response.status_code == 422


@pytest.mark.api
def test_delete_transaction_returns_not_found_for_missing_record(client, monkeypatch):
    from app.routers import transactions

    class FakeRepository:
        def delete(self, user_id, transaction_id): return False

    monkeypatch.setattr(transactions, "TransactionRepository", FakeRepository)
    response = client.delete("/api/transactions/missing")
    assert response.status_code == 404
