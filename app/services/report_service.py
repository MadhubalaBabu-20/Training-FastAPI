from typing import List, Dict
from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.product import Product
from app.models.sale import Sale


def get_overview(db: Session) -> Dict:
    total_products = db.query(func.count(Product.id)).scalar() or 0
    total_sales = db.query(func.count(Sale.id)).scalar() or 0

    total_revenue = (
        db.query(func.coalesce(func.sum(Product.price * Sale.quantity), 0.0)).select_from(Sale).join(Product)
        .scalar() or 0.0
    )

    low_stock_count = db.query(func.count(Product.id)).filter(Product.stock <= 5).scalar() or 0

    return {
        "total_products": int(total_products),
        "total_sales": int(total_sales),
        "total_revenue": float(total_revenue),
        "low_stock_count": int(low_stock_count),
    }


def get_sales_timeseries(db: Session, start: datetime, end: datetime) -> List[Dict]:
    # Group by date (day). Uses SQL func.date which works across many DBs for day-level grouping.
    q = (
        db.query(
            func.date(Sale.created_at).label("date"),
            func.coalesce(func.sum(Product.price * Sale.quantity), 0.0).label("revenue"),
            func.coalesce(func.sum(Sale.quantity), 0).label("quantity"),
        )
        .join(Product, Product.id == Sale.product_id)
        .filter(Sale.created_at >= start, Sale.created_at <= end)
        .group_by(func.date(Sale.created_at))
        .order_by(func.date(Sale.created_at))
    )

    rows = q.all()
    results = []
    for r in rows:
        # r.date may be a date or string depending on DB; convert to isoformat
        d = r.date.isoformat() if hasattr(r.date, "isoformat") else str(r.date)
        results.append({"date": d, "revenue": float(r.revenue or 0.0), "quantity": int(r.quantity or 0)})
    return results


def get_top_products(db: Session, limit: int = 10) -> List[Dict]:
    q = (
        db.query(
            Product.id.label("product_id"),
            Product.name.label("name"),
            func.coalesce(func.sum(Product.price * Sale.quantity), 0.0).label("revenue"),
            func.coalesce(func.sum(Sale.quantity), 0).label("quantity"),
        )
        .join(Sale, Sale.product_id == Product.id)
        .group_by(Product.id)
        .order_by(func.coalesce(func.sum(Product.price * Sale.quantity), 0.0).desc())
        .limit(limit)
    )

    rows = q.all()
    return [
        {"product_id": r.product_id, "name": r.name, "revenue": float(r.revenue or 0.0), "quantity": int(r.quantity or 0)}
        for r in rows
    ]
