import pytest
from uuid import uuid4
from datetime import datetime, timedelta
from smart_finance_manager.services.advanced_services import LoanService, TaxService, CurrencyService, SmartInsightService
from smart_finance_manager.analytics.engine import AnalyticsEngine
from smart_finance_manager.core.models import Transaction, TransactionType, Category

def test_loan_calculation():
    principal = 100000
    rate = 5.0
    months = 12
    monthly = LoanService.calculate_monthly_payment(principal, rate, months)
    assert round(monthly, 2) == 8560.75
    
    schedule = LoanService.generate_amortization_schedule(principal, rate, months)
    assert len(schedule) == 12
    assert schedule[0]['interest'] > schedule[-1]['interest']
    assert schedule[-1]['remaining_balance'] == 0

def test_tax_estimation():
    currency_service = CurrencyService()
    tax_service = TaxService(currency_service)
    brackets = [
        {"min_income": 0, "max_income": 50000, "rate": 0.0},
        {"min_income": 50000, "max_income": 100000, "rate": 0.10},
        {"min_income": 100000, "max_income": None, "rate": 0.20}
    ]
    result = tax_service.estimate_income_tax(120000, brackets)
    # 50k @ 0% = 0
    # 50k @ 10% = 5000
    # 20k @ 20% = 4000
    # Total = 9000
    assert result['estimated_tax'] == 9000
    assert result['effective_rate'] == 7.5

def test_portfolio_rebalancing():
    transactions = [] # Empty for this test
    engine = AnalyticsEngine(transactions)
    assets = [
        {"name": "Gold", "value": 6000, "target_percentage": 50},
        {"name": "Stocks", "value": 4000, "target_percentage": 50}
    ]
    # Total 10000. Gold is 60%, Stocks 40%.
    # Target is 50/50.
    result = engine.analyze_portfolio_rebalancing(assets)
    assert result['rebalance_needed'] is True
    assert len(result['actions']) == 2
    
def test_inflation_impact():
    t1 = Transaction(amount=10000, category=Category.SALARY, transaction_type=TransactionType.INCOME, description="Salary")
    engine = AnalyticsEngine([t1])
    result = engine.calculate_purchasing_power_impact(0.05, 5)
    assert result['future_purchasing_power'] < 10000
    assert result['loss_in_value'] > 0

def test_executive_summary_generation():
    analytics_data = {
        "balance": 5000,
        "health_score": {"score": 85, "status": "ممتاز"},
        "survival_runway": {"runway_days": 120},
        "recommendations": ["وفر أكثر"],
        "proactive_alerts": ["تنبيه مصروفات"]
    }
    summary = SmartInsightService.generate_executive_summary(analytics_data, "ar")
    assert "# تقرير الحالة المالية التنفيذي" in summary
    assert "ممتاز" in summary
