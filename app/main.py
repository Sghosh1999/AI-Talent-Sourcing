from fastapi import FastAPI, HTTPException, UploadFile, File
from typing import List
from fastapi.responses import JSONResponse
import sqlite3
import os
from datetime import datetime
from typing import Optional
import uuid
from services.document_service import DocumentService
from services.search_service import SearchService
from models.database import init_db
from models.schemas import DocumentResponse, ProcessResponse
from models.hr_schemas import SearchRequest, SearchResponse, CandidateInfo


app = FastAPI(title="Document Processing API", version="1.0.0")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

document_service = DocumentService()
search_service = SearchService()

@app.post("/upload_documents", response_model=List[DocumentResponse])
async def upload_multiple_documents(files: List[UploadFile] = File(...)):
    """Upload multiple documents and create database entries"""
    results = []
    
    for file in files:
        if not file.filename.endswith('.pdf'):
            results.append(DocumentResponse(
                doc_id="",
                filename=file.filename,
                upload_time="",
                extraction_status="failed",
                message=f"Skipped {file.filename}: Only PDF files are allowed"
            ))
            continue
        
        try:
            # Check if filename already exists
            conn = sqlite3.connect('documents.db')
            cursor = conn.cursor()
            cursor.execute("SELECT doc_id FROM documents WHERE filename = ?", (file.filename,))
            existing = cursor.fetchone()
            
            if existing:
                conn.close()
                results.append(DocumentResponse(
                    doc_id="",
                    filename=file.filename,
                    upload_time="",
                    extraction_status="failed",
                    message=f"File '{file.filename}' already exists in database"
                ))
                continue
            
            doc_id = str(uuid.uuid4())
            upload_time = datetime.now().isoformat()
            
            # Save file to Resume Database folder
            file_path = f"Resume Database/{file.filename}"
            os.makedirs("Resume Database", exist_ok=True)
            
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Insert into database
            cursor.execute("""
                INSERT INTO documents (doc_id, filename, upload_time, extraction_status)
                VALUES (?, ?, ?, ?)
            """, (doc_id, file.filename, upload_time, 'pending'))
            conn.commit()
            conn.close()
            
            results.append(DocumentResponse(
                doc_id=doc_id,
                filename=file.filename,
                upload_time=upload_time,
                extraction_status='pending',
                message="Document uploaded successfully"
            ))
        
        except Exception as e:
            results.append(DocumentResponse(
                doc_id="",
                filename=file.filename,
                upload_time="",
                extraction_status="failed",
                message=f"Upload failed: {str(e)}"
            ))
    
    return results

@app.post("/upload_document_database", response_model=DocumentResponse)
async def upload_document_database(file: UploadFile = File(...)):
    """Upload single document (legacy endpoint)"""
    results = await upload_multiple_documents([file])
    return results[0]

