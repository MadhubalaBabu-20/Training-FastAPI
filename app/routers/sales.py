from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.sale import SaleCreate, SaleOut
from app.services.product_service import ProductService
from app.core.dependencies import get_current_user

router = APIRouter()

@router.post("/", response_model=SaleOut, dependencies=[Depends(get_current_user)])
def create_sale(payload: SaleCreate, db: Session = Depends(get_db)):
    try:
        sale = ProductService.record_sale(db, payload.product_id, payload.quantity, payload.sold_to)
        return sale
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
