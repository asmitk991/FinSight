import pytest


@pytest.mark.security
@pytest.mark.api
def test_protected_transaction_route_requires_bearer_token(unauthenticated_client):
    assert unauthenticated_client.get("/api/transactions").status_code == 403


@pytest.mark.security
@pytest.mark.api
def test_protected_goal_route_requires_bearer_token(unauthenticated_client):
    assert unauthenticated_client.get("/api/goals").status_code == 403
