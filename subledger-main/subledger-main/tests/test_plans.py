"""Tests for Plan business rules."""


def test_create_plan_success(client):
    response = client.post("/plans", json={
        "name": "Pro Plan",
        "billing_cycle": "monthly",
        "price": "49.99",
        "currency": "USD",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Pro Plan"
    assert data["status"] == "active"
    assert float(data["price"]) == 49.99


def test_create_plan_price_zero_fails(client):
    """Business rule: Plan price must be greater than 0."""
    response = client.post("/plans", json={
        "name": "Free Plan",
        "billing_cycle": "monthly",
        "price": "0",
        "currency": "USD",
    })
    assert response.status_code == 422


def test_create_plan_negative_price_fails(client):
    """Business rule: Plan price must be greater than 0."""
    response = client.post("/plans", json={
        "name": "Bad Plan",
        "billing_cycle": "monthly",
        "price": "-10",
        "currency": "USD",
    })
    assert response.status_code == 422


def test_deactivate_plan(client):
    create = client.post("/plans", json={
        "name": "Starter", "billing_cycle": "monthly", "price": "9.99", "currency": "USD"
    })
    plan_id = create.json()["id"]
    response = client.patch(f"/plans/{plan_id}/deactivate")
    assert response.status_code == 200
    assert response.json()["status"] == "inactive"


def test_get_plan_not_found(client):
    response = client.get("/plans/9999")
    assert response.status_code == 404
