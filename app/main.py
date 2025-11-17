from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from app.db.session import Base, engine
from app.routers import products, sales, categories, suppliers, auth  # add auth router if created
from app.routers import reports, utils
from app.utils.startup import startup_tasks  # if you auto-seed

app = FastAPI(title="Inventory API")

@app.on_event("startup")
def on_startup():
    startup_tasks()  # optional: creates tables & seed data

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(categories.router, prefix="/categories", tags=["categories"])
app.include_router(suppliers.router, prefix="/suppliers", tags=["suppliers"])
app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(sales.router, prefix="/sales", tags=["sales"])
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/dashboard")
def dashboard_redirect():
    return RedirectResponse(url="/static/dashboard.html")

app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(utils.router, prefix="/utils", tags=["utils"])
