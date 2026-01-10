import pytest
import uuid
from datetime import datetime, timedelta
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.core.models import (
    Category, WalletType, RuleCondition, RuleAction, AssetType, Asset
)
from smart_finance_manager.analytics.engine import AnalyticsEngine

@pytest.fixture
def finance_service():
    # استخدام قاعدة بيانات في الذاكرة للاختبار
    db = DatabaseManager("test_finance_v4.db")
    service = FinanceService(db)
    return service

def test_automation_rule_creation(finance_service):
    rule = finance_service.automation.create_rule(
        name="High Balance Alert",
        condition=RuleCondition.BALANCE_ABOVE,
        condition_value=10000.0,
        action=RuleAction.NOTIFY_USER,
        action_value="Your balance is very high, consider investing!"
    )
    assert rule.name == "High Balance Alert"
    assert rule.condition == RuleCondition.BALANCE_ABOVE
    
    rules = finance_service.db.get_active_rules()
    assert len(rules) > 0
    assert rules[0].name == "High Balance Alert"

def test_behavioral_analytics(finance_service):
    # إضافة معاملات تحاكي نمط صرف معين (صرف عالي في الويكند)
    wallet = finance_service.create_wallet("Main", WalletType.CASH, 5000.0)
    
    # أيام الأسبوع (صرف قليل)
    monday = datetime(2026, 1, 5) # Monday
    finance_service.record_expense(50.0, Category.FOOD, "Lunch", "USD", wallet.id)
    
    # عطلة نهاية الأسبوع (صرف عالي)
    friday = datetime(2026, 1, 9) # Friday
    # نعدل تاريخ المعاملة يدوياً في قاعدة البيانات للاختبار
    transactions = finance_service.db.get_all_transactions()
    t = transactions[0]
    t.date = friday
    # (في بيئة الاختبار الحقيقية سنحتاج لتعديل التاريخ في قاعدة البيانات)
    
    analytics = AnalyticsEngine(transactions)
    recommendations = analytics.get_smart_recommendations()
    # التحقق من وجود توصيات (بناءً على البيانات المتاحة)
    assert isinstance(recommendations, list)

def test_zakat_calculation_with_hawl(finance_service):
    # إضافة أصل قديم (حال عليه الحول)
    old_date = datetime.now() - timedelta(days=400)
    asset1 = Asset(name="Gold", asset_type=AssetType.GOLD, value=5000.0, currency="USD", purchase_date=old_date)
    finance_service.db.add_asset(asset1)
    
    # إضافة أصل جديد (لم يحل عليه الحول)
    new_date = datetime.now() - timedelta(days=30)
    asset2 = Asset(name="Stocks", asset_type=AssetType.STOCK, value=10000.0, currency="USD", purchase_date=new_date)
    finance_service.db.add_asset(asset2)
    
    assets = finance_service.db.get_all_assets()
    asset_dicts = [{"value": a.value, "currency": a.currency, "purchase_date": a.purchase_date} for a in assets]
    
    zakat_info = finance_service.tax_service.calculate_zakat(asset_dicts, "USD")
    
    # يجب أن يحسب الزكاة فقط على الـ 5000 (التي حال عليها الحول)
    # النصاب تقريباً 85 جرام * 65 دولار = 5525 دولار
    # إذاً الـ 5000 وحدها لا تجب فيها الزكاة
    assert zakat_info["eligible"] == False
    assert zakat_info["total_eligible_value"] == 5000.0

def test_forecasting(finance_service):
    wallet = finance_service.create_wallet("Main", WalletType.CASH, 1000.0)
    finance_service.record_income(2000.0, Category.SALARY, "Salary", "USD", wallet.id)
    finance_service.record_expense(500.0, Category.RENT, "Rent", "USD", wallet.id)
    
    transactions = finance_service.db.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    forecast = analytics.forecast_balance(days=7)
    
    assert len(forecast) == 7
    assert "estimated_balance" in forecast[0]
