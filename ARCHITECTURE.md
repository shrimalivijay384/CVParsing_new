# CV Parsing System - Architecture & Flow Diagrams

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER BROWSER (Frontend)                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  HTML Template (index.html) - 350 lines                │    │
│  │  - Upload section with drag-drop                       │    │
│  │  - Statistics dashboard                                │    │
│  │  - Search bar and filters                              │    │
│  │  - CV list with actions                                │    │
│  │  - Detail modal for viewing                            │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  CSS Styling (style.css) - 450 lines                   │    │
│  │  - Responsive layout                                   │    │
│  │  - Modern design system                                │    │
│  │  - Color scheme and typography                         │    │
│  │  - Mobile optimization                                 │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  JavaScript Logic (main.js) - 380 lines                │    │
│  │  - File upload handling                                │    │
│  │  - API calls (fetch)                                   │    │
│  │  - Real-time UI updates                                │    │
│  │  - Modal management                                    │    │
│  │  - Search functionality                                │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP/JSON
┌─────────────────────────────────────────────────────────────────┐
│                    FLASK BACKEND (app/__init__.py)              │
│                          540 lines                               │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Route Handlers                                         │    │
│  │  • POST /upload      → Save file, insert CV record    │    │
│  │  • POST /parse/<id>  → Parse and validate             │    │
│  │  • GET  /cv/<id>     → Retrieve with parsed data      │    │
│  │  • GET  /search      → Multi-field search             │    │
│  │  • GET  /stats       → Statistics                     │    │
│  │  • DELETE /delete    → Remove CV and data             │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              ↕ Processing
┌─────────────────────────────────────────────────────────────────┐
│              CV PARSER MODULE (app/cv_parser.py)                │
│                          220 lines                               │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Text Extraction                                        │    │
│  │  • PDF → PyPDF2 → Raw Text                             │    │
│  │  • TXT → Direct Read                                   │    │
│  │  • DOCX → python-docx → Text                           │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Gemini API Integration                                 │    │
│  │  • API Key: Environment variable                       │    │
│  │  • Model: gemini-2.0-flash                             │    │
│  │  • Temperature: 0.1 (consistent output)                │    │
│  │  • Response: Strict JSON schema                        │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Validation                                             │    │
│  │  • Schema compliance check                             │    │
│  │  • Required fields verification                        │    │
│  │  • Type checking                                       │    │
│  │  • Error handling                                      │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              ↕ Data Storage
┌─────────────────────────────────────────────────────────────────┐
│          DATABASE MODULE (app/models/database.py)               │
│                          280 lines                               │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  SQLite Operations                                      │    │
│  │  • Insert CV records                                   │    │
│  │  • Store parsed JSON                                   │    │
│  │  • Update status                                       │    │
│  │  • Search queries                                      │    │
│  │  • Statistics retrieval                                │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              ↕ Persistence
┌─────────────────────────────────────────────────────────────────┐
│                    SQLite Database (cv_database.db)             │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │  CVs Table      │  │  Parsed Data     │  │  Search Index │ │
│  │  ─────────────  │  │  ────────────    │  │  ─────────── │ │
│  │  id             │  │  id              │  │  id           │ │
│  │  filename       │  │  cv_id (FK)      │  │  cv_id (FK)   │ │
│  │  uploaded_at    │  │  personal_info   │  │  searchable   │ │
│  │  parsed_at      │  │  education       │  │  text         │ │
│  │  file_path      │  │  work_experience │  │  created_at   │ │
│  │  status         │  │  skills          │  │  (indexed)    │ │
│  │  (indexed)      │  │  certifications  │  │               │ │
│  │                 │  │  projects        │  │               │ │
│  │                 │  │  languages       │  │               │ │
│  │                 │  │  raw_json        │  │               │ │
│  │                 │  │  (4 indexes)     │  │               │ │
│  └─────────────────┘  └──────────────────┘  └───────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────────┐
│              FILE STORAGE (uploads/ folder)                     │
│  • Original CV files (PDF, TXT, DOCX)                          │
│  • Timestamp-based naming                                       │
│  • Maximum 10MB per file                                        │
└─────────────────────────────────────────────────────────────────┘
```

## CV Processing Pipeline

```
START
  │
  ├─→ [1] USER UPLOADS FILE
  │        │
  │        ├─→ Validate: Type check (PDF/TXT/DOCX)
  │        ├─→ Validate: Size check (< 10MB)
  │        ├─→ Sanitize: Filename
  │        ├─→ Save: To uploads/ folder
  │        └─→ Database: Insert CV record (status: pending)
  │
  ├─→ [2] USER CLICKS PARSE
  │        │
  │        ├─→ Extract Text:
  │        │   • PDF → PyPDF2 reads pages
  │        │   • TXT → Direct read
  │        │   • DOCX → python-docx reads
  │        │
  │        ├─→ API Call to Gemini:
  │        │   • Build prompt with schema
  │        │   • Send CV text
  │        │   • Temperature: 0.1
  │        │   • Expect JSON response
  │        │
  │        ├─→ Parse Response:
  │        │   • Extract JSON from API
  │        │   • Validate schema compliance
  │        │   • Check required fields
  │        │
  │        ├─→ Validate Data:
  │        │   • personal_info: Check full_name
  │        │   • Arrays: education, experience, skills
  │        │   • Types: strings, objects, arrays
  │        │
  │        ├─→ Store in Database:
  │        │   • parsed_data table
  │        │   • Split by category
  │        │   • Store raw_json backup
  │        │   • Update CV status: parsed
  │        │
  │        └─→ Return: Success response with data
  │
  ├─→ [3] USER VIEWS DETAILS
  │        │
  │        ├─→ Fetch: Get CV with parsed_data
  │        ├─→ Format: Organize by sections
  │        ├─→ Display:
  │        │   • Personal info cards
  │        │   • Education list
  │        │   • Work experience timeline
  │        │   • Skills grid
  │        │   • Certifications
  │        │   • Projects
  │        │   • Languages
  │        │   • Raw JSON
  │        │
  │        └─→ Modal: Show in formatted dialog
  │
  ├─→ [4] USER SEARCHES
  │        │
  │        ├─→ Input: Query + optional field
  │        ├─→ Database: SQL search
  │        │   • LIKE operator for text search
  │        │   • JSON extraction for fields
  │        │   • Index-based lookup
  │        │
  │        ├─→ Results: List matching CVs
  │        └─→ Display: Update CV list
  │
  ├─→ [5] USER DELETES CV
  │        │
  │        ├─→ File: Delete from uploads/
  │        ├─→ Database: Delete from cvs (cascades to parsed_data)
  │        └─→ Update: Refresh UI
  │
  └─→ [6] STATISTICS UPDATE
           │
           ├─→ Count: Total CVs
           ├─→ Count: Parsed CVs
           ├─→ Count: Pending CVs
           ├─→ Count: Failed CVs
           └─→ Display: Dashboard cards

