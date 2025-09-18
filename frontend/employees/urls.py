from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('clear-session/', views.clear_session_view, name='clear_session'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('employee/add/', views.employee_form_view, name='add_employee'),
    path('employee/edit/<int:employee_id>/', views.employee_form_view, name='edit_employee'),
    path('employee/delete/<int:employee_id>/', views.delete_employee_view, name='delete_employee'),
    path('ocr/scan/', views.ocr_scan_view, name='ocr_scan'),
]