# CV Parsing System - Complete Setup Guide

## Overview

The CV Parsing System is a full-stack Flask web application that:
1. Accepts CV uploads in multiple formats (PDF, TXT, DOCX)
2. Uses Google's Gemini AI to intelligently extract structured data
3. Validates output using a predefined JSON schema
4. Stores everything in SQLite with optimized queries
5. Provides a modern web interface for searching and analysis

## System Requirements

- **Python**: 3.8 or higher
- **RAM**: Minimum 2GB (4GB recommended)
- **Storage**: 100MB minimum (plus space for uploaded CVs)
- **Internet**: Required for Gemini API calls
- **Browser**: Modern browser (Chrome, Firefox, Safari, Edge)

## Setup Instructions

### Option 1: Using the Automated Setup Script (Recommended)

#### On Linux/Mac:
```bash
cd /home/labuser/CVParsing
chmod +x start.sh
./start.sh
```

#### On Windows:
```bash
cd C:\Users\YourUsername\CVParsing
start.bat
```

### Option 2: Manual Setup

#### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### Step 2: Set Gemini API Key
```bash
# Linux/Mac
export GEMINI_API_KEY="your-api-key-here"

# Windows (Command Prompt)
set GEMINI_API_KEY=your-api-key-here

# Windows (PowerShell)
$env:GEMINI_API_KEY="your-api-key-here"
```

#### Step 3: Run the Application
```bash
python run.py
```

## Getting Your Gemini API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account (create one if needed)
3. Click "Create API Key"
4. Copy the generated API key
5. Set it as the GEMINI_API_KEY environment variable

**Note**: The free tier is sufficient for testing and moderate use.

## Application Features

### 📤 Upload CVs
- Drag and drop interface
- Support for PDF, TXT, and DOCX formats
- Automatic file validation
- Maximum file size: 10MB

### 🤖 AI Parsing
- Uses Gemini 2.0 Flash model
- Extracts 8 categories of information
- Structured JSON output
- Validation against schema

### 🔍 Search & Filter
- Search by name, email, or skills
- Field-specific queries
- Real-time results

### 📊 Analytics
- Dashboard with statistics
- CV processing status tracking
- Visual metrics

## Directory Structure

```
CVParsing/
├── app/                          # Main application package
│   ├── __init__.py              # Flask app factory
│   ├── cv_parser.py             # Gemini API integration
│   ├── models/
│   │   └── database.py          # SQLite operations
│   ├── templates/
│   │   └── index.html           # HTML template
│   └── static/
│       ├── css/style.css        # Styling
│       └── js/main.js           # Frontend logic
├── uploads/                      # Uploaded CV files
├── run.py                       # Application entry point
├── requirements.txt             # Dependencies
├── README.md                    # Full documentation
├── start.sh                     # Linux/Mac startup script
├── start.bat                    # Windows startup script
└── .env.example                 # Environment variables template
```

## Database Schema

### CVs Table
Stores metadata about uploaded CV files

**Columns:**
- `id`: Primary key
- `filename`: Name of uploaded file
- `uploaded_at`: Timestamp of upload
- `parsed_at`: Timestamp of parsing completion
- `file_path`: Path to stored file
- `status`: Current status (pending/parsed/failed)

### Parsed Data Table
Stores extracted CV information as JSON

**Columns:**
- `cv_id`: Foreign key to cvs table
- `personal_info`: Name, email, phone, etc.
- `professional_summary`: Career headline and summary
- `education`: Schools, degrees, dates
- `work_experience`: Jobs, positions, achievements
- `skills`: Technical and soft skills
- `certifications`: Professional certifications
- `projects`: Personal or professional projects
- `languages`: Languages and proficiency levels
- `raw_json`: Complete JSON response for reference

## API Endpoints Reference

### Uploads & Management
```
POST   /upload              Upload a CV file
GET    /cvs                 Get all CV records
GET    /cv/<id>             Get CV details and parsed data
DELETE /delete/<id>         Delete CV and data
```

### Processing
```
POST   /parse/<id>          Parse CV using Gemini API
```

### Search & Analysis
```
GET    /search?q=<query>&field=<field>    Search CVs
GET    /stats                              Get statistics
```

## Extracted Data Categories

Each parsed CV contains:

