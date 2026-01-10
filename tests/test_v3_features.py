import pytest
from datetime import datetime, timedelta
from smart_finance_manager.core.models import (
    Category, TransactionType, WalletType, RecurrenceInterval, AssetType
)
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.analytics.engine import AnalyticsEngine
import os
import uuid

@pytest.fixture
def finance_service():
    db_path = "test_finance_v3.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    db = DatabaseManager(db_path)
    service = FinanceService(db)
    yield service
    if os.path.exists(db_path):
        os.remove(db_path)

def test_wallet_transfer(finance_service):
    w1 = finance_service.create_wallet("Bank", WalletType.BANK, 1000.0)
    w2 = finance_service.create_wallet("Cash", WalletType.CASH, 100.0)
    
    # Transfer 200 from Bank to Cash
    finance_service.transfer_between_wallets(w1.id, w2.id, 200.0)
    
    wallets = finance_service.db.get_wallets()
    bank = next(w for w in wallets if w.id == w1.id)
    cash = next(w for w in wallets if w.id == w2.id)
    
    assert bank.balance == 800.0
    assert cash.balance == 300.0

def test_recurring_transactions(finance_service):
    w = finance_service.create_wallet("Bank", WalletType.BANK, 1000.0)
    
    # Add a daily recurring expense
    finance_service.add_recurring_transaction(
        amount=50.0,
        category=Category.FOOD,
        t_type=TransactionType.EXPENSE,
        description="Daily Lunch",
        interval=RecurrenceInterval.DAILY,
        wallet_id=w.id
    )
    
    # Process it
    count = finance_service.process_recurring_transactions()
    assert count == 1
    
    # Check balance
    wallets = finance_service.db.get_wallets()
    assert wallets[0].balance == 950.0
    
    # Check transactions
    txs = finance_service.db.get_all_transactions()
    assert len(txs) == 1
    assert "[Recurring]" in txs[0].description

def test_audit_logs(finance_service):
    finance_service.record_income(1000, Category.SALARY, "Monthly Salary")
    
    logs = []
    import sqlite3
    with sqlite3.connect(finance_service.db.db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM audit_logs')
        logs = cursor.fetchall()
    
    assert len(logs) > 0
    assert logs[0][1] == "RECORD_INCOME"

def test_analytics_forecast(finance_service):
    # Add some historical data
    w = finance_service.create_wallet("Bank", WalletType.BANK, 0)
    for i in range(5):
        date = datetime.now() - timedelta(days=i)
        tx = finance_service.record_income(100, Category.SALARY, f"Day {i}", "USD", w.id)
        # Manually update date for testing
        import sqlite3
        with sqlite3.connect(finance_service.db.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE transactions SET date = ? WHERE id = ?', (date.isoformat(), str(tx.id)))
    
    txs = finance_service.db.get_all_transactions()
    engine = AnalyticsEngine(txs)
    
    forecast = engine.forecast_balance(days=7)
    assert len(forecast) == 7
    assert forecast[0]['estimated_balance'] > 500 # Current 500 + daily avg

def test_spending_velocity(finance_service):
    # Last month expenses
    last_month = datetime.now() - timedelta(days=30)
    tx1 = finance_service.record_expense(100, Category.FOOD, "Last Month", "USD")
    
    # This month expenses
    tx2 = finance_service.record_expense(200, Category.FOOD, "This Month", "USD")
    
    # Manually update dates
    import sqlite3
    with sqlite3.connect(finance_service.db.db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('UPDATE transactions SET date = ? WHERE id = ?', (last_month.isoformat(), str(tx1.id)))
    
    txs = finance_service.db.get_all_transactions()
    engine = AnalyticsEngine(txs)
    
    velocity = engine.get_spending_velocity()
    assert velocity['velocity_percentage'] == 100.0
    assert velocity['trend'] == "increasing"
