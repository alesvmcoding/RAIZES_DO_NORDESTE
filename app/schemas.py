from typing import Literal
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field as PydanticField


Channel = Literal["APP", "TOTEM", "BALCAO", "PICKUP", "WEB"]
OrderStatus = Literal[
    "AGUARDANDO_PAGAMENTO", "EM_PREPARACAO", "PRONTO", "ENTREGUE", "CANCELADO"
]


class RegisterInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str = PydanticField(min_length=2, max_length=100)
    email: EmailStr
    password: str = PydanticField(min_length=8)
    loyalty_consent: bool = False


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
    loyalty_consent: bool
    loyalty_consent_at: str | None = None


class LoyaltyConsentInput(BaseModel):
    consent: bool


class OrderItemInput(BaseModel):
    product_id: int = PydanticField(gt=0)
    quantity: int = PydanticField(gt=0)


class OrderInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    unit_id: int = PydanticField(gt=0)
    channel: Channel = PydanticField(alias="canalPedido")
    items: list[OrderItemInput] = PydanticField(min_length=1)


class PaymentInput(BaseModel):
    result: Literal["APPROVED", "DECLINED"]


class OrderStatusInput(BaseModel):
    status: OrderStatus


class TokenOutput(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UnitOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    city: str
    active: bool


class MenuItemOutput(BaseModel):
    product_id: int
    name: str
    description: str
    price: Decimal
    available_quantity: int


class OrderItemOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    quantity: int
    unit_price: Decimal


class PaymentOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    status: str
    method: str
    response_payload: str


class OrderOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    unit_id: int
    channel: Channel = PydanticField(serialization_alias="canalPedido")
    status: OrderStatus
    total: Decimal
    items: list[OrderItemOutput]
    payments: list[PaymentOutput]