END
```

## Data Flow Diagram

```
┌──────────────┐
│   CV File    │ (PDF/TXT/DOCX)
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│  Text Extraction     │
│ (PyPDF2/docx/read)   │
└──────┬───────────────┘
       │
       ▼ (Raw Text)
┌──────────────────────┐
│   Gemini API Call    │
│  (gemini-2.0-flash)  │
└──────┬───────────────┘
       │
       ▼ (JSON Response)
┌──────────────────────┐
│  JSON Validation     │
│  (Schema Check)      │
└──────┬───────────────┘
       │
    ┌──┴──┐
    │     │
    ▼     ▼
  PASS  FAIL
    │     │
    │     └─→ Status: Failed
    │        (Stop, log error)
    │
    ▼
┌──────────────────────┐
│ Split into Categories│
│ (8 JSON objects)     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────────────────┐
│     Store in Database            │
│ ├─ personal_info                │
│ ├─ professional_summary          │
│ ├─ education                     │
│ ├─ work_experience               │
│ ├─ skills                        │
│ ├─ certifications                │
│ ├─ projects                      │
│ ├─ languages                     │
│ └─ raw_json (backup)             │
└──────┬───────────────────────────┘
       │
       ▼
┌──────────────────────┐
│ Update CV Status     │
│ status: "parsed"     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Return to Frontend   │
│ (JSON response)      │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Display to User      │
│ (Formatted HTML)     │
└──────────────────────┘
```

## Database Schema Relationships

```
┌─────────────────────┐
│      CVs Table      │
├─────────────────────┤
│ id (PK)             │◄─────┐
│ filename (UNIQUE)   │      │
│ uploaded_at         │      │ (Foreign Key)
│ parsed_at           │      │
│ file_path           │      │
│ status              │      │
└─────────────────────┘      │
                             │
                             │
           ┌─────────────────────────────┐
           │   Parsed Data Table         │
           ├─────────────────────────────┤
           │ id (PK)                     │
           │ cv_id (FK, UNIQUE)          │──────┐
           │ personal_info (JSON)        │      │
           │ professional_summary (JSON) │      │
           │ education (JSON)            │      │
           │ work_experience (JSON)      │      │
           │ skills (JSON)               │      │
           │ certifications (JSON)       │      │
           │ projects (JSON)             │      │
           │ languages (JSON)            │      │
           │ raw_json (JSON)             │      │
           │ created_at                  │      │
           └─────────────────────────────┘      │
                                                │
                                        ┌───────▼──────────┐
                                        │ Search Index     │
                                        ├──────────────────┤
                                        │ id (PK)          │
                                        │ cv_id (FK)       │
                                        │ searchable_text  │
                                        │ created_at       │
                                        └──────────────────┘

