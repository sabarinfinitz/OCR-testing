# filepath: backend/app.py
from flask import Flask, request, render_template_string, jsonify, send_from_directory
from paddleocr import PaddleOCR
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize OCR with configurable options
ocr = PaddleOCR(use_angle_cls=True, lang='en', det_db_thresh=0.3)  # Configurable thresholds

@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head><title>PaddleOCR Test</title></head>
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
            result = ocr.ocr(filepath)
            extracted_text = [line[1][0] for line in result[0]] if result[0] else []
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
        ''', text=' '.join(extracted_text), filename=file.filename)
    return 'No file uploaded'

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)