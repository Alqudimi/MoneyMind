import requests
import pandas as pd
from typing import Dict, List
from datetime import datetime
from fpdf import FPDF
from smart_finance_manager.core.models import Transaction, TransactionType

class CurrencyService:
    """خدمة للتعامل مع العملات وأسعار الصرف"""
    def __init__(self, base_currency: str = "USD"):
        self.base_currency = base_currency
        # في بيئة حقيقية، سنستخدم API مفتاح حقيقي، هنا سنستخدم قيم افتراضية للتوضيح
        self.rates = {
            "USD": 1.0,
            "SAR": 3.75,
            "AED": 3.67,
            "EGP": 48.50,
            "EUR": 0.92
        }

    def convert(self, amount: float, from_currency: str, to_currency: str) -> float:
        if from_currency == to_currency:
            return amount
        
        # التحويل إلى العملة الأساسية أولاً ثم إلى العملة المطلوبة
        amount_in_base = amount / self.rates.get(from_currency, 1.0)
        return amount_in_base * self.rates.get(to_currency, 1.0)

class ReportingService:
    """خدمة لتوليد التقارير المالية المتقدمة"""
    @staticmethod
    def generate_excel_report(transactions: List[Transaction], filename: str):
        data = [{
            'Date': t.date.strftime("%Y-%m-%d"),
            'Type': t.transaction_type.value,
            'Category': t.category.value,
            'Amount': t.amount,
            'Currency': t.currency,
            'Description': t.description
        } for t in transactions]
        
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        return filename

    @staticmethod
    def generate_pdf_report(transactions: List[Transaction], filename: str):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(190, 10, "Financial Report - Smart Finance Manager", ln=True, align="C")
        pdf.ln(10)
        
        pdf.set_font("Arial", "B", 12)
        pdf.cell(30, 10, "Date", 1)
        pdf.cell(30, 10, "Type", 1)
        pdf.cell(40, 10, "Category", 1)
        pdf.cell(30, 10, "Amount", 1)
        pdf.cell(60, 10, "Description", 1)
        pdf.ln()
        
        pdf.set_font("Arial", "", 10)
        for t in transactions:
            pdf.cell(30, 10, t.date.strftime("%Y-%m-%d"), 1)
            pdf.cell(30, 10, t.transaction_type.value, 1)
            pdf.cell(40, 10, t.category.value, 1)
            pdf.cell(30, 10, f"{t.amount} {t.currency}", 1)
            # Clean description to avoid encoding issues in basic PDF
            clean_desc = "".join([c if ord(c) < 128 else "?" for c in t.description[:30]])
            pdf.cell(60, 10, clean_desc, 1)
            pdf.ln()
            
        pdf.output(filename)
        return filename

class TaxService:
    """خدمة لحساب الزكاة والضرائب"""
    def __init__(self, currency_service: CurrencyService):
        self.currency_service = currency_service
        self.ZAKAT_RATE = 0.025  # 2.5%
        self.NISAB_GOLD_GRAMS = 85
        self.GOLD_PRICE_PER_GRAM_USD = 65.0  # قيمة افتراضية
        self.VAT_RATE = 0.15  # Default VAT (e.g., Saudi Arabia)

    def calculate_vat(self, amount: float) -> float:
        return amount * self.VAT_RATE

    def estimate_income_tax(self, annual_income: float, brackets: List[Dict]) -> Dict:
        """حساب ضريبة الدخل التقديرية بناءً على شرائح ضريبية"""
        tax = 0
        remaining = annual_income
        for bracket in sorted(brackets, key=lambda x: x['min_income']):
            if remaining <= 0: break
            
            taxable_in_bracket = remaining
            if bracket['max_income'] is not None:
                taxable_in_bracket = min(remaining, bracket['max_income'] - bracket['min_income'])
            
            tax += taxable_in_bracket * bracket['rate']
            remaining -= taxable_in_bracket
            
        return {
            "annual_income": annual_income,
            "estimated_tax": round(tax, 2),
            "effective_rate": round((tax / annual_income * 100), 2) if annual_income > 0 else 0
        }

    def calculate_zakat(self, assets: List[Dict], currency: str) -> Dict:
        """
        حساب الزكاة بناءً على الأصول السائلة مع مراعاة الحول (مرور سنة)
        """
        nisab_value_usd = self.NISAB_GOLD_GRAMS * self.GOLD_PRICE_PER_GRAM_USD
        nisab_value_local = self.currency_service.convert(nisab_value_usd, "USD", currency)
        
        total_eligible_value = 0
        now = datetime.now()
        
        for asset in assets:
            # التحقق من مرور سنة (الحول) - تبسيطاً نستخدم 354 يوماً للسنة القمرية
            purchase_date = asset.get('purchase_date')
            if isinstance(purchase_date, str):
                purchase_date = datetime.fromisoformat(purchase_date)
            
            days_owned = (now - purchase_date).days
            if days_owned >= 354:
                asset_value_local = self.currency_service.convert(asset['value'], asset['currency'], currency)
                total_eligible_value += asset_value_local
        
        if total_eligible_value >= nisab_value_local:
            zakat_amount = total_eligible_value * self.ZAKAT_RATE
            return {
                "eligible": True,
                "zakat_amount": round(zakat_amount, 2),
                "total_eligible_value": round(total_eligible_value, 2),
                "currency": currency,
                "message": "أصولك التي حال عليها الحول تجاوزت النصاب."
            }
        else:
            return {
                "eligible": False,
                "zakat_amount": 0,
                "total_eligible_value": round(total_eligible_value, 2),
                "currency": currency,
                "message": f"أصولك التي حال عليها الحول لم تتجاوز النصاب ({nisab_value_local} {currency})."
            }

