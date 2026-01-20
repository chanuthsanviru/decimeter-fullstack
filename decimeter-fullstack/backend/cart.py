from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, CartItem, Product

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/items', methods=['GET'])
@jwt_required()
def get_cart():
    try:
        user_id = get_jwt_identity()
        
        cart_items = CartItem.query.filter_by(user_id=user_id).all()
        
        total_items = sum(item.quantity for item in cart_items)
        subtotal = sum(item.quantity * item.product.price for item in cart_items)
        
        return jsonify({
            'success': True,
            'items': [item.to_dict() for item in cart_items],
            'summary': {
                'total_items': total_items,
                'subtotal': subtotal,
                'shipping': 0 if subtotal > 100 else 10,
                'tax': round(subtotal * 0.08, 2),
                'total': round(subtotal + (0 if subtotal > 100 else 10) + (subtotal * 0.08), 2)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/items', methods=['POST'])
@jwt_required()
def add_to_cart():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if not data.get('product_id'):
            return jsonify({'success': False, 'error': 'Product ID is required'}), 400
        
        product_id = data['product_id']
        quantity = data.get('quantity', 1)
        size = data.get('size', 'M')
        color = data.get('color', 'Black')
        
        # Check if product exists
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'success': False, 'error': 'Product not found'}), 404
        
        # Check stock
        if product.stock < quantity:
            return jsonify({'success': False, 'error': 'Insufficient stock'}), 400
        
        # Check if item already in cart with same size and color
        existing_item = CartItem.query.filter_by(
            user_id=user_id,
            product_id=product_id,
            size=size,
            color=color
        ).first()
        
        if existing_item:
            # Update quantity
            existing_item.quantity += quantity
            if existing_item.quantity > product.stock:
                return jsonify({'success': False, 'error': 'Exceeds available stock'}), 400
            cart_item = existing_item
        else:
            # Add new item
            cart_item = CartItem(
                user_id=user_id,
                product_id=product_id,
                quantity=quantity,
                size=size,
                color=color
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        # Get updated cart count
        cart_items = CartItem.query.filter_by(user_id=user_id).all()
        total_items = sum(item.quantity for item in cart_items)
        
        return jsonify({
            'success': True,
            'message': f'{product.name} added to cart',
            'total_items': total_items,
            'item': cart_item.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/items/<item_id>', methods=['PUT'])
@jwt_required()
def update_cart_item(item_id):
    try:
        user_id = get_jwt_identity()
        
        cart_item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        
        if not cart_item:
            return jsonify({'success': False, 'error': 'Cart item not found'}), 404
        
        data = request.get_json()
        
        if 'quantity' in data:
            quantity = data['quantity']
            
            # Check stock
            if quantity > cart_item.product.stock:
                return jsonify({'success': False, 'error': 'Insufficient stock'}), 400
            
            if quantity <= 0:
                # Remove item if quantity is 0 or negative
                db.session.delete(cart_item)
                deleted = True
            else:
                cart_item.quantity = quantity
                deleted = False
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'item': None if deleted else cart_item.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/items/<item_id>', methods=['DELETE'])
@jwt_required()
def remove_cart_item(item_id):
    try:
        user_id = get_jwt_identity()
        
        cart_item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        
        if not cart_item:
            return jsonify({'success': False, 'error': 'Cart item not found'}), 404
        
        db.session.delete(cart_item)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Item removed from cart'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@cart_bp.route('/count', methods=['GET'])
@jwt_required()
def get_cart_count():
    try:
        user_id = get_jwt_identity()
        
        cart_items = CartItem.query.filter_by(user_id=user_id).all()
        total_items = sum(item.quantity for item in cart_items)
        
        return jsonify({
            'success': True,
            'count': total_items
        }), 200
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500