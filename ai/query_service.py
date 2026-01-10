from openai import OpenAI
from typing import List, Dict
import json
from smart_finance_manager.core.models import Transaction
from smart_finance_manager.utils.logger import logger

class FinancialQueryService:
    """
    خدمة تسمح للمستخدم بالاستعلام عن بياناته المالية باستخدام اللغة الطبيعية.
    تستخدم LLM لتحويل السؤال إلى استعلام أو تحليل.
    """
    def __init__(self, transactions: List[Transaction]):
        self.client = OpenAI()
        self.transactions_summary = self._prepare_summary(transactions)

    def _prepare_summary(self, transactions: List[Transaction]) -> str:
        if not transactions:
            return "لا توجد معاملات مسجلة حالياً."
        
        summary = []
        for t in transactions:
            summary.append(f"التاريخ: {t.date.strftime('%Y-%m-%d')}, المبلغ: {t.amount} {t.currency}, الفئة: {t.category.value}, النوع: {t.transaction_type.value}, الوصف: {t.description}")
        
        return "\n".join(summary[:100]) # نرسل آخر 100 معاملة فقط لتوفير الـ tokens

    def ask(self, question: str) -> str:
        try:
            prompt = f"""
            أنت مساعد مالي ذكي. لديك البيانات المالية التالية للمستخدم:
            {self.transactions_summary}
            
            أجب على سؤال المستخدم بناءً على هذه البيانات فقط. كن دقيقاً ومختصراً.
            إذا سأل عن نصيحة، قدم نصيحة مالية بناءً على أنماط صرفه.
            
            سؤال المستخدم: {question}
            """
            
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": "أنت خبير مالي يتحدث العربية بطلاقة."},
                    {"role": "user", "content": prompt}
                ]
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error in FinancialQueryService: {e}")
            return "عذراً، حدث خطأ أثناء معالجة طلبك. يرجى المحاولة لاحقاً."
