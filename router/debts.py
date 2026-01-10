from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/debts", tags=["Debts"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class DebtCreate(BaseModel):
    person_name: str
    amount: float
    is_owed_to_me: bool
    description: str
    due_date: Optional[datetime] = None
    interest_rate: float = 0.0

class DebtPayment(BaseModel):
    amount: float
    wallet_id: Optional[uuid.UUID] = None

@router.post("")
async def add_debt(d: DebtCreate, service: FinanceService = Depends(get_finance_service)):
    return service.add_debt_record(d.person_name, d.amount, d.is_owed_to_me, d.description, d.due_date, d.interest_rate)

@router.get("")
async def list_debts(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_all_debts()

@router.post("/{debt_id}/pay")
async def pay_debt(debt_id: uuid.UUID, p: DebtPayment, service: FinanceService = Depends(get_finance_service)):
    try:
        return service.pay_debt(debt_id, p.amount, p.wallet_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/summary")
async def get_debt_summary(service: FinanceService = Depends(get_finance_service)):
    return service.get_debt_summary()
