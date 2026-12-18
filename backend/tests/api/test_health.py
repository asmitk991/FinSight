import pytest


@pytest.mark.api
def test_health_is_public_and_returns_status(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
