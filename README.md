# AI Talent Sourcing - Resume Processing & Candidate Search System

FastAPI backend with Streamlit frontend for processing PDF resumes and intelligent candidate search using vector embeddings and LLM-based extraction.

## Features

### 📄 Document Management
- Upload single or multiple PDF resumes with automatic database storage
- Process documents into searchable FAISS vector embeddings
- Common vectorstore for all resumes with incremental updates
- Real-time processing status tracking with SQLite database
- Bulk processing capabilities for multiple documents

### 🎯 HR Dashboard
- Intelligent candidate search by job requirements
- Skill-based filtering with 20+ predefined data science skills
- LLM-powered candidate information extraction using Groq
- Ranked results with match scores (0-100)
- Comprehensive candidate profiles with contact details
- Executive search report generation
- Interactive progress tracking during search

### 🤖 AI-Powered Features
- HuggingFace embeddings (sentence-transformers/all-mpnet-base-v2)
- Groq LLM (llama-3.1-8b-instant) for candidate data extraction
- FAISS vector similarity matching
- Automated skill matching and scoring
- Resume summary generation

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your Groq API key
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

- **API**: http://localhost:8000 (docs at /docs)
- **Frontend**: http://localhost:8501

## API Endpoints

### Document Management

#### POST /upload_documents
Upload multiple PDF documents and create database entries.

**Request:** Multipart form with multiple PDF files
**Response:**
```json
[
  {
    "doc_id": "uuid",
    "filename": "document.pdf",
    "upload_time": "2024-01-01T00:00:00",
    "extraction_status": "pending",
    "message": "Document uploaded successfully"
  }
]
```

#### POST /upload_document_database
Upload single document (legacy endpoint).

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

#### POST /process_all_pending
Process all pending documents in bulk.

**Response:**
```json
{
  "processed": 5,
  "results": [
    {
      "doc_id": "uuid",
      "filename": "document.pdf",
      "status": "completed",
      "message": "Document processing completed"
    }
  ]
}
```

#### GET /documents/{doc_id}
Get document status and information.

### HR Search Endpoints

#### GET /job_ids
Get available data science job IDs.

**Response:**
```json
{
  "job_ids": [
    "DS001 - Senior Data Scientist",
    "DS002 - Machine Learning Engineer",
    "DS003 - Data Analyst",
    "DS004 - AI Research Scientist",
    "DS005 - Business Intelligence Analyst"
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
      "match_score": 85,
      "resume_summary": "Experienced data scientist..."
    }
  ],
  "total_found": 1,
  "message": "Found 1 matching candidates",
  "markdown_report": null
}
```

#### POST /generate_report
Generate detailed markdown report on demand.

## Frontend Pages

### 📄 Document Upload (Main Page)
- Upload multiple PDF resumes simultaneously
- Real-time processing status with color-coded indicators
- Bulk processing with "Process All Pending" button
- Document statistics dashboard
- Auto-refresh capabilities

### 👔 HR Dashboard
- Select from 5 predefined data science job IDs
- Multi-select from 20+ predefined skills (Python, ML, TensorFlow, etc.)
- Custom skill input with comma separation
- Interactive search with progress tracking
- Candidate rankings table with pandas DataFrame
- Expandable detailed candidate profiles
- On-demand executive report generation
- Search statistics and analytics

## Technology Stack

- **Backend**: FastAPI, SQLite, FAISS
- **Frontend**: Streamlit, Pandas
- **AI/ML**: HuggingFace Transformers, Groq LLM (llama-3.1-8b-instant)
- **Document Processing**: LangChain, PyPDF
- **Embeddings**: sentence-transformers/all-mpnet-base-v2
- **Vector Store**: FAISS with local persistence

## Project Structure

