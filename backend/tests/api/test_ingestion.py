import io

import pytest


@pytest.mark.api
def test_pdf_ingestion_requires_file(client):
    assert client.post("/api/ingest/pdf").status_code == 422


@pytest.mark.api
def test_image_ingestion_requires_files(client):
    assert client.post("/api/ingest/image").status_code == 422


@pytest.mark.api
def test_pdf_ingestion_passes_uploaded_file_to_service(client, monkeypatch):
    from app.routers import ingestion

    class FakePdf:
        def extract_preview(self, user_id, file_path):
            return {"preview_id": "preview-1", "transactions": []}

    monkeypatch.setattr(ingestion, "PdfIngestionService", FakePdf)
    response = client.post("/api/ingest/pdf", files={"file": ("statement.pdf", io.BytesIO(b"pdf"), "application/pdf")})
    assert response.status_code == 200
    assert response.json() == {"preview_id": "preview-1", "transactions": []}
