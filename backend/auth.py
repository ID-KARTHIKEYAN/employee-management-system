from flask import jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt_identity
from models import User, db
from datetime import datetime

def register_user(username, email, password, role='employee'):
    try:
        if User.query.filter_by(username=username).first():
            return {'error': 'Username already exists'}, 400
        
        if User.query.filter_by(email=email).first():
            return {'error': 'Email already registered'}, 400
        
        user = User(
            username=username,
            email=email,
            role=role,
            is_admin=(role == 'admin')
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        return {
            'message': 'User registered successfully',
            'user': user.to_dict(),
            'access_token': access_token,
            'refresh_token': refresh_token
        }, 201
        
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

def login_user(username, password):
    try:
        user = User.query.filter_by(username=username).first()
        
        if not user or not user.check_password(password):
            return {'error': 'Invalid username or password'}, 401
        
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        return {
            'message': 'Login successful',
            'user': user.to_dict(),
            'access_token': access_token,
            'refresh_token': refresh_token
        }, 200
        
    except Exception as e:
        return {'error': str(e)}, 500

def refresh_access_token():
    try:
        current_user_id = get_jwt_identity()
        access_token = create_access_token(identity=current_user_id)
        
        return {
            'access_token': access_token
        }, 200
        
    except Exception as e:
        return {'error': str(e)}, 500

def get_current_user():
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(int(current_user_id))
        
        if not user:
            return {'error': 'User not found'}, 404
        
        return user.to_dict(), 200
        
    except Exception as e:
        return {'error': str(e)}, 500