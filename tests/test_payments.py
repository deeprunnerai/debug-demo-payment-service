import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import Payment

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_health_check():
    """This test should pass"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_payment_missing_stripe_key():
    """
    This test will fail because STRIPE_API_KEY is not set correctly
    The error will reveal the env var name mismatch bug
    """
    response = client.post(
        "/api/v1/payments",
        json={
            "amount": 1000,
            "currency": "usd",
            "customer_id": "cus_test123",
            "description": "Test payment"
        }
    )
    # This will fail with a Stripe authentication error
    assert response.status_code == 200


def test_get_nonexistent_payment():
    """This test should pass - proper error handling for 404"""
    response = client.get("/api/v1/payments/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_list_payments():
    """This test passes but hints at performance issues with large datasets"""
    response = client.get("/api/v1/payments")
    assert response.status_code == 200
    assert "payments" in response.json()


def test_refund_nonexistent_payment():
    """This test should pass"""
    response = client.post("/api/v1/payments/99999/refund")
    assert response.status_code == 404


@pytest.mark.skip(reason="Requires valid Stripe test key")
def test_duplicate_payment_creation():
    """
    Test for idempotency - currently skipped
    This test would reveal the lack of idempotency key handling
    """
    payment_data = {
        "amount": 5000,
        "currency": "usd",
        "customer_id": "cus_test456",
        "description": "Idempotency test"
    }

    # Create payment twice with same data
    response1 = client.post("/api/v1/payments", json=payment_data)
    response2 = client.post("/api/v1/payments", json=payment_data)

    # Should return same payment, not create duplicate
    # But currently will create two charges
    assert response1.json()["payment_id"] == response2.json()["payment_id"]


@pytest.mark.skip(reason="Load test - requires concurrent requests")
def test_connection_pool_under_load():
    """
    This test would reveal the connection pool bottleneck
    Currently skipped but would fail under concurrent load
    """
    import concurrent.futures

    def make_request():
        return client.get("/api/v1/payments")

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(make_request) for _ in range(50)]
        results = [f.result() for f in futures]

    # With pool_size=1, this will be very slow or timeout
    assert all(r.status_code == 200 for r in results)
