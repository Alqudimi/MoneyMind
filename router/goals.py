from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/goals", tags=["Goals"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class GoalCreate(BaseModel):
    name: str
    target_amount: float
    current_amount: float = 0.0
    deadline: Optional[datetime] = None
    category: str = "general"
    priority: int = 1

@router.post("")
async def create_goal(g: GoalCreate, service: FinanceService = Depends(get_finance_service)):
    from core.models import FinancialGoal
    goal = FinancialGoal(name=g.name, target_amount=g.target_amount, current_amount=g.current_amount, deadline=g.deadline, category=g.category, priority=g.priority)
    service.db.add_goal(goal)
    return goal

@router.get("")
async def list_goals(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_all_goals()

@router.post("/{goal_id}/contribute")
async def contribute_to_goal(goal_id: uuid.UUID, amount: float, service: FinanceService = Depends(get_finance_service)):
    goals = service.db.get_all_goals()
    goal = next((g for g in goals if g.id == goal_id), None)
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    goal.current_amount += amount
    service.db.update_goal(goal)
    return goal
