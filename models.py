
from app import db


class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(
        db.String(100), unique=True, nullable=False
    )


class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)
    product_name = db.Column(db.String(150), nullable=False)
    brand = db.Column(db.String(100))
    price = db.Column(db.Numeric(10, 2), nullable=False)

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.category_id")
    )

    image_url = db.Column(db.Text)
    description = db.Column(db.Text)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "product_name": self.product_name,
            "brand": self.brand,
            "price": float(self.price),
            "category_id": self.category_id,
            "image_url": self.image_url,
            "description": self.description,
            "created_at": (
                self.created_at.isoformat()
                if self.created_at else None
            )
        }
