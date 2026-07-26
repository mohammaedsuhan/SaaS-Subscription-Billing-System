"""Tests for Invoice and Payment business rules."""
import pytest


@pytest.fixture
def active_subscription(client):
    plan = client.post("/plans", json={
        "name": "Pro", "billing_cycle": "monthly", "price": "100.00", "currency": "USD"
    }).json()
    customer = client.post("/customers", json={
        "name": "Alice", "email": "alice@example.com"
    }).json()
    sub = client.post("/subscriptions", json={
        "customer_id": customer["id"], "plan_id": plan["id"]
    }).json()
    return sub, customer


def test_generate_invoice(client, active_subscription):
    """Invoice amount_due should come from the plan price."""
    sub, customer = active_subscription
    response = client.post("/invoices/generate", json={"subscription_id": sub["id"]})
    assert response.status_code == 201
    data = response.json()
    assert float(data["amount_due"]) == 100.00
    assert float(data["amount_paid"]) == 0.00
    assert data["status"] == "issued"


def test_cannot_generate_invoice_for_cancelled_subscription(client, active_subscription):
    sub, _ = active_subscription
    client.patch(f"/subscriptions/{sub['id']}/cancel")
    response = client.post("/invoices/generate", json={"subscription_id": sub["id"]})
    assert response.status_code == 400


def test_payment_success_updates_invoice_status(client, active_subscription):
    """Successful payment should update amount_paid and move invoice to paid."""
    sub, _ = active_subscription
    invoice = client.post("/invoices/generate", json={"subscription_id": sub["id"]}).json()

    response = client.post("/payments/record", json={
        "invoice_id": invoice["id"],
        "amount": "100.00",
        "currency": "USD",
        "status": "success",
        "provider_reference": "ch_test_001",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["invoice_status"] == "paid"
    assert float(data["invoice_amount_paid"]) == 100.00


def test_partial_payment_sets_partially_paid(client, active_subscription):
    """Partial payment should set invoice to partially_paid."""
    sub, _ = active_subscription
    invoice = client.post("/invoices/generate", json={"subscription_id": sub["id"]}).json()

    response = client.post("/payments/record", json={
        "invoice_id": invoice["id"],
        "amount": "40.00",
        "currency": "USD",
        "status": "success",
    })
    assert response.status_code == 201
    assert response.json()["invoice_status"] == "partially_paid"


def test_failed_payment_does_not_increase_amount_paid(client, active_subscription):
    """Business rule: A failed payment should not increase amount_paid."""
    sub, _ = active_subscription
    invoice = client.post("/invoices/generate", json={"subscription_id": sub["id"]}).json()

    response = client.post("/payments/record", json={
        "invoice_id": invoice["id"],
        "amount": "100.00",
        "currency": "USD",
        "status": "failed",
        "failure_reason": "insufficient_funds",
    })
    assert response.status_code == 201
    data = response.json()
    assert float(data["invoice_amount_paid"]) == 0.00
    assert data["payment_attempt"]["status"] == "failed"


def test_payment_cannot_exceed_unpaid_amount(client, active_subscription):
    """Business rule: A successful payment cannot exceed the remaining unpaid amount."""
    sub, _ = active_subscription
    invoice = client.post("/invoices/generate", json={"subscription_id": sub["id"]}).json()

    response = client.post("/payments/record", json={
        "invoice_id": invoice["id"],
        "amount": "200.00",  # more than amount_due of 100.00
        "currency": "USD",
        "status": "success",
    })
    assert response.status_code == 400
    assert "exceeds remaining" in response.json()["detail"]


def test_ledger_entries_created_for_invoice_and_payment(client, active_subscription):
    """Ledger entries should be created for invoice_created and payment_success."""
    sub, customer = active_subscription
    invoice = client.post("/invoices/generate", json={"subscription_id": sub["id"]}).json()

    client.post("/payments/record", json={
        "invoice_id": invoice["id"],
        "amount": "100.00",
        "currency": "USD",
        "status": "success",
    })

    ledger = client.get(f"/customers/{customer['id']}/ledger").json()
    entry_types = [e["entry_type"] for e in ledger]
    assert "invoice_created" in entry_types
    assert "payment_success" in entry_types
