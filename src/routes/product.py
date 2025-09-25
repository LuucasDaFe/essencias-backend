from flask import Blueprint, request, jsonify
from src.models.product import db, Product, ProductImage
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
import uuid

product_bp = Blueprint('product', __name__)

def admin_required():
    """Decorator para verificar se o usuário é admin"""
    claims = get_jwt()
    if claims.get('role') != 'ADMIN':
        return jsonify({'message': 'Admin access required'}), 403
    return None

@product_bp.route('/products', methods=['POST'])
@jwt_required()
def create_product():
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('price'):
        return jsonify({'message': 'Name and price are required'}), 400
    
    try:
        product = Product(
            name=data['name'],
            description=data.get('description', ''),
            price=float(data['price']),
            stock=int(data.get('stock', 0))
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify(product.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating product: {str(e)}'}), 500

@product_bp.route('/products', methods=['GET'])
def get_products():
    try:
        products = Product.query.all()
        return jsonify([product.to_dict() for product in products]), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching products: {str(e)}'}), 500

@product_bp.route('/products/<product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        return jsonify(product.to_dict()), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching product: {str(e)}'}), 500

@product_bp.route('/products/<product_id>', methods=['PUT'])
@jwt_required()
def update_product(product_id):
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            product.name = data['name']
        if 'description' in data:
            product.description = data['description']
        if 'price' in data:
            product.price = float(data['price'])
        if 'stock' in data:
            product.stock = int(data['stock'])
        
        db.session.commit()
        
        return jsonify(product.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error updating product: {str(e)}'}), 500

@product_bp.route('/products/<product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({'message': 'Product deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error deleting product: {str(e)}'}), 500

@product_bp.route('/products/<product_id>/images', methods=['POST'])
@jwt_required()
def add_product_image(product_id):
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    try:
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        data = request.get_json()
        if not data or not data.get('image_url'):
            return jsonify({'message': 'Image URL is required'}), 400
        
        # Determinar a ordem da imagem
        max_order = db.session.query(db.func.max(ProductImage.order)).filter_by(product_id=product_id).scalar() or 0
        
        image = ProductImage(
            product_id=product_id,
            image_url=data['image_url'],
            order=max_order + 1
        )
        
        db.session.add(image)
        db.session.commit()
        
        return jsonify(image.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error adding image: {str(e)}'}), 500

@product_bp.route('/products/<product_id>/images/<image_id>', methods=['DELETE'])
@jwt_required()
def delete_product_image(product_id, image_id):
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    try:
        image = ProductImage.query.filter_by(id=image_id, product_id=product_id).first()
        if not image:
            return jsonify({'message': 'Image not found'}), 404
        
        db.session.delete(image)
        db.session.commit()
        
        return jsonify({'message': 'Image deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error deleting image: {str(e)}'}), 500

