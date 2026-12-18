import pytest


@pytest.mark.api
def test_agent_query_rejects_missing_question(client):
    response = client.post("/api/agent/query", json={})
    assert response.status_code == 422


@pytest.mark.api
def test_agent_query_returns_service_response(client, monkeypatch):
    from app.routers import agent

    class FakeAgent:
        def query(self, **kwargs):
            return {"answer": "INR 100.00", "supporting_transactions": [], "metrics": {"debit_total": 100}}

    monkeypatch.setattr(agent, "FinanceAgentService", FakeAgent)
    response = client.post("/api/agent/query", json={"question": "How much did I spend?"})
    assert response.status_code == 200
    assert response.json()["metrics"]["debit_total"] == 100


@pytest.mark.api
def test_agent_report_rejects_missing_date_range(client):
    assert client.post("/api/agent/report", json={}).status_code == 422


@pytest.mark.api
def test_agent_executive_report_returns_service_response(client, monkeypatch):
    from app.routers import agent

    class FakeAgent:
        def executive_report(self, **kwargs):
            return {"headline": "Stable", "overview": "Overview", "behavioral_insights": [], "recommendations": [], "health_score": 80, "health_label": "Excellent"}

    monkeypatch.setattr(agent, "FinanceAgentService", FakeAgent)
    response = client.post("/api/agent/executive-report", json={"start_date": "2026-03-01", "end_date": "2026-03-31"})
    assert response.status_code == 200
    assert response.json()["health_score"] == 80
