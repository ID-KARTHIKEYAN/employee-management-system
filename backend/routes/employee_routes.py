from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Employee, User, db
from datetime import datetime
from sqlalchemy import or_
from utils import role_required, sanitize_input
from functools import wraps

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin privileges required'}), 403
        return fn(*args, **kwargs)
    return wrapper

def hr_or_admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if not user or user.role not in ['admin', 'hr']:
            return jsonify({'error': 'HR or Admin privileges required'}), 403
        return fn(*args, **kwargs)
    return wrapper

employee_bp = Blueprint('employees', __name__)

@employee_bp.route('/', methods=['GET'])
@jwt_required()
def get_employees():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')
        department = request.args.get('department', '')
        is_active = request.args.get('is_active', 'true').lower() == 'true'
        
        query = Employee.query
        
        if search:
            search_filter = or_(
                Employee.first_name.ilike(f'%{search}%'),
                Employee.last_name.ilike(f'%{search}%'),
                Employee.email.ilike(f'%{search}%'),
                Employee.employee_id.ilike(f'%{search}%')
            )
            query = query.filter(search_filter)
        
        if department:
            query = query.filter(Employee.department == department)
        
        query = query.filter(Employee.is_active == is_active)
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'employees': [emp.to_dict() for emp in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/<int:employee_id>', methods=['GET'])
@jwt_required()
def get_employee(employee_id):
    try:
        employee = Employee.query.get(employee_id)
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        return jsonify(employee.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/', methods=['POST'])
@jwt_required()
@hr_or_admin_required
def create_employee():
    try:
        data = request.get_json()
        current_user_id = int(get_jwt_identity())
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        required_fields = ['employee_id', 'first_name', 'last_name', 'email']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        if Employee.query.filter_by(employee_id=data['employee_id']).first():
            return jsonify({'error': 'Employee ID already exists'}), 400
        
        if Employee.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        employee = Employee(
            employee_id=data['employee_id'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data.get('phone'),
            department=data.get('department'),
            position=data.get('position'),
            hire_date=datetime.strptime(data['hire_date'], '%Y-%m-%d').date() if data.get('hire_date') else None,
            salary=data.get('salary'),
            address=data.get('address'),
            city=data.get('city'),
            state=data.get('state'),
            country=data.get('country'),
            postal_code=data.get('postal_code'),
            date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date() if data.get('date_of_birth') else None,
            gender=data.get('gender'),
            marital_status=data.get('marital_status'),
            emergency_contact_name=data.get('emergency_contact_name'),
            emergency_contact_phone=data.get('emergency_contact_phone'),
            notes=data.get('notes'),
            created_by=current_user_id
        )
        
        db.session.add(employee)
        db.session.commit()
        
        return jsonify({
            'message': 'Employee created successfully',
            'employee': employee.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/<int:employee_id>', methods=['PUT'])
@jwt_required()
@admin_required
def update_employee(employee_id):
    try:
        employee = Employee.query.get(employee_id)
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        if 'employee_id' in data and data['employee_id'] != employee.employee_id:
            if Employee.query.filter_by(employee_id=data['employee_id']).first():
                return jsonify({'error': 'Employee ID already exists'}), 400
            employee.employee_id = data['employee_id']
        
        if 'email' in data and data['email'] != employee.email:
            if Employee.query.filter_by(email=data['email']).first():
                return jsonify({'error': 'Email already registered'}), 400
            employee.email = data['email']
        
        for field in ['first_name', 'last_name', 'phone', 'department', 'position',
                     'salary', 'address', 'city', 'state', 'country', 'postal_code',
                     'gender', 'marital_status', 'emergency_contact_name',
                     'emergency_contact_phone', 'notes', 'is_active']:
            if field in data:
                setattr(employee, field, data[field])
        
        if 'hire_date' in data:
            employee.hire_date = datetime.strptime(data['hire_date'], '%Y-%m-%d').date() if data['hire_date'] else None
        
        if 'date_of_birth' in data:
            employee.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date() if data['date_of_birth'] else None
        
        employee.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Employee updated successfully',
            'employee': employee.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/<int:employee_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_employee(employee_id):
    try:
        employee = Employee.query.get(employee_id)
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        db.session.delete(employee)
        db.session.commit()
        
        return jsonify({'message': 'Employee deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@employee_bp.route('/departments', methods=['GET'])
@jwt_required()
def get_departments():
    try:
        departments = db.session.query(Employee.department).distinct().all()
        return jsonify([d[0] for d in departments if d[0]]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500