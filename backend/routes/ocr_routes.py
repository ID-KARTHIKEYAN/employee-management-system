from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from ocr_service import OCRService
from config import Config

ocr_bp = Blueprint('ocr', __name__)
ocr_service = OCRService()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@ocr_bp.route('/scan', methods=['POST'])
@jwt_required()
def scan_document():
    try:
        # Check if file was provided
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        print(f"Received file: {file.filename}")  # Debug log
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Please upload an image or PDF file'}), 400
        
        # Ensure upload directory exists with proper permissions
        upload_dir = os.path.abspath(Config.UPLOAD_FOLDER)
        print(f"Upload directory: {upload_dir}")  # Debug log
        
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file with secure filename
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(upload_dir, filename)
        print(f"Saving file to: {filepath}")  # Debug log
        
        file.save(filepath)
        
        try:
            # Verify file exists
            if not os.path.exists(filepath):
                return jsonify({
                    'success': False,
                    'error': 'File was not saved properly',
                    'message': 'Internal server error'
                }), 500

            print(f"Processing document: {filepath}")  # Debug log
            
            # Check if EasyOCR is properly configured
            try:
                import easyocr
                # Initialize reader to verify it's working
                reader = easyocr.Reader(['en'])
                print("EasyOCR initialized successfully")  # Debug log
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': f'EasyOCR not properly configured: {str(e)}',
                    'message': 'OCR system configuration error'
                }), 500

            # Process the document
            result = ocr_service.process_document(filepath)
            print(f"OCR result: {result}")  # Debug log
            
            # Clean up - delete temporary file
            try:
                os.remove(filepath)
                print(f"Cleaned up temporary file: {filepath}")  # Debug log
            except Exception as ce:
                print(f"Warning: Could not delete temporary file: {str(ce)}")
            
            if result.get('success'):
                return jsonify({
                    'success': True,
                    'extracted_text': result.get('extracted_text', ''),
                    'parsed_data': result.get('parsed_data', {}),
                    'message': 'Document scanned successfully'
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'error': result.get('error', 'Unknown error'),
                    'message': 'Failed to process document'
                }), 500
                
        except Exception as e:
            print(f"Error processing document: {str(e)}")  # Debug log
            # Clean up on error
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except:
                    pass
            return jsonify({
                'success': False,
                'error': str(e),
                'message': 'Failed to process document'
            }), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ocr_bp.route('/extract-text', methods=['POST'])
@jwt_required()
def extract_text():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Create upload directory if it doesn't exist
        upload_dir = Config.UPLOAD_FOLDER
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        try:
            # Extract text only
            text = ocr_service.extract_text_from_image(filepath)
            
            # Clean up
            os.remove(filepath)
            
            return jsonify({
                'success': True,
                'text': text,
                'message': 'Text extracted successfully'
            }), 200
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(filepath):
                os.remove(filepath)
            raise e
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

from datetime import datetime