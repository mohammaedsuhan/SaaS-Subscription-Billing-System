"""Tests for Customer business rules."""


def test_create_customer_success(client):
    response = client.post("/customers", json={
        "name": "Alice",
        "email": "alice@example.com",
        "company_name": "Acme Corp",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["status"] == "active"


def test_duplicate_email_fails(client):
    """Business rule: Customer email must be unique."""
    client.post("/customers", json={"name": "Alice", "email": "alice@example.com"})
    response = client.post("/customers", json={"name": "Alice2", "email": "alice@example.com"})
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_list_customers(client):
    client.post("/customers", json={"name": "Alice", "email": "alice@example.com"})
    client.post("/customers", json={"name": "Bob", "email": "bob@example.com"})
    response = client.get("/customers")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_customer_not_found(client):
    response = client.get("/customers/9999")
    assert response.status_code == 404
