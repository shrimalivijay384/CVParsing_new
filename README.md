# CV Parsing System

A user-friendly Flask web application for automated CV parsing using Google's Gemini AI API. The system extracts structured information from CV files, validates the data using JSON schema, and stores everything in SQLite for searching and analysis.

## Features

### 🚀 Core Features
- **Multi-format Upload**: Support for PDF, TXT, and DOCX files
- **AI-Powered Parsing**: Uses Google Gemini 2.0 Flash API for intelligent CV analysis
- **Structured JSON Output**: Guaranteed JSON schema compliance for consistent data extraction
- **SQLite Database**: Persistent storage with indexed queries for fast searching
- **Advanced Search**: Search by name, email, skills, and more
- **Statistics Dashboard**: Real-time overview of CV processing status
- **User-Friendly Interface**: Modern, responsive web interface

### 📊 Extracted Data
The system extracts and organizes the following information from CVs:

- **Personal Information**: Name, email, phone, location, LinkedIn, GitHub, portfolio
- **Professional Summary**: Headline and professional overview
- **Education**: Institutions, degrees, fields of study, dates, GPA
- **Work Experience**: Companies, positions, dates, descriptions, achievements
- **Skills**: Skill names, proficiency levels, years of experience
- **Certifications**: Certification names, organizations, dates, credential IDs
- **Projects**: Project names, descriptions, technologies, links, dates
- **Languages**: Languages spoken and proficiency levels

### 🔐 Security Features
- **User Authentication**: Secure login/registration with password hashing (PBKDF2-SHA256)
- **Role-Based Access Control**: 4 predefined roles (Admin, Analyst, Recruiter, Viewer)
- **Permission System**: Granular permissions for all operations (view, parse, upload, delete, manage users)
- **Session Management**: Secure HTTP-only cookies with 24-hour expiration
- **User Management**: Admin interface to manage users, roles, and access levels
- **Account Activation**: Admins can activate/deactivate user accounts
- **Password Security**: Strong password requirements and secure storage
- **Audit Trail**: Last login tracking and admin action logging

## Project Structure

```
CVParsing/
├── app/
│   ├── __init__.py              # Flask app factory and routes
│   ├── cv_parser.py             # Gemini API integration and CV parsing logic
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py          # SQLite database operations
│   ├── templates/
│   │   └── index.html           # Main HTML template
│   └── static/
│       ├── css/
│       │   └── style.css        # Styling
│       └── js/
│           └── main.js          # Frontend JavaScript
├── uploads/                      # Uploaded CV files (created at runtime)
├── run.py                        # Application entry point
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Google Gemini API key (free tier available at https://makersuite.google.com/app/apikey)

### Step 1: Clone or Setup the Project

```bash
cd /home/labuser/CVParsing
```

### Step 2: Create Virtual Environment (Optional but Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Google Gemini API Key

Get your free API key from: https://makersuite.google.com/app/apikey

Then set it as an environment variable:

```bash
# On Linux/Mac
export GEMINI_API_KEY="your-api-key-here"

# On Windows (Command Prompt)
set GEMINI_API_KEY=your-api-key-here

# On Windows (PowerShell)
$env:GEMINI_API_KEY="your-api-key-here"
```

### Step 5: Initialize Admin User (First Time Setup)

For the first time, initialize an admin user:

```bash
python init_admin.py
```

Follow the prompts to create your admin account. You'll need:
- Admin username
- Admin email
- Strong password (minimum 8 characters)

### Step 6: Run the Application

```bash
python run.py
```

The application will start on `http://localhost:5000`

### Step 7: Login to Dashboard

1. Go to http://localhost:5000/auth/login
2. Login with your admin credentials created in Step 5
3. You're now authenticated and can access all admin features

## Security Setup

### First-Time Setup

1. **Create Admin User**: Run `python init_admin.py` to create your first admin account
2. **Set Environment Variables**: Configure `SECRET_KEY` for production
3. **Enable HTTPS**: Use HTTPS in production environments (see AUTHENTICATION_SETUP.md)
4. **Regular Backups**: Backup your `cvs.db` database regularly

### User Management

- **Create Users**: Admin can create new users via the User Management interface
- **Assign Roles**: Choose appropriate role for each user (Admin, Analyst, Recruiter, or Viewer)
- **Manage Access**: Deactivate/activate users as needed

### Important Security Notes

- ⚠️ **Change SECRET_KEY**: Before production deployment, set a unique `SECRET_KEY` via environment variables
- ⚠️ **HTTPS Required**: Always use HTTPS in production (set `SESSION_COOKIE_SECURE=True`)
- ⚠️ **Regular Updates**: Keep the application and dependencies updated for security patches
- ⚠️ **Database Backups**: Regularly backup the SQLite database

### For More Details

