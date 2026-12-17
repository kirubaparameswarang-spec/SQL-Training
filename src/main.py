
from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.database import get_db
from src.routers.customers import router as customer_router
from src.routers.webhooks import router as webhook_router


app = FastAPI(
    title="Customer Management API",
    description="REST API for managing customer records and webhooks",
    version="1.1.0"
)


app.include_router(customer_router)
app.include_router(webhook_router)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": "healthy",
        "database": "connected"
    }
