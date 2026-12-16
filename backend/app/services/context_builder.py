
from sqlalchemy.orm import selectinload

from backend.app.database.connection import SessionLocal
from backend.app.models.models import (
    Customer,
    Order,
    OrderItem,
    SupportTicket
)

def build_customer_context(ticket_id: int):
    """
    Build a structured business context for a support ticket.

    Transactional facts are retrieved from PostgreSQL,
    not inferred from policy documents.
    """

    db = SessionLocal()

    try:
        # 1. Retrieve the ticket and its customer.
        ticket = (
            db.query(SupportTicket)
            .options(
                selectinload(SupportTicket.customer),
                selectinload(SupportTicket.resolutions)
            )
            .filter(SupportTicket.id == ticket_id)
            .first()
        )

        if ticket is None:
            return None

        customer = ticket.customer

        # 2. Retrieve this customer's orders and their products.
        orders = (
            db.query(Order)
            .options(
                selectinload(Order.items).selectinload(
                    # Load each order item's associated product.
                    # This avoids a separate query per product.
                    __import__(
                        "backend.app.models.models",
                        fromlist=["OrderItem"]
                    ).OrderItem.product
                )
            )
            .filter(Order.customer_id == customer.id)
            .order_by(Order.created_at.desc())
            .all()
        )

        # 3. Retrieve the customer's previous support tickets.
        previous_tickets = (
            db.query(SupportTicket)
            .options(selectinload(SupportTicket.resolutions))
            .filter(
                SupportTicket.customer_id == customer.id,
                SupportTicket.id != ticket.id
            )
            .order_by(SupportTicket.created_at.desc())
            .limit(10)
            .all()
        )

        context = {
            "customer": {
                "id": customer.id,
                "name": customer.name,
                "email": customer.email
            },

            "current_ticket": {
                "id": ticket.id,
                "ticket_number": ticket.ticket_number,
                "subject": ticket.subject,
                "description": ticket.description,
                "category": ticket.category,
                "priority": ticket.priority,
                "status": ticket.status,
                "created_at": (
                    ticket.created_at.isoformat()
                    if ticket.created_at else None
                ),
                "previous_resolutions": [
                    {
                        "resolution_text": r.resolution_text,
                        "resolution_status": r.resolution_status,
                        "created_at": (
                            r.created_at.isoformat()
                            if r.created_at else None
                        )
                    }
                    for r in ticket.resolutions
                ]
            },

            "orders": [
                {
                    "id": order.id,
                    "order_number": order.order_number,
                    "status": order.status,
                    "total_amount": str(order.total_amount),
                    "created_at": (
                        order.created_at.isoformat()
                        if order.created_at else None
                    ),
                    "items": [
                        {
                            "product_id": item.product_id,
                            "product_name": (
                                item.product.name
                                if item.product else None
                            ),
                            "quantity": item.quantity,
                            "unit_price": str(item.unit_price)
                        }
                        for item in order.items
                    ]
                }
                for order in orders
            ],

            "previous_tickets": [
                {
                    "ticket_number": previous.ticket_number,
                    "subject": previous.subject,
                    "category": previous.category,
                    "status": previous.status,
                    "resolutions": [
                        {
                            "resolution_text": r.resolution_text,
                            "resolution_status": r.resolution_status
                        }
                        for r in previous.resolutions
                    ]
                }
                for previous in previous_tickets
            ]
        }

        return context

    finally:
        db.close()