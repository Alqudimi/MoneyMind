from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from core.models import Category, BudgetPeriod
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/budgets", tags=["Budgets"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class BudgetCreate(BaseModel):
    category: Category
    limit: float
    period_type: BudgetPeriod
    period_value: str
    rollover: float = 0.0

@router.post("")
async def set_budget(b: BudgetCreate, service: FinanceService = Depends(get_finance_service)):
    return service.set_budget(b.category, b.limit, b.period_type, b.period_value, b.rollover)

@router.get("")
async def list_budgets(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_budgets()

@router.get("/{budget_id}")
async def get_budget(budget_id: uuid.UUID, service: FinanceService = Depends(get_finance_service)):
    budgets = service.db.get_budgets()
    budget = next((b for b in budgets if b.id == budget_id), None)
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget
