import sqlite3
import json
from datetime import datetime
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent.parent / 'cv_database.db'

def get_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize the database with required tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create CVs table to store basic CV information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cvs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            parsed_at TIMESTAMP,
            file_path TEXT NOT NULL,
            status TEXT DEFAULT 'pending' -- pending, parsed, failed
        )
    ''')
    
    # Create parsed_data table to store extracted CV information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parsed_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cv_id INTEGER NOT NULL UNIQUE,
            personal_info TEXT NOT NULL, -- JSON
            professional_summary TEXT, -- JSON
            education TEXT NOT NULL, -- JSON
            work_experience TEXT NOT NULL, -- JSON
            skills TEXT NOT NULL, -- JSON
            certifications TEXT, -- JSON
            projects TEXT, -- JSON
            languages TEXT, -- JSON
            raw_json TEXT NOT NULL, -- Complete JSON response
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cv_id) REFERENCES cvs(id) ON DELETE CASCADE
        )
    ''')
    
    # Create search index table for faster queries
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS search_index (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cv_id INTEGER NOT NULL,
            searchable_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cv_id) REFERENCES cvs(id) ON DELETE CASCADE
        )
    ''')
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cvs_filename ON cvs(filename)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cvs_status ON cvs(status)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_parsed_data_cv_id ON parsed_data(cv_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_search_index_cv_id ON search_index(cv_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_search_index_text ON search_index(searchable_text)')
    
    conn.commit()
    conn.close()

def insert_cv(filename, file_path):
    """Insert a new CV record."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO cvs (filename, file_path, status)
            VALUES (?, ?, ?)
        ''', (filename, file_path, 'pending'))
        conn.commit()
        cv_id = cursor.lastrowid
        conn.close()
        return cv_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def update_cv_status(cv_id, status, parsed_at=None):
    """Update CV status."""
    conn = get_connection()
    cursor = conn.cursor()
    if parsed_at:
        cursor.execute('''
            UPDATE cvs SET status = ?, parsed_at = ? WHERE id = ?
        ''', (status, parsed_at, cv_id))
    else:
        cursor.execute('''
            UPDATE cvs SET status = ? WHERE id = ?
        ''', (status, cv_id))
    conn.commit()
    conn.close()

def insert_parsed_data(cv_id, parsed_json):
    """Insert parsed CV data into the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    personal_info = json.dumps(parsed_json.get('personal_info', {}))
    professional_summary = json.dumps(parsed_json.get('professional_summary', {}))
    education = json.dumps(parsed_json.get('education', []))
    work_experience = json.dumps(parsed_json.get('work_experience', []))
    skills = json.dumps(parsed_json.get('skills', []))
    certifications = json.dumps(parsed_json.get('certifications', []))
    projects = json.dumps(parsed_json.get('projects', []))
    languages = json.dumps(parsed_json.get('languages', []))
    raw_json = json.dumps(parsed_json)
    
    cursor.execute('''
        INSERT INTO parsed_data 
        (cv_id, personal_info, professional_summary, education, work_experience, 
         skills, certifications, projects, languages, raw_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (cv_id, personal_info, professional_summary, education, work_experience,
          skills, certifications, projects, languages, raw_json))
    
    conn.commit()
    conn.close()

def get_all_cvs():
    """Retrieve all CV records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, filename, uploaded_at, parsed_at, status
        FROM cvs
        ORDER BY uploaded_at DESC
    ''')
    results = cursor.fetchall()
    conn.close()
    return results

def get_cv_details(cv_id):
    """Retrieve detailed information about a specific CV."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, filename, uploaded_at, parsed_at, status FROM cvs WHERE id = ?', (cv_id,))
    cv = cursor.fetchone()
    
    if not cv:
        conn.close()
        return None
    
    cursor.execute('SELECT raw_json FROM parsed_data WHERE cv_id = ?', (cv_id,))
    parsed = cursor.fetchone()
    
    conn.close()
    
    cv_dict = dict(cv)
    if parsed:
        cv_dict['parsed_data'] = json.loads(parsed['raw_json'])
    
    return cv_dict

def search_cvs(query, field=None):
    """Search CVs by name, skills, or other criteria."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query_lower = f"%{query.lower()}%"
    
    if field == 'name':
        cursor.execute('''
            SELECT DISTINCT c.id, c.filename, c.uploaded_at, c.parsed_at, c.status
            FROM cvs c
            JOIN parsed_data pd ON c.id = pd.cv_id
            WHERE LOWER(json_extract(pd.personal_info, '$.full_name')) LIKE ?
            ORDER BY c.uploaded_at DESC
        ''', (query_lower,))
    elif field == 'skills':
        cursor.execute('''
            SELECT DISTINCT c.id, c.filename, c.uploaded_at, c.parsed_at, c.status
            FROM cvs c
            JOIN parsed_data pd ON c.id = pd.cv_id
            WHERE LOWER(pd.skills) LIKE ?
            ORDER BY c.uploaded_at DESC
        ''', (query_lower,))
    elif field == 'email':
        cursor.execute('''
            SELECT DISTINCT c.id, c.filename, c.uploaded_at, c.parsed_at, c.status
            FROM cvs c
            JOIN parsed_data pd ON c.id = pd.cv_id
            WHERE LOWER(json_extract(pd.personal_info, '$.email')) LIKE ?
            ORDER BY c.uploaded_at DESC
        ''', (query_lower,))
    else:
        # General search across all fields
        cursor.execute('''
            SELECT DISTINCT c.id, c.filename, c.uploaded_at, c.parsed_at, c.status
            FROM cvs c
            JOIN parsed_data pd ON c.id = pd.cv_id
            WHERE LOWER(pd.raw_json) LIKE ?
            ORDER BY c.uploaded_at DESC
        ''', (query_lower,))
    
    results = cursor.fetchall()
    conn.close()
    return results

def delete_cv(cv_id):
    """Delete a CV and its associated data."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM cvs WHERE id = ?', (cv_id,))
    conn.commit()
    conn.close()

def get_statistics():
    """Get database statistics."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total FROM cvs')
    total_cvs = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as parsed FROM cvs WHERE status = ?', ('parsed',))
    parsed_cvs = cursor.fetchone()['parsed']
    
    cursor.execute('SELECT COUNT(*) as failed FROM cvs WHERE status = ?', ('failed',))
    failed_cvs = cursor.fetchone()['failed']
    
    conn.close()
    
    return {
        'total_cvs': total_cvs,
        'parsed_cvs': parsed_cvs,
        'failed_cvs': failed_cvs,
        'pending_cvs': total_cvs - parsed_cvs - failed_cvs
    }
