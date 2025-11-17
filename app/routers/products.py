from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.session import get_db
from app.schemas.product import ProductCreate, ProductOut, ProductUpdate
from app.models.product import Product
from app.services.product_service import ProductService
from app.core.dependencies import get_current_user

router = APIRouter()

@router.post("/", response_model=ProductOut, dependencies=[Depends(get_current_user)])
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    return ProductService.create(db, payload)

@router.get("/", response_model=List[ProductOut])
def list_products(q: Optional[str] = Query(None), category_id: Optional[int] = None,
                  supplier_id: Optional[int] = None, min_stock: Optional[int] = None,
                  include_inactive: bool = Query(False),
                  limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    query = db.query(Product)
    if not include_inactive:
        query = query.filter(Product.is_active == True)
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if supplier_id:
        query = query.filter(Product.supplier_id == supplier_id)
    if min_stock is not None:
        query = query.filter(Product.stock >= min_stock)
    return query.offset(offset).limit(limit).all()

@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    if not p.is_active:
        raise HTTPException(status_code=404, detail="Product not found")
    return p

@router.put("/{product_id}", response_model=ProductOut, dependencies=[Depends(get_current_user)])
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        return ProductService.update(db, product, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{product_id}", dependencies=[Depends(get_current_user)])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    # Soft-delete: mark product as inactive
    product.is_active = False
    db.add(product)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to soft-delete product")
    return {"ok": True}

