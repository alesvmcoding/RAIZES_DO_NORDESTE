from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


def now_utc():
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    email: str = Field(index=True, unique=True)
    password_hash: str
    role: str = "CLIENTE"
    loyalty_consent: bool = False
    loyalty_consent_at: datetime | None = None


class Unit(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    city: str
    active: bool = True


class Product(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str = ""
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    active: bool = True


class Inventory(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("unit_id", "product_id"),)

    id: int | None = Field(default=None, primary_key=True)
    unit_id: int = Field(foreign_key="unit.id", index=True)
    product_id: int = Field(foreign_key="product.id", index=True)
    quantity: int = Field(default=0, ge=0)


class Order(SQLModel, table=True):
    __tablename__ = "orders"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    unit_id: int = Field(foreign_key="unit.id", index=True)
    channel: str = Field(index=True)
    status: str = Field(default="AGUARDANDO_PAGAMENTO", index=True)
    total: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    created_at: datetime = Field(default_factory=now_utc)


class OrderItem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id", index=True)
    product_id: int = Field(foreign_key="product.id")
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)


class Payment(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id", index=True)
    status: str
    method: str = "MOCK"
    response_payload: str = "{}"
    created_at: datetime = Field(default_factory=now_utc)


class AuditLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    action: str
    entity: str
    entity_id: int
    details: str = "{}"
    created_at: datetime = Field(default_factory=now_utc)
