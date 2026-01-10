import uuid
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.core.models import WalletType, Category, BudgetPeriod
from datetime import datetime

def test_workflow():
    db = DatabaseManager("test_finance.db")
    service = FinanceService(db)
    
    print("1. Creating Wallets...")
    cash_wallet = service.create_wallet("Cash", WalletType.CASH, 1000.0)
    bank_wallet = service.create_wallet("Bank", WalletType.BANK, 5000.0)
    print(f"Created: {cash_wallet.name} and {bank_wallet.name}")
    
    print("\n2. Recording Transactions with Wallets...")
    service.record_expense(50.0, Category.FOOD, "Lunch at KFC", "USD", cash_wallet.id)
    service.record_income(200.0, Category.FREELANCE, "Logo Design", "USD", bank_wallet.id)
    
    print("\n3. Transferring between wallets...")
    service.transfer_between_wallets(bank_wallet.id, cash_wallet.id, 500.0)
    
    wallets = db.get_wallets()
    for w in wallets:
        print(f"Wallet {w.name}: {w.balance} {w.currency}")
        
    print("\n4. Testing Advanced Debts...")
    debt = service.add_debt_record("Ahmed", 1000.0, False, "Loan for car", interest_rate=0.05)
    print(f"Debt created for {debt.person_name}, remaining: {debt.remaining_amount}")
    
    service.pay_debt(debt.id, 300.0, bank_wallet.id)
    updated_debt = [d for d in db.get_all_debts() if d.id == debt.id][0]
    print(f"After payment, remaining: {updated_debt.remaining_amount}")
    
    print("\n5. Testing Flexible Budgets...")
    service.set_budget(Category.FOOD, 200.0, BudgetPeriod.MONTHLY, datetime.now().strftime("%Y-%m"), rollover=50.0)
    status = service.get_budgets_status()
    print(f"Budget Status: {status}")

if __name__ == "__main__":
    test_workflow()
