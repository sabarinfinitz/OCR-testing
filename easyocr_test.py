from flask import Flask, request, render_template_string, send_from_directory
import easyocr
import os
import cv2
import numpy as np
import re

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'])  # Specify language(s)

def enhance_image(filepath):
    """
    Enhance the image by improving contrast and brightness.
    """
    image = cv2.imread(filepath)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    enhanced = cv2.equalizeHist(gray)  # Improve contrast
    enhanced_path = os.path.join(app.config['UPLOAD_FOLDER'], 'enhanced_' + os.path.basename(filepath))
    cv2.imwrite(enhanced_path, enhanced)
    return enhanced_path

def filter_numbers(ocr_results):
    """
    Filter OCR results to extract only numbers (including decimals).
    """
    number_pattern = r'^\d+(\.\d+)?$'  # Regex for integers and decimals
    filtered_results = [line[1] for line in ocr_results if re.match(number_pattern, line[1])]
    return filtered_results

@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head><title>EasyOCR Test</title></head>
    <body>
        <h1>Upload Image for OCR</h1>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file" accept="image/*" required>
            <button type="submit">Upload & Extract</button>
        </form>
    </body>
    </html>
    ''')

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        try:
            # Enhance the image for better OCR accuracy
            enhanced_path = enhance_image(filepath)

            # Use EasyOCR to extract text
            ocr_results = reader.readtext(enhanced_path)

            # Filter results to extract numbers
            extracted_text = filter_numbers(ocr_results)
        except Exception as e:
            return f'OCR Error: {str(e)}'
        return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head><title>OCR Result</title></head>
        <body>
            <h1>Extracted Text</h1>
            <p>{{ text }}</p>
            <img src="{{ url_for('uploaded_file', filename=filename) }}" width="300">
            <br><a href="/">Upload Another</a>
        </body>
        </html>
        ''', text=', '.join(extracted_text), filename=file.filename)
    return 'No file uploaded'

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)