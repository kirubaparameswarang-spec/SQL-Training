from database import SessionLocal
from models import Customer, Product


db = SessionLocal()

try:
    db.query(Customer).delete()
    db.query(Product).delete()

    customers = [
        Customer(name="Arun", city="Chennai", phone="9876543210"),
        Customer(name="Priya", city="Bangalore", phone="9876543211"),
        Customer(name="Rahul", city="Mumbai", phone="9876543212"),
    ]

    products = [
        Product(name="Laptop", price=50000, stock=10),
        Product(name="Mouse", price=1000, stock=20),
        Product(name="Keyboard", price=2000, stock=15),
    ]

    db.add_all(customers + products)
    db.commit()

    print("Sample customers and products inserted successfully.")

finally:
    db.close()