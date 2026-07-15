from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class InventoryError(Exception):
    """Base inventory domain error."""


class InsufficientStockError(InventoryError):
    """Raised when a reservation exceeds available stock."""


class ProductNotFoundError(InventoryError):
    """Raised when a requested product does not exist."""


@dataclass(slots=True)
class StockItem:
    id: UUID
    available_quantity: int


class InventoryRepository(Protocol):
    async def lock_product(self, product_id: UUID) -> StockItem | None: ...
    async def find_reservation(self, idempotency_key: str) -> UUID | None: ...
    async def create_reservation(self, product: StockItem, quantity: int, key: str) -> UUID: ...
    async def commit(self) -> None: ...


class InventoryService:
    def __init__(self, repository: InventoryRepository) -> None:
        self.repository = repository

    async def reserve(self, product_id: UUID, quantity: int, idempotency_key: str) -> UUID:
        existing = await self.repository.find_reservation(idempotency_key)
        if existing:
            return existing

        product = await self.repository.lock_product(product_id)
        if product is None:
            raise ProductNotFoundError
        if product.available_quantity < quantity:
            raise InsufficientStockError

        product.available_quantity -= quantity
        reservation_id = await self.repository.create_reservation(
            product, quantity, idempotency_key
        )
        await self.repository.commit()
        return reservation_id
