import os
from datetime import timedelta

class Config:
    # Base configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    ENV = os.environ.get('FLASK_ENV', 'development')
    
    # Security configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)  # Shorter token expiration
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)  # Shorter refresh token
    
    # JWT Security Settings
    JWT_COOKIE_SECURE = ENV == 'production'  # Require HTTPS in production
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_CSRF_CHECK_FORM = True
    
    # Security Headers
    SECURITY_HEADERS = {
        'X-Frame-Options': 'SAMEORIGIN',
        'X-XSS-Protection': '1; mode=block',
        'X-Content-Type-Options': 'nosniff',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'Content-Security-Policy': "default-src 'self'"
    }
    
    # Password Reset Settings
    PASSWORD_RESET_TIMEOUT = 3600  # 1 hour
    
    # HR Registration Settings
    HR_REGISTRATION_KEY = os.environ.get('HR_REGISTRATION_KEY') or 'HR-secure-key-2025'  # Change this in production!
    MAX_LOGIN_ATTEMPTS = 5
    LOGIN_LOCKOUT_TIME = 300  # 5 minutes
    
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///employees.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File upload configuration
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
    
    # OCR configuration
    TESSERACT_CMD = (
        r'C:\Program Files\Tesseract-OCR\tesseract.exe' if os.path.exists(r'C:\Program Files\Tesseract-OCR\tesseract.exe')
        else r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe' if os.path.exists(r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe')
        else '/usr/bin/tesseract' if os.path.exists('/usr/bin/tesseract')
        else None
    )