Cascade Delete:
  Delete from cvs → automatically delete from parsed_data → auto delete search_index
```

## Request/Response Flow

```
UPLOAD FLOW:
┌─────────────┐                    ┌──────────────┐
│   Browser   │                    │  Flask App   │
└─────────────┘                    └──────────────┘
      │                                   │
      │  POST /upload                     │
      │  (multipart/form-data)            │
      ├──────────────────────────────────►│
      │                                   │ Validate file
      │                                   │ Save to disk
      │                                   │ Insert CV record
      │  200 OK                           │
      │  {cv_id, filename, ...}           │
      │◄──────────────────────────────────┤
      │                                   │


PARSE FLOW:
┌─────────────┐                    ┌──────────────┐       ┌──────────────┐
│   Browser   │                    │  Flask App   │       │  Gemini API  │
└─────────────┘                    └──────────────┘       └──────────────┘
      │                                   │                      │
      │  POST /parse/<cv_id>              │                      │
      ├──────────────────────────────────►│                      │
      │                                   │                      │
      │                                   │  Extract text        │
      │                                   │  Build prompt        │
      │                                   │  POST (with schema)  │
      │                                   ├─────────────────────►│
      │                                   │                      │
      │                                   │  JSON response       │
      │                                   │◄─────────────────────┤
      │                                   │  Validate schema     │
      │                                   │  Store in DB         │
      │  200 OK                           │                      │
      │  {parsed_data: {...}}             │                      │
      │◄──────────────────────────────────┤                      │
      │                                   │                      │


SEARCH FLOW:
┌─────────────┐                    ┌──────────────┐       ┌──────────────┐
│   Browser   │                    │  Flask App   │       │   SQLite DB  │
└─────────────┘                    └──────────────┘       └──────────────┘
      │                                   │                      │
      │  GET /search?q=...&field=...     │                      │
      ├──────────────────────────────────►│                      │
      │                                   │                      │
      │                                   │  SELECT * FROM ...   │
      │                                   │  WHERE field LIKE    │
      │                                   ├─────────────────────►│
      │                                   │                      │
      │                                   │  Results (rows)      │
      │                                   │◄─────────────────────┤
      │                                   │  Convert to dict     │
      │  200 OK                           │                      │
      │  {results: [...], count: ...}     │                      │
      │◄──────────────────────────────────┤                      │
      │                                   │                      │
```

## Component Interaction Diagram

```
                    ┌─────────────────────────┐
                    │   User Web Browser      │
                    │  (HTML/CSS/JavaScript)  │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼─────────────┐
                    │   Flask Application     │
                    │ (app/__init__.py - 540) │
                    └─┬──┬──┬──┬──┬──────┬────┘
                      │  │  │  │  │      │
         ┌────────────┘  │  │  │  │      └─────────────┐
         │               │  │  │  │                    │
         ▼               ▼  ▼  ▼  ▼                    ▼
    ┌────────┐    ┌─────────────────┐         ┌──────────────────┐
    │ Upload │    │ Parse & Validate│         │ Search & Retrieve│
    │ Routes │    │  Routes         │         │ Routes           │
    └────┬───┘    └────────┬────────┘         └────────┬─────────┘
         │                 │                           │
         ▼                 ▼                           ▼
    ┌────────────────────────────┐      ┌──────────────────────────┐
    │  CV Parser Module          │      │ Database Module          │
    │ (app/cv_parser.py - 220)   │      │ (app/models/database.py) │
    │                            │      │ (280)                    │
    │ • Text Extraction          │      │ • Insert operations      │
    │ • Gemini API Call          │      │ • Search queries         │
    │ • JSON Validation          │      │ • Status updates         │
    │ • Error Handling           │      │ • Statistics retrieval   │
    └────────┬───────────────────┘      └──────────┬───────────────┘
             │                                      │
             └──────────────┬───────────────────────┘
                            ▼
                    ┌───────────────────┐
                    │  SQLite Database  │
                    │  (cv_database.db) │
                    │ • 3 tables        │
                    │ • 4 indexes       │
                    │ • Relationships   │
                    └───────────────────┘
```

---

These diagrams show the complete system architecture, data flow, and interaction between components.
