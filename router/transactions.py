from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime
from core.models import Category, TransactionType
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/transactions", tags=["Transactions"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class TransactionCreate(BaseModel):
    amount: float
    category: Optional[Category] = None
    description: str
    currency: str = "USD"
    wallet_id: Optional[uuid.UUID] = None

@router.post("/income")
async def add_income(t: TransactionCreate, service: FinanceService = Depends(get_finance_service)):
    return service.record_income(t.amount, t.category, t.description, t.currency, t.wallet_id)

@router.post("/expense")
async def add_expense(t: TransactionCreate, service: FinanceService = Depends(get_finance_service)):
    return service.record_expense(t.amount, t.category, t.description, t.currency, t.wallet_id)

@router.get("")
async def list_transactions(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_all_transactions()

@router.get("/{transaction_id}")
async def get_transaction(transaction_id: uuid.UUID, service: FinanceService = Depends(get_finance_service)):
    transactions = service.db.get_all_transactions()
    transaction = next((t for t in transactions if t.id == transaction_id), None)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.get("/category/{category}")
async def list_transactions_by_category(category: Category, service: FinanceService = Depends(get_finance_service)):
    transactions = service.db.get_all_transactions()
    return [t for t in transactions if t.category == category]
