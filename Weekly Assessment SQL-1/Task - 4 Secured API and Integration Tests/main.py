
import os
import hmac
import hashlib
import json

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from models import Order as DBOrder

load_dotenv()

app = FastAPI(title="Weekly Assessment SQL-1 API")

API_KEY = os.getenv("API_KEY")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")


class OrderCreate(BaseModel):
    customer: str = Field(min_length=1)
    amount: float = Field(gt=0)


class OrderUpdate(BaseModel):
    customer: str = Field(min_length=1)
    amount: float = Field(gt=0)


def verify_api_key(x_api_key: str = Header(default=None)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key missing")

    if not API_KEY or not hmac.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=403, detail="Invalid API key")


@app.get("/")
def home():
    return {"message": "Secured Orders API is running"}


@app.get("/orders", dependencies=[Depends(verify_api_key)])
def get_orders(db: Session = Depends(get_db)):
    return db.query(DBOrder).order_by(DBOrder.id).all()


@app.get("/orders/{order_id}", dependencies=[Depends(verify_api_key)])
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(DBOrder).filter(DBOrder.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@app.post("/orders", status_code=201, dependencies=[Depends(verify_api_key)])
def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    existing = db.query(DBOrder).filter(
        DBOrder.customer.ilike(order.customer)
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Customer order already exists"
        )

    new_order = DBOrder(**order.model_dump())

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order


@app.put("/orders/{order_id}", dependencies=[Depends(verify_api_key)])
def update_order(
    order_id: int,
    order: OrderUpdate,
    db: Session = Depends(get_db)
):
    existing = db.query(DBOrder).filter(DBOrder.id == order_id).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Order not found")

    duplicate = db.query(DBOrder).filter(
        DBOrder.customer.ilike(order.customer),
        DBOrder.id != order_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Customer order already exists"
        )

    existing.customer = order.customer
    existing.amount = order.amount

    db.commit()
    db.refresh(existing)

    return existing


@app.delete("/orders/{order_id}", dependencies=[Depends(verify_api_key)])
def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(DBOrder).filter(DBOrder.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    db.delete(order)
    db.commit()

    return {"message": "Order deleted successfully"}


@app.post("/webhooks/order-events")
async def receive_order_event(
    request: Request,
    x_signature: str = Header(default="")
):
    if not WEBHOOK_SECRET:
        raise HTTPException(
            status_code=500,
            detail="Webhook secret not configured"
        )

    body = await request.body()

    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    supplied_signature = x_signature.removeprefix("sha256=")

    if not hmac.compare_digest(supplied_signature, expected_signature):
        raise HTTPException(
            status_code=401,
            detail="Invalid webhook signature"
        )

    try:
        event = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    return {
        "message": "Webhook accepted",
        "event": event
    }