```
AI-Talent-Sourcing/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── documents.db               # SQLite database
│   ├── models/
│   │   ├── __init__.py
│   │   ├── database.py            # Database initialization
│   │   ├── schemas.py             # Document schemas
│   │   └── hr_schemas.py          # HR search schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── document_service.py    # Document processing
│   │   └── search_service.py      # Candidate search
│   ├── vector_stores/
│   │   └── resume_vectorstore/    # FAISS index files
│   └── Resume Database/           # Uploaded PDF files
├── Resume Database/               # Additional resume storage
├── frontend/
│   ├── app.py                     # Main Streamlit app
│   ├── pages/
│   │   └── hr_dashboard.py        # HR search interface
│   ├── requirements.txt
│   └── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Database Schema

```sql
CREATE TABLE documents (
    doc_id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    upload_time TEXT NOT NULL,
    extraction_status TEXT NOT NULL DEFAULT 'pending',
    resume_summary TEXT
);
```

## Usage Workflow

1. **Upload Resumes**: Use main page to upload single/multiple PDF resumes
2. **Process Documents**: Click individual "Process" or "Process All Pending"
3. **HR Search**: Navigate to HR Dashboard page
4. **Configure Search**: Select job ID, required skills, and candidate count
5. **Execute Search**: Get ranked results with match scores
6. **Review Candidates**: Examine detailed profiles and summaries
7. **Generate Report**: Create executive summary report

## Key Features

- **Incremental Vector Store**: All resumes stored in single FAISS index
- **LLM Extraction**: Groq-powered candidate information extraction
- **Smart Scoring**: Skill-based matching with 0-100 scores
- **Bulk Operations**: Process multiple documents simultaneously
- **Real-time Updates**: Live status tracking and progress indicators
- **Comprehensive Profiles**: Contact info, experience, skills, and summaries
- **Executive Reporting**: On-demand detailed markdown reports
- **Caching**: Optimized database caching for faster searches

## Dependencies

```
fastapi
uvicorn
langchain-community==0.3.23
langchain-huggingface==0.3.1
langchain-groq
pypdf==5.9.0
faiss-cpu
python-dotenv
streamlit
requests
sentence-transformers
pandas
langchain==0.3.24
```

## Future Improvements

### 🔄 Reranker Models
- Implement cross-encoder reranking for improved search accuracy
- Fine-tuned rerankers for domain-specific candidate matching
- Multi-stage retrieval with semantic and lexical reranking

### 📂 Resume Categorization
- Automatic classification of resumes by job roles and seniority levels
- Skills taxonomy and competency mapping
- Industry-specific resume categorization

### 📅 Interview Scheduling
- Integrated calendar management for HR teams
- Automated interview slot booking with candidates
- Email notifications and reminders
- Video conferencing integration

### 🎤 Audio Transcribing
- Real-time interview audio transcription
- Support for multiple languages and accents
- Speaker identification and diarization
- Integration with popular video conferencing platforms

### 📊 Analysis of Audio Transcribing & Database Storing
- Sentiment analysis of interview conversations
- Key topic extraction and candidate assessment scoring
- Automated interview summary generation
- Searchable interview transcript database
- Performance analytics and hiring insights

## Contributing

We welcome contributions! Here's how you can help:

### 🚀 Getting Started
1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/AI-Talent-Sourcing.git`
3. Add upstream remote: `git remote add upstream https://github.com/original-repo/AI-Talent-Sourcing.git`
4. Create a feature branch: `git checkout -b feature/your-feature-name`
5. Set up the development environment following the Setup instructions

### 🔄 Syncing with Main
Keep your fork updated with the main repository:

```bash
# Fetch latest changes from upstream
git fetch upstream

# Switch to main branch
git checkout main

# Merge upstream changes
git merge upstream/main

# Push updates to your fork
git push origin main

# Update your feature branch (optional)
git checkout feature/your-feature-name
git rebase main
```

### 💡 Ways to Contribute
- **Bug Fixes**: Report and fix issues
- **Feature Development**: Implement items from Future Improvements
- **Documentation**: Improve README, add code comments
- **Testing**: Add unit tests and integration tests
- **Performance**: Optimize search algorithms and database queries
- **UI/UX**: Enhance Streamlit frontend design

### 📝 Contribution Guidelines
- Follow existing code style and structure
- Add docstrings to new functions and classes
- Test your changes thoroughly
- Update documentation for new features
- Submit pull requests with clear descriptions

### 🐛 Reporting Issues
- Use GitHub Issues to report bugs
- Include steps to reproduce the problem
- Provide system information and error logs
- Suggest potential solutions if possible

### 📧 Contact
For questions or discussions, please open an issue or reach out to the maintainers.