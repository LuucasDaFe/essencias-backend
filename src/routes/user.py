from flask import Blueprint, jsonify, request
from src.models.user import User, db
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt, create_access_token

user_bp = Blueprint('user', __name__)

def admin_required():
    """Decorator para verificar se o usuário é admin"""
    claims = get_jwt()
    if claims.get('role') != 'ADMIN':
        return jsonify({'message': 'Admin access required'}), 403
    return None

@user_bp.route('/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Username, email and password are required'}), 400
        
        # Verificar se o usuário já existe
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'message': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email already exists'}), 400
        
        user = User(
            username=data['username'], 
            email=data['email'],
            role=data.get('role', 'CUSTOMER')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify(user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating user: {str(e)}'}), 500

@user_bp.route('/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'message': 'Username and password are required'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'message': 'Invalid credentials'}), 401
        
        # Criar token JWT com informações do usuário
        additional_claims = {'role': user.role}
        access_token = create_access_token(identity=user.id, additional_claims=additional_claims)
        
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'message': f'Error during login: {str(e)}'}), 500

@user_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@user_bp.route('/users', methods=['POST'])
@jwt_required()
def create_user():
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Username, email and password are required'}), 400
        
        # Verificar se o usuário já existe
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'message': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email already exists'}), 400
        
        user = User(
            username=data['username'], 
            email=data['email'],
            role=data.get('role', 'CUSTOMER')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify(user.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error creating user: {str(e)}'}), 500

@user_bp.route('/users/<user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Admin pode ver qualquer usuário, usuário comum só pode ver a si mesmo
        if claims.get('role') != 'ADMIN' and current_user_id != user_id:
            return jsonify({'message': 'Access denied'}), 403
        
        user = db.session.get(User, user_id) 
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        return jsonify(user.to_dict())
    except Exception as e:
        return jsonify({'message': f'Error fetching user: {str(e)}'}), 500

@user_bp.route('/users/<user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        
        # Admin pode editar qualquer usuário, usuário comum só pode editar a si mesmo
        if claims.get('role') != 'ADMIN' and current_user_id != user_id:
            return jsonify({'message': 'Access denied'}), 403
        
        user = db.session.get(User, user_id) 
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        data = request.get_json()
        
        if 'username' in data:
            # Verificar se o novo username já existe
            existing_user = User.query.filter_by(username=data['username']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'message': 'Username already exists'}), 400
            user.username = data['username']
        
        if 'email' in data:
            # Verificar se o novo email já existe
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'message': 'Email already exists'}), 400
            user.email = data['email']
        
        if 'password' in data:
            user.set_password(data['password'])
        
        # Apenas admin pode alterar role
        if 'role' in data and claims.get('role') == 'ADMIN':
            user.role = data['role']
        
        db.session.commit()
        return jsonify(user.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error updating user: {str(e)}'}), 500

@user_bp.route('/users/<user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    admin_check = admin_required()
    if admin_check:
        return admin_check
    
    try:
        user = db.session.get(User, user_id) 
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'Error deleting user: {str(e)}'}), 500
