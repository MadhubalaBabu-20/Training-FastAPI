from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.db.session import get_db
from app.schemas.supplier import SupplierCreate, SupplierOut
from app.models.supplier import Supplier
from app.core.dependencies import get_current_user

router = APIRouter()

@router.post("/", response_model=SupplierOut, dependencies=[Depends(get_current_user)])
def create_supplier(payload: SupplierCreate, db: Session = Depends(get_db)):
    s = Supplier(name=payload.name, contact=payload.contact)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

@router.get("/", response_model=List[SupplierOut])
def list_suppliers(db: Session = Depends(get_db)):
    return db.query(Supplier).all()
