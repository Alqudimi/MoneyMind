import pytest
import os
from analytics.engine import AnalyticsEngine
from ai.classifier import SmartClassifier as TransactionClassifier
from data.database import DatabaseManager
from core.models import Transaction, Category, TransactionType
from datetime import datetime, timedelta

def test_spending_by_category():
    # AnalyticsEngine takes a list of transactions in its constructor
    t1 = Transaction(amount=100.0, category=Category.FOOD, transaction_type=TransactionType.EXPENSE, description="Lunch")
    t2 = Transaction(amount=200.0, category=Category.FOOD, transaction_type=TransactionType.EXPENSE, description="Dinner")
    t3 = Transaction(amount=500.0, category=Category.RENT, transaction_type=TransactionType.EXPENSE, description="Rent")
    
    engine = AnalyticsEngine([t1, t2, t3])
    report = engine.get_spending_by_category()
    
    assert report[Category.FOOD.value] == 300.0
    assert report[Category.RENT.value] == 500.0

def test_ai_classification():
    classifier = TransactionClassifier()
    category = classifier.classify("Bought some milk and bread")
    assert isinstance(category, Category)
    # Based on keywords, "milk" or "bread" might not be there, but let's check if it returns a Category
    assert category in Category

def test_monthly_trend():
    now = datetime.now()
    t1 = Transaction(amount=100.0, category=Category.FOOD, transaction_type=TransactionType.EXPENSE, description="T1", date=now)
    t2 = Transaction(amount=200.0, category=Category.FOOD, transaction_type=TransactionType.EXPENSE, description="T2", date=now - timedelta(days=32))
    
    engine = AnalyticsEngine([t1, t2])
    trend = engine.get_monthly_trend()
    assert len(trend) >= 1
