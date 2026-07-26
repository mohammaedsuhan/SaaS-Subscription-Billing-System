# SubLedger — Low-Level Design

## 1. Entity Relationship Diagram

```
┌──────────┐       ┌──────────────┐       ┌──────────────┐
│  Plan    │       │ Subscription │       │   Invoice    │
│──────────│1    N │──────────────│1    N │──────────────│
│ id       │───────│ id           │───────│ id           │
│ name     │       │ customer_id  │       │ subscription_│
│ billing_ │       │ plan_id      │       │ customer_id  │
│ cycle    │       │ status       │       │ amount_due   │
│ price    │       │ start_date   │       │ amount_paid  │
│ currency │       │ period_start │       │ currency     │
│ status   │       │ period_end   │       │ status       │
└──────────┘       │ cancelled_at │       │ period_start │
                   └──────────────┘       │ period_end   │
                          │               │ due_date     │
┌──────────┐              │               └──────────────┘
│ Customer │──────────────┘                     │
│──────────│1                                   │1
│ id       │                            ┌───────┴──────────────┐
│ name     │                            │                      │
│ email    │               ┌────────────┴──┐     ┌────────────┴──┐
│ company  │               │PaymentAttempt │     │  LedgerEntry  │
│ status   │               │───────────────│     │───────────────│
└──────────┘               │ id            │     │ id            │
     │                     │ invoice_id    │     │ customer_id   │
     │1                    │ amount        │     │ invoice_id    │
     │N                    │ currency      │     │ entry_type    │
     │                     │ status        │     │ amount        │
┌────┴──────────┐          │ provider_ref  │     │ reference_id  │
│  LedgerEntry  │          │ failure_reason│     │ description   │
│ (see right)   │          └───────────────┘     └───────────────┘
└───────────────┘
```

### Relationships
- Customer → Subscriptions (1:N)
- Customer → LedgerEntries (1:N)
- Plan → Subscriptions (1:N)
- Subscription → Invoices (1:N)
- Invoice → PaymentAttempts (1:N)
- Invoice → LedgerEntries (1:N)

---

## 2. Service Responsibility Table

| Service | Owns | Does NOT do |
|---|---|---|
| PlanService | Validate price > 0, billing cycle, status transitions | DB queries, HTTP responses |
| CustomerService | Enforce email uniqueness, create/fetch customers | Subscription logic |
| SubscriptionService | Create/cancel subscriptions, check active plan, prevent duplicate active subscription | Invoice generation |
| InvoiceService | Generate invoices, snapshot plan price at generation time, trigger ledger entry | Payment recording |
| PaymentService | Record payment attempts, validate amount vs remaining, update invoice status, trigger ledger | Invoice creation |
| LedgerService | Create append-only ledger entries, fetch customer ledger history | Any mutation of existing entries |

---

## 3. Repository Responsibility Table

| Repository | Entities | Common Methods |
|---|---|---|
| PlanRepository | Plan | create, get_by_id, get_all, update, deactivate |
| CustomerRepository | Customer | create, get_by_id, get_by_email, get_all |
| SubscriptionRepository | Subscription | create, get_by_id, get_all, get_active_subscription_for_plan, cancel |
| InvoiceRepository | Invoice | create, get_by_id, update_payment |
| PaymentRepository | PaymentAttempt | create |
| LedgerRepository | LedgerEntry | create, get_by_customer |

Repositories contain **only** DB read/write logic. No business rules, no HTTP exceptions.

---

## 4. Business Rule Ownership

| Rule | Where it lives |
|---|---|
| Plan price > 0 | `PlanCreate` schema validator + `PlanService.create_plan` + DB CheckConstraint |
| Customer email unique | `CustomerService.create_customer` checks via `CustomerRepository.get_by_email` + DB unique constraint |
| Inactive plan cannot be subscribed to | `SubscriptionService.create_subscription` |
| No duplicate active subscription to same plan | `SubscriptionService.create_subscription` via `SubscriptionRepository.get_active_subscription_for_plan` |
| Invoice amount_due comes from plan price | `InvoiceService.generate_invoice` snapshots `plan.price` at generation time |
| Payment cannot exceed unpaid amount | `PaymentService.record_payment` |
| Fully paid invoice → paid status | `PaymentService.record_payment` |
| Partial payment → partially_paid status | `PaymentService.record_payment` |
| Failed payment does not increase amount_paid | `PaymentService.record_payment` |
| Ledger entries are append-only | `LedgerRepository` has no update/delete methods by design |

---

## 5. Design Pattern: Repository Pattern + Service Layer

### Repository Pattern
Every entity has a dedicated repository class that owns all DB interactions for that entity. Routes and services never call SQLAlchemy directly — they go through repositories.

**Why:** Testability. You can swap the repository with a mock in tests. You can change the ORM without touching business logic.

### Service Layer Pattern
All business logic lives in service classes, not in routes. Routes only parse HTTP input and call the appropriate service method.

**Why:** Single Responsibility. A route's job is HTTP. A service's job is business logic. Mixing them makes both harder to test and maintain.

---

## 6. Invoice Generation Flow

```
Route /invoices/generate
  │
  ▼
InvoiceService.generate_invoice(subscription_id)
  ├── SubscriptionRepository.get_by_id(subscription_id)
  ├── Validate: subscription exists and status == "active"
  ├── PlanRepository.get_by_id(subscription.plan_id)
  ├── Snapshot plan.price as amount_due
  ├── Calculate period_start, period_end, due_date
  ├── InvoiceRepository.create(...)  → Invoice record
  ├── LedgerService.record_invoice_created(...)  → LedgerEntry record
  └── Return Invoice
```

---

## 7. Payment Recording Flow

```
Route /payments/record
  │
  ▼
PaymentService.record_payment(invoice_id, amount, status, ...)
  ├── InvoiceRepository.get_by_id(invoice_id)
  ├── Validate: invoice exists
  ├── If status == "success":
  │     Validate: amount <= (amount_due - amount_paid)
  ├── PaymentRepository.create(...)  → PaymentAttempt record
  ├── If status == "failed":
  │     LedgerService.record_payment_failure(...)
  │     (amount_paid NOT updated)
  └── If status == "success":
        InvoiceRepository.update_payment(new_amount_paid, new_status)
        LedgerService.record_payment_success(...)
        Return updated invoice status
```
