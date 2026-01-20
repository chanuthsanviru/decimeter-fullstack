from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import User, CartItem, Order, db

checkout_bp = Blueprint('checkout', __name__)

@checkout_bp.route('/checkout', methods=['POST'])
@jwt_required()
def checkout():
    """
    Checkout the current user's cart.
    Creates an Order and clears the cart.
    Expects:
    {
        "payment_method": "string",  # optional, placeholder
    }
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    cart_items = CartItem.query.filter_by(user_id=user_id).all()
    if not cart_items:
        return jsonify({'error': 'Cart is empty'}), 400

    # Calculate total
    total_price = sum([item.product.price * item.quantity for item in cart_items])

    # Create order
    new_order = Order(user_id=user_id, total=total_price)
    db.session.add(new_order)
    db.session.commit()

    # Add items to order_items table if exists, else keep simple
    for item in cart_items:
        new_order.items.append(item)  # if you have a relationship Order.items
        db.session.delete(item)       # remove from cart

    db.session.commit()

    return jsonify({
        'message': 'Order placed successfully',
        'order_id': new_order.id,
        'total': float(total_price)
    }), 200

# Register blueprint in app.py
# app.register_blueprint(checkout_bp, url_prefix='/api')
