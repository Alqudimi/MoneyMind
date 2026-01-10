from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import uuid
from core.models import WalletType
from data.database import DatabaseManager
from services.finance_service import FinanceService

router = APIRouter(prefix="/wallets", tags=["Wallets"])

def get_finance_service():
    db_manager = DatabaseManager()
    return FinanceService(db_manager)

class WalletCreate(BaseModel):
    name: str
    wallet_type: WalletType
    initial_balance: float = 0.0
    currency: str = "USD"

class WalletTransfer(BaseModel):
    from_wallet_id: uuid.UUID
    to_wallet_id: uuid.UUID
    amount: float

@router.post("")
async def create_wallet(w: WalletCreate, service: FinanceService = Depends(get_finance_service)):
    return service.create_wallet(w.name, w.wallet_type, w.initial_balance, w.currency)

@router.get("")
async def list_wallets(service: FinanceService = Depends(get_finance_service)):
    return service.db.get_wallets()

@router.post("/transfer")
async def transfer_funds(t: WalletTransfer, service: FinanceService = Depends(get_finance_service)):
    try:
        success = service.transfer_between_wallets(t.from_wallet_id, t.to_wallet_id, t.amount)
        return {"status": "success"} if success else {"status": "failed"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{wallet_id}")
async def get_wallet(wallet_id: uuid.UUID, service: FinanceService = Depends(get_finance_service)):
    wallets = service.db.get_wallets()
    wallet = next((w for w in wallets if w.id == wallet_id), None)
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    return wallet
