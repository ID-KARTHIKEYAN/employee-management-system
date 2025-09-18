from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    jwt = JWTManager(app)
    
    # Configure CORS with more secure settings
    CORS(app, 
         origins=['http://localhost:8000', 'http://127.0.0.1:8000', 'http://localhost:3000'],
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization'],
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
    
    # Initialize security middleware
    from middleware import SecurityMiddleware
    SecurityMiddleware(app)
    
    # Import and register blueprints
    from routes.auth_routes import auth_bp
    from routes.employee_routes import employee_bp
    from routes.ocr_routes import ocr_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(employee_bp, url_prefix='/api/employees')
    app.register_blueprint(ocr_bp, url_prefix='/api/ocr')
    
    # Create tables
    with app.app_context():
        db.create_all()
        
        # Create default admin user only in development environment
        from models import User
        if app.config.get('ENV') == 'development':
            admin = User.query.filter_by(username='admin').first()
            if not admin:
                # Get admin credentials from environment variables or use defaults only in development
                admin_username = os.environ.get('ADMIN_USERNAME', 'admin')
                admin_password = os.environ.get('ADMIN_PASSWORD', 'admin123')
                admin_email = os.environ.get('ADMIN_EMAIL', 'admin@example.com')
                
                admin = User(
                    username=admin_username,
                    email=admin_email,
                    role='admin',
                    is_admin=True
                )
                admin.set_password(admin_password)
                db.session.add(admin)
                db.session.commit()
                print("Development admin user created. Please change credentials in production.")
    
    # Root endpoint
    @app.route('/')
    def index():
        return jsonify({
            'message': 'Employee Management API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'employees': '/api/employees',
                'ocr': '/api/ocr'
            }
        })
    
    # Health check endpoint
    @app.route('/health')
    def health():
        return jsonify({'status': 'healthy'}), 200
    
    # JWT error handlers
    @jwt.invalid_token_loader
    def invalid_token_callback(error_string):
        return jsonify({'error': 'Invalid token', 'message': error_string}), 422
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401
    
    @jwt.unauthorized_loader
    def unauthorized_callback(error_string):
        return jsonify({'error': 'Authorization header is expected', 'message': error_string}), 401
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    
    # Create upload folder if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    app.run(debug=True, host='0.0.0.0', port=5001)