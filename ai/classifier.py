import re
from typing import Dict
from smart_finance_manager.core.models import Category

class SmartClassifier:
    """
    A rule-based and keyword-matching classifier that can be extended 
    to use ML models (like Scikit-Learn) in the future.
    """
    def __init__(self):
        self.keywords = {
            Category.FOOD: ["restaurant", "grocery", "food", "supermarket", "kfc", "mcdonalds", "coffee", "starbucks", "مطعم", "اكل", "سوبرماركت", "قهوة", "بقالة"],
            Category.TRANSPORT: ["uber", "careem", "taxi", "fuel", "gas", "metro", "bus", "parking", "اوبر", "كريم", "تاكسي", "بنزين", "وقود", "مواصلات"],
            Category.RENT: ["rent", "apartment", "housing", "ايجار", "شقة", "سكن"],
            Category.UTILITIES: ["electricity", "water", "internet", "bill", "phone", "recharge", "كهرباء", "ماء", "انترنت", "فاتورة", "شحن"],
            Category.ENTERTAINMENT: ["netflix", "cinema", "movie", "game", "spotify", "gym", "نتفلكس", "سينما", "فيلم", "لعبة", "نادي", "ترفيه"],
            Category.HEALTH: ["pharmacy", "doctor", "hospital", "medicine", "clinic", "صيدلية", "دكتور", "مستشفى", "دواء", "عيادة"],
            Category.SALARY: ["salary", "payroll", "bonus", "راتب", "مكافأة", "دخل"],
            Category.FREELANCE: ["upwork", "fiverr", "project", "client", "عمل حر", "مشروع", "عميل"],
            Category.SHOPPING: ["mall", "clothes", "amazon", "noon", "تسوق", "ملابس", "سوق", "امازون", "نون"],
            Category.EDUCATION: ["school", "university", "course", "book", "مدرسة", "جامعة", "دورة", "كتاب", "تعليم"]
        }

    def classify(self, description: str) -> Category:
        desc_lower = description.lower()
        for category, keywords in self.keywords.items():
            for kw in keywords:
                if re.search(rf"\b{kw}\b", desc_lower):
                    return category
        return Category.OTHER

    def learn_from_correction(self, description: str, correct_category: Category):
        """
        Simple learning mechanism: add new keywords based on user corrections.
        """
        words = description.lower().split()
        if words:
            # Add the most significant word as a keyword
            self.keywords[correct_category].append(words[0])

    def parse_receipt_text(self, text: str) -> Dict:
        """
        Extracts amount, date, and potential category from receipt text.
        """
        result = {
            "amount": None,
            "date": None,
            "category": Category.OTHER,
            "description": "OCR Receipt Transaction"
        }
        
        # Extract amount (looking for patterns like 123.45 or 123,45)
        amounts = re.findall(r"(\d+[\.,]\d{2})", text)
        if amounts:
            # Usually the largest amount is the total
            result["amount"] = max([float(a.replace(",", ".")) for a in amounts])
            
        # Extract date (simple YYYY-MM-DD or DD/MM/YYYY)
        date_match = re.search(r"(\d{4}-\d{2}-\d{2})|(\d{2}/\d{2}/\d{4})", text)
        if date_match:
            result["date"] = date_match.group(0)
            
        # Classify based on text
        result["category"] = self.classify(text)
        
        return result
