from flask import Blueprint, request, jsonify
from src.models.order import Order, OrderItem
from src.models.user import User
from flask_jwt_extended import jwt_required, get_jwt_identity
from src import db

order_bp = Blueprint('order', __name__)

@order_bp.route('/orders', methods=['POST'])
@jwt_required()
def create_order():
    current_user = get_jwt_identity()
    user = User.query.get(current_user)

    if not user:
        return jsonify({"msg": "User not found"}), 404

    data = request.get_json()
    order = Order(user_id=user.id)

    for item in data.get('items', []):
        order_item = OrderItem(product_id=item['product_id'], quantity=item['quantity'])
        order.items.append(order_item)

    db.session.add(order)
    db.session.commit()

    return jsonify({"msg": "Order created", "order_id": order.id}), 201

@order_bp.route('/orders/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    current_user = get_jwt_identity()
    order = Order.query.filter_by(id=order_id, user_id=current_user).first()

    if not order:
        return jsonify({"msg": "Order not found"}), 404

    return jsonify({
        "id": order.id,
        "items": [{"product_id": item.product_id, "quantity": item.quantity} for item in order.items],
        "status": order.status
    }), 200

@order_bp.route('/orders', methods=['GET'])
@jwt_required()
def get_orders():
    current_user = get_jwt_identity()
    orders = Order.query.filter_by(user_id=current_user).all()

    return jsonify([{
        "id": order.id,
        "status": order.status,
        "items": [{"product_id": item.product_id, "quantity": item.quantity} for item in order.items]
    } for order in orders]), 200