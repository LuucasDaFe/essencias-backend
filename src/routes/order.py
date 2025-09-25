from flask import Blueprint, request, jsonify
from src.models.order import db, Order, OrderItem
from src.models.cart import Cart, CartItem
from src.models.user import User
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
import urllib.parse

order_bp = Blueprint('order', __name__)

def admin_required():
    """Decorator para verificar se o usuário é admin"""
    claims = get_jwt()
    if claims.get('role') != 'ADMIN':
        return jsonify({'message': 'Admin access required'}), 403
    return None

def generate_whatsapp_message(order):
    """Gera a mensagem do WhatsApp para o pedido"""
    user = User.query.get(order.user_id)
    
    message_lines = [
        f"🛍️ *Novo Pedido - #{order.id[:8]}*",
        f"👤 Cliente: {user.username if user else 'N/A'}",
        f"📧 Email: {user.email if user else 'N/A'}",
        f"📅 Data: {order.created_at.strftime('%d/%m/%Y %H:%M')}",
        "",
        "🛒 *Produtos:*"
    ]
    
    for item in order.items:
        product_name = item.product.name if item.product else 'Produto não encontrado'
        message_lines.append(f"• {product_name}")
        message_lines.append(f"  Qtd: {item.quantity} | Preço: R$ {item.price_at_purchase:.2f}")
    
    message_lines.extend([
        "",
        f"💰 *Total: R$ {order.total_amount:.2f}*",
        "",
        "📱 Entre em contato para confirmar o pedido!"
    ])
    
    return "\n".join(message_lines)

@order_bp.route('/orders', methods=['POST'])
@jwt_required()
def create_order():
    try:
        user_id = get_jwt_identity()
        
        # Buscar o carrinho do usuário
        cart = Cart.query.filter_by(user_id=user_id).first()
        if not cart or not cart.items:
            return jsonify({'message': 'Cart is empty'}), 400
        
        # Calcular total
        total_amount = sum(item.quantity * item.price_at_purchase for item in cart.items)
        
        # Criar pedido
        order = Order(
            user_id=user_id,
            total_amount=total_amount,
            status='PENDING'
        )
        
        db.session.add(order)
        db.session.flush()  # Para obter o ID do pedido
        
        # Criar itens do pedido
        for cart_item in cart.items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=cart_item.product_id,
                quantity=cart_item.quantity,
                price_at_purchase=cart_item.price_at_purchase
            )
            db.session.add(order_item)
        
        # Limpar carrinho
        for cart_item in cart.items:
            db.session.delete(cart_item)
        
        db.session.commit()
        
        return jsonify(order.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating order: {str(e)}'}), 500

@order_bp.route('/orders', methods=['GET'])
@jwt_required()
def get_orders():
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        
        if claims.get('role') == 'ADMIN':
            # Admin pode ver todos os pedidos
            orders = Order.query.all()
        else:
            # Usuário comum só vê seus próprios pedidos
            orders = Order.query.filter_by(user_id=user_id).all()
        
        return jsonify([order.to_dict() for order in orders]), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching orders: {str(e)}'}), 500

@order_bp.route('/orders/<order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'message': 'Order not found'}), 404
        
        # Verificar se o usuário pode ver este pedido
        if claims.get('role') != 'ADMIN' and order.user_id != user_id:
            return jsonify({'message': 'Access denied'}), 403
        
        return jsonify(order.to_dict()), 200
    except Exception as e:
        return jsonify({'message': f'Error fetching order: {str(e)}'}), 500

@order_bp.route('/orders/<order_id>/send-whatsapp', methods=['POST'])
@jwt_required()
def send_whatsapp_message(order_id):
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        
        order = Order.query.get(order_id)
        if not order:
            return jsonify({'message': 'Order not found'}), 404
        
        # Verificar se o usuário pode enviar mensagem para este pedido
        if claims.get('role') != 'ADMIN' and order.user_id != user_id:
            return jsonify({'message': 'Access denied'}), 403
        
        # Gerar mensagem do WhatsApp
        message = generate_whatsapp_message(order)
        
        # Codificar mensagem para URL
        encoded_message = urllib.parse.quote(message)
        
        # Gerar link do WhatsApp (você pode configurar um número específico)
        whatsapp_number = "5511999999999"  # Substitua pelo número real
        whatsapp_url = f"https://wa.me/{whatsapp_number}?text={encoded_message}"
        
        # Marcar como enviado
        order.whatsapp_message_sent = True
        db.session.commit()
        
        return jsonify({
            'message': 'WhatsApp message generated successfully',
            'whatsapp_url': whatsapp_url,
            'message_text': message
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error generating WhatsApp message: {str(e)}'}), 500

