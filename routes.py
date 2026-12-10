
from flask import Blueprint, request, jsonify
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from app import db
from app.models.models import Product, Category

products_bp = Blueprint("products", __name__)



@products_bp.route("/health", methods=["GET"])
def health():
    try:
        db.session.execute(select(1))
        return jsonify({
            "status": "success",
            "message": "Flask connected to PostgreSQL"
        }), 200

    except SQLAlchemyError as e:
        db.session.rollback()
        print("DATABASE ERROR:", repr(e.orig))
        return jsonify({
            "status": "error",
            "message": str(e.orig)
        }), 500


@products_bp.route("/products", methods=["GET"])
def get_products():
    products = db.session.execute(
        select(Product).order_by(Product.product_id)
    ).scalars().all()

    return jsonify([p.to_dict() for p in products]), 200


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(product.to_dict()), 200


@products_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON body required"}), 400

    name = data.get("product_name")
    price = data.get("price")
    category_id = data.get("category_id")

    if not name or price is None or category_id is None:
        return jsonify({
            "error": "product_name, price and category_id are required"
        }), 400

    try:
        price = float(price)
        if price < 0:
            return jsonify({"error": "Price cannot be negative"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "Price must be a number"}), 400

    category = db.session.get(Category, category_id)
    if not category:
        return jsonify({"error": "Category not found"}), 400

    product = Product(
        product_name=name,
        brand=data.get("brand"),
        price=price,
        category_id=category_id,
        image_url=data.get("image_url"),
        description=data.get("description")
    )

    try:
        db.session.add(product)
        db.session.commit()
        return jsonify(product.to_dict()), 201
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not create product"}), 500


@products_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    if "product_name" in data:
        if not data["product_name"]:
            return jsonify({"error": "Product name cannot be empty"}), 400
        product.product_name = data["product_name"]

    if "brand" in data:
        product.brand = data["brand"]

    if "price" in data:
        try:
            new_price = float(data["price"])
            if new_price < 0:
                raise ValueError
            product.price = new_price
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid price"}), 400

    if "category_id" in data:
        category = db.session.get(Category, data["category_id"])
        if not category:
            return jsonify({"error": "Category not found"}), 400
        product.category_id = data["category_id"]

    if "image_url" in data:
        product.image_url = data["image_url"]

    if "description" in data:
        product.description = data["description"]

    try:
        db.session.commit()
        return jsonify(product.to_dict()), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not update product"}), 500


@products_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    product = db.session.get(Product, product_id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    try:
        db.session.delete(product)
        db.session.commit()
        return jsonify({
            "message": "Product deleted successfully"
        }), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Could not delete product"}), 500
