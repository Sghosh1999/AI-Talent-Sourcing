# AI Talent Scout - Document Processing & Resume Search System

FastAPI backend server with Streamlit frontend for processing PDF resumes and intelligent candidate search using vector embeddings and LLM-based extraction.

## Features

### 📄 Document Management
- Upload PDF resumes with automatic database storage
- Process documents into searchable vector embeddings
- Common vectorstore for all resumes (incremental updates)
- Real-time processing status tracking

### 🎯 HR Dashboard
- Intelligent candidate search by job requirements
- Skill-based filtering with predefined data science skills
- LLM-powered candidate information extraction
- Ranked results with match scores
- Comprehensive candidate profiles with contact details

### 🤖 AI-Powered Features
- HuggingFace embeddings for semantic search
- Groq LLM for candidate data extraction
- Vector similarity matching
- Automated skill matching and ranking

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys (Groq API key is included)
```

3. Start the FastAPI backend:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Start the Streamlit frontend (in a new terminal):
```bash
cd frontend
streamlit run app.py
```

- API: http://localhost:8000 (docs at /docs)
- Frontend: http://localhost:8501

## API Endpoints

### Document Management

#### POST /upload_document_database
Upload a PDF document and create database entry.

**Request:** Multipart form with PDF file
**Response:**
```json
{
  "doc_id": "uuid",
  "filename": "document.pdf",
  "upload_time": "2024-01-01T00:00:00",
  "extraction_status": "pending",
  "message": "Document uploaded successfully"
}
```

#### POST /process_documents/{doc_id}
Process document and append to common vector store.

**Response:**
```json
{
  "doc_id": "uuid",
  "filename": "document.pdf",
  "status": "completed",
  "message": "Document processing completed"
}
```

#### GET /documents/{doc_id}
Get document status.

**Response:**
```json
{
  "doc_id": "uuid",
  "filename": "document.pdf",
  "upload_time": "2024-01-01T00:00:00",
  "extraction_status": "completed",
  "message": "Document found"
}
```

### HR Search Endpoints

#### GET /job_ids
Get available data science job IDs.

**Response:**
```json
{
  "job_ids": [
    "DS001 - Senior Data Scientist",
    "DS002 - Machine Learning Engineer",
    "DS003 - Data Analyst"
  ]
}
```

#### POST /search_candidates
Search candidates based on job requirements and skills.

**Request:**
```json
{
  "job_id": "DS001 - Senior Data Scientist",
  "skills": ["Python", "Machine Learning", "TensorFlow"],
  "top_k": 10
}
```

**Response:**
```json
{
  "candidates": [
    {
      "doc_id": "uuid",
      "filename": "resume.pdf",
      "name": "John Doe",
      "phone": "+1-234-567-8900",
      "email": "john@example.com",
      "current_company": "Tech Corp",
      "matching_skills": "Python, Machine Learning, TensorFlow",
      "experience_years": "5 years",
      "match_score": 3
    }
  ],
  "total_found": 1,
  "message": "Found 1 matching candidates"
}
```

## Frontend Pages

### 📄 Document Upload (Main Page)
- Upload PDF resumes
- View processing status
- Track document statistics
- Real-time status updates

### 👔 HR Dashboard
- Select from predefined data science job IDs
- Multi-select skill requirements
- Custom skill input
- Candidate search and ranking
- Detailed candidate profiles
- Match score analytics

## Technology Stack

- **Backend**: FastAPI, SQLite, FAISS
- **Frontend**: Streamlit, Pandas
- **AI/ML**: HuggingFace Transformers, Groq LLM
- **Document Processing**: LangChain, PyPDF
- **Embeddings**: sentence-transformers/all-mpnet-base-v2

## Project Structure

```
AI-Talent-Scout/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py
│   │   ├── schemas.py
│   │   └── hr_schemas.py
│   └── services/
│       ├── __init__.py
│       ├── document_service.py
│       └── search_service.py
├── Resume Database/
├── vector_stores/
├── frontend/
│   ├── app.py
│   ├── pages/
│   │   └── hr_dashboard.py
│   ├── requirements.txt
│   └── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Usage Workflow

1. **Upload Resumes**: Use the main page to upload PDF resumes
2. **Process Documents**: Click process to create vector embeddings
3. **HR Search**: Navigate to HR Dashboard page
4. **Select Job & Skills**: Choose job ID and required skills
5. **Get Ranked Results**: View candidates ranked by skill match
6. **Review Profiles**: Examine detailed candidate information

## Key Features

- **Incremental Vector Store**: All resumes stored in single searchable index
- **LLM Extraction**: Automatic extraction of candidate details
- **Skill Matching**: Intelligent ranking based on skill requirements
- **Real-time Processing**: Live status updates and search results
- **Comprehensive Profiles**: Contact info, experience, and skill matching