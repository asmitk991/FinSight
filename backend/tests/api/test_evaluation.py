import pytest


@pytest.mark.api
def test_evaluation_run_returns_runner_result(client, monkeypatch):
    from app.routers import evaluation

    class FakeService:
        def load_cases(self, path):
            return []

        def run(self, user_id, cases):
            return {"experiment_id": "run-1", "case_count": 0, "results": []}

    monkeypatch.setattr(evaluation, "EvaluationService", FakeService)
    response = client.post("/api/evaluation/run")
    assert response.status_code == 200
    assert response.json()["experiment_id"] == "run-1"


@pytest.mark.api
def test_evaluation_run_requires_authentication(unauthenticated_client):
    assert unauthenticated_client.post("/api/evaluation/run").status_code == 403
