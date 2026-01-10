import uuid
from typing import List
from smart_finance_manager.core.models import (
    AutomationRule, RuleCondition, RuleAction, Transaction, 
    TransactionType, Category, AuditLog
)
from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.utils.logger import logger

class AutomationService:
    """خدمة أتمتة العمليات المالية بناءً على قواعد ذكية"""
    def __init__(self, db_manager: DatabaseManager, finance_service):
        self.db_manager = db_manager
        self.finance_service = finance_service

    def create_rule(self, name: str, condition: RuleCondition, condition_value: float, 
                    action: RuleAction, action_value: str) -> AutomationRule:
        rule = AutomationRule(
            name=name,
            condition=condition,
            condition_value=condition_value,
            action=action,
            action_value=action_value
        )
        self.db_manager.add_automation_rule(rule)
        logger.info(f"تم إنشاء قاعدة أتمتة جديدة: {name}")
        return rule

    def _check_condition(self, condition: RuleCondition, value: float, context) -> bool:
        if condition == RuleCondition.INCOME_RECEIVED:
            return isinstance(context, Transaction) and context.transaction_type == TransactionType.INCOME and context.amount >= value
        elif condition == RuleCondition.EXPENSE_EXCEEDS:
            return isinstance(context, Transaction) and context.transaction_type == TransactionType.EXPENSE and context.amount >= value
        elif condition == RuleCondition.BALANCE_ABOVE:
            # Context could be a wallet or we check total balance
            balance = context.balance if hasattr(context, 'balance') else self.finance_service.get_balance()["net_balance"]
            return balance > value
        elif condition == RuleCondition.BALANCE_BELOW:
            balance = context.balance if hasattr(context, 'balance') else self.finance_service.get_balance()["net_balance"]
            return balance < value
        elif condition == RuleCondition.CATEGORY_SPENDING_EXCEEDS:
            if not isinstance(context, Transaction): return False
            # Need to check total spending in this category for the current month
            from smart_finance_manager.analytics.engine import AnalyticsEngine
            analytics = AnalyticsEngine(self.db_manager.get_all_transactions())
            spending = analytics.get_spending_by_category().get(context.category.value, 0)
            return spending > value
        elif condition == RuleCondition.SAVINGS_RATE_BELOW:
            from smart_finance_manager.analytics.engine import AnalyticsEngine
            analytics = AnalyticsEngine(self.db_manager.get_all_transactions())
            return analytics.get_savings_rate() < value
        return False

    def process_rules_on_transaction(self, transaction: Transaction):
        """معالجة القواعد التي تنطبق عند حدوث معاملة جديدة"""
        rules = self.db_manager.get_active_rules()
        for rule in rules:
            primary_met = self._check_condition(rule.condition, rule.condition_value, transaction)
            
            if rule.secondary_condition:
                secondary_met = self._check_condition(rule.secondary_condition, rule.secondary_condition_value, transaction)
                if rule.logic_operator == "AND":
                    is_met = primary_met and secondary_met
                else: # OR
                    is_met = primary_met or secondary_met
            else:
                is_met = primary_met
                
            if is_met:
                self._execute_action(rule, transaction)

    def process_balance_rules(self):
        """معالجة القواعد التي تعتمد على رصيد المحفظة"""
        rules = self.db_manager.get_active_rules()
        wallets = self.db_manager.get_wallets()
        
        for rule in rules:
            for wallet in wallets:
                if rule.condition == RuleCondition.BALANCE_ABOVE:
                    if wallet.balance > rule.condition_value:
                        self._execute_action(rule, wallet)
                elif rule.condition == RuleCondition.BALANCE_BELOW:
                    if wallet.balance < rule.condition_value:
                        self._execute_action(rule, wallet)

    def _execute_action(self, rule: AutomationRule, context):
        """تنفيذ الإجراء المحدد في القاعدة"""
        logger.info(f"تنفيذ القاعدة: {rule.name}")
        
        if rule.action == RuleAction.NOTIFY_USER:
            # في نظام حقيقي، قد نرسل إشعاراً حقيقياً، هنا نسجله في الـ logs والـ Audit
            msg = f"تنبيه أتمتة [{rule.name}]: {rule.action_value}"
            logger.warning(msg)
            self.db_manager.add_audit_log(AuditLog(
                action="AUTOMATION_NOTIFY",
                entity_type="RULE",
                entity_id=str(rule.id),
                details=msg
            ))

        elif rule.action == RuleAction.TRANSFER_TO_WALLET:
            try:
                # نفترض أن action_value هو معرف المحفظة الهدف، و context هو المحفظة المصدر أو المعاملة
                target_wallet_id = uuid.UUID(rule.action_value)
                # لنقل نسبة مئوية أو مبلغ ثابت (هنا سنفترض مبلغ ثابت للتوضيح)
                amount_to_transfer = 100.0 # مثال
                
                # نحتاج لمعرفة المحفظة المصدر
                from_wallet_id = None
                if hasattr(context, 'wallet_id'):
                    from_wallet_id = context.wallet_id
                elif hasattr(context, 'id'):
                    from_wallet_id = context.id
                
                if from_wallet_id and from_wallet_id != target_wallet_id:
                    self.finance_service.transfer_between_wallets(
                        from_wallet_id, target_wallet_id, amount_to_transfer, 
                        description=f"تحويل تلقائي بواسطة قاعدة: {rule.name}"
                    )
            except Exception as e:
                logger.error(f"فشل تنفيذ تحويل تلقائي: {e}")
