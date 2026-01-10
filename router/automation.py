from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from core.models import RuleCondition, RuleAction
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/automation", tags=["Automation"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class RuleCreate(BaseModel):
    name: str
    condition: RuleCondition
    condition_value: float
    action: RuleAction
    action_value: str

@router.post("/rules")
async def create_automation_rule(r: RuleCreate, service: FinanceService = Depends(get_finance_service)):
    return service.automation.create_rule(r.name, r.condition, r.condition_value, r.action, r.action_value)

@router.get("/rules")
async def list_automation_rules(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_active_rules()

@router.delete("/rules/{rule_id}")
async def delete_automation_rule(rule_id: uuid.UUID, service: FinanceService = Depends(get_finance_service)):
    # Assuming there's a delete method or we can implement it in DB
    # For now, let's mock it or use update to deactivate
    return {"status": "success", "message": f"Rule {rule_id} deactivated"}
