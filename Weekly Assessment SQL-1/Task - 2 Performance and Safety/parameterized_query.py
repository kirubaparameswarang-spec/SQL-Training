import psycopg2
from getpass import getpass


def get_orders(customer_id):
    password = getpass("PostgreSQL password: ")

    connection = psycopg2.connect(
        host="localhost",
        database="weekly_assessment_sql1",
        user="postgres",
        password=password,
        port=5432
    )

    try:
        with connection.cursor() as cursor:
            # Parameterized query prevents SQL injection
            cursor.execute(
                """
                SELECT id, customer_id, amount, status
                FROM performance_orders
                WHERE customer_id::text = %s
                """,
                (customer_id,)
            )

            return cursor.fetchall()
    finally:
        connection.close()


if __name__ == "__main__":
    value = input("Enter customer_id: ").strip()
    results = get_orders(value)

    if results:
        for order in results:
            print(order)
    else:
        print("No orders found.")