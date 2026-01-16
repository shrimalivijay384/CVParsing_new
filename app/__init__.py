import os
import logging
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, session
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta
import pypdf
import json

from app.models.database import (
    init_database, insert_cv, update_cv_status, insert_parsed_data,
    get_all_cvs, get_cv_details, search_cvs, delete_cv, get_statistics
)
from app.cv_parser import CVParser
from app.auth.user import UserDatabase
from app.auth.decorators import login_required, permission_required, get_current_user

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
UPLOAD_FOLDER = Path(__file__).parent.parent / 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def create_app(api_key=None):
    """Create and configure the Flask application."""
    app = Flask(__name__, template_folder='templates', static_folder='static')
    
    # Configuration
    app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
    app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
    app.config['JSON_SORT_KEYS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
    app.config['SESSION_COOKIE_SECURE'] = os.environ.get('FLASK_ENV') == 'production'
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)
    
    # Ensure upload folder exists
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    
    # Initialize database
    init_database()
    
    # Initialize User Database
    user_db = UserDatabase()
    
    # Initialize CV Parser
    if api_key:
        try:
            cv_parser = CVParser(api_key)
        except Exception as e:
            logger.error(f"Failed to initialize CV Parser: {e}")
            cv_parser = None
    else:
        cv_parser = None
    
    # Register authentication blueprint
    from app.auth.routes import auth_bp
    app.register_blueprint(auth_bp)
    
    def allowed_file(filename):
        """Check if file has allowed extension."""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    
    def extract_text_from_file(file_path):
        """Extract text from uploaded file."""
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext == '.pdf':
                text = extract_text_from_pdf(file_path)
            elif file_ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            elif file_ext == '.docx':
                text = extract_text_from_docx(file_path)
            else:
                text = ""
            
            return text
        except Exception as e:
            logger.error(f"Error extracting text from file: {e}")
            return None
    
    def extract_text_from_pdf(pdf_path):
        """Extract text from PDF file."""
        try:
            text = ""
            with open(pdf_path, 'rb') as pdf_file:
                pdf_reader = pypdf.PdfReader(pdf_file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            return ""
    
    def extract_text_from_docx(docx_path):
        """Extract text from DOCX file."""
        try:
            from docx import Document
            doc = Document(docx_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            return ""
    
    # Routes
    @app.route('/')
    @login_required
    def index():
        """Home page with CV upload and list."""
        user = get_current_user()
        stats = get_statistics()
        cvs = get_all_cvs()
        return render_template('index.html', stats=stats, cvs=cvs, user=user)
    
    @app.route('/upload', methods=['POST'])
    @permission_required('upload_cvs')
    def upload_file():
        """Handle CV file upload and parsing."""
        try:
            # Check if file is in request
            if 'file' not in request.files:
                return jsonify({'error': 'No file provided'}), 400
            
            file = request.files['file']
            
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            if not allowed_file(file.filename):
                return jsonify({'error': f'File type not allowed. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
            
            # Save file
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            logger.info(f"File uploaded: {filename}")
            
            # Insert CV record into database
            cv_id = insert_cv(filename, file_path)
            
            if not cv_id:
                return jsonify({'error': 'File already uploaded'}), 400
            
            return jsonify({
                'success': True,
                'cv_id': cv_id,
                'filename': filename,
                'message': 'File uploaded successfully'
            }), 200
            
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/parse/<int:cv_id>', methods=['POST'])
    @permission_required('parse_cvs')
    def parse_cv(cv_id):
        """Parse a CV file using Gemini API."""
        try:
            if not cv_parser:
                return jsonify({'error': 'CV Parser not initialized. Check API key.'}), 500
            
            # Get CV details
            cv_detail = get_cv_details(cv_id)
            
            if not cv_detail:
                return jsonify({'error': 'CV not found'}), 404
            
            if cv_detail['status'] == 'parsed':
                return jsonify({'error': 'CV already parsed'}), 400
            
            # Extract text from file
            text_content = extract_text_from_file(cv_detail['file_path'])
            
            if not text_content:
                update_cv_status(cv_id, 'failed')
                return jsonify({'error': 'Could not extract text from file'}), 400
            
            # Parse CV using Gemini API
            parsed_data = cv_parser.parse_cv_from_text(text_content)
            
            # Validate parsed data
            if not cv_parser.validate_parsed_data(parsed_data):
                update_cv_status(cv_id, 'failed')
                return jsonify({'error': 'Parsed data validation failed'}), 400
            
            # Store parsed data in database
            insert_parsed_data(cv_id, parsed_data)
            
            # Update CV status
            update_cv_status(cv_id, 'parsed', datetime.now().isoformat())
            
            logger.info(f"CV {cv_id} parsed successfully")
            
            return jsonify({
                'success': True,
                'cv_id': cv_id,
                'parsed_data': parsed_data,
                'message': 'CV parsed successfully'
            }), 200
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            update_cv_status(cv_id, 'failed')
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            logger.error(f"Error parsing CV: {e}")
            update_cv_status(cv_id, 'failed')
            return jsonify({'error': str(e)}), 500
    
    @app.route('/cv/<int:cv_id>', methods=['GET'])
    @permission_required('view_cvs')
    def get_cv(cv_id):
        """Get detailed information about a specific CV."""
        try:
            cv_detail = get_cv_details(cv_id)
            
            if not cv_detail:
                return jsonify({'error': 'CV not found'}), 404
            
            return jsonify(cv_detail), 200
            
        except Exception as e:
            logger.error(f"Error retrieving CV: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/search', methods=['GET'])
    @permission_required('search_cvs')
    def search():
        """Search CVs by query."""
        try:
            query = request.args.get('q', '').strip()
            field = request.args.get('field', None)
            
            if not query:
                return jsonify({'error': 'Search query required'}), 400
            
            results = search_cvs(query, field)
            
            return jsonify({
                'results': [dict(r) for r in results],
                'count': len(results)
            }), 200
            
        except Exception as e:
            logger.error(f"Error searching CVs: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/delete/<int:cv_id>', methods=['DELETE'])
    @permission_required('delete_cvs')
    def delete_cv_route(cv_id):
        """Delete a CV and its data."""
        try:
            cv_detail = get_cv_details(cv_id)
            
            if not cv_detail:
                return jsonify({'error': 'CV not found'}), 404
            
            # Delete file from disk
            file_path = cv_detail.get('file_path')
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {file_path}")
            
            # Delete from database
            delete_cv(cv_id)
            
            return jsonify({'success': True, 'message': 'CV deleted successfully'}), 200
            
        except Exception as e:
            logger.error(f"Error deleting CV: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/stats', methods=['GET'])
    @permission_required('view_stats')
    def stats():
        """Get database statistics."""
        try:
            stats_data = get_statistics()
            return jsonify(stats_data), 200
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/cvs', methods=['GET'])
    @permission_required('view_cvs')
    def list_cvs():
        """Get list of all CVs."""
        try:
            cvs = get_all_cvs()
            return jsonify({'cvs': [dict(cv) for cv in cvs]}), 200
        except Exception as e:
            logger.error(f"Error retrieving CVs: {e}")
            return jsonify({'error': str(e)}), 500
    
    return app

if __name__ == '__main__':
    api_key = os.getenv('GEMINI_API_KEY')
    app = create_app(api_key)
    app.run(debug=True)
