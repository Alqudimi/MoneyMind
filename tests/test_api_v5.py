from fastapi.testclient import TestClient
from smart_finance_manager.main import app
import pytest
import os

client = TestClient(app)

def test_api_health():
    response = client.get("/summary")
    assert response.status_code == 200
    data = response.json()
    assert "balance" in data

def test_api_wallets():
    # إنشاء محفظة
    response = client.post("/wallets", json={
        "name": "Test Wallet",
        "wallet_type": "bank",
        "initial_balance": 1000.0,
        "currency": "USD"
    })
    assert response.status_code == 200
    
    # قائمة المحافظ
    response = client.get("/wallets")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_api_transactions():
    # إضافة دخل
    response = client.post("/transactions/income", json={
        "amount": 500.0,
        "description": "Freelance",
        "category": "freelance"
    })
    assert response.status_code == 200
    
    # إضافة مصروف
    response = client.post("/transactions/expense", json={
        "amount": 50.0,
        "description": "Coffee",
        "category": "food"
    })
    assert response.status_code == 200

def test_api_advanced_features():
    # اختبار القروض
    response = client.post("/loans/calculate", json={
        "bank_name": "Test Bank",
        "principal_amount": 10000,
        "interest_rate": 5.0,
        "term_months": 12
    })
    assert response.status_code == 200
    assert "monthly_payment" in response.json()
    
    # اختبار الضرائب
    response = client.get("/tax/estimate?annual_income=60000")
    assert response.status_code == 200
    assert response.json()["estimated_tax"] > 0
    
    # اختبار التقرير التنفيذي
    response = client.get("/reports/executive-summary?lang=ar")
    assert response.status_code == 200
    assert "summary_md" in response.json()
