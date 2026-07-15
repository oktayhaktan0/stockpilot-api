from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models import Reservation
from app.repository import SqlAlchemyInventoryRepository
from app.schemas import HealthRead, ReservationCreate, ReservationRead
from app.service import InsufficientStockError, InventoryService, ProductNotFoundError

app = FastAPI(
    title="StockPilot API",
    version="1.0.0",
    summary="Concurrency-safe inventory reservations for modern commerce systems.",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get("/health", response_model=HealthRead, tags=["Operations"])
async def health() -> HealthRead:
    return HealthRead(status="ok", service="stockpilot-api", version="1.0.0")


@app.post(
    "/v1/reservations",
    response_model=ReservationRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Inventory"],
)
async def create_reservation(
    payload: ReservationCreate,
    idempotency_key: Annotated[str, Header(min_length=8, max_length=120)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ReservationRead:
    service = InventoryService(SqlAlchemyInventoryRepository(session))
    try:
        reservation_id = await service.reserve(
            payload.product_id, payload.quantity, idempotency_key
        )
    except ProductNotFoundError as error:
        raise HTTPException(status_code=404, detail="Product not found") from error
    except InsufficientStockError as error:
        raise HTTPException(status_code=409, detail="Insufficient stock") from error

    reservation = await session.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=500, detail="Reservation could not be loaded")
    return ReservationRead.model_validate(reservation)
