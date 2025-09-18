import os
import re
from datetime import datetime
import json
try:
    import easyocr
    import numpy as np
    from PIL import Image
    import cv2
    OCR_AVAILABLE = True
except ImportError as e:
    print(f"OCR dependencies not available: {e}")
    OCR_AVAILABLE = False

class OCRService:
    def __init__(self):
        if not OCR_AVAILABLE:
            raise Exception("OCR dependencies not installed. Please install: pip install easyocr opencv-python pillow")
        
        try:
            # Initialize EasyOCR reader
            self.reader = easyocr.Reader(['en'])
        except Exception as e:
            raise Exception(f"Failed to initialize OCR reader: {str(e)}")
        
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'[\+]?[(]?[0-9]{1,4}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,5}[-\s\.]?[0-9]{1,5}',
            'date': r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b|\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b',
            'employee_id': r'\b(EMP|ID|Employee)[\s:-]?([A-Z0-9]{3,10})\b',
            'name': r'\b([A-Z][a-z]+)\s+([A-Z][a-z]+)\b',
            'postal_code': r'\b\d{5,6}\b',
        }
        
    def extract_text_from_image(self, image_path):
        """Extract text from an image using EasyOCR."""
        try:
            # Read the image using OpenCV
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("Could not read image file")
                
            # Convert to RGB for EasyOCR
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Perform OCR
            results = self.reader.readtext(image_rgb)
            
            # Extract and combine text from results
            text = ' '.join([result[1] for result in results])
            
            return text
            
        except Exception as e:
            raise Exception(f"Failed to extract text from image: {str(e)}")
    
    def process_document(self, file_path):
        """Process a document file (image or PDF) and extract text using OCR."""
        try:
            print(f"OCR Service - Processing file: {file_path}")
            
            if not os.path.exists(file_path):
                raise Exception("File not found")

            # Get file extension
            _, ext = os.path.splitext(file_path)
            ext = ext.lower()

            print(f"File extension: {ext}")

            # Extract text based on file type
            text = ""
            if ext == '.pdf':
                try:
                    from pdf2image import convert_from_path
                    print("Converting PDF to images...")
                    # For Windows, specify poppler path if needed
                    poppler_path = os.path.join(os.environ.get('PROGRAMFILES', ''), 'poppler', 'Library', 'bin')
                    if os.path.exists(poppler_path):
                        images = convert_from_path(file_path, poppler_path=poppler_path)
                    else:
                        images = convert_from_path(file_path)
                    
                    for i, image in enumerate(images):
                        print(f"Processing PDF page {i+1}")
                        # Convert PIL Image to numpy array for EasyOCR
                        image_np = np.array(image)
                        # Read text using EasyOCR
                        results = self.reader.readtext(image_np)
                        # Extract text from results
                        page_text = ' '.join([result[1] for result in results])
                        text += page_text + "\n"
                except Exception as e:
                    print(f"PDF processing error: {str(e)}")
                    raise Exception(f"Error processing PDF: {str(e)}")
            else:
                # Process image file
                print("Processing image file...")
                # Read image using OpenCV for EasyOCR
                image = cv2.imread(file_path)
                
                if image is None:
                    raise Exception("Could not read image file")
                
                # Convert BGR to RGB for EasyOCR
                image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                
                # Attempt OCR
                print("Performing OCR on image...")
                results = self.reader.readtext(image_rgb)
                # Extract text from results
                text = ' '.join([result[1] for result in results])

            if not text or text.strip() == "":
                raise Exception("No text could be extracted from the document")

            print("Successfully extracted text from document")
            print(f"Extracted text length: {len(text)}")

            # Parse the extracted text
            print("Parsing extracted text for employee data...")
            parsed_data = self.parse_employee_data(text)
            print(f"Found {len(parsed_data)} data fields")

            # Return success with both raw text and parsed data
            return {
                'success': True,
                'extracted_text': text,
                'parsed_data': parsed_data,
                'error': None
            }

        except Exception as e:
            error_msg = str(e)
            print(f"OCR Service Error: {error_msg}")
            return {
                'success': False,
                'error': error_msg,
                'extracted_text': None,
                'parsed_data': None
            }
    
    def parse_employee_data(self, text):
        employee_data = {}
        
        # Extract email
        email_match = re.search(self.patterns['email'], text)
        if email_match:
            employee_data['email'] = email_match.group(0)
        
        # Extract phone numbers
        phone_matches = re.findall(self.patterns['phone'], text)
        if phone_matches:
            # Clean and format phone numbers
            phones = [re.sub(r'[^\d+]', '', phone) for phone in phone_matches]
            employee_data['phone'] = phones[0] if phones else None
            if len(phones) > 1:
                employee_data['emergency_contact_phone'] = phones[1]
        
        # Extract dates
        date_matches = re.findall(self.patterns['date'], text)
        if date_matches:
            dates = []
            for date_str in date_matches:
                try:
                    # Try different date formats
                    for fmt in ['%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d', '%d-%m-%Y', '%m-%d-%Y', '%Y-%m-%d']:
                        try:
                            date_obj = datetime.strptime(date_str, fmt)
                            dates.append(date_obj)
                            break
                        except ValueError:
                            continue
                except:
                    pass
            
            if dates:
                # Assume the earliest date is date of birth
                dates.sort()
                employee_data['date_of_birth'] = dates[0].strftime('%Y-%m-%d')
                if len(dates) > 1:
                    employee_data['hire_date'] = dates[-1].strftime('%Y-%m-%d')
        
        # Extract employee ID
        emp_id_match = re.search(self.patterns['employee_id'], text, re.IGNORECASE)
        if emp_id_match:
            employee_data['employee_id'] = emp_id_match.group(2) if emp_id_match.group(2) else emp_id_match.group(0)
        
            
        # Extract names with multiple patterns
        lines = text.split('\n')
        name_patterns = [
            r'name[\s:]+(([A-Z][a-z]+)\s+([A-Z][a-z]+))',  # Name: John Doe
            r'\b([A-Z][a-z]+)\s+([A-Z][a-z]+)\b',          # John Doe
            r'first name[\s:]+(([A-Z][a-z]+))',            # First Name: John
            r'last name[\s:]+(([A-Z][a-z]+))'             # Last Name: Doe
        ]
        
        for line in lines[:10]:  # Check first 10 lines for name
            if 'first_name' not in employee_data or 'last_name' not in employee_data:
                # Try full name patterns first
                for pattern in name_patterns[:2]:
                    name_match = re.search(pattern, line, re.IGNORECASE)
                    if name_match:
                        if 'first_name' not in employee_data:
                            employee_data['first_name'] = name_match.group(2)
                        if 'last_name' not in employee_data:
                            employee_data['last_name'] = name_match.group(3)
                        break
                        
                # Try individual name patterns
                if 'first_name' not in employee_data:
                    first_match = re.search(name_patterns[2], line, re.IGNORECASE)
                    if first_match:
                        employee_data['first_name'] = first_match.group(1)
                        
                if 'last_name' not in employee_data:
                    last_match = re.search(name_patterns[3], line, re.IGNORECASE)
                    if last_match:
                        employee_data['last_name'] = last_match.group(1)
        
        # Extract department and position (keyword-based)
        dept_keywords = ['Department', 'Dept', 'Division']
        pos_keywords = ['Position', 'Title', 'Role', 'Designation']
        
        for line in lines:
            line_lower = line.lower()
            for keyword in dept_keywords:
                if keyword.lower() in line_lower:
                    parts = line.split(':')
                    if len(parts) > 1:
                        employee_data['department'] = parts[1].strip()
                        break
            
            for keyword in pos_keywords:
                if keyword.lower() in line_lower:
                    parts = line.split(':')
                    if len(parts) > 1:
                        employee_data['position'] = parts[1].strip()
                        break
        
        # Extract address information
        address_lines = []
        city_state_pattern = r'\b([A-Za-z\s]+),\s*([A-Z]{2})\s*(\d{5,6})?\b'
        
        for line in lines:
            city_state_match = re.search(city_state_pattern, line)
            if city_state_match:
                employee_data['city'] = city_state_match.group(1).strip()
                employee_data['state'] = city_state_match.group(2)
                if city_state_match.group(3):
                    employee_data['postal_code'] = city_state_match.group(3)
            elif re.search(r'\d+\s+[A-Za-z]+\s+(Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln)', line, re.IGNORECASE):
                address_lines.append(line.strip())
        
        if address_lines:
            employee_data['address'] = ', '.join(address_lines)
        
        # Extract gender
        gender_keywords = {
            'male': ['Male', 'M', 'Gender: M', 'Sex: M'],
            'female': ['Female', 'F', 'Gender: F', 'Sex: F']
        }
        
        text_lower = text.lower()
        for gender, keywords in gender_keywords.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    employee_data['gender'] = gender.capitalize()
                    break
        
        # Extract marital status
        marital_keywords = ['Single', 'Married', 'Divorced', 'Widowed']
        for keyword in marital_keywords:
            if keyword.lower() in text_lower:
                employee_data['marital_status'] = keyword
                break
        
        # Extract salary (if present)
        salary_pattern = r'\$?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        salary_match = re.search(r'(Salary|Compensation|Pay)[\s:]+' + salary_pattern, text, re.IGNORECASE)
        if salary_match:
            salary_str = salary_match.group(2).replace(',', '').replace('$', '')
            try:
                employee_data['salary'] = float(salary_str)
            except:
                pass
        
        return employee_data
    