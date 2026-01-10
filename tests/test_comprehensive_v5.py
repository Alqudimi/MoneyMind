import pytest
import os
from uuid import uuid4
from datetime import datetime, timedelta
from smart_finance_manager.core.models import (
    Category, TransactionType, WalletType, AssetType, BudgetPeriod,
    RuleCondition, RuleAction, Transaction, Wallet, Asset
)
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.analytics.engine import AnalyticsEngine
from smart_finance_manager.services.advanced_services import LoanService, TaxService, CurrencyService

@pytest.fixture
def db_manager():
    db_path = "test_comprehensive.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    manager = DatabaseManager(db_path)
    yield manager
    if os.path.exists(db_path):
        os.remove(db_path)

@pytest.fixture
def finance_service(db_manager):
    return FinanceService(db_manager)

def test_core_finance_operations(finance_service):
    # 1. إنشاء محفظة
    wallet = finance_service.create_wallet("Main Bank", WalletType.BANK, 1000.0, "USD")
    assert wallet.balance == 1000.0
    
    # 2. تسجيل دخل
    finance_service.record_income(5000.0, Category.SALARY, "Monthly Salary", "USD", wallet.id)
    balance = finance_service.get_balance()
    assert balance["total_income"] == 5000.0
    # 1000 initial + 5000 income = 6000
    assert balance["net_balance"] == 6000.0
    
    # 3. تسجيل مصروف
    finance_service.record_expense(1000.0, Category.RENT, "Rent Payment", "USD", wallet.id)
    balance = finance_service.get_balance()
    assert balance["total_expense"] == 1000.0
    assert balance["net_balance"] == 5000.0

def test_advanced_analytics(finance_service):
    wallet = finance_service.create_wallet("Cash", WalletType.CASH, 0.0, "USD")
    finance_service.record_income(10000.0, Category.SALARY, "Salary", "USD", wallet.id)
    finance_service.record_expense(2000.0, Category.FOOD, "Groceries", "USD", wallet.id)
    finance_service.record_expense(1000.0, Category.TRANSPORT, "Fuel", "USD", wallet.id)
    
    transactions = finance_service.db.get_all_transactions()
    engine = AnalyticsEngine(transactions)
    
    # اختبار درجة الصحة المالية
    health = engine.calculate_health_score()
    assert health["score"] > 0
    
    # اختبار التنبؤ المالي
    forecast = engine.forecast_balance(days=30)
    assert "forecast" in forecast
    
    # اختبار تأثير التضخم
    inflation = engine.calculate_purchasing_power_impact(0.05, 5)
    assert "future_purchasing_power" in inflation
    assert inflation["future_purchasing_power"] < 7000.0 # (10000-3000) / (1.05^5)

def test_loan_and_tax_services():
    # اختبار القروض
    monthly = LoanService.calculate_monthly_payment(100000, 5.0, 12)
    assert round(monthly, 2) == 8560.75
    
    # اختبار الضرائب
    currency_service = CurrencyService()
    tax_service = TaxService(currency_service)
    brackets = [{"min_income": 0, "max_income": 50000, "rate": 0.1}]
    tax_result = tax_service.estimate_income_tax(40000, brackets)
    assert tax_result["estimated_tax"] == 4000.0

def test_portfolio_management(finance_service):
    finance_service.add_asset("Gold", AssetType.GOLD, 5000.0, "USD")
    # تحديث الأصل ليشمل النسبة المستهدفة (عبر الوصول المباشر للداتابيز للتبسيط في التست)
    assets = finance_service.db.get_all_assets()
    asset = assets[0]
    asset.target_percentage = 50.0
    finance_service.db.add_asset(asset) # Insert or replace
    
    finance_service.add_asset("Bitcoin", AssetType.CRYPTO, 5000.0, "USD")
    assets = finance_service.db.get_all_assets()
    asset2 = next(a for a in assets if a.name == "Bitcoin")
    asset2.target_percentage = 50.0
    finance_service.db.add_asset(asset2)
    
    # التحقق من إعادة التوازن
    asset_dicts = [{"name": a.name, "value": a.value, "target_percentage": a.target_percentage} for a in finance_service.db.get_all_assets()]
    engine = AnalyticsEngine([])
    rebalance = engine.analyze_portfolio_rebalancing(asset_dicts)
    assert rebalance["rebalance_needed"] is False # 50/50 is perfect

def test_automation_rules(finance_service):
    # إنشاء قاعدة: إذا قل الرصيد عن 500، أرسل تنبيه
    finance_service.automation.create_rule(
        "Low Balance Alert",
        RuleCondition.BALANCE_BELOW,
        500.0,
        RuleAction.NOTIFY_USER,
        "Warning: Low balance!"
    )
    
    wallet = finance_service.create_wallet("Wallet", WalletType.CASH, 1000.0, "USD")
    # صرف مبلغ يجعل الرصيد 400
    finance_service.record_expense(600.0, Category.OTHER, "Big Purchase", "USD", wallet.id)
    
    # التحقق من تفعيل القاعدة (عبر اللوج أو الحالة، هنا نكتفي بالتأكد من عدم وجود كراش)
    assert len(finance_service.db.get_active_rules()) == 1
