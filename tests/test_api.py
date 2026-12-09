from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app
client = TestClient(app)
# Fake database connection for testing
class FakeCursor:
    def execute(self, query):
        pass
    def fetchone(self):
        return (1,)
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        pass
class FakeConnection:
    def cursor(self):
        return FakeCursor()
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        pass
def test_health_check():
    with patch("app.main.get_connection", return_value=FakeConnection()):
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
def test_create_transfer_with_invalid_amount():
    response = client.post(
        "/transfers",
        json={
            "customer_id": 1,
            "recipient_id": 1,
            "amount": 5.00
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Transfer amount must be between 10 and 1000 USD"
    )
