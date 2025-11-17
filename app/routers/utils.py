from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

from app.db.session import get_db
from app.models.product import Product
from app.models.sale import Sale
from app.models.category import Category
from app.models.supplier import Supplier

router = APIRouter()


@router.post("/seed_sample_data")
def seed_sample_data(days: int = 30, products_count: int = 5, sales_count: int = 200, db: Session = Depends(get_db)):
    """Create sample products and sales for the last `days` days.
    Returns a short summary of created records.
    """
    created_products = 0
    created_sales = 0

    # Ensure there is at least one category and supplier
    category = db.query(Category).first()
    if not category:
        category = Category(name="Sample Category")
        db.add(category)
        db.commit()
        db.refresh(category)

    supplier = db.query(Supplier).first()
    if not supplier:
        supplier = Supplier(name="Sample Supplier", contact="supplier@example.com")
        db.add(supplier)
        db.commit()
        db.refresh(supplier)

    existing_products = db.query(Product).count()
    # Create products up to products_count
    products = db.query(Product).all()
    if existing_products < products_count:
        for i in range(existing_products + 1, products_count + 1):
            p = Product(
                name=f"Sample Product {i}",
                sku=f"SP{i:03}",
                description="Auto-generated sample product",
                price=round(random.uniform(10.0, 200.0), 2),
                stock=random.randint(50, 200),
                category_id=category.id,
                supplier_id=supplier.id,
            )
            db.add(p)
            db.commit()
            db.refresh(p)
            products.append(p)
            created_products += 1

    if not products:
        # ensure we have at least one product
        p = Product(name="Sample Product 1", sku="SP001", description="Auto", price=9.99, stock=100, category_id=category.id, supplier_id=supplier.id)
        db.add(p)
        db.commit()
        db.refresh(p)
        products = [p]
        created_products += 1

    # Generate sales_count sales over the last `days` days
    end = datetime.utcnow()
    start = end - timedelta(days=days)

    for _ in range(sales_count):
        rand_seconds = random.randint(0, int((end - start).total_seconds()))
        sold_at = start + timedelta(seconds=rand_seconds)
        product = random.choice(products)
        quantity = random.randint(1, 5)
        sale = Sale(product_id=product.id, quantity=quantity, sold_to=f"Customer {random.randint(1,100)}", created_at=sold_at)
        db.add(sale)
        created_sales += 1

    db.commit()

    return {"products_created": created_products, "sales_created": created_sales, "total_products": len(products)}
