
from database import SessionLocal
from models import Customer, Product, Order
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()


def run_sql_demo():
    db = SessionLocal()

    try:
        product = db.query(Product).filter_by(id=1).first()

        if not product:
            raise ValueError("Product ID 1 not found")

        # Reset test data for consistent output
        db.query(Order).delete()
        product.stock = 10
        db.commit()

        # Successful order
        old_stock = product.stock
        product.stock -= 2

        order = Order(
            customer_id=1,
            product_id=1,
            qty=2,
            total_amount=product.price * 2
        )

        db.add(order)
        db.commit()

        print(f"Order placed: stock {old_stock} -> {product.stock}")

        # Reset stock and orders for rollback demonstration
        db.query(Order).delete()
        product.stock = 10
        db.commit()

        try:
            product.stock -= 1
            raise RuntimeError("Forced failure for rollback test")

        except RuntimeError:
            db.rollback()
            db.refresh(product)
            print(
                "Forced failure: rolled back, "
                f"stock still {product.stock}"
            )

    finally:
        db.close()


def run_mongodb_demo():
    uri = os.getenv("MONGODB_URI")

    client = MongoClient(uri)

    try:
        collection = client["weekly_assessment_orm"]["order_events"]

        collection.delete_many({})

        events = [
            {"event_id": 1, "customer_id": 1, "amount": 500},
            {"event_id": 2, "customer_id": 1, "amount": 800},
            {"event_id": 3, "customer_id": 2, "amount": 1000},
            {"event_id": 4, "customer_id": 2, "amount": 2000},
            {"event_id": 5, "customer_id": 3, "amount": 1500},
        ]

        collection.insert_many(events)

        result = collection.aggregate([
            {
                "$group": {
                    "_id": "$customer_id",
                    "total_amount": {"$sum": "$amount"}
                }
            },
            {"$match": {"_id": 1}}
        ])

        customer = next(result, None)

        if customer:
            print(
                f"Mongo totals: customer 1 -> "
                f"{customer['total_amount']}"
            )

    finally:
        client.close()


if __name__ == "__main__":
    run_sql_demo()
    run_mongodb_demo()
