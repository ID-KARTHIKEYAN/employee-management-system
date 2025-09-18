#!/bin/bash

# Employee Management System - Start Script

echo "Starting Employee Management System..."
echo "======================================="

# Activate virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend
pip install -q -r requirements.txt

# Start Flask backend
echo "Starting Flask API server on port 5001..."
python app.py &
FLASK_PID=$!
cd ..

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd frontend
pip install -q -r requirements.txt

# Run migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Start Django frontend
echo "Starting Django server on port 8000..."
python manage.py runserver &
DJANGO_PID=$!
cd ..

echo ""
echo "======================================="
echo "Servers are running!"
echo "Flask API: http://localhost:5001"
echo "Django Frontend: http://localhost:8000"
echo ""
echo "Default login credentials:"
echo "Username: admin"
echo "Password: admin123"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "======================================="

# Wait for Ctrl+C
trap "kill $FLASK_PID $DJANGO_PID; exit" INT
wait