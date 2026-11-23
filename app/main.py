from collections import defaultdict
from contextlib import asynccontextmanager
from decimal import Decimal
import json
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select

from app.database import engine, get_session
from app.config import SEED_PASSWORDS
from app.models import (
    AuditLog,
    Inventory,
    Order,
    OrderItem,
    Payment,
    Product,
    Unit,
    User,
    now_utc,
)
from app.schemas import (
    LoyaltyConsentInput,
    MenuItemOutput,
    OrderInput,
    OrderOutput,
    OrderStatusInput,
    PaymentInput,
    RegisterInput,
    TokenOutput,
    UnitOutput,
    UserPublic,
)
from app.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_demo_data()
    yield


app = FastAPI(title="Raízes do Nordeste API", version="1.0.0", lifespan=lifespan)
SessionDep = Annotated[Session, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def seed_demo_data():
    with Session(engine) as session:
        demo_users = [
            ("Administrador", "admin@raizes.local", "ADMIN"),
            ("Cliente Demonstração", "cliente@raizes.local", "CLIENTE"),
            ("Cozinha Demonstração", "cozinha@raizes.local", "COZINHA"),
            ("Atendente Demonstração", "atendente@raizes.local", "ATENDENTE"),
        ]
        for name, email, role in demo_users:
            password = SEED_PASSWORDS[role]
            if not password:
                continue
            if not session.exec(select(User).where(User.email == email)).first():
                session.add(User(
                    name=name, email=email, password_hash=hash_password(password),
                    role=role, loyalty_consent=(role == "CLIENTE"),
                    loyalty_consent_at=now_utc() if role == "CLIENTE" else None,
                ))

        unit = session.exec(select(Unit).where(Unit.name == "Unidade Recife Centro")).first()
        if not unit:
            unit = Unit(name="Unidade Recife Centro", city="Recife")
            session.add(unit)
            session.flush()

        products = [
            ("Tapioca de queijo", "Tapioca recheada com queijo coalho", Decimal("18.00"), 20),
            ("Cuscuz completo", "Cuscuz com acompanhamentos", Decimal("22.00"), 15),
            ("Suco de cajá", "Suco regional", Decimal("9.00"), 25),
        ]
        for name, description, price, quantity in products:
            product = session.exec(select(Product).where(Product.name == name)).first()
            if not product:
                product = Product(name=name, description=description, price=price)
                session.add(product)
                session.flush()
            inventory = session.exec(select(Inventory).where(
                Inventory.unit_id == unit.id, Inventory.product_id == product.id
            )).first()
            if not inventory:
                session.add(Inventory(unit_id=unit.id, product_id=product.id, quantity=quantity))
        session.commit()


@app.post("/auth/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(data: RegisterInput, session: SessionDep):
    if session.exec(select(User).where(User.email == data.email)).first():
        raise HTTPException(status_code=409, detail="E-mail já cadastrado")
    user = User(
        name=data.name, email=str(data.email), password_hash=hash_password(data.password),
        loyalty_consent=data.loyalty_consent,
        loyalty_consent_at=now_utc() if data.loyalty_consent else None,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return UserPublic(
        id=user.id, name=user.name, email=user.email,
        role=user.role, loyalty_consent=user.loyalty_consent,
        loyalty_consent_at=user.loyalty_consent_at.isoformat() if user.loyalty_consent_at else None,
    )


@app.post("/auth/token", response_model=TokenOutput)
def login(data: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    user = session.exec(select(User).where(User.email == data.username)).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos")
    return TokenOutput(access_token=create_access_token(user))


@app.get("/auth/me", response_model=UserPublic)
def me(user: CurrentUser):
    return UserPublic(
        id=user.id, name=user.name, email=user.email,
        role=user.role, loyalty_consent=user.loyalty_consent,
        loyalty_consent_at=user.loyalty_consent_at.isoformat() if user.loyalty_consent_at else None,
    )


@app.patch("/auth/me/loyalty-consent", response_model=UserPublic)
def update_loyalty_consent(data: LoyaltyConsentInput, session: SessionDep, user: CurrentUser):
    user.loyalty_consent = data.consent
    user.loyalty_consent_at = now_utc()
    session.add(user)
    session.add(AuditLog(
        user_id=user.id, action="LOYALTY_CONSENT_UPDATED", entity="USER",
        entity_id=user.id, details=json.dumps({"consent": data.consent}),
    ))
    session.commit()
    session.refresh(user)
    return UserPublic(
        id=user.id, name=user.name, email=user.email, role=user.role,
        loyalty_consent=user.loyalty_consent,
        loyalty_consent_at=user.loyalty_consent_at.isoformat(),
    )


@app.get("/units", response_model=list[UnitOutput])
def list_units(session: SessionDep):
    return session.exec(select(Unit).where(Unit.active == True)).all()  # noqa: E712


@app.get("/units/{unit_id}/menu", response_model=list[MenuItemOutput])
def unit_menu(unit_id: int, session: SessionDep):
    unit = session.get(Unit, unit_id)
    if not unit or not unit.active:
        raise HTTPException(status_code=404, detail="Unidade não encontrada")
    rows = session.exec(
        select(Product, Inventory)
        .join(Inventory, Inventory.product_id == Product.id)
        .where(Inventory.unit_id == unit_id, Product.active == True, Inventory.quantity > 0)  # noqa: E712
    ).all()
    return [MenuItemOutput(
        product_id=product.id, name=product.name, description=product.description,
        price=product.price, available_quantity=inventory.quantity,
    ) for product, inventory in rows]


@app.post("/orders", response_model=OrderOutput, status_code=status.HTTP_201_CREATED)
def create_order(data: OrderInput, session: SessionDep, user: CurrentUser):
    if user.role not in {"CLIENTE", "ATENDENTE", "GERENTE", "ADMIN"}:
        raise HTTPException(status_code=403, detail="Perfil sem permissão para criar pedidos")
    unit = session.get(Unit, data.unit_id)
    if not unit or not unit.active:
        raise HTTPException(status_code=404, detail="Unidade não encontrada")

    quantities = defaultdict(int)
    for item in data.items:
        quantities[item.product_id] += item.quantity

    details = []
    total = Decimal("0.00")
    for product_id, quantity in quantities.items():
        product = session.get(Product, product_id)
        stock = session.exec(select(Inventory).where(
            Inventory.unit_id == data.unit_id, Inventory.product_id == product_id
        )).first()
        if not product or not product.active:
            raise HTTPException(status_code=404, detail=f"Produto {product_id} não encontrado")
        if not stock:
            raise HTTPException(status_code=404, detail=f"Produto {product_id} indisponível nesta unidade")
        if stock.quantity < quantity:
            raise HTTPException(status_code=409, detail=f"Estoque insuficiente para {product.name}")
        details.append((product, stock, quantity))
        total += product.price * quantity

    order = Order(user_id=user.id, unit_id=unit.id, channel=data.channel, total=total.quantize(Decimal("0.01")))
    session.add(order)
    session.flush()
    for product, stock, quantity in details:
        stock.quantity -= quantity
        session.add(OrderItem(
            order_id=order.id, product_id=product.id,
            quantity=quantity, unit_price=product.price,
        ))
    log_action(session, user, "ORDER_CREATED", order.id, {"status": order.status})
    session.commit()
    session.refresh(order)
    return order_view(order, session)


def order_view(order: Order, session: Session) -> OrderOutput:
    items = session.exec(select(OrderItem).where(OrderItem.order_id == order.id)).all()
    payments = session.exec(select(Payment).where(Payment.order_id == order.id)).all()
    return OrderOutput(
        id=order.id, user_id=order.user_id, unit_id=order.unit_id,
        channel=order.channel, status=order.status, total=order.total,
        items=items, payments=payments,
    )


def log_action(session: Session, user: User, action: str, order_id: int, details: dict):
    session.add(AuditLog(
        user_id=user.id, action=action, entity="ORDER", entity_id=order_id,
        details=json.dumps(details, ensure_ascii=False),
    ))


@app.get("/orders", response_model=list[OrderOutput])
def list_orders(
    session: SessionDep,
    user: CurrentUser,
    canal_pedido: str | None = Query(default=None, alias="canalPedido"),
    order_status: str | None = Query(default=None, alias="status"),
):
    query = select(Order)
    if user.role == "CLIENTE":
        query = query.where(Order.user_id == user.id)
    if canal_pedido:
        query = query.where(Order.channel == canal_pedido)
    if order_status:
        query = query.where(Order.status == order_status)
    return [order_view(order, session) for order in session.exec(query).all()]


@app.get("/orders/{order_id}", response_model=OrderOutput)
def get_order(order_id: int, session: SessionDep, user: CurrentUser):
    order = session.get(Order, order_id)
    if not order or (user.role == "CLIENTE" and order.user_id != user.id):
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return order_view(order, session)


@app.post("/orders/{order_id}/payment", response_model=OrderOutput)
def pay_order(order_id: int, data: PaymentInput, session: SessionDep, user: CurrentUser):
    order = session.get(Order, order_id)
    if not order or (user.role == "CLIENTE" and order.user_id != user.id):
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    if user.role not in {"CLIENTE", "ATENDENTE", "GERENTE", "ADMIN"}:
        raise HTTPException(status_code=403, detail="Perfil sem permissão para pagar")
    if order.status != "AGUARDANDO_PAGAMENTO":
        raise HTTPException(status_code=409, detail="Pedido não está aguardando pagamento")

    payment_status = "APROVADO" if data.result == "APPROVED" else "RECUSADO"
    session.add(Payment(
        order_id=order.id, status=payment_status,
        response_payload=f'{{"simulado":true,"resultado":"{data.result}"}}',
    ))
    if data.result == "APPROVED":
        order.status = "EM_PREPARACAO"
    else:
        order.status = "CANCELADO"
        restore_order_stock(order.id, order.unit_id, session)
    session.add(order)
    log_action(session, user, "PAYMENT_PROCESSED", order.id, {
        "payment_status": payment_status, "order_status": order.status,
    })
    session.commit()
    session.refresh(order)
    return order_view(order, session)


def restore_order_stock(order_id: int, unit_id: int, session: Session):
    for item in session.exec(select(OrderItem).where(OrderItem.order_id == order_id)).all():
        stock = session.exec(select(Inventory).where(
            Inventory.unit_id == unit_id, Inventory.product_id == item.product_id
        )).first()
        if stock:
            stock.quantity += item.quantity


@app.patch("/orders/{order_id}/status", response_model=OrderOutput)
def update_order_status(
    order_id: int,
    data: OrderStatusInput,
    session: SessionDep,
    user: CurrentUser,
):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    allowed = {
        ("EM_PREPARACAO", "PRONTO"): {"COZINHA", "GERENTE", "ADMIN"},
        ("PRONTO", "ENTREGUE"): {"ATENDENTE", "GERENTE", "ADMIN"},
    }
    target = data.status
    if target == "CANCELADO":
        if user.id != order.user_id and user.role not in {"GERENTE", "ADMIN"}:
            raise HTTPException(status_code=403, detail="Sem permissão para cancelar este pedido")
        if order.status in {"CANCELADO", "ENTREGUE"}:
            raise HTTPException(status_code=409, detail="Pedido não pode ser cancelado neste status")
        if user.id == order.user_id and order.status != "AGUARDANDO_PAGAMENTO":
            raise HTTPException(status_code=409, detail="Cliente só pode cancelar antes do pagamento")
        restore_order_stock(order.id, order.unit_id, session)
    elif user.role not in allowed.get((order.status, target), set()):
        raise HTTPException(status_code=403, detail="Transição de status não permitida")

    order.status = target
    session.add(order)
    log_action(session, user, "ORDER_STATUS_CHANGED", order.id, {"status": target})
    session.commit()
    session.refresh(order)
    return order_view(order, session)


@app.get("/audit", response_model=list[AuditLog])
def list_audit_logs(
    session: SessionDep,
    user: Annotated[User, Depends(require_roles("ADMIN", "GERENTE"))],
):
    return session.exec(select(AuditLog).order_by(AuditLog.created_at.desc())).all()
