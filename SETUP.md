# 🚀 Employee Management System - Setup Guide

## Quick Setup (5 Minutes)

### Step 1: Install Dependencies

**Backend Dependencies:**
```bash
cd ntt_task/emp/backend
pip install -r requirements.txt
```

**Frontend Dependencies:**
```bash
cd ntt_task/emp/frontend
pip install django==4.2.5 requests
```

### Step 2: Start Servers

**Terminal 1 - Backend:**
```bash
cd ntt_task/emp/backend
python app.py
```
✅ Backend running on: http://127.0.0.1:5001

**Terminal 2 - Frontend:**
```bash
cd ntt_task/emp/frontend
python manage.py runserver
```
✅ Frontend running on: http://127.0.0.1:8000

### Step 3: Access Application
Open browser: http://127.0.0.1:8000

**Login Credentials:**
- Admin: `admin` / `admin123`
- Manager: `manager` / `manager123`

## Troubleshooting

### OCR Dependencies Issue
If OCR fails, install manually:
```bash
pip install easyocr==1.7.0 opencv-python==4.8.1.78 pillow==10.0.1
```

### Port Already in Use
Change ports in:
- Backend: `app.py` (line with `app.run()`)
- Frontend: `python manage.py runserver 8001`

### Database Issues
Delete `db.sqlite3` and restart backend to recreate database.

## Features Ready to Use
✅ Employee Management (CRUD)
✅ OCR Document Scanning
✅ Modern Dark UI
✅ Role-based Access
✅ Search & Export
✅ Responsive Design
