from app.db.session import Base, engine, SessionLocal
from app.models.user import User
from app.core.security import get_password_hash
from app.models.category import Category
from app.models.supplier import Supplier

def startup_tasks():
    print("Initializing system...")

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # Auto-create admin user
    if not db.query(User).filter_by(username="admin").first():
        admin = User(
            username="admin",
            hashed_password=get_password_hash("admin123")
        )
        db.add(admin)
        db.commit()
        print("Admin created (admin/admin123)")

    # Categories
    if db.query(Category).count() == 0:
        db.add_all([
            Category(name="Electronics"),
            Category(name="Food"),
            Category(name="Medicine"),
        ])
        db.commit()

    # Suppliers
    if db.query(Supplier).count() == 0:
        db.add_all([
            Supplier(name="Supplier A", contact="a@example.com"),
            Supplier(name="Supplier B", contact="b@example.com"),
        ])
        db.commit()

    db.close()
    print("System ready!")
