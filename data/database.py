import sqlite3
import json
from typing import List, Optional
from core.models import (
    Transaction, TransactionType, Category, Debt, Budget, 
    FinancialGoal, Asset, Wallet, WalletType, BudgetPeriod, AssetType,
    RecurringTransaction, RecurrenceInterval, WalletTransfer, AuditLog,
    AutomationRule, RuleCondition, RuleAction, AssetPriceHistory
)
from security.encryption import EncryptionManager
from utils.logger import logger
from datetime import datetime
import uuid

class DatabaseManager:
    def __init__(self, db_path: str = "finance.db"):
        self.db_path = db_path
        self.encryption = EncryptionManager()
        self._init_db()
        logger.info(f"Database initialized at {db_path}")

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id TEXT PRIMARY KEY,
                    amount REAL,
                    category TEXT,
                    type TEXT,
                    description TEXT,
                    wallet_id TEXT,
                    date TEXT,
                    currency TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS debts (
                    id TEXT PRIMARY KEY,
                    person_name TEXT,
                    amount REAL,
                    remaining_amount REAL,
                    is_owed_to_me INTEGER,
                    description TEXT,
                    due_date TEXT,
                    created_at TEXT,
                    is_settled INTEGER,
                    interest_rate REAL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS budgets (
                    id TEXT PRIMARY KEY,
                    category TEXT,
                    "limit" REAL,
                    period_type TEXT,
                    period_value TEXT,
                    spent REAL,
                    rollover_amount REAL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS goals (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    target_amount REAL,
                    current_amount REAL,
                    deadline TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS assets (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    type TEXT,
                    value REAL,
                    currency TEXT,
                    purchase_date TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS wallets (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    type TEXT,
                    balance REAL,
                    currency TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS recurring_transactions (
                    id TEXT PRIMARY KEY,
                    amount REAL,
                    category TEXT,
                    type TEXT,
                    description TEXT,
                    interval TEXT,
                    wallet_id TEXT,
                    start_date TEXT,
                    last_processed TEXT,
                    currency TEXT,
                    is_active INTEGER
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS wallet_transfers (
                    id TEXT PRIMARY KEY,
                    from_wallet_id TEXT,
                    to_wallet_id TEXT,
                    amount REAL,
                    fee REAL,
                    description TEXT,
                    date TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id TEXT PRIMARY KEY,
                    action TEXT,
                    entity_type TEXT,
                    entity_id TEXT,
                    details TEXT,
                    timestamp TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS automation_rules (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    condition TEXT,
                    condition_value REAL,
                    action TEXT,
                    action_value TEXT,
                    is_active INTEGER,
                    logic_operator TEXT,
                    secondary_condition TEXT,
                    secondary_condition_value REAL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS asset_price_history (
                    id TEXT PRIMARY KEY,
                    asset_id TEXT,
                    price REAL,
                    date TEXT
                )
            ''')
            conn.commit()

    def add_wallet(self, w: Wallet):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO wallets (id, name, type, balance, currency)
                VALUES (?, ?, ?, ?, ?)
            ''', (str(w.id), w.name, w.wallet_type.value, w.balance, w.currency))
            conn.commit()

    def get_wallets(self) -> List[Wallet]:
        wallets = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM wallets')
            rows = cursor.fetchall()
            for row in rows:
                wallets.append(Wallet(
                    id=uuid.UUID(row[0]),
                    name=row[1],
                    wallet_type=WalletType(row[2]),
                    balance=row[3],
                    currency=row[4]
                ))
        return wallets

    def update_wallet_balance(self, wallet_id: uuid.UUID, new_balance: float):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE wallets SET balance = ? WHERE id = ?', (new_balance, str(wallet_id)))
            conn.commit()

    def add_transaction(self, t: Transaction):
        try:
            encrypted_desc = self.encryption.encrypt(t.description)
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO transactions (id, amount, category, type, description, wallet_id, date, currency)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (str(t.id), t.amount, t.category.value, t.transaction_type.value, 
                      encrypted_desc, str(t.wallet_id) if t.wallet_id else None, t.date.isoformat(), t.currency))
                conn.commit()
            logger.info(f"Transaction added: {t.id}")
        except Exception as e:
            logger.error(f"Error adding transaction: {e}")
            raise e

    def get_all_transactions(self) -> List[Transaction]:
        transactions = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM transactions ORDER BY date DESC')
            rows = cursor.fetchall()
            for row in rows:
                try:
                    decrypted_desc = self.encryption.decrypt(row[4])
                except:
                    decrypted_desc = row[4]
                
                transactions.append(Transaction(
                    id=uuid.UUID(row[0]),
                    amount=row[1],
                    category=Category(row[2]),
                    transaction_type=TransactionType(row[3]),
                    description=decrypted_desc,
                    wallet_id=uuid.UUID(row[5]) if row[5] else None,
                    date=datetime.fromisoformat(row[6]),
                    currency=row[7]
                ))
        return transactions

    def add_debt(self, d: Debt):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO debts (id, person_name, amount, remaining_amount, is_owed_to_me, description, due_date, created_at, is_settled, interest_rate)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (str(d.id), d.person_name, d.amount, d.remaining_amount, 1 if d.is_owed_to_me else 0,
                  d.description, d.due_date.isoformat() if d.due_date else None,
                  d.created_at.isoformat(), 1 if d.is_settled else 0, d.interest_rate))
            conn.commit()

    def update_debt(self, d: Debt):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE debts SET remaining_amount = ?, is_settled = ? WHERE id = ?
            ''', (d.remaining_amount, 1 if d.is_settled else 0, str(d.id)))
            conn.commit()

    def get_all_debts(self) -> List[Debt]:
        debts = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM debts')
            rows = cursor.fetchall()
            for row in rows:
                debts.append(Debt(
                    id=uuid.UUID(row[0]),
                    person_name=row[1],
                    amount=row[2],
                    remaining_amount=row[3],
                    is_owed_to_me=bool(row[4]),
                    description=row[5],
                    due_date=datetime.fromisoformat(row[6]) if row[6] else None,
                    created_at=datetime.fromisoformat(row[7]),
                    is_settled=bool(row[8]),
                    interest_rate=row[9]
                ))
        return debts

    def add_budget(self, b: Budget):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO budgets (id, category, "limit", period_type, period_value, spent, rollover_amount)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (str(b.id), b.category.value, b.limit, b.period_type.value, b.period_value, b.spent, b.rollover_amount))
            conn.commit()

    def get_budgets(self) -> List[Budget]:
        budgets = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM budgets')
            rows = cursor.fetchall()
            for row in rows:
                budgets.append(Budget(
                    id=uuid.UUID(row[0]),
                    category=Category(row[1]),
                    limit=row[2],
                    period_type=BudgetPeriod(row[3]),
                    period_value=row[4],
                    spent=row[5],
                    rollover_amount=row[6]
                ))
        return budgets

    def add_goal(self, g: FinancialGoal):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO goals (id, name, target_amount, current_amount, deadline)
                VALUES (?, ?, ?, ?, ?)
            ''', (str(g.id), g.name, g.target_amount, g.current_amount, 
                  g.deadline.isoformat() if g.deadline else None))
            conn.commit()

    def get_all_goals(self) -> List[FinancialGoal]:
        goals = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM goals')
            rows = cursor.fetchall()
            for row in rows:
                goals.append(FinancialGoal(
                    id=uuid.UUID(row[0]),
                    name=row[1],
                    target_amount=row[2],
                    current_amount=row[3],
                    deadline=datetime.fromisoformat(row[4]) if row[4] else None
                ))
        return goals

    def update_goal(self, g: FinancialGoal):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE goals SET current_amount = ? WHERE id = ?
            ''', (g.current_amount, str(g.id)))
            conn.commit()

    def add_asset(self, a: Asset):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO assets (id, name, type, value, currency, purchase_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (str(a.id), a.name, a.asset_type.value, a.value, a.currency, a.purchase_date.isoformat()))
            conn.commit()

    def get_all_assets(self) -> List[Asset]:
        assets = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM assets')
            rows = cursor.fetchall()
            for row in rows:
                assets.append(Asset(
                    id=uuid.UUID(row[0]),
                    name=row[1],
                    asset_type=AssetType(row[2]),
                    value=row[3],
                    currency=row[4],
                    purchase_date=datetime.fromisoformat(row[5])
                ))
        return assets

    def add_recurring_transaction(self, rt: RecurringTransaction):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO recurring_transactions (id, amount, category, type, description, interval, wallet_id, start_date, last_processed, currency, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (str(rt.id), rt.amount, rt.category.value, rt.transaction_type.value, rt.description, rt.interval.value, 
                  str(rt.wallet_id), rt.start_date.isoformat(), rt.last_processed.isoformat() if rt.last_processed else None, 
                  rt.currency, 1 if rt.is_active else 0))
            conn.commit()

    def get_active_recurring_transactions(self) -> List[RecurringTransaction]:
        rts = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM recurring_transactions WHERE is_active = 1')
            rows = cursor.fetchall()
            for row in rows:
                rts.append(RecurringTransaction(
                    id=uuid.UUID(row[0]),
                    amount=row[1],
                    category=Category(row[2]),
                    transaction_type=TransactionType(row[3]),
                    description=row[4],
                    interval=RecurrenceInterval(row[5]),
                    wallet_id=uuid.UUID(row[6]),
                    start_date=datetime.fromisoformat(row[7]),
                    last_processed=datetime.fromisoformat(row[8]) if row[8] else None,
                    currency=row[9],
                    is_active=bool(row[10])
                ))
        return rts

    def update_recurring_last_processed(self, rt_id: uuid.UUID, last_date: datetime):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE recurring_transactions SET last_processed = ? WHERE id = ?', (last_date.isoformat(), str(rt_id)))
            conn.commit()

    def add_wallet_transfer(self, wt: WalletTransfer):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO wallet_transfers (id, from_wallet_id, to_wallet_id, amount, fee, description, date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (str(wt.id), str(wt.from_wallet_id), str(wt.to_wallet_id), wt.amount, wt.fee, wt.description, wt.date.isoformat()))
            conn.commit()

    def add_audit_log(self, log: AuditLog):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO audit_logs (id, action, entity_type, entity_id, details, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (str(log.id), log.action, log.entity_type, log.entity_id, log.details, log.timestamp.isoformat()))
            conn.commit()

    def add_automation_rule(self, rule: AutomationRule):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO automation_rules (id, name, condition, condition_value, action, action_value, is_active, logic_operator, secondary_condition, secondary_condition_value)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (str(rule.id), rule.name, rule.condition.value, rule.condition_value,
                rule.action.value, rule.action_value, 1 if rule.is_active else 0,
                rule.logic_operator, 
                rule.secondary_condition.value if rule.secondary_condition else None,
                rule.secondary_condition_value))
            conn.commit()

    def get_active_rules(self) -> List[AutomationRule]:
        rules = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM automation_rules WHERE is_active = 1')
            rows = cursor.fetchall()
            for row in rows:
                rules.append(AutomationRule(
                    id=uuid.UUID(row[0]),
                    name=row[1],
                    condition=RuleCondition(row[2]),
                    condition_value=row[3],
                    action=RuleAction(row[4]),
                    action_value=row[5],
                    is_active=bool(row[6]),
                    logic_operator=row[7] if len(row) > 7 else "AND",
                    secondary_condition=RuleCondition(row[8]) if len(row) > 8 and row[8] else None,
                    secondary_condition_value=row[9] if len(row) > 9 else None
                ))
        return rules

    def add_asset_price_history(self, history: AssetPriceHistory):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO asset_price_history (id, asset_id, price, date)
                VALUES (?, ?, ?, ?)
            ''', (str(history.id), str(history.asset_id), history.price, history.date.isoformat()))
            conn.commit()

    def get_asset_price_history(self, asset_id: uuid.UUID) -> List[AssetPriceHistory]:
        history = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM asset_price_history WHERE asset_id = ? ORDER BY date ASC', (str(asset_id),))
            rows = cursor.fetchall()
            for row in rows:
                history.append(AssetPriceHistory(
                    id=uuid.UUID(row[0]),
                    asset_id=uuid.UUID(row[1]),
                    price=row[2],
                    date=datetime.fromisoformat(row[3])
                ))
        return history
