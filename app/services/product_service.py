from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.sale import Sale
from app.models.category import Category
from app.models.supplier import Supplier
from sqlalchemy.exc import IntegrityError

class ProductService:
    @staticmethod
    def create(db: Session, payload):
        data = payload.dict()

        # Basic validation
        if "price" in data and data["price"] is not None and data["price"] < 0:
            raise ValueError("price must be non-negative")
        if "stock" in data and data["stock"] is not None and data["stock"] < 0:
            raise ValueError("stock must be non-negative")

        # Check sku uniqueness if provided
        if data.get("sku"):
            if db.query(Product).filter(Product.sku == data["sku"]).first():
                raise ValueError("sku already exists")

        product = Product(**data)
        db.add(product)
        try:
            db.commit()
        except IntegrityError as e:
            db.rollback()
            # detect common unique constraint failures
            msg = str(e)
            if "products_sku_key" in msg or "unique constraint" in msg.lower():
                raise ValueError("sku already exists")
            raise ValueError("database integrity error")
        db.refresh(product)
        return product

    @staticmethod
    def update(db: Session, product: Product, payload):
        data = payload.dict(exclude_unset=True)

        # Validate foreign keys if provided
        if "category_id" in data:
            if data["category_id"] is not None:
                if not db.query(Category).filter(Category.id == data["category_id"]).first():
                    raise ValueError("category_id does not exist")
        if "supplier_id" in data:
            if data["supplier_id"] is not None:
                if not db.query(Supplier).filter(Supplier.id == data["supplier_id"]).first():
                    raise ValueError("supplier_id does not exist")
        # Validate SKU uniqueness if provided
        if "sku" in data:
            sku_val = data["sku"]
            if sku_val is not None:
                other = db.query(Product).filter(Product.sku == sku_val, Product.id != product.id).first()
                if other:
                    raise ValueError("sku already exists")

        for k, v in data.items():
            setattr(product, k, v)

        db.add(product)
        try:
            db.commit()
        except IntegrityError as e:
            db.rollback()
            msg = str(e)
            if "products_sku_key" in msg or "unique constraint" in msg.lower():
                raise ValueError("sku already exists")
            raise ValueError("database integrity error")
        db.refresh(product)
        return product

    @staticmethod
    def record_sale(db: Session, product_id: int, qty: int, sold_to: str | None = None):
        # SELECT ... FOR UPDATE style
        product = db.query(Product).filter(Product.id == product_id).with_for_update().first()
        if not product:
            raise ValueError("Product not found")
        if product.stock < qty:
            raise ValueError("Insufficient stock")
        product.stock -= qty
        sale = Sale(product_id=product_id, quantity=qty, sold_to=sold_to)
        db.add(sale)
        db.add(product)
        db.commit()
        db.refresh(sale)
        return sale
