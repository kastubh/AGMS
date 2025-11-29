from flask import Blueprint, request, jsonify
from app import db
from app.models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/register', methods=['POST'])
def register():
    """
    Register a new user (Farmer or Restaurant).
    Expects JSON: { "username": "...", "email": "...", "password": "...", "role": "..." }
    """
    data = request.get_json()
    
    # Basic Validation
    if not data or not data.get('username') or not data.get('password') or not data.get('role'):
        return jsonify({"msg": "Missing required fields"}), 400
        
    if data['role'] not in ['farmer', 'restaurant', 'admin']:
        return jsonify({"msg": "Invalid role"}), 400
        
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"msg": "Username already exists"}), 400
        
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"msg": "Email already exists"}), 400
        
    # Create User
    new_user = User(
        username=data['username'],
        email=data['email'],
        role=data['role'],
        location=data.get('location', ''),
        contact_info=data.get('contact_info', '')
    )
    new_user.set_password(data['password'])
    
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"msg": "User registered successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": f"Error registering user: {str(e)}"}), 500

@auth_bp.route('/api/login', methods=['POST'])
def login():
    """
    Login user and return JWT token.
    Expects JSON: { "email": "...", "password": "..." }
    """
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({"msg": "Missing email or password"}), 400
        
    user = User.query.filter_by(email=data['email']).first()
    
    if user and user.check_password(data['password']):
        # Create JWT token with identity (user_id) and additional claims (role)
        access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
        return jsonify({
            "access_token": access_token,
            "user": user.to_dict()
        }), 200
    else:
        return jsonify({"msg": "Invalid email or password"}), 401

@auth_bp.route('/api/me', methods=['GET'])
@jwt_required()
def me():
    """
    Get current user details.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if user:
        return jsonify(user.to_dict()), 200
    return jsonify({"msg": "User not found"}), 404
