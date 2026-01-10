from fastapi import APIRouter, HTTPException, Depends
from data.database import DatabaseManager
from services.finance_service import FinanceService
from ai.query_service import FinancialQueryService

router = APIRouter(prefix="/ai", tags=["AI"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

@router.get("/ask")
async def ask_ai(question: str, service: FinanceService = Depends(get_finance_service)):
    transactions = service.db.get_all_transactions()
    query_service = FinancialQueryService(transactions)
    answer = query_service.ask(question)
    return {"question": question, "answer": answer}

@router.post("/classify")
async def classify_description(description: str, service: FinanceService = Depends(get_finance_service)):
    category = service.classifier.classify(description)
    return {"description": description, "suggested_category": category.value}
