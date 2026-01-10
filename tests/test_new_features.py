import pytest
from datetime import datetime
from smart_finance_manager.core.models import Category, TransactionType, AssetType
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.analytics.engine import AnalyticsEngine

@pytest.fixture
def finance_service():
    db = DatabaseManager()
    # Clear DB for testing if needed (assuming it's in-memory or we can reset)
    return FinanceService(db)

def test_zakat_calculation(finance_service):
    # Add some assets to reach nisab
    finance_service.add_asset("Gold", AssetType.GOLD, 6000, "USD") # Above nisab
    zakat = finance_service.get_zakat_calculation("USD")
    assert zakat["eligible"] is True
    assert zakat["zakat_amount"] == 6000 * 0.025

def test_health_score(finance_service):
    # Add income and expenses
    finance_service.record_income(10000, Category.SALARY, "Salary")
    finance_service.record_expense(2000, Category.RENT, "Rent")
    
    transactions = finance_service.db.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    score_data = analytics.calculate_health_score()
    
    assert score_data["score"] > 0
    assert "status" in score_data

def test_receipt_parsing(finance_service):
    receipt_text = "Supermarket XYZ \n Date: 2026-01-10 \n Total: 150.50 \n Items: Milk, Bread"
    parsed = finance_service.parse_receipt(receipt_text)
    
    assert parsed["amount"] == 150.50
    assert parsed["category"] == Category.FOOD

def test_goal_simulation(finance_service):
    finance_service.record_income(5000, Category.SALARY, "Salary")
    finance_service.record_expense(3000, Category.RENT, "Rent") # Savings = 2000
    
    # Goal of 10000 should take 5 months
    transactions = finance_service.db.get_all_transactions()
    analytics = AnalyticsEngine(transactions)
    simulation = analytics.simulate_goal_completion(10000, 0)
    
    assert simulation["months_needed"] == 5.0

def test_data_export(finance_service):
    finance_service.record_income(1000, Category.SALARY, "Test")
    json_path = finance_service.export_data("json")
    csv_path = finance_service.export_data("csv")
    
    import os
    assert os.path.exists(json_path)
    assert os.path.exists(csv_path)
    
    # Cleanup
    os.remove(json_path)
    os.remove(csv_path)
