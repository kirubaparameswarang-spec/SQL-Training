from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.auth import verify_api_key
from src.database import get_db
from src.models.customer import Customer
from src.schemas.customer import CustomerCreate, CustomerUpdate, CustomerOut


router = APIRouter(
    prefix="/customers",
    tags=["Customers"],
    dependencies=[Depends(verify_api_key)]
)


@router.post("/", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Customer).where(Customer.email == data.email))
    if existing:
        raise HTTPException(status_code=409, detail="Email already exists")

    customer = Customer(**data.model_dump())
    db.add(customer)

    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")

    return customer


@router.get("/", response_model=list[CustomerOut])
def list_customers(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str | None = None,
    db: Session = Depends(get_db)
):
    query = select(Customer)

    if search:
        query = query.where(Customer.name.ilike(f"%{search}%"))

    query = query.order_by(Customer.id).offset((page - 1) * per_page).limit(per_page)
    return db.scalars(query).all()


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    return customer


@router.put("/{customer_id}", response_model=CustomerOut)
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
    db: Session = Depends(get_db)
):
    customer = db.get(Customer, customer_id)

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    updates = data.model_dump(exclude_unset=True)

    if "name" in updates and updates["name"] is None:
        raise HTTPException(status_code=422, detail="Name cannot be null")

    if "email" in updates and updates["email"] is None:
        raise HTTPException(status_code=422, detail="Email cannot be null")

    if "email" in updates:
        existing = db.scalar(
            select(Customer).where(
                Customer.email == updates["email"],
                Customer.id != customer_id
            )
        )
        if existing:
            raise HTTPException(status_code=409, detail="Email already exists")

    for field, value in updates.items():
        setattr(customer, field, value)

    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")

    return customer


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    db.delete(customer)
    db.commit()