# CV Parsing System - Complete Documentation

## 🎯 Project Overview

The **CV Parsing System** is a production-ready Flask web application that leverages Google's Gemini AI to automatically extract and structure information from CV files. The system processes CVs through an intelligent pipeline:

```
Upload CV → Extract Text → Parse with Gemini AI → Validate JSON → Store in SQLite
     ↓                                                               ↓
  (PDF/TXT/DOCX)                                            Search & Analyze
```

## 🌟 Key Features

### Smart Upload Management
- **Multi-format Support**: PDF, TXT, DOCX files
- **Drag & Drop Interface**: Intuitive file upload
- **File Validation**: Type and size checking
- **Real-time Status**: Track upload progress

### AI-Powered Parsing
- **Gemini 2.0 Flash Model**: Fast, accurate extraction
- **Structured Output**: Guaranteed JSON format
- **Schema Validation**: Type-safe data extraction
- **Error Handling**: Graceful failure recovery

### Data Storage & Retrieval
- **SQLite Database**: Reliable persistent storage
- **Optimized Queries**: Indexed searches
- **JSON Flexibility**: Stores both parsed and raw data
- **Relationship Management**: Foreign keys and constraints

### Search & Analytics
- **Multi-field Search**: By name, email, skills, etc.
- **Real-time Filtering**: Instant results
- **Statistics Dashboard**: Visual metrics
- **Status Tracking**: Monitor CV processing

### User Interface
- **Modern Design**: Clean, responsive layout
- **Dark/Light Compatible**: Works with all themes
- **Mobile Friendly**: Responsive on all devices
- **Accessibility**: Semantic HTML, ARIA labels

## 📁 Project Structure

```
CVParsing/
├── app/                                  # Main application package
│   ├── __init__.py                      # Flask app factory & routes (540 lines)
│   ├── cv_parser.py                     # Gemini API integration (220 lines)
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py                  # SQLite operations (280 lines)
│   ├── templates/
│   │   └── index.html                   # Main HTML template (350 lines)
│   └── static/
│       ├── css/
│       │   └── style.css                # Styling (450 lines)
│       └── js/
│           └── main.js                  # Frontend logic (380 lines)
├── uploads/                              # Uploaded CV files storage
├── run.py                               # Application entry point
├── requirements.txt                     # Python dependencies
├── README.md                            # User documentation
├── SETUP_GUIDE.md                       # Detailed setup instructions
├── DEPLOYMENT.md                        # Production deployment guide
├── test_setup.py                        # Verification tests
├── start.sh                             # Linux/Mac startup script
├── start.bat                            # Windows startup script
├── .env.example                         # Environment variables template
└── .gitignore                           # Git ignore rules

Total Lines of Code: ~2,200+ lines
Languages: Python (Flask), HTML, CSS, JavaScript
```

## 🔧 Technical Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Flask 3.0.0 | Web framework |
| **AI** | Google Gemini 2.0 Flash | CV parsing & extraction |
| **Database** | SQLite3 | Persistent storage |
| **PDF Processing** | PyPDF2 4.1.2 | Extract text from PDFs |
| **Document Processing** | python-docx 1.0.1 | Extract text from DOCX |
| **Frontend** | HTML/CSS/JavaScript | User interface |
| **Server** | Werkzeug 3.0.0 | WSGI server |

## 🚀 Quick Start

### 1. Clone/Setup
```bash
cd /home/labuser/CVParsing
```

### 2. Get API Key
Visit: https://makersuite.google.com/app/apikey and copy your key

### 3. Run Setup Script
```bash
# Linux/Mac
./start.sh

# Windows
start.bat
```

### 4. Set API Key (if not already set)
```bash
export GEMINI_API_KEY="your-key-here"
```

### 5. Access Application
Open browser to: `http://localhost:5000`

## 📊 Database Schema

### CVs Table
```sql
CREATE TABLE cvs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT UNIQUE NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    parsed_at TIMESTAMP,
    file_path TEXT NOT NULL,
    status TEXT DEFAULT 'pending'
);
```

**Status Values**:
- `pending`: Awaiting parsing
- `parsed`: Successfully parsed
- `failed`: Parsing failed

### Parsed Data Table
```sql
CREATE TABLE parsed_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cv_id INTEGER NOT NULL UNIQUE,
    personal_info TEXT,        -- JSON
    professional_summary TEXT, -- JSON
    education TEXT,            -- JSON
    work_experience TEXT,      -- JSON
    skills TEXT,               -- JSON
    certifications TEXT,       -- JSON
    projects TEXT,             -- JSON
    languages TEXT,            -- JSON
    raw_json TEXT,             -- Complete JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cv_id) REFERENCES cvs(id)
);
```

### Search Index Table
```sql
CREATE TABLE search_index (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cv_id INTEGER NOT NULL,
    searchable_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cv_id) REFERENCES cvs(id)
);
```

## 🔌 API Reference

### Upload Endpoints

**Upload CV File**
```
POST /upload
Content-Type: multipart/form-data

Parameters:
  file: (binary) - CV file (PDF, TXT, or DOCX)

Response:
  {
    "success": true,
    "cv_id": 1,
    "filename": "20260116_120000_resume.pdf",
    "message": "File uploaded successfully"
  }
```

**Get All CVs**
```
GET /cvs

Response:
  {
    "cvs": [
      {
        "id": 1,
        "filename": "resume.pdf",
        "uploaded_at": "2026-01-16 12:00:00",
        "parsed_at": "2026-01-16 12:05:00",
        "status": "parsed"
      }
    ]
  }
```

### Parsing Endpoints

**Parse CV**
```
POST /parse/<cv_id>

Response:
  {
    "success": true,
    "cv_id": 1,
    "parsed_data": { ... },
    "message": "CV parsed successfully"
  }
```

**Get CV Details**
```
GET /cv/<cv_id>

Response:
  {
    "id": 1,
    "filename": "resume.pdf",
    "status": "parsed",
    "parsed_data": {
      "personal_info": {
        "full_name": "John Doe",
        "email": "john@example.com",
        ...
      },
      "education": [...],
      "work_experience": [...],
      ...
    }
  }
```

### Search Endpoints

**Search CVs**
```
GET /search?q=<query>&field=<field>

Parameters:
  q: Search query (required)
  field: Search field (optional) - name, email, skills

Response:
  {
    "results": [...],
    "count": 5
  }
```

**Get Statistics**
```
GET /stats

Response:
  {
    "total_cvs": 10,
    "parsed_cvs": 8,
    "pending_cvs": 1,
    "failed_cvs": 1
  }
```

### Delete Endpoint

**Delete CV**
```
DELETE /delete/<cv_id>

Response:
  {
    "success": true,
    "message": "CV deleted successfully"
  }
```

## 📋 Extracted Data Fields

### Personal Information
- Full Name (required)
- Email Address
- Phone Number
- Location
- LinkedIn Profile
- GitHub Profile
- Portfolio Website

### Professional Summary
- Professional Headline
- Career Summary

### Education
- Institution Name
- Degree Type
- Field of Study
- Start Date
- End Date
- GPA

### Work Experience
- Company Name
- Job Title
- Employment Type
- Location
- Start Date
- End Date
- Job Description
- Key Achievements

### Skills
- Skill Name
- Proficiency Level
- Years of Experience

### Certifications
- Name
- Issuing Organization
- Issue Date
- Expiration Date
- Credential ID

### Projects
- Project Name
- Description
- Technologies Used
- Link
- Dates

### Languages
- Language Name
- Proficiency Level

## 🔐 Security Features

### File Upload Security
- ✅ Type validation (PDF, TXT, DOCX only)
- ✅ Size limit (10MB max)
- ✅ Filename sanitization
- ✅ Timestamp-based file naming

