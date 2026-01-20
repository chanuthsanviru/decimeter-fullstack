from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)

# Configure app
env = os.environ.get('FLASK_ENV', 'production')
if env == 'development':
    app.config.from_object('config.DevelopmentConfig')
else:
    app.config.from_object('config.ProductionConfig')

# Initialize extensions
from models import db
db.init_app(app)

# Initialize Flask-Migrate
migrate = Migrate(app, db)

# Initialize JWT
jwt = JWTManager(app)

# Configure CORS
from flask_cors import CORS
CORS(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)

# Import blueprints
from auth import auth_bp
from cart import cart_bp
from checkout import checkout_bp
from products import products_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(cart_bp, url_prefix='/api/cart')
app.register_blueprint(checkout_bp, url_prefix='/api/checkout')
app.register_blueprint(products_bp, url_prefix='/api/products')

# Create tables automatically in development
@app.before_first_request
def create_tables():
    if app.config['DEBUG']:
        db.create_all()

# Health check endpoint
@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'decimeter-backend',
        'environment': env,
        'database_connected': bool(db.engine)
    }), 200

# Seed products endpoint (run once after deployment)
@app.route('/api/seed-products', methods=['POST'])
def seed_products():
    from models import Product
    import json
    
    products_data = [
        {"id": 1, "name": "Decimeter T", "description": "Premium cotton t-shirt", "price": 10.0, "category": "t-shirts", "image_url": "images/shirt1.jpg", "stock": 50},
        {"id": 2, "name": "Decimeter T2", "description": "Alternative design t-shirt", "price": 10.0, "category": "t-shirts", "image_url": "images/shirt2.jpg", "stock": 50},
        {"id": 3, "name": "Cargo Pants", "description": "Utility cargo pants", "price": 45.0, "category": "pants", "image_url": "images/cargo.jpg", "stock": 30},
        {"id": 4, "name": "Black Hoodie", "description": "Heavyweight cotton hoodie", "price": 65.0, "category": "hoodies", "image_url": "images/hoodie.jpg", "stock": 25},
        {"id": 5, "name": "Red Jacket", "description": "Premium red jacket", "price": 89.0, "category": "jackets", "image_url": "images/jacket.jpg", "stock": 20},
        {"id": 6, "name": "Street Pants", "description": "Street style pants", "price": 55.0, "category": "pants", "image_url": "images/pants.jpg", "stock": 30},
        {"id": 7, "name": "White Tee", "description": "Basic white t-shirt", "price": 12.0, "category": "t-shirts", "image_url": "images/tee.jpg", "stock": 40},
        {"id": 8, "name": "Winter Hoodie", "description": "Winter collection hoodie", "price": 75.0, "category": "hoodies", "image_url": "images/hoodie2.jpg", "stock": 20},
        {"id": 101, "name": "Shadow Collection", "description": "Limited edition shadow collection", "price": 89.0, "category": "drops", "image_url": "images/shadow-drop.jpg", "stock": 10},
        {"id": 102, "name": "Liquid Hoodie", "description": "Holographic reflective hoodie", "price": 120.0, "category": "drops", "image_url": "images/liquid-hoodie.jpg", "stock": 15},
        {"id": 103, "name": "Quantum Cargos", "description": "Techwear cargo pants", "price": 95.0, "category": "drops", "image_url": "images/quantum-cargos.jpg", "stock": 12}
    ]
    
    try:
        count = 0
        for product_data in products_data:
            # Use merge to handle existing records
            product = Product(
                id=product_data['id'],
                name=product_data['name'],
                description=product_data['description'],
                price=product_data['price'],
                category=product_data['category'],
                image_url=product_data['image_url'],
                stock=product_data['stock']
            )
            db.session.merge(product)
            count += 1
        
        db.session.commit()
        return jsonify({
            'success': True,
            'message': f'{count} products seeded successfully',
            'count': count
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    with app.app_context():
        # Create tables if they don't exist (for production without migrations)
        db.create_all()
    app.run(host='0.0.0.0', port=port, debug=(env == 'development'))