from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product, Reservation
from app.service import StockItem


class SqlAlchemyInventoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def lock_product(self, product_id: UUID) -> StockItem | None:
        result = await self.session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        )
        product = result.scalar_one_or_none()
        if product is None:
            return None
        return StockItem(id=product.id, available_quantity=product.available_quantity)

    async def find_reservation(self, idempotency_key: str) -> UUID | None:
        result = await self.session.execute(
            select(Reservation.id).where(Reservation.idempotency_key == idempotency_key)
        )
        return result.scalar_one_or_none()

    async def create_reservation(self, product: StockItem, quantity: int, key: str) -> UUID:
        database_product = await self.session.get(Product, product.id)
        if database_product is None:
            raise RuntimeError("Locked product disappeared before commit")
        database_product.available_quantity = product.available_quantity
        reservation = Reservation(product_id=product.id, quantity=quantity, idempotency_key=key)
        self.session.add(reservation)
        await self.session.flush()
        return reservation.id

    async def commit(self) -> None:
        await self.session.commit()
