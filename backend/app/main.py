
from fastapi import FastAPI
from backend.app.api.products import router as product_router
from backend.app.api.orders import router as order_router
from backend.app.api.customers import router as customer_router
from backend.app.api.tickets import router as ticket_router
from backend.app.api.resolutions import router as resolution_router
app = FastAPI(
    title="ResolveAI",
    description="Enterprise Customer Support Intelligence Platform",
    version="1.0.0"
)

app.include_router(customer_router)
app.include_router(ticket_router)
app.include_router(product_router)
app.include_router(order_router)
app.include_router(resolution_router)
@app.get("/")
def home():
    return {"message": "Welcome to ResolveAI", "status": "Running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
