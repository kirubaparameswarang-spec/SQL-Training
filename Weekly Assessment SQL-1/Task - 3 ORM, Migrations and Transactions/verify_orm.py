from database import SessionLocal
from models import Customer

db = SessionLocal()

try:
    customers = db.query(Customer).all()

    for customer in customers:
        print(f"Customer: {customer.name}")
        print(f"City: {customer.city}")
        print(f"Phone: {customer.phone}")
        print(f"Orders: {len(customer.orders)}")

        for order in customer.orders:
            print(
                f"  Order ID: {order.id}, "
                f"Product ID: {order.product_id}, "
                f"Quantity: {order.qty}, "
                f"Total: {order.total_amount}"
            )

        print("-" * 30)

finally:
    db.close()