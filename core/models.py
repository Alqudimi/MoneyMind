from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List
from uuid import UUID, uuid4

class TransactionType(Enum):
    INCOME = "income"
    EXPENSE = "expense"

class Category(Enum):
    FOOD = "food"
    RENT = "rent"
    TRANSPORT = "transport"
    SALARY = "salary"
    FREELANCE = "freelance"
    GIFT = "gift"
    UTILITIES = "utilities"
    ENTERTAINMENT = "entertainment"
    HEALTH = "health"
    DEBT = "debt"
    INVESTMENT = "investment"
    SHOPPING = "shopping"
    EDUCATION = "education"
    OTHER = "other"

class AssetType(Enum):
    CASH = "cash"
    STOCK = "stock"
    CRYPTO = "crypto"
    GOLD = "gold"
    REAL_ESTATE = "real_estate"

class WalletType(Enum):
    CASH = "cash"
    BANK = "bank"
    CREDIT_CARD = "credit_card"
    DIGITAL_WALLET = "digital_wallet"

class BudgetPeriod(Enum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"

@dataclass
class Wallet:
    name: str
    wallet_type: WalletType
    balance: float = 0.0
    currency: str = "USD"
    id: UUID = field(default_factory=uuid4)

@dataclass
class Transaction:
    amount: float
    category: Category
    transaction_type: TransactionType
    description: str
    wallet_id: Optional[UUID] = None
    date: datetime = field(default_factory=datetime.now)
    currency: str = "USD"
    id: UUID = field(default_factory=uuid4)
    tax_amount: float = 0.0        # VAT or other taxes
    is_taxable: bool = False

@dataclass
class Debt:
    person_name: str
    amount: float
    remaining_amount: float
    is_owed_to_me: bool  # True if someone owes me, False if I owe someone
    description: str
    due_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)
    is_settled: bool = False
    interest_rate: float = 0.0  # Annual interest rate if applicable

@dataclass
class Budget:
    category: Category
    limit: float
    period_value: str  # e.g., "2026-01" for monthly, "2026-W01" for weekly
    period_type: BudgetPeriod = BudgetPeriod.MONTHLY
    spent: float = 0.0
    rollover_amount: float = 0.0  # Amount carried over from previous period
    id: UUID = field(default_factory=uuid4)

@dataclass
class FinancialGoal:
    name: str
    target_amount: float
    current_amount: float = 0.0
    deadline: Optional[datetime] = None
    id: UUID = field(default_factory=uuid4)
    category: str = "general" # e.g., "retirement", "emergency_fund", "purchase"
    priority: int = 1 # 1 (Low) to 5 (High)

@dataclass
class Asset:
    name: str
    asset_type: AssetType
    value: float
    currency: str = "USD"
    purchase_date: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)
    target_percentage: float = 0.0  # Target % in portfolio
    expected_roi: float = 0.0      # Expected annual return %

class RecurrenceInterval(Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"

@dataclass
class RecurringTransaction:
    amount: float
    category: Category
    transaction_type: TransactionType
    description: str
    interval: RecurrenceInterval
    wallet_id: UUID
    start_date: datetime = field(default_factory=datetime.now)
    last_processed: Optional[datetime] = None
    currency: str = "USD"
    id: UUID = field(default_factory=uuid4)
    is_active: bool = True

@dataclass
class WalletTransfer:
    from_wallet_id: UUID
    to_wallet_id: UUID
    amount: float
    fee: float = 0.0
    description: str = ""
    date: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)

@dataclass
class AuditLog:
    action: str
    entity_type: str
    entity_id: str
    details: str
    timestamp: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)

class RuleCondition(Enum):
    BALANCE_ABOVE = "balance_above"
    BALANCE_BELOW = "balance_below"
    INCOME_RECEIVED = "income_received"
    EXPENSE_EXCEEDS = "expense_exceeds"
    CATEGORY_SPENDING_EXCEEDS = "category_spending_exceeds"
    SAVINGS_RATE_BELOW = "savings_rate_below"

class RuleAction(Enum):
    TRANSFER_TO_WALLET = "transfer_to_wallet"
    NOTIFY_USER = "notify_user"
    CATEGORIZE_AS = "categorize_as"

@dataclass
class AutomationRule:
    name: str
    condition: RuleCondition
    condition_value: float
    action: RuleAction
    action_value: str  # Can be wallet_id, category_name, or message
    is_active: bool = True
    id: UUID = field(default_factory=uuid4)
    logic_operator: str = "AND" # For future complex rules
    secondary_condition: Optional[RuleCondition] = None
    secondary_condition_value: Optional[float] = None

@dataclass
class AssetPriceHistory:
    asset_id: UUID
    price: float
    date: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)

@dataclass
class FinancialScenario:
    name: str
    description: str
    impact_amount: float # Monthly impact (positive for income, negative for expense)
    one_time_cost: float = 0.0
    start_date: datetime = field(default_factory=datetime.now)
    duration_months: int = 12
    id: UUID = field(default_factory=uuid4)

@dataclass
class CreditScoreHistory:
    score: int
    date: datetime = field(default_factory=datetime.now)
    reasons: List[str] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)

@dataclass
class RiskAssessment:
    survival_runway_days: int
    risk_level: str # Low, Medium, High
    vulnerabilities: List[str]
    date: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)

@dataclass
class AssetAllocation:
    category: str
    target_percentage: float
    current_percentage: float
    rebalance_needed: bool
    id: UUID = field(default_factory=uuid4)

@dataclass
class Loan:
    bank_name: str
    principal_amount: float
    interest_rate: float  # Annual percentage
    term_months: int
    start_date: datetime = field(default_factory=datetime.now)
    id: UUID = field(default_factory=uuid4)
    is_fixed_rate: bool = True
    remaining_balance: float = 0.0

@dataclass
class TaxBracket:
    min_income: float
    max_income: Optional[float]
    rate: float  # e.g., 0.15 for 15%
    id: UUID = field(default_factory=uuid4)
