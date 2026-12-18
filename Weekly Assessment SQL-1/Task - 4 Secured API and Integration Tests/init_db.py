
from database import Base, engine
from models import Order

Base.metadata.create_all(bind=engine)

print("Test database tables created successfully.")