@app.post("/process_documents/{doc_id}", response_model=ProcessResponse)
async def process_documents(doc_id: str):
    """Process document and create vector store"""
    try:
        # Get document info from database
        conn = sqlite3.connect('documents.db')
        cursor = conn.cursor()
        cursor.execute("SELECT filename FROM documents WHERE doc_id = ?", (doc_id,))
        result = cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="Document not found")
        
        filename = result[0]
        file_path = f"Resume Database/{filename}"
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        # Update status to processing
        cursor.execute("UPDATE documents SET extraction_status = ? WHERE doc_id = ?", 
                      ('processing', doc_id))
        conn.commit()
        
        # Process document and generate summary
        success, summary = await document_service.process_document(file_path, doc_id)
        
        # Update status and summary
        status = 'completed' if success else 'failed'
        cursor.execute("UPDATE documents SET extraction_status = ?, resume_summary = ? WHERE doc_id = ?", 
                      (status, summary, doc_id))
        conn.commit()
        conn.close()
        
        return ProcessResponse(
            doc_id=doc_id,
            filename=filename,
            status=status,
            message=f"Document processing {'completed' if success else 'failed'}"
        )
    
    except Exception as e:
        # Update status to failed
        conn = sqlite3.connect('documents.db')
        cursor = conn.cursor()
        cursor.execute("UPDATE documents SET extraction_status = ? WHERE doc_id = ?", 
                      ('failed', doc_id))
        conn.commit()
        conn.close()
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@app.get("/documents/{doc_id}", response_model=DocumentResponse)
async def get_document_status(doc_id: str):
    """Get document status"""
    conn = sqlite3.connect('documents.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE doc_id = ?", (doc_id,))
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return DocumentResponse(
        doc_id=result[0],
        filename=result[1],
        upload_time=result[2],
        extraction_status=result[3],
        message="Document found"
    )

@app.get("/job_ids")
async def get_job_ids():
    """Get available job IDs"""
    job_ids = [
        "DS001 - Senior Data Scientist",
        "DS002 - Machine Learning Engineer", 
        "DS003 - Data Analyst",
        "DS004 - AI Research Scientist",
        "DS005 - Business Intelligence Analyst"
    ]
    return {"job_ids": job_ids}

@app.post("/search_candidates", response_model=SearchResponse)
async def search_candidates(request: SearchRequest):
    """Search candidates based on job requirements and skills"""
    try:
        candidates, markdown_report = search_service.search_resumes(request.job_id, request.skills, request.top_k)
        
        candidate_list = [
            CandidateInfo(
                doc_id=c['doc_id'],
                filename=c['filename'],
                name=c.get('name', 'Not found'),
                phone=c.get('phone', 'Not found'),
                email=c.get('email', 'Not found'),
                current_company=c.get('current_company', 'Not found'),
                matching_skills=c.get('matching_skills', 'Not found'),
                experience_years=c.get('experience_years', 'Not found'),
                match_score=c.get('match_score', 0),
                resume_summary=c.get('resume_summary', 'No summary available')
            ) for c in candidates
        ]
        
        return SearchResponse(
            candidates=candidate_list,
            total_found=len(candidate_list),
            message=f"Found {len(candidate_list)} matching candidates",
            markdown_report=markdown_report
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.post("/generate_report")
async def generate_report(request: SearchRequest):
    """Generate detailed markdown report on demand"""
    try:
        conn = sqlite3.connect('documents.db')
        cursor = conn.cursor()
        cursor.execute("SELECT filename, resume_summary FROM documents WHERE extraction_status = 'completed' LIMIT ?", (request.top_k,))
        results = cursor.fetchall()
        conn.close()
        
        summaries = [f"**{filename}**: {summary}" for filename, summary in results if summary]
        report = search_service._generate_markdown_report(request.job_id, request.skills, summaries)
        
        return {"markdown_report": report}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")

@app.post("/process_all_pending")
async def process_all_pending():
    """Process all pending documents"""
    try:
        conn = sqlite3.connect('documents.db')
        cursor = conn.cursor()
        cursor.execute("SELECT doc_id, filename FROM documents WHERE extraction_status = 'pending'")
        pending_docs = cursor.fetchall()
        
        results = []
        for doc_id, filename in pending_docs:
            file_path = f"Resume Database/{filename}"
            
            # Update to processing
            cursor.execute("UPDATE documents SET extraction_status = ? WHERE doc_id = ?", 
                          ('processing', doc_id))
            conn.commit()
            
            # Process document
            success, summary = await document_service.process_document(file_path, doc_id)
            status = 'completed' if success else 'failed'
            
            # Update status and summary
            cursor.execute("UPDATE documents SET extraction_status = ?, resume_summary = ? WHERE doc_id = ?", 
                          (status, summary, doc_id))
            conn.commit()
            
            results.append({
                "doc_id": doc_id,
                "filename": filename,
                "status": status,
                "message": f"Document processing {'completed' if success else 'failed'}"
            })
        
        conn.close()
        return {"processed": len(results), "results": results}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk processing failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)