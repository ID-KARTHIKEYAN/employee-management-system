import re
from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from models import User

def validate_password(password):
    """
    Validate password complexity requirements.
    Returns (bool, str) tuple: (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r"\d", password):
        return False, "Password must contain at least one number"
    
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character"
    
    return True, ""

def role_required(allowed_roles):
    """
    Decorator to check if the user has one of the allowed roles
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)
            
            if not user:
                return jsonify({"error": "User not found"}), 404
                
            if user.role not in allowed_roles:
                return jsonify({"error": "Access denied"}), 403
                
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def sanitize_input(text):
    """
    Basic input sanitization
    """
    if not text:
        return text
        
    # Remove any HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Convert special characters to HTML entities
    text = text.replace('&', '&amp;')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    text = text.replace('"', '&quot;')
    text = text.replace("'", '&#x27;')
    
    return text
