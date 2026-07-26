from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.services.customer_service import CustomerService
from app.services.ledger_service import LedgerService
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.schemas.ledger import LedgerEntryResponse

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer. Email must be unique."""
    return CustomerService(db).create_customer(data)


@router.get("", response_model=list[CustomerResponse])
def list_customers(db: Session = Depends(get_db)):
    """List all customers."""
    return CustomerService(db).list_customers()


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Fetch a customer by ID."""
    return CustomerService(db).get_customer(customer_id)


@router.get("/{customer_id}/ledger", response_model=list[LedgerEntryResponse])
def get_customer_ledger(customer_id: int, db: Session = Depends(get_db)):
    """Fetch append-only ledger history for a customer."""
    # Verify customer exists first
    CustomerService(db).get_customer(customer_id)
    return LedgerService(db).get_customer_ledger(customer_id)
