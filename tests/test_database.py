import pytest
import os
import uuid
from datetime import datetime
from data.database import DatabaseManager
from core.models import Wallet, WalletType, Transaction, Category, TransactionType

@pytest.fixture
def db_manager():
    test_db = "test_finance.db"
    # Ensure the test database file is in the same directory as the test script
    # to avoid permission issues in other directories.
    test_db_path = os.path.join(os.path.dirname(__file__), test_db)
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
    manager = DatabaseManager(test_db_path)
    yield manager
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

def test_add_and_get_wallet(db_manager):
    wallet = Wallet(name="Test Wallet", wallet_type=WalletType.CASH, balance=500.0)
    db_manager.add_wallet(wallet)
    wallets = db_manager.get_wallets()
    assert len(wallets) == 1
    assert wallets[0].name == "Test Wallet"
    assert wallets[0].balance == 500.0

def test_update_wallet_balance(db_manager):
    wallet = Wallet(name="Test Wallet", wallet_type=WalletType.CASH, balance=500.0)
    db_manager.add_wallet(wallet)
    db_manager.update_wallet_balance(wallet.id, 750.0)
    wallets = db_manager.get_wallets()
    assert wallets[0].balance == 750.0

def test_add_and_get_transaction(db_manager):
    wallet = Wallet(name="Test Wallet", wallet_type=WalletType.CASH, balance=500.0)
    db_manager.add_wallet(wallet)
    
    transaction = Transaction(
        amount=100.0,
        category=Category.FOOD,
        transaction_type=TransactionType.EXPENSE,
        description="Dinner",
        wallet_id=wallet.id
    )
    db_manager.add_transaction(transaction)
    transactions = db_manager.get_all_transactions()
    assert len(transactions) == 1
    assert transactions[0].amount == 100.0
    assert transactions[0].description == "Dinner"
