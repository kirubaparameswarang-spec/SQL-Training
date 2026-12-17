
import hashlib
import hmac

from src.config import settings


def create_customer(client, email="arun@example.com"):
    return client.post(
        "/customers/",
        headers={"X-API-Key": settings.api_key},
        json={
            "name": "Arun",
            "email": email,
            "phone": "9876543210",
            "city": "Chennai"
        }
    )


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_customer(client):
    response = create_customer(client)
    assert response.status_code == 201
    assert response.json()["name"] == "Arun"


def test_list_customers(client):
    create_customer(client)
    response = client.get(
        "/customers/",
        headers={"X-API-Key": settings.api_key}
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_customer(client):
    created = create_customer(client)
    customer_id = created.json()["id"]

    response = client.get(
        f"/customers/{customer_id}",
        headers={"X-API-Key": settings.api_key}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Arun"


def test_update_customer(client):
    created = create_customer(client)
    customer_id = created.json()["id"]

    response = client.put(
        f"/customers/{customer_id}",
        headers={"X-API-Key": settings.api_key},
        json={"city": "Coimbatore"}
    )
    assert response.status_code == 200
    assert response.json()["city"] == "Coimbatore"


def test_delete_customer(client):
    created = create_customer(client)
    customer_id = created.json()["id"]

    response = client.delete(
        f"/customers/{customer_id}",
        headers={"X-API-Key": settings.api_key}
    )
    assert response.status_code == 204


def test_missing_api_key(client):
    response = client.get("/customers/")
    assert response.status_code == 401


def test_invalid_api_key(client):
    response = client.get(
        "/customers/",
        headers={"X-API-Key": "wrong-key"}
    )
    assert response.status_code == 403


def test_customer_not_found(client):
    response = client.get(
        "/customers/9999",
        headers={"X-API-Key": settings.api_key}
    )
    assert response.status_code == 404


def test_duplicate_email(client):
    create_customer(client)
    response = create_customer(client)

    assert response.status_code == 409


def test_invalid_customer_input(client):
    response = client.post(
        "/customers/",
        headers={"X-API-Key": settings.api_key},
        json={
            "name": "",
            "email": "invalid-email"
        }
    )
    assert response.status_code == 422


def test_webhook_valid_signature(client):
    payload = b'{"event":"customer.created","customer_id":101}'

    signature = hmac.new(
        settings.webhook_secret.encode("utf-8"),
        payload,
        hashlib.sha256
    ).hexdigest()

    response = client.post(
        "/webhooks/customer-events",
        content=payload,
        headers={"X-Signature": signature}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "accepted"


def test_webhook_tampered_payload(client):
    original = b'{"event":"customer.created","customer_id":101}'
    tampered = b'{"event":"customer.created","customer_id":999}'

    signature = hmac.new(
        settings.webhook_secret.encode("utf-8"),
        original,
        hashlib.sha256
    ).hexdigest()

    response = client.post(
        "/webhooks/customer-events",
        content=tampered,
        headers={"X-Signature": signature}
    )

    assert response.status_code == 401


def test_webhook_missing_signature(client):
    response = client.post(
        "/webhooks/customer-events",
        json={"event": "customer.created"}
    )
    assert response.status_code == 401
