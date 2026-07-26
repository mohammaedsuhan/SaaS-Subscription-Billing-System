from fastapi import FastAPI
from app.routes import plans, customers, subscriptions, invoices, payments

app = FastAPI(
    title="SubLedger API",
    description="""
A simplified billing backend for SaaS companies.

Manages plans, customers, subscriptions, invoices, payments, and ledger entries
with strict separation between routes, services, repositories, models, and schemas.
    """,
    version="1.0.0",
)

# Register all routers
app.include_router(plans.router)
app.include_router(customers.router)
app.include_router(subscriptions.router)
app.include_router(invoices.router)
app.include_router(payments.router)


@app.get("/health", tags=["Health"])
def health_check():
    """Quick health check endpoint."""
    return {"status": "ok", "service": "subledger"}
