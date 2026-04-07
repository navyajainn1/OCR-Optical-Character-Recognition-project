from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from flask import session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from ocr_engine import OCREngine
import os
from datetime import datetime


app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max
app.config['UPLOAD_FOLDER'] = 'uploads'
app.secret_key = "ocr_project_secret_2026"

# Ensure uploads folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize OCR engine
ocr = OCREngine(lang="eng")

from db_config import get_connection

# -----------------------------
# AUTH CHECK ENDPOINT
# -----------------------------
@app.route('/api/me', methods=['GET'])
def me():
    """Return current user info if logged in"""
    if 'user_id' not in session:
        return jsonify({'logged_in': False}), 200

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name, email FROM users WHERE id = %s", (session['user_id'],))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user:
        return jsonify({'logged_in': True, 'user': user}), 200
    else:
        session.pop('user_id', None)
        return jsonify({'logged_in': False}), 200


# -----------------------------
# SAVE TO DATABASE FUNCTION
# -----------------------------

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json

    name = data.get('name')
    email = data.get('email')
    password = generate_password_hash(data.get('password'))

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
            (name, email, password)
        )
        conn.commit()
        # Auto-login after signup
        cursor.execute("SELECT LAST_INSERT_ID()")
        user_id = cursor.fetchone()[0]
        session['user_id'] = user_id
        return jsonify({'message': 'User created', 'user': {'id': user_id, 'name': name, 'email': email}}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    finally:
        cursor.close()
        conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json

    email = data.get('email')
    password = data.get('password')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        return jsonify({
            'message': 'Login successful',
            'user': {'id': user['id'], 'name': user['name'], 'email': user['email']}
        }), 200
    else:
        return jsonify({'error': 'Invalid credentials'}), 401
    

@app.route('/api/logout', methods=['GET'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logged out'})

def save_to_db(file_name, text):
    if 'user_id' not in session:
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO ocr_results (file_name, extracted_text, user_id)
        VALUES (%s, %s, %s)
        """
        cursor.execute(query, (file_name, text, session['user_id']))

        conn.commit()
    finally:
        cursor.close()
        conn.close()

# -----------------------------
# FETCH HISTORY
# -----------------------------
def fetch_history():
    if 'user_id' not in session:
        return []

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT id, file_name, upload_time
    FROM ocr_results
    WHERE user_id = %s
    ORDER BY upload_time DESC
    """

    cursor.execute(query, (session['user_id'],))
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return results

# -----------------------------
# FETCH SINGLE RECORD
# -----------------------------
def fetch_single(record_id):
    if 'user_id' not in session:
        return None

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT *
    FROM ocr_results
    WHERE id = %s AND user_id = %s
    """

    cursor.execute(query, (record_id, session['user_id']))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result


# Store processing results
processing_results = {}


# -----------------------------
# PAGE ROUTES
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')


@app.route('/api/process', methods=['POST'])
def process_file():
    """Main OCR processing endpoint"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Get file extension
        ext = os.path.splitext(filename)[1].lower()
        
        result = {
            'filename': filename,
            'uploadTime': datetime.now().isoformat(),
            'pages': []
        }
        
        try:
            # -----------------------------
            # IMAGE OCR
            # -----------------------------
            if ext in ['.png', '.jpg', '.jpeg']:
                text = ocr.extract_from_image(filepath)

                # SAVE TO DB
                save_to_db(filename, text)

                result['type'] = 'image'
                result['pages'].append({
                    'page': 1,
                    'text': text,
                    'wordCount': len(text.split()),
                    'charCount': len(text)
                })

            # -----------------------------
            # PDF OCR
            # -----------------------------
            elif ext == '.pdf':
                pdf_result = ocr.extract_from_pdf(filepath)
                result['type'] = 'pdf'

                full_text = ""

                for page_data in pdf_result:
                    result['pages'].append({
                        'page': page_data['page'],
                        'text': page_data['text'],
                        'wordCount': len(page_data['text'].split()),
                        'charCount': len(page_data['text'])
                    })

                    full_text += page_data['text'] + "\n"

                # SAVE FULL PDF TEXT TO DB
                save_to_db(filename, full_text)

            else:
                return jsonify({'error': 'Unsupported file format'}), 400
            
            # Calculate total stats
            result['totalPages'] = len(result['pages'])
            result['totalWords'] = sum(p['wordCount'] for p in result['pages'])
            result['totalChars'] = sum(p['charCount'] for p in result['pages'])
            
            # Store result
            processing_results[filename] = result
            
            return jsonify(result), 200
        
        except Exception as e:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': f'OCR Processing failed: {str(e)}'}), 500
    
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500


# -----------------------------
# HISTORY API
# -----------------------------
@app.route('/api/history', methods=['GET'])
def get_history():
    data = fetch_history()
    return jsonify(data), 200


@app.route('/api/history/<int:record_id>', methods=['GET'])
def get_history_detail(record_id):
    result = fetch_single(record_id)

    if not result:
        return jsonify({'error': 'Not found'}), 404

    return jsonify(result), 200


@app.route('/api/download/<filename>', methods=['GET'])
def download_text(filename):
    """Download extracted text as .txt file"""
    if filename not in processing_results:
        return jsonify({'error': 'File not found'}), 404
    
    result = processing_results[filename]
    content = f"OCR Extraction Results\n"
    content += f"File: {result['filename']}\n"
    content += f"Time: {result['uploadTime']}\n"
    content += f"Total Pages: {result['totalPages']}\n"
    content += f"Total Words: {result['totalWords']}\n"
    content += f"Total Characters: {result['totalChars']}\n"
    content += "="*50 + "\n\n"
    
    for page in result['pages']:
        content += f"--- Page {page['page']} ---\n"
        content += page['text']
        content += "\n\n"

    from flask import send_file
    from io import BytesIO
    
    output = BytesIO()
    output.write(content.encode('utf-8'))
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/plain',
        as_attachment=True,
        download_name=f"ocr_result_{result['filename'].replace('.pdf', '').replace('.png', '').replace('.jpg', '')}.txt"
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)
