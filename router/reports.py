from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/reports", tags=["Reports"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

@router.get("/generate")
async def generate_report(format: str = "pdf", service: FinanceService = Depends(get_finance_service)):
    return service.generate_report(format)

@router.get("/executive-summary")
async def get_executive_summary(lang: str = "ar", service: FinanceService = Depends(get_finance_service)):
    from services.advanced_services import SmartInsightService
    from analytics.engine import AnalyticsEngine
    
    transactions = service.db.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    
    balance = service.get_balance()
    debts = service.get_debt_summary()
    assets = service.db.get_all_assets()
    asset_dicts = [{"asset_type": a.asset_type.value, "value": a.value} for a in assets]
    
    summary_data = {
        "balance": balance,
        "debts": debts,
        "recommendations": analytics.get_smart_recommendations(),
        "proactive_alerts": analytics.get_proactive_alerts(),
        "health_score": analytics.calculate_health_score(),
        "credit_score": analytics.calculate_advanced_credit_score(),
        "survival_runway": analytics.calculate_survival_runway(),
        "wealth_tips": analytics.get_wealth_optimization_tips(),
        "asset_risk": analytics.analyze_asset_concentration(asset_dicts),
        "forecast_advanced": analytics.forecast_balance_advanced(days=30),
        "purchasing_power": analytics.calculate_purchasing_power_impact()
    }
    
    return {"summary_md": SmartInsightService.generate_executive_summary(summary_data, lang)}

@router.get("/zakat")
async def calculate_zakat(currency: str = "SAR", service: FinanceService = Depends(get_finance_service)):
    return service.get_zakat_calculation(currency)

@router.get("/tax-estimate")
async def estimate_tax(annual_income: float, service: FinanceService = Depends(get_finance_service)):
    brackets = [
        {"min_income": 0, "max_income": 50000, "rate": 0.0},
        {"min_income": 50000, "max_income": 100000, "rate": 0.10},
        {"min_income": 100000, "max_income": None, "rate": 0.20}
    ]
    return service.tax_service.estimate_income_tax(annual_income, brackets)
