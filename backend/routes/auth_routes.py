from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from auth import register_user, login_user, refresh_access_token, get_current_user
from utils import validate_password, sanitize_input
import re

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    username = sanitize_input(data.get('username', '').strip())
    email = sanitize_input(data.get('email', '').strip().lower())
    password = data.get('password', '')
    role = data.get('role', 'employee').strip()
    
    # Input validation
    if not username or not email or not password:
        return jsonify({'error': 'Username, email, and password are required'}), 400
    
    # Username validation
    if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
        return jsonify({'error': 'Username must be 3-20 characters long and contain only letters, numbers, and underscores'}), 400
    
    # Email validation
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return jsonify({'error': 'Invalid email address'}), 400
    
    # Password validation
    is_valid, error_message = validate_password(password)
    if not is_valid:
        return jsonify({'error': error_message}), 400
    
    # Role validation - prevent admin registration and validate HR key
    if role not in ['hr', 'employee']:
        return jsonify({'error': 'Invalid role. Only HR and Employee roles are allowed for registration'}), 400

    # Require HR registration key for HR role
    if role == 'hr':
        hr_key = data.get('hr_key')
        if not hr_key:
            return jsonify({'error': 'HR registration key is required for HR role'}), 400
        if hr_key != current_app.config['HR_REGISTRATION_KEY']:
            return jsonify({'error': 'Invalid HR registration key'}), 403
    
    result, status_code = register_user(username, email, password, role)
    return jsonify(result), status_code

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    result, status_code = login_user(username, password)
    return jsonify(result), status_code

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    result, status_code = refresh_access_token()
    return jsonify(result), status_code

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    result, status_code = get_current_user()
    return jsonify(result), status_code

@auth_bp.route('/verify', methods=['GET'])
@jwt_required()
def verify_token():
    return jsonify({'valid': True, 'user_id': get_jwt_identity()}), 200