class LoanService:
    """خدمة لإدارة القروض والتمويل"""
    @staticmethod
    def calculate_monthly_payment(principal: float, annual_rate: float, months: int) -> float:
        if annual_rate == 0: return principal / months
        monthly_rate = annual_rate / 12 / 100
        return (principal * monthly_rate) / (1 - (1 + monthly_rate)**-months)

    @staticmethod
    def generate_amortization_schedule(principal: float, annual_rate: float, months: int) -> List[Dict]:
        monthly_payment = LoanService.calculate_monthly_payment(principal, annual_rate, months)
        monthly_rate = annual_rate / 12 / 100
        balance = principal
        schedule = []
        
        for i in range(1, months + 1):
            interest = balance * monthly_rate
            principal_paid = monthly_payment - interest
            balance -= principal_paid
            schedule.append({
                "month": i,
                "payment": round(monthly_payment, 2),
                "principal": round(principal_paid, 2),
                "interest": round(interest, 2),
                "remaining_balance": round(max(0, balance), 2)
            })
        return schedule

class SmartInsightService:
    """خدمة لتوليد تقارير ذكية بصيغة Markdown"""
    @staticmethod
    def generate_executive_summary(analytics_data: Dict, language: str = "ar") -> str:
        if language == "ar":
            summary = f"# تقرير الحالة المالية التنفيذي\n\n"
            summary += f"## ملخص الأداء\n"
            summary += f"- **الرصيد الحالي**: {analytics_data.get('balance', 0)}\n"
            summary += f"- **درجة الصحة المالية**: {analytics_data.get('health_score', {}).get('score', 0)}/100 ({analytics_data.get('health_score', {}).get('status', 'N/A')})\n"
            summary += f"- **مدة البقاء المتوقعة**: {analytics_data.get('survival_runway', {}).get('runway_days', 0)} يوم\n\n"
            
            summary += f"## التوصيات الذكية\n"
            for rec in analytics_data.get('recommendations', []):
                summary += f"- {rec}\n"
            
            summary += f"\n## تنبيهات هامة\n"
            for alert in analytics_data.get('proactive_alerts', []):
                summary += f"- ⚠️ {alert}\n"
        else:
            summary = f"# Executive Financial Summary\n\n"
            summary += f"## Performance Overview\n"
            summary += f"- **Current Balance**: {analytics_data.get('balance', 0)}\n"
            summary += f"- **Financial Health Score**: {analytics_data.get('health_score', {}).get('score', 0)}/100\n"
            summary += f"- **Survival Runway**: {analytics_data.get('survival_runway', {}).get('runway_days', 0)} days\n\n"
            
        return summary

class DataExportService:
    """خدمة لتصدير البيانات بصيغ برمجية"""
    @staticmethod
    def export_to_json(transactions: List[Transaction], filename: str):
        import json
        data = [{
            'id': str(t.id),
            'amount': t.amount,
            'category': t.category.value,
            'type': t.transaction_type.value,
            'description': t.description,
            'date': t.date.isoformat(),
            'currency': t.currency
        } for t in transactions]
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return filename

    @staticmethod
    def export_to_csv(transactions: List[Transaction], filename: str):
        data = [{
            'amount': t.amount,
            'category': t.category.value,
            'type': t.transaction_type.value,
            'description': t.description,
            'date': t.date.strftime("%Y-%m-%d"),
            'currency': t.currency
        } for t in transactions]
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        return filename
