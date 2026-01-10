import pytest
from uuid import UUID, uuid4
from datetime import datetime
from core.models import (
    Wallet, WalletType, Transaction, TransactionType, Category,
    Debt, Budget, FinancialGoal, Asset, AssetType
)

def test_wallet_creation():
    wallet_id = uuid4()
    wallet = Wallet(
        name="Main Bank",
        wallet_type=WalletType.BANK,
        balance=1000.0,
        currency="USD",
        id=wallet_id
    )
    assert wallet.name == "Main Bank"
    assert wallet.wallet_type == WalletType.BANK
    assert wallet.balance == 1000.0
    assert wallet.id == wallet_id

def test_transaction_creation():
    wallet_id = uuid4()
    transaction = Transaction(
        amount=50.0,
        category=Category.FOOD,
        transaction_type=TransactionType.EXPENSE,
        description="Lunch",
        wallet_id=wallet_id
    )
    assert transaction.amount == 50.0
    assert transaction.category == Category.FOOD
    assert transaction.transaction_type == TransactionType.EXPENSE
    assert transaction.wallet_id == wallet_id
    assert isinstance(transaction.date, datetime)

def test_debt_creation():
    debt = Debt(
        person_name="Ahmed",
        amount=500.0,
        remaining_amount=500.0,
        is_owed_to_me=True,
        description="Loan for laptop"
    )
    assert debt.person_name == "Ahmed"
    assert debt.amount == 500.0
    assert debt.is_owed_to_me is True
    assert debt.is_settled is False

def test_budget_creation():
    budget = Budget(
        category=Category.SHOPPING,
        limit=200.0,
        period_value="2026-01"
    )
    assert budget.category == Category.SHOPPING
    assert budget.limit == 200.0
    assert budget.spent == 0.0

def test_asset_creation():
    asset = Asset(
        name="Bitcoin",
        asset_type=AssetType.CRYPTO,
        value=45000.0
    )
    assert asset.name == "Bitcoin"
    assert asset.asset_type == AssetType.CRYPTO
    assert asset.value == 45000.0