1. **Personal Information**
   - Full name (required)
   - Email address
   - Phone number
   - Location
   - LinkedIn profile
   - GitHub profile
   - Portfolio website

2. **Professional Summary**
   - Professional headline
   - Career summary/objective

3. **Education**
   - Institution name
   - Degree type
   - Field of study
   - Graduation date
   - GPA (if available)

4. **Work Experience**
   - Company name
   - Job title
   - Employment type
   - Start and end dates
   - Job description
   - Key achievements

5. **Skills**
   - Skill name
   - Proficiency level
   - Years of experience

6. **Certifications**
   - Certification name
   - Issuing organization
   - Issue and expiration dates
   - Credential ID

7. **Projects**
   - Project name
   - Description
   - Technologies used
   - Project link
   - Dates

8. **Languages**
   - Language name
   - Proficiency level

## Common Tasks

### Adding a New CV
1. Click the upload box or drag-and-drop a file
2. Wait for confirmation
3. CV will appear in the list with "pending" status

### Parsing a CV
1. Click the "Parse" button next to a pending CV
2. Wait for processing (usually 5-10 seconds)
3. Status will change to "parsed" or "failed"

### Viewing Parsed Data
1. Click "View" button for a parsed CV
2. Data is organized in sections
3. Scroll to see all information
4. Raw JSON available for integration

### Searching CVs
1. Enter search term in the search box
2. (Optional) Select specific field to search
3. Click "Search" button
4. Results update in real-time

### Exporting Data
Currently, you can:
- Copy JSON data from the modal
- Use browser developer tools to export table data
- Access SQLite database directly for bulk export

## Troubleshooting

### Issue: "Import google.generativeai could not be resolved"
**Solution**: This is a VS Code warning. Dependencies will work correctly at runtime.

### Issue: API Key Error
```
Error: The API key is invalid
```
**Solution:**
1. Verify API key is correctly set
2. Check for extra spaces in the key
3. Generate a new key from https://makersuite.google.com/app/apikey

### Issue: PDF Text Extraction Fails
**Solution:**
- Scanned PDFs don't contain extractable text
- Try converting scanned PDF to digital text first
- Use online OCR tools if needed

### Issue: "File already uploaded"
**Solution:**
- A CV with this filename already exists
- Rename the file and try again
- Or delete the existing CV first

### Issue: Port 5000 Already in Use
**Solution:**
```bash
# Change port in run.py or set environment variable
export FLASK_PORT=5001
python run.py
```

### Issue: Database Locked
**Solution:**
```bash
# Close all instances of the application
# Delete cv_database.db if needed
# Restart application
```

## Performance Tips

1. **Batch Processing**: Upload multiple CVs before parsing
2. **Search Optimization**: Use specific fields when possible
3. **Database Maintenance**: Periodically delete old CV records
4. **Cache**: Modern browsers cache static assets

## Security Considerations

1. **API Key**: Never commit to version control
2. **File Uploads**: Validated for type and size
3. **Database**: Store-relative paths, no absolute paths
4. **Production**: Use environment variables, not hardcoded secrets

## Advanced Configuration

### Changing Model
Edit `app/cv_parser.py`:
```python
self.model_name = "gemini-2.0-flash"  # Change to different model
```

### Adjusting Upload Limits
Edit `app/__init__.py`:
```python
MAX_FILE_SIZE = 10 * 1024 * 1024  # Change to desired size
```

### Custom Database Path
Edit `app/models/database.py`:
```python
DATABASE_PATH = Path(__file__).parent.parent.parent / 'custom_path.db'
```

## Next Steps

1. ✅ Set up the application
2. ✅ Get your Gemini API key
3. ✅ Upload and parse sample CVs
4. ✅ Explore search functionality
5. 📊 Consider integrations or custom features

## Support & Resources

- **Gemini API Docs**: https://ai.google.dev/docs
- **Flask Documentation**: https://flask.palletsprojects.com/
- **SQLite Docs**: https://www.sqlite.org/docs.html
- **PyPDF2 Docs**: https://pypdf2.readthedocs.io/

## Version Information

**Current Version**: 1.0.0  
**Last Updated**: January 2026  
**Python Version Required**: 3.8+  
**Flask Version**: 3.0.0+  

---

**Ready to get started?** Run the application using `./start.sh` (Linux/Mac) or `start.bat` (Windows) and visit http://localhost:5000 in your browser!
