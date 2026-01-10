import pytest
from datetime import datetime, timedelta
from smart_finance_manager.core.models import Transaction, TransactionType, Category
from smart_finance_manager.analytics.engine import AnalyticsEngine

def test_money_leak_detection():
    # Create transactions with a "leak" (frequent small expense)
    transactions = []
    # Add many small expenses to ensure it's detected as a leak
    for i in range(10):
        transactions.append(Transaction(
            amount=5.0,
            category=Category.FOOD,
            transaction_type=TransactionType.EXPENSE,
            description="Coffee",
            date=datetime.now() - timedelta(days=i)
        ))
    
    # Add a large expense to increase the average monthly spending
    transactions.append(Transaction(
        amount=2000.0,
        category=Category.RENT,
        transaction_type=TransactionType.EXPENSE,
        description="Rent",
        date=datetime.now() - timedelta(days=1)
    ))
    
    engine = AnalyticsEngine(transactions)
    leaks = engine.detect_money_leaks()
    
    assert len(leaks) > 0
    assert any(l['description'] == "Coffee" for l in leaks)

def test_credit_score_calculation():
    transactions = [
        Transaction(amount=1000, category=Category.SALARY, transaction_type=TransactionType.INCOME, description="S1"),
        Transaction(amount=200, category=Category.RENT, transaction_type=TransactionType.EXPENSE, description="R1")
    ]
    engine = AnalyticsEngine(transactions)
    score_data = engine.calculate_advanced_credit_score()
    
    assert 300 <= score_data['score'] <= 850
    assert "score" in score_data
    assert "level" in score_data

def test_scenario_simulation():
    transactions = [
        Transaction(amount=2000, category=Category.SALARY, transaction_type=TransactionType.INCOME, description="S1"),
        Transaction(amount=1000, category=Category.RENT, transaction_type=TransactionType.EXPENSE, description="R1")
    ]
    engine = AnalyticsEngine(transactions)
    # Simulate buying a car with 200 monthly payment and 1000 down payment
    result = engine.simulate_scenario(impact_monthly=-200, one_time_cost=1000, months=12)
    
    assert result['net_impact'] < 0
    assert "verdict" in result

def test_fire_readiness():
    transactions = [
        Transaction(amount=10000, category=Category.SALARY, transaction_type=TransactionType.INCOME, description="S1"),
        Transaction(amount=2000, category=Category.RENT, transaction_type=TransactionType.EXPENSE, description="R1")
    ]
    engine = AnalyticsEngine(transactions)
    fire_data = engine.calculate_fire_readiness()
    
    assert fire_data['fire_number'] == (2000 * 12) * 25
    assert fire_data['progress_percentage'] > 0
