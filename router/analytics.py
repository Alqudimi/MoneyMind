from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from data.database import DatabaseManager
from services.finance_service import FinanceService
from analytics.engine import AnalyticsEngine

router = APIRouter(prefix="/analytics", tags=["Analytics"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

def get_analytics_engine(service: FinanceService = Depends(get_finance_service)):
    transactions = service.db.get_all_transactions()
    return AnalyticsEngine(transactions)

@router.get("/summary")
async def get_financial_summary(service: FinanceService = Depends(get_finance_service), analytics: AnalyticsEngine = Depends(get_analytics_engine)):
    balance = service.get_balance()
    debts = service.get_debt_summary()
    assets = service.db.get_all_assets()
    asset_dicts = [{"asset_type": a.asset_type.value, "value": a.value} for a in assets]
    
    return {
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

@router.get("/subscriptions")
async def get_subscriptions(analytics: AnalyticsEngine = Depends(get_analytics_engine)):
    return analytics.detect_subscriptions()

@router.get("/money-leaks")
async def get_money_leaks(analytics: AnalyticsEngine = Depends(get_analytics_engine)):
    return analytics.detect_money_leaks()

@router.get("/fire-readiness")
async def get_fire_readiness(annual_expenses: Optional[float] = None, analytics: AnalyticsEngine = Depends(get_analytics_engine)):
    return analytics.calculate_fire_readiness(annual_expenses)

@router.get("/simulate-scenario")
async def simulate_scenario(impact_monthly: float, one_time_cost: float = 0, months: int = 12, analytics: AnalyticsEngine = Depends(get_analytics_engine)):
    return analytics.simulate_scenario(impact_monthly, one_time_cost, months)

@router.get("/purchasing-power")
async def get_purchasing_power(inflation_rate: float = 0.05, analytics: AnalyticsEngine = Depends(get_analytics_engine)):
    return analytics.calculate_purchasing_power_impact(inflation_rate)
