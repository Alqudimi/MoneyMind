from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from core.models import AssetType
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/assets", tags=["Assets"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class AssetCreate(BaseModel):
    name: str
    asset_type: AssetType
    value: float
    currency: str = "USD"

@router.post("")
async def add_asset(a: AssetCreate, service: FinanceService = Depends(get_finance_service)):
    return service.add_asset(a.name, a.asset_type, a.value, a.currency)

@router.get("")
async def list_assets(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_all_assets()

@router.get("/total-wealth")
async def get_total_wealth(currency: str = "USD", service: FinanceService = Depends(get_finance_service)):
    return {"total_wealth": service.get_total_wealth(currency), "currency": currency}

@router.get("/rebalance")
async def check_rebalance(service: FinanceService = Depends(get_finance_service)):
    from analytics.engine import AnalyticsEngine
    assets = service.db.get_all_assets()
    asset_dicts = [{
        "name": a.name,
        "value": a.value,
        "target_percentage": getattr(a, 'target_percentage', 0)
    } for a in assets]
    transactions = service.db.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.analyze_portfolio_rebalancing(asset_dicts)
