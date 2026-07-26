"""Tests for Subscription business rules."""
import pytest


@pytest.fixture
def plan_and_customer(client):
    plan = client.post("/plans", json={
        "name": "Pro", "billing_cycle": "monthly", "price": "49.99", "currency": "USD"
    }).json()
    customer = client.post("/customers", json={
        "name": "Alice", "email": "alice@example.com"
    }).json()
    return plan, customer


def test_create_subscription_success(client, plan_and_customer):
    plan, customer = plan_and_customer
    response = client.post("/subscriptions", json={
        "customer_id": customer["id"],
        "plan_id": plan["id"],
    })
    assert response.status_code == 201
    assert response.json()["status"] == "active"


def test_cannot_subscribe_to_inactive_plan(client, plan_and_customer):
    """Business rule: A subscription cannot be created for an inactive plan."""
    plan, customer = plan_and_customer
    client.patch(f"/plans/{plan['id']}/deactivate")
    response = client.post("/subscriptions", json={
        "customer_id": customer["id"],
        "plan_id": plan["id"],
    })
    assert response.status_code == 400
    assert "inactive" in response.json()["detail"]


def test_no_duplicate_active_subscription(client, plan_and_customer):
    """Business rule: A customer cannot have two active subscriptions to the same plan."""
    plan, customer = plan_and_customer
    client.post("/subscriptions", json={"customer_id": customer["id"], "plan_id": plan["id"]})
    response = client.post("/subscriptions", json={"customer_id": customer["id"], "plan_id": plan["id"]})
    assert response.status_code == 409
    assert "already has an active subscription" in response.json()["detail"]


def test_cancel_subscription(client, plan_and_customer):
    plan, customer = plan_and_customer
    sub = client.post("/subscriptions", json={
        "customer_id": customer["id"], "plan_id": plan["id"]
    }).json()
    response = client.patch(f"/subscriptions/{sub['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
