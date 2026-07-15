from uuid import UUID, uuid4

import pytest

from app.service import InsufficientStockError, InventoryService, ProductNotFoundError, StockItem


class FakeRepository:
    def __init__(self, product: StockItem | None) -> None:
        self.product = product
        self.reservations: dict[str, UUID] = {}
        self.committed = False

    async def lock_product(self, product_id: UUID) -> StockItem | None:
        return self.product if self.product and self.product.id == product_id else None

    async def find_reservation(self, idempotency_key: str) -> UUID | None:
        return self.reservations.get(idempotency_key)

    async def create_reservation(self, product: StockItem, quantity: int, key: str) -> UUID:
        reservation_id = uuid4()
        self.reservations[key] = reservation_id
        return reservation_id

    async def commit(self) -> None:
        self.committed = True


@pytest.mark.asyncio
async def test_reservation_decrements_stock_and_commits() -> None:
    product = StockItem(id=uuid4(), available_quantity=10)
    repository = FakeRepository(product)
    result = await InventoryService(repository).reserve(product.id, 3, "checkout-001")
    assert result == repository.reservations["checkout-001"]
    assert product.available_quantity == 7
    assert repository.committed is True


@pytest.mark.asyncio
async def test_reservation_is_idempotent() -> None:
    product = StockItem(id=uuid4(), available_quantity=10)
    repository = FakeRepository(product)
    service = InventoryService(repository)
    first = await service.reserve(product.id, 2, "checkout-002")
    second = await service.reserve(product.id, 2, "checkout-002")
    assert first == second
    assert product.available_quantity == 8


@pytest.mark.asyncio
async def test_rejects_insufficient_stock() -> None:
    product = StockItem(id=uuid4(), available_quantity=1)
    with pytest.raises(InsufficientStockError):
        await InventoryService(FakeRepository(product)).reserve(product.id, 2, "checkout-003")


@pytest.mark.asyncio
async def test_rejects_unknown_product() -> None:
    with pytest.raises(ProductNotFoundError):
        await InventoryService(FakeRepository(None)).reserve(uuid4(), 1, "checkout-004")
