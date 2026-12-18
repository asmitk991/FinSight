from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import TransactionRecord, TransactionSource, TransactionType
from app.services.auth import get_current_user_id


TEST_USER = "11111111-1111-1111-1111-111111111111"


@pytest.fixture
def user_id():
    return TEST_USER


@pytest.fixture
def sample_transaction():
    def build(**overrides):
        values = {
            "date": "2026-03-01T12:00:00",
            "merchant": "Coffee Day Global Limited",
            "amount": 110.0,
            "currency": "INR",
            "type": TransactionType.debit,
            "category": "food",
            "source": TransactionSource.pdf,
            "raw_text": "01 Mar 2026 | Coffee Day Global Limited | 110 | debit",
            "embedding_text": "Coffee Day Global Limited transaction on 01 March 2026 for INR 110.00, food category, debit.",
            "reference_id": "ref-1",
        }
        values.update(overrides)
        return TransactionRecord(**values)

    return build


@pytest.fixture
def client():
    app.dependency_overrides[get_current_user_id] = lambda: TEST_USER
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def unauthenticated_client():
    return TestClient(app)


@pytest.fixture
def fake_supabase_client():
    class Query:
        def __init__(self, rows=None):
            self.rows = rows or []
            self.calls = []

        def select(self, value):
            self.calls.append(("select", value)); return self

        def eq(self, field, value):
            self.calls.append(("eq", field, value)); return self

        def gte(self, field, value):
            self.calls.append(("gte", field, value)); return self

        def lte(self, field, value):
            self.calls.append(("lte", field, value)); return self

        def order(self, field, desc=False):
            self.calls.append(("order", field, desc)); return self

        def execute(self):
            return SimpleNamespace(data=self.rows)

    class Client:
        def __init__(self, rows=None):
            self.query = Query(rows)
            self.last_table = None

        def table(self, name):
            self.last_table = name
            return self.query

    return Client
