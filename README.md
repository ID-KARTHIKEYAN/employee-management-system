# Employee Management System

A comprehensive employee management system featuring a Flask API backend, Django frontend, JWT authentication, and OCR capabilities for document scanning and employee information extraction.

## Features

- **User Authentication**
  - JWT-based secure authentication system
  - Role-based access (Employee, HR, Admin)
  - Secure HR registration with key verification
  - Token refresh mechanism

- **Employee Management**
  - Complete CRUD operations for employee records
  - Detailed employee profiles
  - Department and position management
  - Salary and contact information tracking

- **OCR Document Processing**
  - Document scanning and text extraction
  - Automatic form field population
  - Manual review and correction interface
  - Support for various document formats

- **User Interface**
  - Modern, responsive web interface
  - Bootstrap-based design
  - Interactive forms with validation
  - Real-time feedback

- **Security Features**
  - JWT token authentication
  - Password hashing
  - CSRF protection
  - Secure HR registration system
  - Input sanitization

- **Database**
  - SQLite for development
  - PostgreSQL ready for production
  - Efficient data relationships
  - Data integrity constraints

## Project Structure

```
emp/
├── backend/                 # Flask API Backend
│   ├── app.py              # Main Flask application
│   ├── models.py           # Database models
│   ├── auth.py             # JWT authentication logic
│   ├── config.py           # Configuration settings
│   ├── ocr_service.py      # OCR processing service
│   ├── routes/             # API endpoints
│   │   ├── auth_routes.py  # Authentication endpoints
│   │   ├── employee_routes.py  # Employee CRUD endpoints
│   │   └── ocr_routes.py   # OCR scanning endpoints
│   └── requirements.txt    # Python dependencies
│
├── frontend/               # Django Frontend
│   ├── manage.py          # Django management script
│   ├── employee_portal/   # Django project settings
│   ├── employees/         # Django app
│   │   ├── views.py       # View controllers
│   │   ├── urls.py        # URL routing
│   │   └── templates/     # HTML templates
│   └── requirements.txt   # Python dependencies
│
└── README.md              # This file
```

## Prerequisites

- Python 3.8 or higher
- Tesseract OCR (for OCR functionality)
- pip (Python package manager)

## Installation & Setup

### Prerequisites

1. **Python 3.8 or higher**
2. **pip** (Python package manager)
3. **EasyOCR** dependencies
4. **Virtual Environment** (recommended)

### Step 1: Clone and Setup Environment

```bash
# Clone the repository (if using git)
git clone <repository-url>
cd emp

# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Backend Setup (Flask)

```bash
# Navigate to backend
cd backend

# Install dependencies
pip install -r requirements.txt

# Initialize database
python
>>> from app import db
>>> db.create_all()
>>> exit()

# Start the Flask server
python app.py
```

The Flask API will run on `http://localhost:5000`

### Step 3: Frontend Setup (Django)

Open a new terminal window and activate the virtual environment again:

```bash
# Navigate to frontend
cd frontend

# Install dependencies
pip install -r requirements.txt

# Apply migrations
python manage.py migrate

# Start the Django server
python manage.py runserver
```

The frontend will be available at `http://localhost:8000`

```bash
## Usage Guide

### User Types and Registration

1. **Employee**
   - Can register without special key
   - Access to personal information
   - View employee directory

2. **HR Personnel**
   - Requires HR registration key
   - Full access to employee management
   - OCR document processing capabilities
   - Employee data management

3. **Admin**
   - System administration
   - User management
   - Full system access

### OCR Document Processing

1. Navigate to the OCR Scan page
2. Upload employee document
3. Review extracted information
4. Edit/complete any missing fields
5. Save to employee database

### Security Notes

1. HR Registration Key
   - Required for HR role registration
   - Set in backend configuration
   - Change default key in production

2. Environment Variables
   ```bash
   # Backend (.env)
   FLASK_ENV=development
   SECRET_KEY=your-secret-key
   JWT_SECRET_KEY=your-jwt-secret
   HR_REGISTRATION_KEY=your-hr-key

   # Frontend (.env)
   API_BASE_URL=http://localhost:5000
   ```

## API Endpoints

### Authentication
- POST `/auth/register` - User registration
- POST `/auth/login` - User login
- POST `/auth/refresh` - Refresh access token

### Employee Management
- GET `/employees` - List all employees
- POST `/employees` - Create new employee
- GET `/employees/<id>` - Get employee details
- PUT `/employees/<id>` - Update employee
- DELETE `/employees/<id>` - Delete employee

### OCR Processing
- POST `/ocr/scan` - Process document
- GET `/ocr/result/<id>` - Get scan results

## Usage Guide

### 1. Login
Navigate to `http://localhost:8000` and login with the default credentials or register a new account.

### 2. Dashboard
After login, you'll see the employee dashboard with:
- List of all employees
- Quick statistics
- Action buttons for adding employees and OCR scanning

### 3. Add Employee
Click "Add Employee" to manually enter employee information through the form.

### 4. OCR Scanning
1. Click "OCR Scan" from the dashboard
2. Upload an image or PDF containing employee information
3. Review the extracted data
4. Click "Create Employee from Data" to auto-fill the employee form

### 5. Edit/Delete Employee
Use the action buttons in the employee list to edit or delete records.

## Environment Variables

Create a `.env` file in the backend directory for production:

```env
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
DATABASE_URL=postgresql://user:password@localhost/dbname
```

## Testing the System

### 1. Test Backend API

```bash
# Test health endpoint
curl http://localhost:5000/health

# Register a new user
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"test123"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### 2. Test Frontend
1. Open `http://localhost:8000` in your browser
2. Login with admin credentials
3. Try adding, editing, and deleting employees
4. Test OCR functionality with a sample document

## Troubleshooting

### Common Issues

1. **OCR not working**: Ensure Tesseract is installed and in your PATH
2. **CORS errors**: Check that both servers are running on correct ports
3. **Database errors**: Run migrations: `python manage.py migrate`
4. **Import errors**: Ensure virtual environment is activated

### Debug Mode

Both Flask and Django are configured to run in debug mode for development. 
Disable debug mode in production by setting:
- Flask: Set `DEBUG=False` in config.py
- Django: Set `DEBUG=False` in settings.py


## License

This project is created for educational/interview purposes.

## Contact

svkarthick0@gmail.com

---
## hr key
HR-secure-key-2025

**Note**: This system was developed as part of an interview project for NTT DATA. It demonstrates full-stack development capabilities with Python, including API development, frontend integration, authentication, and OCR functionality.