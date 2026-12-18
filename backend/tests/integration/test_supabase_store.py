import pytest

from app.services import supabase_store as module


@pytest.mark.integration
def test_list_transactions_builds_user_and_date_filters(fake_supabase_client):
    client = fake_supabase_client([])
    store = module.SupabaseStore.__new__(module.SupabaseStore)
    store.client = client
    rows = store.list_transactions("user-a", {"start_date": "2026-03-01", "end_date": "2026-03-31", "category": "food", "source": "pdf"})
    assert rows == []
    assert client.last_table == "transactions"
    assert ("eq", "user_id", "user-a") in client.query.calls
    assert ("gte", "date", "2026-03-01") in client.query.calls
    assert ("lte", "date", "2026-03-31") in client.query.calls
    assert ("eq", "category", "food") in client.query.calls
    assert ("eq", "source", "pdf") in client.query.calls


@pytest.mark.integration
def test_store_without_client_is_safe_for_local_tests():
    store = module.SupabaseStore.__new__(module.SupabaseStore)
    store.client = None
    assert store.list_transactions("user-a") == []
    assert store.match_transactions("user-a", [0.1]) == []
    assert store.delete("user-a", "tx-1") is False
    assert store.save_many([]) == []