See [AUTHENTICATION_SETUP.md](AUTHENTICATION_SETUP.md) and [SECURITY_GUIDE.md](SECURITY_GUIDE.md) for comprehensive security documentation.

## Usage

### 1. Upload a CV
- Click the upload area or drag-and-drop a CV file (PDF, TXT, or DOCX)
- The file will be saved and added to the database with "pending" status

### 2. Parse the CV
- Click the "Parse" button next to the uploaded CV
- The system will send the CV text to Gemini API for analysis
- The extracted data will be validated and stored in the database
- Status will change to "parsed" or "failed"

### 3. View Parsed Data
- Click "View" button for parsed CVs to see all extracted information
- Data is displayed in organized sections with formatted tables
- Raw JSON is also available for integration with other systems

### 4. Search & Filter
- Use the search box to find CVs by name, email, or skills
- Select a specific field to narrow down your search
- Results update in real-time in the CV list

### 5. Manage CVs
- Delete CVs with the "Delete" button (removes file and database records)
- View real-time statistics of all processed CVs

## API Endpoints

### File Management
- `POST /upload` - Upload a CV file
- `GET /cvs` - Get list of all CVs
- `GET /cv/<cv_id>` - Get detailed CV information
- `DELETE /delete/<cv_id>` - Delete a CV

### Processing
- `POST /parse/<cv_id>` - Parse a CV using Gemini API

### Search & Analysis
- `GET /search?q=<query>&field=<field>` - Search CVs
- `GET /stats` - Get database statistics

## Database Schema

### CVs Table
```sql
CREATE TABLE cvs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT UNIQUE NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    parsed_at TIMESTAMP,
    file_path TEXT NOT NULL,
    status TEXT DEFAULT 'pending'  -- pending, parsed, failed
);
```

### Parsed Data Table
```sql
CREATE TABLE parsed_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cv_id INTEGER NOT NULL UNIQUE,
    personal_info TEXT NOT NULL,  -- JSON
    professional_summary TEXT,     -- JSON
    education TEXT NOT NULL,       -- JSON
    work_experience TEXT NOT NULL, -- JSON
    skills TEXT NOT NULL,          -- JSON
    certifications TEXT,           -- JSON
    projects TEXT,                 -- JSON
    languages TEXT,                -- JSON
    raw_json TEXT NOT NULL,        -- Complete JSON response
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cv_id) REFERENCES cvs(id)
);
```

## Gemini API Integration

The system uses the **Gemini 2.0 Flash** model for efficient CV parsing:

- **Temperature**: 0.1 (for consistent, deterministic output)
- **Response Format**: Strictly enforced JSON schema
- **Speed**: Fast processing (Flash model)
- **Cost**: Free tier available

### JSON Schema
The extracted data strictly adheres to the defined schema in `cv_parser.py`, ensuring:
- Consistent data structure across all CVs
- Valid JSON validation
- Easy integration with downstream systems
- Type-safe data handling

## Troubleshooting

### API Key Not Working
1. Verify your API key is correct
2. Check that it's properly set as environment variable
3. Ensure you have internet connection for API calls

### Upload Fails
- Check file size (max 10MB)
- Verify file format is PDF, TXT, or DOCX
- Ensure `uploads/` folder has write permissions

### Parsing Fails
- Check API key is valid
- Verify CV text is extractable (for PDFs, ensure they're not scanned images)
- Check application logs for detailed error messages

### Database Errors
- Delete `cv_database.db` to reinitialize database
- Ensure write permissions in the application directory

## Performance Considerations

- **Database Indexing**: Searches are optimized with indexes on frequently queried fields
- **JSON Storage**: Parsed data is stored as JSON for flexibility and fast retrieval
- **Batch Processing**: Can be extended for processing multiple CVs in parallel
- **Caching**: Implement caching layer for frequently accessed CVs

## Security Notes

- Store API keys securely, never commit to version control
- Validate all file uploads
- Sanitize user input in search queries
- Use HTTPS in production
- Implement rate limiting for API endpoints

## Future Enhancements

- [ ] Batch processing for multiple CVs
- [ ] Export functionality (CSV, Excel)
- [ ] Advanced filtering and analytics
- [ ] User authentication
- [ ] Resume ranking/scoring
- [ ] Skill recommendations
- [ ] Integration with job postings
- [ ] API for third-party applications

## License

This project is provided as-is for educational and commercial use.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review application logs in terminal
3. Verify all dependencies are installed correctly
4. Ensure proper environment setup

## Version History

### Version 1.0 (Current)
- Initial release
- Multi-format CV upload
- AI-powered parsing with Gemini API
- SQLite storage
- Search functionality
- Statistics dashboard
- Responsive UI

---

**Built with**: Flask, Google Gemini API, SQLite, PyPDF2, Python-docx
**Last Updated**: January 2026
