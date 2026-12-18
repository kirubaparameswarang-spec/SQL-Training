import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")

client = MongoClient(MONGODB_URI)
db = client["weekly_assessment_orm"]
collection = db["order_events"]

try:
    collection.delete_many({})

    events = [
        {"event_id": 1, "customer_id": 1, "amount": 500},
        {"event_id": 2, "customer_id": 1, "amount": 800},
        {"event_id": 3, "customer_id": 2, "amount": 1000},
        {"event_id": 4, "customer_id": 2, "amount": 2000},
        {"event_id": 5, "customer_id": 3, "amount": 1500},
    ]

    collection.insert_many(events)
    print("5 order events inserted successfully.")

    pipeline = [
        {
            "$group": {
                "_id": "$customer_id",
                "total_amount": {"$sum": "$amount"},
                "order_count": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]

    print("\nOrder totals by customer:")

    for result in collection.aggregate(pipeline):
        print(result)

finally:
    client.close()