### API Security
- ✅ Environment variable for API key
- ✅ No hardcoded secrets
- ✅ Input validation on all endpoints
- ✅ Error messages don't expose system details

### Database Security
- ✅ SQL injection prevention (parameterized queries)
- ✅ Foreign key constraints
- ✅ Indexed queries
- ✅ Transaction support

## 🧪 Testing

### Run Setup Tests
```bash
python test_setup.py
```

Tests verify:
- Python dependencies
- Directory structure
- Required files
- Database initialization
- API key configuration
- Flask app creation
- JSON schema validity

## 📈 Performance Optimizations

### Database
- Indexed queries on `filename`, `status`, `cv_id`
- Search index table for text queries
- Foreign key constraints for data integrity

### API
- Temperature 0.1 for Gemini (consistent output)
- Timeout handling
- Error recovery

### Frontend
- CSS minification
- JavaScript optimization
- Lazy loading of modals
- Cached static assets

## 🛠️ Configuration

### Environment Variables
```bash
# Required
GEMINI_API_KEY=your-api-key

# Optional
FLASK_ENV=development
FLASK_DEBUG=True
MAX_FILE_SIZE=10485760
HOST=0.0.0.0
PORT=5000
```

### Application Configuration
Edit in `app/__init__.py`:
```python
UPLOAD_FOLDER = Path(__file__).parent.parent / 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
```

## 🚨 Troubleshooting

### Common Issues

**API Key Not Working**
- Verify key from https://makersuite.google.com/app/apikey
- Check for extra spaces
- Ensure environment variable is set

**PDF Text Extraction Fails**
- Scanned PDFs need OCR
- Try uploaded a different PDF
- Use online OCR tool first

**Database Locked**
- Close all app instances
- Delete `cv_database.db`
- Restart application

**Port 5000 in Use**
- Change port in `run.py`
- Or use: `lsof -i :5000` to find process

## 📝 Logging

Application logs can be seen in terminal:
```
[2026-01-16 12:00:00] File uploaded: resume.pdf
[2026-01-16 12:00:01] Starting CV parsing with Gemini API
[2026-01-16 12:00:05] CV parsing completed successfully
[2026-01-16 12:00:05] CV 1 parsed successfully
```

## 🔄 Workflow Examples

### Workflow 1: Simple CV Parsing
```
1. User opens http://localhost:5000
2. Drags CV file to upload box
3. Clicks "Parse" button
4. Waits for processing (5-10 seconds)
5. Clicks "View" to see results
```

### Workflow 2: Batch Processing
```
1. Upload multiple CVs
2. Parse each one
3. Use search to find specific skills
4. Export results from database
```

### Workflow 3: Integration
```
1. Parse CV using API
2. Get JSON response
3. Import into your system
4. Use data for candidate tracking
```

## 📚 Additional Resources

- **Flask Docs**: https://flask.palletsprojects.com/
- **Gemini API**: https://ai.google.dev/docs
- **SQLite**: https://www.sqlite.org/docs.html
- **PyPDF2**: https://pypdf2.readthedocs.io/
- **Python-docx**: https://python-docx.readthedocs.io/

## 🎓 Learning Resources

This project demonstrates:
- Flask web application architecture
- RESTful API design
- Database design and optimization
- Integration with third-party APIs
- HTML/CSS/JavaScript frontend
- Error handling and validation
- Asynchronous operations

## 📞 Support

For issues:
1. Check SETUP_GUIDE.md
2. Review logs in terminal
3. Run `test_setup.py` to verify installation
4. Check API key configuration

## 📄 License

This project is provided as-is for educational and commercial use.

## 🎉 Next Steps

1. ✅ Review documentation
2. ✅ Run setup script
3. ✅ Get Gemini API key
4. ✅ Upload test CV
5. ✅ Parse and analyze data
6. 🚀 Deploy to production

---

**Version**: 1.0.0  
**Last Updated**: January 16, 2026  
**Author**: AI Assistant  
**Status**: Production Ready ✅
