from flask import Blueprint, request, jsonify, session
from src.models.cart import db, Cart, CartItem
from src.models.product import Product
from flask_jwt_extended import jwt_required, get_jwt_identity
import uuid

cart_bp = Blueprint('cart', __name__)

def get_or_create_cart(user_id=None):
    """Obtém ou cria um carrinho para o usuário"""
    if user_id:
        cart = Cart.query.filter_by(user_id=user_id).first()
    else:
        # Para usuários não logados, usar sessão
        cart_id = session.get('cart_id')
        cart = Cart.query.get(cart_id) if cart_id else None
    
    if not cart:
        cart = Cart(user_id=user_id)
        db.session.add(cart)
        db.session.commit()
        
        if not user_id:
            session['cart_id'] = cart.id
    
    return cart

@cart_bp.route('/cart', methods=['GET'])
def get_cart():
    try:
        user_id = None
        try:
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
        except:
            pass
        
        cart = get_or_create_cart(user_id)
        return jsonify(cart.to_dict()), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching cart: {str(e)}'}), 500

@cart_bp.route('/cart/items', methods=['POST'])
def add_to_cart():
    try:
        data = request.get_json()
        
        if not data or not data.get('product_id') or not data.get('quantity'):
            return jsonify({'message': 'Product ID and quantity are required'}), 400
        
        product_id = data['product_id']
        quantity = int(data['quantity'])
        
        if quantity <= 0:
            return jsonify({'message': 'Quantity must be greater than 0'}), 400
        
        # Verificar se o produto existe
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        # Verificar estoque
        if product.stock < quantity:
            return jsonify({'message': 'Insufficient stock'}), 400
        
        user_id = None
        try:
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
        except:
            pass
        
        cart = get_or_create_cart(user_id)
        
        # Verificar se o item já existe no carrinho
        existing_item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
        
        if existing_item:
            # Atualizar quantidade
            new_quantity = existing_item.quantity + quantity
            if product.stock < new_quantity:
                return jsonify({'message': 'Insufficient stock for total quantity'}), 400
            
            existing_item.quantity = new_quantity
        else:
            # Adicionar novo item
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                quantity=quantity,
                price_at_purchase=product.price
            )
            db.session.add(cart_item)
        
        db.session.commit()
        
        return jsonify(cart.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error adding to cart: {str(e)}'}), 500

@cart_bp.route('/cart/items/<item_id>', methods=['PUT'])
def update_cart_item(item_id):
    try:
        data = request.get_json()
        
        if not data or 'quantity' not in data:
            return jsonify({'message': 'Quantity is required'}), 400
        
        quantity = int(data['quantity'])
        
        if quantity <= 0:
            return jsonify({'message': 'Quantity must be greater than 0'}), 400
        
        cart_item = CartItem.query.get(item_id)
        if not cart_item:
            return jsonify({'message': 'Cart item not found'}), 404
        
        # Verificar estoque
        if cart_item.product.stock < quantity:
            return jsonify({'message': 'Insufficient stock'}), 400
        
        cart_item.quantity = quantity
        db.session.commit()
        
        return jsonify(cart_item.cart.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error updating cart item: {str(e)}'}), 500

@cart_bp.route('/cart/items/<item_id>', methods=['DELETE'])
def remove_from_cart(item_id):
    try:
        cart_item = CartItem.query.get(item_id)
        if not cart_item:
            return jsonify({'message': 'Cart item not found'}), 404
        
        cart = cart_item.cart
        db.session.delete(cart_item)
        db.session.commit()
        
        return jsonify(cart.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error removing from cart: {str(e)}'}), 500

