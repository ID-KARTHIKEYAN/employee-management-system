from functools import wraps
from flask import request, current_app, Response
from models import User
import time

class SecurityMiddleware:
    def __init__(self, app):
        self.app = app
        self.login_attempts = {}
        
        # Apply security headers to all responses
        @app.after_request
        def add_security_headers(response):
            for header, value in current_app.config['SECURITY_HEADERS'].items():
                response.headers[header] = value
            return response
        
        # Rate limiting for login attempts
        @app.before_request
        def check_login_attempts():
            if request.endpoint == 'auth.login':
                ip = request.remote_addr
                if ip in self.login_attempts:
                    attempts, first_attempt = self.login_attempts[ip]
                    
                    # Reset attempts if lockout time has passed
                    if time.time() - first_attempt >= current_app.config['LOGIN_LOCKOUT_TIME']:
                        self.login_attempts[ip] = (0, time.time())
                    elif attempts >= current_app.config['MAX_LOGIN_ATTEMPTS']:
                        return Response('Too many login attempts. Please try again later.', 429)
        
        # Clear old login attempts periodically
        def cleanup_login_attempts():
            current_time = time.time()
            self.login_attempts = {
                ip: (attempts, timestamp)
                for ip, (attempts, timestamp) in self.login_attempts.items()
                if current_time - timestamp < current_app.config['LOGIN_LOCKOUT_TIME']
            }
        
        # Run cleanup every hour
        if not app.debug:
            from apscheduler.schedulers.background import BackgroundScheduler
            scheduler = BackgroundScheduler()
            scheduler.add_job(cleanup_login_attempts, 'interval', hours=1)
            scheduler.start()
    
    def increment_login_attempts(self, ip):
        if ip in self.login_attempts:
            attempts, timestamp = self.login_attempts[ip]
            self.login_attempts[ip] = (attempts + 1, timestamp)
        else:
            self.login_attempts[ip] = (1, time.time())
    
    def reset_login_attempts(self, ip):
        if ip in self.login_attempts:
            del self.login_attempts[ip]
