from flask import Blueprint, jsonify
from backend.models import Product
from backend.app import db

products_bp = Blueprint('products', __name__)

@products_bp.route('/products', methods=['GET'])
def get_products():
    """
    Returns a list of all products.
    Each product includes: id, name, price, description, image_url
    """
    products = Product.query.all()
    product_list = [
        {
            'id': p.id,
            'name': p.name,
            'price': float(p.price),
            'description': p.description,
            'image_url': p.image_url
        } for p in products
    ]
    return jsonify({'products': product_list}), 200

@products_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """
    Returns details of a single product
    """
    product = Product.query.get_or_404(product_id)
    return jsonify({
        'id': product.id,
        'name': product.name,
        'price': float(product.price),
        'description': product.description,
        'image_url': product.image_url
    }), 200

# Register blueprint in app.py
# app.register_blueprint(products_bp, url_prefix='/api')
