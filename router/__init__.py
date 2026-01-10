from fastapi import APIRouter
from router.wallets import router as wallets_router
from router.transactions import router as transactions_router
from router.debts import router as debts_router
from router.budgets import router as budgets_router
from router.analytics import router as analytics_router
from router.ai import router as ai_router
from router.automation import router as automation_router
from router.assets import router as assets_router
from router.goals import router as goals_router
from router.reports import router as reports_router

api_router = APIRouter()

api_router.include_router(wallets_router)
api_router.include_router(transactions_router)
api_router.include_router(debts_router)
api_router.include_router(budgets_router)
api_router.include_router(analytics_router)
api_router.include_router(ai_router)
api_router.include_router(automation_router)
api_router.include_router(assets_router)
api_router.include_router(goals_router)
api_router.include_router(reports_router)
