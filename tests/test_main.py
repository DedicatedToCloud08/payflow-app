from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz_returns_ok():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_then_fetch_payment():
    created = client.post("/payments", json={"amount_cents": 2500, "currency": "EUR"})
    assert created.status_code == 201
    payment_id = created.json()["id"]

    fetched = client.get(f"/payments/{payment_id}")
    assert fetched.status_code == 200
    assert fetched.json()["amount_cents"] == 2500
    assert fetched.json()["status"] == "PENDING"


def test_rejects_negative_amount():
    response = client.post("/payments", json={"amount_cents": -5, "currency": "EUR"})
    assert response.status_code == 422


def test_unknown_payment_returns_404():
    response = client.get("/payments/does-not-exist")
    assert response.status_code == 404
