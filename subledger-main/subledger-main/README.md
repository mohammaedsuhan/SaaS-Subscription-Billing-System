# SubLedger

A simplified billing backend for SaaS companies built with FastAPI, SQLAlchemy, Alembic, and PostgreSQL.

## Stack

- **FastAPI** — web framework + auto Swagger docs
- **SQLAlchemy** — ORM
- **Alembic** — database migrations
- **PostgreSQL** — database
- **uv** — package manager
- **Docker + docker-compose** — containerization
- **pytest** — testing

---

## Setup

### Option 1: Docker (recommended)

```bash
# Start PostgreSQL + API
docker-compose up --build

# In a new terminal, run migrations
docker-compose exec api uv run alembic upgrade head
```

API runs at: http://localhost:8000  
Swagger docs: http://localhost:8000/docs

---

### Option 2: Local (uv)

**Prerequisites:** Python 3.12, PostgreSQL running locally

```bash
# 1. Clone and enter the project
cd subledger

# 2. Create and activate virtual environment
uv venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Mac/Linux

# 3. Install dependencies
uv add fastapi uvicorn sqlalchemy alembic psycopg2-binary pydantic-settings python-dotenv pytest httpx email-validator

# 4. Set up environment
copy .env.example .env
# Edit .env with your PostgreSQL credentials

# 5. Run migrations
uv run alembic upgrade head

# 6. Start the server
uv run uvicorn app.main:app --reload
```

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /plans | Create a plan |
| GET | /plans | List all plans |
| GET | /plans/{id} | Get plan by ID |
| PATCH | /plans/{id} | Update plan |
| PATCH | /plans/{id}/deactivate | Deactivate plan |
| POST | /customers | Create a customer |
| GET | /customers | List customers |
| GET | /customers/{id} | Get customer |
| GET | /customers/{id}/ledger | Customer ledger history |
| POST | /subscriptions | Create subscription |
| GET | /subscriptions | List subscriptions |
| PATCH | /subscriptions/{id}/cancel | Cancel subscription |
| POST | /invoices/generate | Generate invoice |
| GET | /invoices/{id} | Get invoice |
| POST | /payments/record | Record payment attempt |

Full interactive docs at `/docs` (Swagger UI).

---

## Running Tests

```bash
uv run pytest tests/ -v
```

Tests use SQLite in-memory — no PostgreSQL required for testing.

---

## Assumptions & Limitations


- Authentication/RBAC is out of scope
- No real payment gateway integration (Stripe etc.)
- Proration is not implemented
- One active subscription per customer per plan (base rule)
- Invoice due date is set to 7 days after period_end
- billing_cycle values: monthly (30d), quarterly (90d), yearly (365d), custom (30d)
