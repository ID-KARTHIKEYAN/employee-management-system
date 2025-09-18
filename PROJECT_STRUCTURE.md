# 📁 Project Structure & Architecture

## 🏗 System Architecture

```
┌─────────────────┐    HTTP/REST API    ┌─────────────────┐
│   Django        │◄──────────────────►│   Flask         │
│   Frontend      │    Port 8000       │   Backend       │
│   (UI Layer)    │                    │   (API Layer)   │
└─────────────────┘                    └─────────────────┘
         │                                       │
         │                                       │
         ▼                                       ▼
┌─────────────────┐                    ┌─────────────────┐
│   Templates     │                    │   SQLite        │
│   Static Files  │                    │   Database      │
│   (HTML/CSS/JS) │                    │   (Data Layer)  │
└─────────────────┘                    └─────────────────┘
```

## 📂 Directory Structure

```
ntt_task/emp/
├── 🎨 frontend/                     # Django Frontend Application
│   ├── 📁 employee_portal/          # Django Project Settings
│   │   ├── __init__.py
│   │   ├── settings.py              # Django configuration
│   │   ├── urls.py                  # Main URL routing
│   │   ├── wsgi.py                  # WSGI configuration
│   │   └── asgi.py                  # ASGI configuration
│   │
│   ├── 📁 employees/                # Main Django Application
│   │   ├── 📁 templates/            # HTML Templates
│   │   │   ├── base.html            # Base template with navigation
│   │   │   ├── dashboard.html       # Employee dashboard
│   │   │   ├── login.html           # Login page
│   │   │   ├── register.html        # Registration page
│   │   │   ├── employee_form.html   # Add/Edit employee form
│   │   │   ├── ocr_scan.html        # OCR document upload
│   │   │   └── ocr_result.html      # OCR processing results
│   │   │
│   │   ├── 📁 static/               # Static Assets
│   │   │   └── 📁 css/
│   │   │       └── style.css        # Main stylesheet (16KB)
│   │   │
│   │   ├── __init__.py
│   │   ├── apps.py                  # App configuration
│   │   ├── views.py                 # View controllers (299 lines)
│   │   └── urls.py                  # URL routing
│   │
│   ├── manage.py                    # Django management script
│   ├── requirements.txt             # Frontend dependencies
│   └── db.sqlite3                   # SQLite database (auto-created)
│
├── ⚙️ backend/                      # Flask Backend API
│   ├── 📁 routes/                   # API Route Handlers
│   │   ├── __init__.py
│   │   ├── auth_routes.py           # Authentication endpoints
│   │   ├── employee_routes.py       # Employee CRUD operations
│   │   └── ocr_routes.py            # OCR processing endpoints
│   │
│   ├── 📁 uploads/                  # File Upload Directory
│   │   └── (temporary files)        # Auto-cleaned after processing
│   │
│   ├── app.py                       # Flask application entry point
│   ├── models.py                    # Database models & schemas
│   ├── auth.py                      # JWT authentication logic
│   ├── ocr_service.py               # OCR processing service (288 lines)
│   ├── config.py                    # Configuration settings
│   ├── middleware.py                # Custom middleware
│   ├── utils.py                     # Utility functions
│   └── requirements.txt             # Backend dependencies
│
├── 📄 README.md                     # Comprehensive documentation
├── 📄 SETUP.md                      # Quick setup guide
├── 📄 PROJECT_STRUCTURE.md          # This file
├── 📄 start_servers.sh              # Server startup script
└── 📄 documentation.pdf             # Detailed documentation
```

## 🔧 Component Breakdown

### Frontend (Django)
**Purpose:** User interface and user experience
**Technology:** Django 4.2.5, Bootstrap 5.1.3, JavaScript ES6+

**Key Files:**
- `views.py` - Handles HTTP requests, API communication
- `templates/` - HTML templates with Jinja2 templating
- `static/css/style.css` - Modern dark theme with glassmorphism
- `urls.py` - URL routing and navigation

### Backend (Flask)
**Purpose:** REST API and business logic
**Technology:** Flask 2.3.3, SQLAlchemy, JWT Authentication

**Key Components:**
- `app.py` - Main Flask application with CORS and JWT setup
- `routes/` - API endpoints organized by functionality
- `models.py` - Database models and relationships
- `ocr_service.py` - AI-powered document processing

### Database Layer
**Technology:** SQLite (Development), PostgreSQL/MySQL (Production)
**Models:**
- User (Authentication)
- Employee (Main entity)
- OCR_Result (Document processing history)

## 🔄 Data Flow

### 1. User Authentication
```
User Login → Django View → Flask Auth API → JWT Token → Session Storage
```

### 2. Employee Management
```
Form Submit → Django View → Flask Employee API → Database → Response → UI Update
```

### 3. OCR Processing
```
File Upload → Django View → Flask OCR API → EasyOCR Service → Parsed Data → Results Page
```

## 🛡 Security Architecture

### Authentication Flow
1. **Login:** Username/Password → JWT Token
2. **Authorization:** JWT Token in headers for API calls
3. **Session Management:** Token stored in Django session
4. **Role-based Access:** Admin, HR, Employee permissions

### Data Protection
- **Input Validation:** Form validation on frontend and backend
- **File Upload Security:** Type validation, size limits, secure filenames
- **SQL Injection Prevention:** SQLAlchemy ORM with parameterized queries
- **XSS Protection:** Django's built-in template escaping

## 📊 Performance Considerations

### Frontend Optimizations
- **CSS Minification:** Single stylesheet with optimized selectors
- **JavaScript Bundling:** Inline scripts for better performance
- **Image Optimization:** Responsive images and lazy loading
- **Caching:** Browser caching for static assets

### Backend Optimizations
- **Database Indexing:** Optimized queries with proper indexes
- **File Processing:** Temporary file cleanup after OCR processing
- **Memory Management:** Efficient image processing with OpenCV
- **API Response Caching:** Cacheable employee data responses

## 🔌 API Architecture

### RESTful Design
```
GET    /api/employees/          # List all employees
POST   /api/employees/          # Create new employee
GET    /api/employees/{id}      # Get specific employee
PUT    /api/employees/{id}      # Update employee
DELETE /api/employees/{id}      # Delete employee
```

### Error Handling
- **Consistent Format:** JSON error responses
- **HTTP Status Codes:** Proper status codes for different scenarios
- **Validation Errors:** Detailed field-level error messages
- **Logging:** Comprehensive error logging for debugging


## 🧪 Testing Strategy

### Frontend Testing
- **Unit Tests:** Django test framework
- **Integration Tests:** API communication testing
- **UI Tests:** Selenium for browser automation
- **Accessibility Tests:** WCAG compliance testing

### Backend Testing
- **Unit Tests:** Flask test client
- **API Tests:** Endpoint testing with different scenarios
- **OCR Tests:** Document processing accuracy tests
- **Performance Tests:** Load testing with multiple concurrent users

This architecture provides a solid foundation for a scalable, maintainable employee management system with modern UI/UX and AI-powered features.
