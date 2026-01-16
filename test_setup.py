"""
CV Parsing System - Test Suite
Tests to verify the application setup and functionality
"""

import os
import sys
import json
import tempfile
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        import flask
        print("  ✓ Flask")
    except ImportError as e:
        print(f"  ✗ Flask: {e}")
        return False
    
    try:
        import google.generativeai
        print("  ✓ google-generativeai")
    except ImportError as e:
        print(f"  ✗ google-generativeai: {e}")
        return False
    
    try:
        import pypdf
        print("  ✓ pypdf")
    except ImportError as e:
        print(f"  ✗ pypdf: {e}")
        return False
    
    try:
        import docx
        print("  ✓ python-docx")
    except ImportError as e:
        print(f"  ✗ python-docx: {e}")
        return False
    
    return True

def test_directory_structure():
    """Test that required directories exist."""
    print("\nTesting directory structure...")
    base_path = Path(__file__).parent
    
    required_dirs = [
        'app',
        'app/models',
        'app/templates',
        'app/static',
        'app/static/css',
        'app/static/js',
        'uploads'
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        dir_path = base_path / dir_name
        if dir_path.exists():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ - NOT FOUND")
            all_exist = False
    
    return all_exist

def test_files_exist():
    """Test that required files exist."""
    print("\nTesting required files...")
    base_path = Path(__file__).parent
    
    required_files = [
        'app/__init__.py',
        'app/cv_parser.py',
        'app/models/database.py',
        'app/models/__init__.py',
        'app/templates/index.html',
        'app/static/css/style.css',
        'app/static/js/main.js',
        'run.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_exist = True
    for file_name in required_files:
        file_path = base_path / file_name
        if file_path.exists():
            print(f"  ✓ {file_name}")
        else:
            print(f"  ✗ {file_name} - NOT FOUND")
            all_exist = False
    
    return all_exist

def test_database_initialization():
    """Test that database can be initialized."""
    print("\nTesting database initialization...")
    try:
        from app.models.database import init_database, get_statistics
        
        # Create temporary database
        with tempfile.TemporaryDirectory() as tmpdir:
            os.environ['DATABASE_PATH'] = os.path.join(tmpdir, 'test.db')
            init_database()
            stats = get_statistics()
            
            if 'total_cvs' in stats:
                print("  ✓ Database initialized successfully")
                print(f"    - Tables created")
                print(f"    - Initial stats: {stats}")
                return True
            else:
                print("  ✗ Database initialization failed")
                return False
    except Exception as e:
        print(f"  ✗ Database initialization error: {e}")
        return False

def test_api_key():
    """Test that API key is configured."""
    print("\nTesting API configuration...")
    api_key = os.getenv('GEMINI_API_KEY')
    
    if api_key:
        # Only show first 10 characters for security
        masked_key = api_key[:10] + '*' * (len(api_key) - 10)
        print(f"  ✓ GEMINI_API_KEY is set: {masked_key}")
        return True
    else:
        print("  ⚠ GEMINI_API_KEY is not set")
        print("    - Set it with: export GEMINI_API_KEY='your-key'")
        print("    - Get key from: https://makersuite.google.com/app/apikey")
        return False

def test_flask_app():
    """Test that Flask app can be created."""
    print("\nTesting Flask app creation...")
    try:
        from app import create_app
        
        # Create app without API key (won't test parsing)
        app = create_app()
        
        if app:
            print("  ✓ Flask app created successfully")
            print(f"    - App name: {app.name}")
            return True
        else:
            print("  ✗ Failed to create Flask app")
            return False
    except Exception as e:
        print(f"  ✗ Flask app creation error: {e}")
        return False

def test_json_schema():
    """Test that JSON schema is valid."""
    print("\nTesting JSON schema...")
    try:
        from app.cv_parser import CV_PARSING_SCHEMA
        
        if CV_PARSING_SCHEMA and 'properties' in CV_PARSING_SCHEMA:
            properties = CV_PARSING_SCHEMA['properties']
            required_fields = ['personal_info', 'education', 'work_experience', 'skills']
            
            missing = [f for f in required_fields if f not in properties]
            if not missing:
                print("  ✓ JSON schema is valid")
                print(f"    - Total fields: {len(properties)}")
                return True
            else:
                print(f"  ✗ Missing fields: {missing}")
                return False
        else:
            print("  ✗ Invalid schema structure")
            return False
    except Exception as e:
        print(f"  ✗ Schema validation error: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 50)
    print("CV Parsing System - Test Suite")
    print("=" * 50)
    
    results = {
        'Imports': test_imports(),
        'Directory Structure': test_directory_structure(),
        'Required Files': test_files_exist(),
        'Database': test_database_initialization(),
        'API Configuration': test_api_key(),
        'Flask App': test_flask_app(),
        'JSON Schema': test_json_schema()
    }
    
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Application is ready to use.")
        print("\nNext steps:")
        print("  1. Set your API key: export GEMINI_API_KEY='your-key'")
        print("  2. Run: python run.py")
        print("  3. Open: http://localhost:5000")
        return 0
    else:
        print("\n⚠ Some tests failed. Please review the errors above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
