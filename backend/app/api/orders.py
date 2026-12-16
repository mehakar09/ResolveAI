
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4
from decimal import Decimal

from backend.app.database.connection import get_db
from backend.app.models.models import (
    Customer,
    Product,
    Order,
    OrderItem
)

from backend.app.schemas.order import (
    OrderCreate,
    OrderResponse
)

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# CREATE ORDER
@router.post("/", response_model=OrderResponse, status_code=201)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.id == order_data.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    if not order_data.items:
        raise HTTPException(
            status_code=400,
            detail="Order must contain at least one item"
        )

    product_ids = {
        item.product_id for item in order_data.items
    }

    products = db.query(Product).filter(
        Product.id.in_(product_ids),
        Product.is_active.is_(True)
    ).all()

    product_map = {
        product.id: product for product in products
    }

    if len(product_map) != len(product_ids):
        raise HTTPException(
            status_code=400,
            detail="One or more products do not exist or are inactive"
        )

    total_amount = Decimal("0.00")

    new_order = Order(
        order_number=f"ORD-{uuid4().hex[:8].upper()}",
        customer_id=order_data.customer_id,
        status="placed",
        total_amount=Decimal("0.00")
    )

    db.add(new_order)
    db.flush()

    for item in order_data.items:

        product = product_map[item.product_id]

        unit_price = product.price

        total_amount += unit_price * item.quantity

        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=unit_price
        )

        db.add(order_item)

    new_order.total_amount = total_amount

    try:
        db.commit()
        db.refresh(new_order)
        return new_order

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create order"
        )


# GET ALL ORDERS
@router.get("/", response_model=list[OrderResponse])
def get_orders(db: Session = Depends(get_db)):
    return (
        db.query(Order)
        .order_by(Order.created_at.desc())
        .all()
    )


# GET INDIVIDUAL ORDER
@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db)
):

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# GET CUSTOMER ORDER HISTORY
@router.get(
    "/customer/{customer_id}",
    response_model=list[OrderResponse]
)
def get_customer_orders(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .order_by(Order.created_at.desc())
        .all()
    )
