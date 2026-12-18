import pytest


@pytest.mark.api
def test_create_goal_rejects_deadline_before_start(client):
    response = client.post("/api/goals", json={"name": "Trip", "target_amount": 10000, "current_amount": 0, "start_date": "2026-05-01", "deadline": "2026-04-01"})
    assert response.status_code == 422


@pytest.mark.api
def test_create_goal_rejects_invalid_target_type(client):
    response = client.post("/api/goals", json={"name": "Trip", "target_amount": "not-a-number", "start_date": "2026-01-01", "deadline": "2026-04-01"})
    assert response.status_code == 422


@pytest.mark.api
def test_missing_goal_is_404(client, monkeypatch):
    from app.routers import goals

    class FakeService:
        def progress(self, user_id, goal_id): return None

    monkeypatch.setattr(goals, "service", lambda: FakeService())
    response = client.get("/api/goals/missing/progress")
    assert response.status_code == 404


@pytest.mark.api
def test_create_goal_returns_progress_contract(client, monkeypatch):
    from app.routers import goals

    class FakeService:
        def create(self, user_id, payload):
            return {"goal": {"id": "goal-1", "user_id": user_id, "name": payload.name}, "progress_percentage": 0}

    monkeypatch.setattr(goals, "service", lambda: FakeService())
    response = client.post("/api/goals", json={"name": "Trip", "target_amount": 10000, "start_date": "2026-01-01", "deadline": "2026-04-01"})
    assert response.status_code == 200
    assert response.json()["goal"]["user_id"] == "11111111-1111-1111-1111-111111111111"
