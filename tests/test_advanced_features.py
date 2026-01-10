import sys
import os
from datetime import datetime

# إضافة مسار المشروع للتمكن من الاستيراد
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from smart_finance_manager.data.database import DatabaseManager
from smart_finance_manager.services.finance_service import FinanceService
from smart_finance_manager.core.models import Category, AssetType

def test_advanced_features():
    # 1. إعداد قاعدة بيانات للاختبار
    db_path = "test_finance.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    db_manager = DatabaseManager(db_path)
    finance_service = FinanceService(db_manager)
    
    print("--- بدء اختبار الميزات المتقدمة ---")
    
    # 2. اختبار التصنيف التلقائي باللغة العربية
    print("\n1. اختبار التصنيف التلقائي (العربية):")
    t1 = finance_service.record_expense(50.0, None, "عشاء في مطعم هندي", "SAR")
    print(f"الوصف: 'عشاء في مطعم هندي' -> التصنيف التلقائي: {t1.category.value}")
    
    t2 = finance_service.record_expense(100.0, None, "تعبئة بنزين للسيارة", "SAR")
    print(f"الوصف: 'تعبئة بنزين للسيارة' -> التصنيف التلقائي: {t2.category.value}")
    
    # 3. اختبار نظام الأصول والعملات
    print("\n2. اختبار الأصول والعملات:")
    finance_service.add_asset("سبائك ذهب", AssetType.GOLD, 1000, "USD")
    finance_service.add_asset("محفظة أسهم", AssetType.STOCK, 5000, "SAR")
    
    wealth_usd = finance_service.get_total_wealth("USD")
    wealth_sar = finance_service.get_total_wealth("SAR")
    
    print(f"إجمالي الثروة بالدولار: {wealth_usd:.2f} USD")
    print(f"إجمالي الثروة بالريال السعودي: {wealth_sar:.2f} SAR")
    
    # 4. اختبار التقارير
    print("\n3. اختبار توليد التقارير:")
    pdf_path = finance_service.generate_report("pdf")
    excel_path = finance_service.generate_report("excel")
    print(f"تم توليد تقرير PDF: {pdf_path}")
    print(f"تم توليد تقرير Excel: {excel_path}")
    
    print("\n--- انتهى الاختبار بنجاح ---")

if __name__ == "__main__":
    test_advanced_features()
