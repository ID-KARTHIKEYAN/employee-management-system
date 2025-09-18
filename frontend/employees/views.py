from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import requests
import json
from django.conf import settings

def get_headers(request):
    token = request.session.get('access_token')
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    return headers

def handle_api_error(request, response):
    """Handle API errors and clear session if token is invalid"""
    if response.status_code in [401, 422]:
        try:
            error_data = response.json()
            if 'token' in error_data.get('error', '').lower() or 'authorization' in error_data.get('error', '').lower():
                # Clear invalid session
                request.session.flush()
                return True  # Session was cleared
        except:
            pass
    return False  # Session not cleared

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        try:
            response = requests.post(
                f'{settings.API_BASE_URL}/auth/login',
                json={'username': username, 'password': password}
            )
            
            if response.status_code == 200:
                data = response.json()
                request.session['access_token'] = data['access_token']
                request.session['refresh_token'] = data['refresh_token']
                request.session['user'] = data['user']
                messages.success(request, 'Login successful!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid username or password')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'login.html')

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role', 'employee')
        # Prevent admin registration from frontend
        if role == 'admin':
            messages.error(request, 'Admin registration is not allowed')
            return render(request, 'register.html')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'register.html')
        
        # Get HR key if role is HR
        hr_key = request.POST.get('hr_key') if role == 'hr' else None
        
        # Validate HR key is provided for HR role
        if role == 'hr' and not hr_key:
            messages.error(request, 'HR registration key is required for HR role')
            return render(request, 'register.html')
        
        try:
            # Prepare registration data
            registration_data = {
                'username': username,
                'email': email,
                'password': password,
                'role': role
            }
            
            # Add HR key if registering as HR
            if role == 'hr':
                registration_data['hr_key'] = hr_key
            
            response = requests.post(
                f'{settings.API_BASE_URL}/auth/register',
                json=registration_data
            )
            
            if response.status_code == 201:
                data = response.json()
                request.session['access_token'] = data['access_token']
                request.session['refresh_token'] = data['refresh_token']
                request.session['user'] = data['user']
                messages.success(request, 'Registration successful!')
                return redirect('dashboard')
            else:
                error_data = response.json()
                messages.error(request, error_data.get('error', 'Registration failed'))
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'register.html')

def logout_view(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully!')
    return redirect('login')

def clear_session_view(request):
    request.session.flush()
    messages.success(request, 'Session cleared! Please login again.')
    return redirect('login')

def dashboard_view(request):
    if not request.session.get('access_token'):
        return redirect('login')
    
    try:
        headers = get_headers(request)
        response = requests.get(
            f'{settings.API_BASE_URL}/employees/',
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            employees = data.get('employees', [])
        else:
            # Handle token errors
            if handle_api_error(request, response):
                messages.error(request, 'Session expired. Please login again.')
                return redirect('login')
            employees = []
            messages.error(request, 'Failed to load employees')
    except Exception as e:
        employees = []
        messages.error(request, f'Error: {str(e)}')
    
    context = {
        'user': request.session.get('user', {}),
        'employees': employees
    }
    return render(request, 'dashboard.html', context)

def check_role_access(request, required_roles):
    user = request.session.get('user', {})
    return user.get('role') in required_roles

def employee_form_view(request, employee_id=None):
    if not request.session.get('access_token'):
        return redirect('login')
    
    # Check if user is either admin or HR
    if not check_role_access(request, ['admin', 'hr']):
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('dashboard')
    
    employee = None
    if employee_id:
        try:
            headers = get_headers(request)
            response = requests.get(
                f'{settings.API_BASE_URL}/employees/{employee_id}',
                headers=headers
            )
            if response.status_code == 200:
                employee = response.json()
        except:
            pass
    
    if request.method == 'POST':
        data = {
            'employee_id': request.POST.get('employee_id'),
            'first_name': request.POST.get('first_name'),
            'last_name': request.POST.get('last_name'),
            'email': request.POST.get('email'),
            'phone': request.POST.get('phone'),
            'department': request.POST.get('department'),
            'position': request.POST.get('position'),
            'hire_date': request.POST.get('hire_date'),
            'salary': request.POST.get('salary'),
            'address': request.POST.get('address'),
            'city': request.POST.get('city'),
            'state': request.POST.get('state'),
            'country': request.POST.get('country'),
            'postal_code': request.POST.get('postal_code'),
            'date_of_birth': request.POST.get('date_of_birth'),
            'gender': request.POST.get('gender'),
            'marital_status': request.POST.get('marital_status'),
            'emergency_contact_name': request.POST.get('emergency_contact_name'),
            'emergency_contact_phone': request.POST.get('emergency_contact_phone'),
            'notes': request.POST.get('notes')
        }
        
        # Remove empty values
        data = {k: v for k, v in data.items() if v}
        
        try:
            headers = get_headers(request)
            
            if employee_id:
                # Update existing employee
                response = requests.put(
                    f'{settings.API_BASE_URL}/employees/{employee_id}',
                    json=data,
                    headers=headers
                )
            else:
                # Create new employee
                response = requests.post(
                    f'{settings.API_BASE_URL}/employees/',
                    json=data,
                    headers=headers
                )
            
            if response.status_code in [200, 201]:
                messages.success(request, 'Employee saved successfully!')
                return redirect('dashboard')
            else:
                # Handle token errors
                if handle_api_error(request, response):
                    messages.error(request, 'Session expired. Please login again.')
                    return redirect('login')
                try:
                    error_data = response.json()
                    messages.error(request, error_data.get('error', 'Failed to save employee'))
                except:
                    messages.error(request, 'Failed to save employee')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context = {
        'employee': employee,
        'user': request.session.get('user', {})
    }
    return render(request, 'employee_form.html', context)

def delete_employee_view(request, employee_id):
    if not request.session.get('access_token'):
        return redirect('login')
    
    # Only admin can delete employees
    if not check_role_access(request, ['admin']):
        messages.error(request, 'Admin privileges required to delete employees.')
        return redirect('dashboard')
    
    try:
        headers = get_headers(request)
        response = requests.delete(
            f'{settings.API_BASE_URL}/employees/{employee_id}',
            headers=headers
        )
        
        if response.status_code == 200:
            messages.success(request, 'Employee deleted successfully!')
        else:
            messages.error(request, 'Failed to delete employee')
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
    
    return redirect('dashboard')

def ocr_scan_view(request):
    if not request.session.get('access_token'):
        return redirect('login')
    
    if request.method == 'POST' and request.FILES.get('document'):
        try:
            headers = {'Authorization': f'Bearer {request.session.get("access_token")}'}
            files = {'file': request.FILES['document']}
            
            response = requests.post(
                f'{settings.API_BASE_URL}/ocr/scan',
                files=files,
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                parsed_data = data.get('parsed_data', {})
                messages.success(request, 'Document scanned successfully!')
                return render(request, 'ocr_result.html', {
                    'parsed_data': parsed_data,
                    'extracted_text': data.get('extracted_text', ''),
                    'user': request.session.get('user', {})
                })
            else:
                messages.error(request, 'Failed to scan document')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'ocr_scan.html', {'user': request.session.get('user', {})})