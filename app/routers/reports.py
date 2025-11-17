from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from datetime import datetime
import io

from app.db.session import get_db
from app.services.report_service import get_overview, get_sales_timeseries, get_top_products

router = APIRouter()


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    return get_overview(db)


@router.get("/sales_timeseries")
def sales_timeseries(start: str = Query(...), end: str = Query(...), db: Session = Depends(get_db)):
    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD or ISO format")
    return get_sales_timeseries(db, start_dt, end_dt)


@router.get("/sales_timeseries/chart")
def sales_timeseries_chart(start: str = Query(...), end: str = Query(...), db: Session = Depends(get_db)):
    """Return a PNG image of the sales timeseries (server-side chart)."""
    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD or ISO format")

    data = get_sales_timeseries(db, start_dt, end_dt)

    # create matplotlib chart
    try:
        import matplotlib.pyplot as plt
    except Exception:
        raise HTTPException(status_code=500, detail="matplotlib is required to generate charts on server")

    labels = [d["date"] for d in data]
    revenues = [d["revenue"] for d in data]

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.plot(labels, revenues, marker="o", linestyle="-", color="tab:blue")
    ax.set_title("Revenue over time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return Response(content=buf.getvalue(), media_type="image/png")


@router.get("/top_products")
def top_products(limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db)):
    return get_top_products(db, limit)
