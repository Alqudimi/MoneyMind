import pytest
from smart_finance_manager.core.models import Category, TransactionType
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.data.database import DatabaseManager
import os

@pytest.fixture
def db_manager():
    db_path = "test_finance.db"
    manager = DatabaseManager(db_path)
    yield manager
    if os.path.exists(db_path):
        os.remove(db_path)

def test_record_income(db_manager):
    service = FinanceService(db_manager)
    service.record_income(5000, Category.SALARY, "Monthly Salary")
    balance = service.get_balance()
    assert balance["total_income"] == 5000
    assert balance["net_balance"] == 5000

def test_record_expense(db_manager):
    service = FinanceService(db_manager)
    service.record_income(5000, Category.SALARY, "Monthly Salary")
    service.record_expense(1000, Category.RENT, "Monthly Rent")
    balance = service.get_balance()
    assert balance["total_expense"] == 1000
    assert balance["net_balance"] == 4000

def test_debt_management(db_manager):
    service = FinanceService(db_manager)
    service.add_debt_record("Ahmed", 200, True, "Loan to Ahmed")
    summary = service.get_debt_summary()
    assert summary["owed_to_me"] == 200
    assert summary["net_debt"] == 200
