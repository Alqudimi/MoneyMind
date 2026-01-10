import pytest
import os
from services.finance_service import FinanceService
from data.database import DatabaseManager
from core.models import Wallet, WalletType, Category, TransactionType, BudgetPeriod

@pytest.fixture
def finance_service():
    test_db_path = os.path.join(os.path.dirname(__file__), "test_service.db")
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    db = DatabaseManager(test_db_path)
    service = FinanceService(db)
    yield service
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

def test_add_income(finance_service):
    wallet = finance_service.create_wallet("Bank", WalletType.BANK, 1000.0)
    
    finance_service.record_income(
        amount=500.0,
        category=Category.SALARY,
        description="Monthly Salary",
        wallet_id=wallet.id
    )
    
    wallets = finance_service.db.get_wallets()
    assert wallets[0].balance == 1500.0

def test_add_expense(finance_service):
    wallet = finance_service.create_wallet("Bank", WalletType.BANK, 1000.0)
    
    finance_service.record_expense(
        amount=200.0,
        category=Category.FOOD,
        description="Groceries",
        wallet_id=wallet.id
    )
    
    wallets = finance_service.db.get_wallets()
    assert wallets[0].balance == 800.0

def test_budget_tracking(finance_service):
    # The set_budget signature is: set_budget(self, category: Category, limit: float, period_type: BudgetPeriod, period_value: str, rollover: float = 0.0)
    finance_service.set_budget(Category.FOOD, 500.0, BudgetPeriod.MONTHLY, "2026-01")
    wallet = finance_service.create_wallet("Cash", WalletType.CASH, 1000.0)
    
    finance_service.record_expense(
        amount=100.0,
        category=Category.FOOD,
        description="Lunch",
        wallet_id=wallet.id
    )
    
    budgets = finance_service.db.get_budgets()
    assert len(budgets) > 0
    assert budgets[0].limit == 500.0
