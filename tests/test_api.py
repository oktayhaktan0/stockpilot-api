from collections.abc import AsyncIterator
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import get_session
from app.main import app
from app.service import InsufficientStockError, InventoryService, ProductNotFoundError


class FakeSession:
    def __init__(self, reservation: SimpleNamespace | None = None) -> None:
        self.reservation = reservation

    async def get(self, model: object, identifier: object) -> SimpleNamespace | None:
        return self.reservation


def client_with_session(session: FakeSession) -> TestClient:
    async def override_session() -> AsyncIterator[FakeSession]:
        yield session

    app.dependency_overrides[get_session] = override_session
    return TestClient(app)


def test_health_endpoint() -> None:
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "stockpilot-api", "version": "1.0.0"}


def test_reservation_returns_not_found(monkeypatch) -> None:
    async def missing(*args: object) -> None:
        raise ProductNotFoundError

    monkeypatch.setattr(InventoryService, "reserve", missing)
    response = client_with_session(FakeSession()).post(
        "/v1/reservations",
        headers={"Idempotency-Key": "checkout-404"},
        json={"product_id": str(uuid4()), "quantity": 1},
    )
    app.dependency_overrides.clear()
    assert response.status_code == 404


def test_reservation_returns_conflict(monkeypatch) -> None:
    async def unavailable(*args: object) -> None:
        raise InsufficientStockError

    monkeypatch.setattr(InventoryService, "reserve", unavailable)
    response = client_with_session(FakeSession()).post(
        "/v1/reservations",
        headers={"Idempotency-Key": "checkout-409"},
        json={"product_id": str(uuid4()), "quantity": 100},
    )
    app.dependency_overrides.clear()
    assert response.status_code == 409


def test_reservation_returns_created_record(monkeypatch) -> None:
    reservation_id = uuid4()
    product_id = uuid4()

    async def created(*args: object) -> object:
        return reservation_id

    monkeypatch.setattr(InventoryService, "reserve", created)
    reservation = SimpleNamespace(
        id=reservation_id,
        product_id=product_id,
        quantity=2,
        status="confirmed",
        created_at="2026-07-15T12:00:00Z",
    )
    response = client_with_session(FakeSession(reservation)).post(
        "/v1/reservations",
        headers={"Idempotency-Key": "checkout-created"},
        json={"product_id": str(product_id), "quantity": 2},
    )
    app.dependency_overrides.clear()
    assert response.status_code == 201
    assert response.json()["id"] == str(reservation_id)


def test_reservation_handles_missing_created_record(monkeypatch) -> None:
    async def created(*args: object) -> object:
        return uuid4()

    monkeypatch.setattr(InventoryService, "reserve", created)
    response = client_with_session(FakeSession()).post(
        "/v1/reservations",
        headers={"Idempotency-Key": "checkout-missing"},
        json={"product_id": str(uuid4()), "quantity": 2},
    )
    app.dependency_overrides.clear()
    assert response.status_code == 500
