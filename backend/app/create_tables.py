
from backend.app.database.connection import Base, engine

# Import all models so SQLAlchemy registers their tables
from backend.app.models.models import (
    Customer,
    Product,
    Order,
    OrderItem,
    SupportTicket,
    TicketResolution,
    KnowledgeDocument
)

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("All database tables created successfully!")

if __name__ == "__main__":
    create_tables()
