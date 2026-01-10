from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from smart_finance_manager.core.models import (
    Category, TransactionType, AssetType, WalletType, BudgetPeriod,
    RuleCondition, RuleAction
)
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.analytics.engine import AnalyticsEngine
from datetime import datetime
import uuid

app = FastAPI(title="Smart Personal Finance Manager API - V2.0")

db_manager = DatabaseManager()
finance_service = FinanceService(db_manager)

class TransactionCreate(BaseModel):
    amount: float
    category: Optional[Category] = None
    description: str
    currency: str = "USD"
    wallet_id: Optional[uuid.UUID] = None

class WalletCreate(BaseModel):
    name: str
    wallet_type: WalletType
    initial_balance: float = 0.0
    currency: str = "USD"

class WalletTransfer(BaseModel):
    from_wallet_id: uuid.UUID
    to_wallet_id: uuid.UUID
    amount: float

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

class BudgetCreate(BaseModel):
    category: Category
    limit: float
    period_type: BudgetPeriod
    period_value: str
    rollover: float = 0.0

class RuleCreate(BaseModel):
    name: str
    condition: RuleCondition
    condition_value: float
    action: RuleAction
    action_value: str

class LoanCreate(BaseModel):
    bank_name: str
    principal_amount: float
    interest_rate: float
    term_months: int

class TaxBracketCreate(BaseModel):
    min_income: float
    max_income: Optional[float]
    rate: float

@app.post("/wallets")
async def create_wallet(w: WalletCreate):
    return finance_service.create_wallet(w.name, w.wallet_type, w.initial_balance, w.currency)

@app.get("/wallets")
async def list_wallets():
    return db_manager.get_wallets()

@app.post("/wallets/transfer")
async def transfer_funds(t: WalletTransfer):
    try:
        return {"status": "success"} if finance_service.transfer_between_wallets(t.from_wallet_id, t.to_wallet_id, t.amount) else {"status": "failed"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/transactions/income")
async def add_income(t: TransactionCreate):
    return finance_service.record_income(t.amount, t.category, t.description, t.currency, t.wallet_id)

@app.post("/transactions/expense")
async def add_expense(t: TransactionCreate):
    return finance_service.record_expense(t.amount, t.category, t.description, t.currency, t.wallet_id)

@app.post("/debts")
async def add_debt(d: DebtCreate):
    return finance_service.add_debt_record(d.person_name, d.amount, d.is_owed_to_me, d.description, d.due_date, d.interest_rate)

@app.post("/debts/{debt_id}/pay")
async def pay_debt(debt_id: uuid.UUID, p: DebtPayment):
    try:
        return finance_service.pay_debt(debt_id, p.amount, p.wallet_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/budgets")
async def set_budget(b: BudgetCreate):
    return finance_service.set_budget(b.category, b.limit, b.period_type, b.period_value, b.rollover)

@app.get("/analytics/subscriptions")
async def get_subscriptions():
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.detect_subscriptions()

@app.get("/summary")
async def get_financial_summary():
    balance = finance_service.get_balance()
    debts = finance_service.get_debt_summary()
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    
    assets = db_manager.get_all_assets()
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

@app.get("/analytics/money-leaks")
async def get_money_leaks():
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.detect_money_leaks()

@app.get("/analytics/fire-readiness")
async def get_fire_readiness(annual_expenses: Optional[float] = None):
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.calculate_fire_readiness(annual_expenses)

@app.get("/analytics/simulate-scenario")
async def simulate_scenario(impact_monthly: float, one_time_cost: float = 0, months: int = 12):
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.simulate_scenario(impact_monthly, one_time_cost, months)

@app.get("/ai/ask")
async def ask_ai(question: str):
    from smart_finance_manager.ai.query_service import FinancialQueryService
    transactions = db_manager.get_all_transactions()
    query_service = FinancialQueryService(transactions)
    answer = query_service.ask(question)
    return {"question": question, "answer": answer}

@app.get("/analytics/purchasing-power")
async def get_purchasing_power(inflation_rate: float = 0.05):
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.calculate_purchasing_power_impact(inflation_rate)

@app.post("/automation/rules")
async def create_automation_rule(r: RuleCreate):
    return finance_service.automation.create_rule(r.name, r.condition, r.condition_value, r.action, r.action_value)

@app.get("/automation/rules")
async def list_automation_rules():
    return db_manager.get_active_rules()

@app.get("/zakat/calculate")
async def calculate_zakat(currency: str = "SAR"):
    assets = db_manager.get_all_assets()
    # Convert assets to dict for the service
    asset_dicts = [{
        "name": a.name,
        "value": a.value,
        "currency": a.currency,
        "purchase_date": a.purchase_date
    } for a in assets]
    return finance_service.tax_service.calculate_zakat(asset_dicts, currency)

@app.get("/tax/estimate")
async def estimate_tax(annual_income: float):
    # Example brackets for demonstration
    brackets = [
        {"min_income": 0, "max_income": 50000, "rate": 0.0},
        {"min_income": 50000, "max_income": 100000, "rate": 0.10},
        {"min_income": 100000, "max_income": None, "rate": 0.20}
    ]
    return finance_service.tax_service.estimate_income_tax(annual_income, brackets)

@app.post("/loans/calculate")
async def calculate_loan(l: LoanCreate):
    from smart_finance_manager.services.advanced_services import LoanService
    monthly = LoanService.calculate_monthly_payment(l.principal_amount, l.interest_rate, l.term_months)
    schedule = LoanService.generate_amortization_schedule(l.principal_amount, l.interest_rate, l.term_months)
    return {
        "monthly_payment": round(monthly, 2),
        "total_payment": round(monthly * l.term_months, 2),
        "total_interest": round((monthly * l.term_months) - l.principal_amount, 2),
        "schedule_preview": schedule[:6] # Show first 6 months
    }

@app.get("/portfolio/rebalance")
async def check_rebalance():
    assets = db_manager.get_all_assets()
    asset_dicts = [{
        "name": a.name,
        "value": a.value,
        "target_percentage": getattr(a, 'target_percentage', 0)
    } for a in assets]
    transactions = db_manager.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    return analytics.analyze_portfolio_rebalancing(asset_dicts)

@app.get("/reports/executive-summary")
async def get_executive_summary(lang: str = "ar"):
    from smart_finance_manager.services.advanced_services import SmartInsightService
    summary_data = await get_financial_summary()
    return {"summary_md": SmartInsightService.generate_executive_summary(summary_data, lang)}

# Keep other existing endpoints...
@app.get("/transactions")
async def list_transactions():
    return db_manager.get_all_transactions()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
