import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
import sqlite3
import json

class CandidateScore(BaseModel):
    name: str = Field(description="Candidate's full name")
    phone: str = Field(description="Phone number")
    email: str = Field(description="Email address")
    current_company: str = Field(description="Current or most recent company")
    experience_years: str = Field(description="Years of experience as string")
    matching_skills: str = Field(description="Comma-separated matching skills as string")
    match_score: int = Field(description="Match score from 0-100")

class SearchService:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
        self.vectorstore_path = "vector_stores/resume_vectorstore"
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            max_tokens=1000,
            timeout=10,
            max_retries=1,
            api_key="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"
        )
        self.parser = JsonOutputParser(pydantic_object=CandidateScore)
        self._vectorstore = None
        self._db_cache = {}
        
    def search_resumes(self, job_id: str, skills: list, top_k: int = 10):
        """Search resumes based on job requirements and skills"""
        try:
            # Load vectorstore once and cache
            if self._vectorstore is None:
                if not os.path.exists(self.vectorstore_path):
                    return [], None
                self._vectorstore = FAISS.load_local(self.vectorstore_path, self.embeddings, allow_dangerous_deserialization=True)
            
            # Create optimized search query
            query = " ".join(skills)  # Simplified query
            
            # Search with exact top_k needed
            docs = self._vectorstore.similarity_search(query, k=top_k * 2)
            
            # Extract unique doc_ids efficiently
            doc_ids = list(dict.fromkeys([doc.metadata['doc_id'] for doc in docs]))
            
            # Batch database query
            if not self._db_cache:
                self._load_db_cache()
            
            results = []
            summaries = []
            
            # Process only top candidates
            for doc_id in doc_ids[:top_k]:
                if doc_id in self._db_cache:
                    filename, summary = self._db_cache[doc_id]
                    
                    # Get first chunk only for speed
                    doc_chunk = next((doc.page_content for doc in docs if doc.metadata['doc_id'] == doc_id), "")
                    
                    # Quick scoring using summary only
                    candidate_info = self._quick_score_resume(summary or doc_chunk[:1000], skills)
                    if candidate_info:
                        candidate_info['doc_id'] = doc_id
                        candidate_info['filename'] = filename
                        candidate_info['resume_summary'] = summary or "No summary available"
                        results.append(candidate_info)
                        
                        if summary:
                            summaries.append(f"**{filename}**: {summary[:200]}...")  # Truncate for speed
            
            # Sort by match score
            results.sort(key=lambda x: x.get('match_score', 0), reverse=True)
            
            # Skip report generation for speed (generate on demand)
            return results[:top_k], None
            
        except Exception as e:
            print(f"Search error: {e}")
            return [], None
    
    def _load_db_cache(self):
        """Load all completed documents into cache"""
        conn = sqlite3.connect('documents.db')
        cursor = conn.cursor()
        cursor.execute("SELECT doc_id, filename, resume_summary FROM documents WHERE extraction_status = 'completed'")
        for row in cursor.fetchall():
            self._db_cache[row[0]] = (row[1], row[2])
        conn.close()
    
    def _quick_score_resume(self, text: str, required_skills: list):
        """Quick scoring using LLM for extraction"""
        try:
            # Use LLM for extraction instead of regex
            prompt = PromptTemplate(
                template="""
                Extract the following information from this resume summary:
                - Name (full name of the person)
                - Phone number 
                - Email address
                - Current company
                - Years of experience
                - Skills that match: {skills}
                
                Resume text: {text}
                
                {format_instructions}
                """,
                input_variables=["text", "skills"],
                partial_variables={"format_instructions": self.parser.get_format_instructions()}
            )
            
            chain = prompt | self.llm | self.parser
            result = chain.invoke({
                "text": text[:2000],
                "skills": ", ".join(required_skills)
            })
            
            # Calculate match score
            text_lower = text.lower()
            skill_matches = [skill for skill in required_skills if skill.lower() in text_lower]
            match_score = min(int((len(skill_matches) / len(required_skills)) * 100), 100)
            
            if isinstance(result, dict):
                result['match_score'] = match_score
                # Ensure all fields are strings except match_score
                for key, value in result.items():
                    if key != 'match_score' and isinstance(value, list):
                        result[key] = ", ".join(value)
                return result
            
            return self._get_default_candidate_info()
            
        except Exception as e:
            print(f"Quick scoring error: {e}")
            return self._get_default_candidate_info()
    
    def _score_resume(self, text: str, summary: str, required_skills: list, job_id: str):
        """Score resume using LLM with detailed analysis"""
        prompt = PromptTemplate(
            template="""
            Analyze this resume for the job: {job_id}
            Required skills: {skills}
            
            Resume content: {text}
            Resume summary: {summary}
            
            Extract and score (0-100):
            - Name (as string)
            - Phone number (as string)
            - Email (as string)
            - Current company (as string)
            - Years of experience (as string, e.g., "5 years")
            - Matching skills from required list (as comma-separated string)
            - Overall match score (0-100) based on skills and experience relevance (as integer)
            
            Use "Not found" for missing info. Ensure all fields except match_score are strings.
            
            {format_instructions}
            """,
            input_variables=["text", "summary", "skills", "job_id"],
            partial_variables={"format_instructions": self.parser.get_format_instructions()}
        )
        
        try:
            chain = prompt | self.llm | self.parser
            result = chain.invoke({
                "text": text[:3000], 
                "summary": summary[:1000],
                "skills": ", ".join(required_skills),
                "job_id": job_id
            })
            
            # Ensure all fields are strings except match_score
            if isinstance(result, dict):
                # Convert lists to comma-separated strings
                if isinstance(result.get('matching_skills'), list):
                    result['matching_skills'] = ", ".join(result['matching_skills'])
                
                # Ensure experience_years is string
                if isinstance(result.get('experience_years'), (int, float)):
                    result['experience_years'] = str(result['experience_years'])
                
                # Ensure match_score is integer
                if 'match_score' in result:
                    try:
                        result['match_score'] = int(result['match_score'])
                    except:
                        result['match_score'] = 0
                        
                return result
            
            return self._get_default_candidate_info()
            
        except Exception as e:
            print(f"LLM scoring error: {e}")
            return self._get_default_candidate_info()
    
    def _get_default_candidate_info(self):
        """Return default candidate info when LLM fails"""
        return {
            "name": "NA",
            "phone": "NA",
            "email": "NA",
            "current_company": "NA",
            "experience_years": "NA",
            "matching_skills": "NA",
            "match_score": 0
        }
    
    def _generate_markdown_report(self, job_id: str, skills: list, summaries: list) -> str:
        """Generate markdown report from resume summaries"""
        try:
            # Create summary vectorstore
            from langchain.schema import Document
            
            if not summaries:
                return "# Candidate Search Report\n\nNo candidate summaries available."
            
            # Create documents from summaries
            summary_docs = [Document(page_content=summary) for summary in summaries]
            
            # Create temporary vectorstore for summaries
            summary_vectorstore = FAISS.from_documents(summary_docs, self.embeddings)
            retriever = summary_vectorstore.as_retriever(search_kwargs={"k": len(summaries)})
            
            # Create query for retrieval
            query = f"Job position: {job_id}. Required skills: {', '.join(skills)}"
            
            # Retrieve relevant summaries
            retrieved_docs = retriever.get_relevant_documents(query)
            retrieved_summaries = [doc.page_content for doc in retrieved_docs]
            
            # Generate report using LLM
            prompt = PromptTemplate(
                template="""
                Generate a comprehensive markdown report for the job position: {job_id}
                Required skills: {skills}
                
                Based on the following candidate resume summaries:
                {summaries}
                
                Create a professional report with:
                1. Executive Summary
                2. Top Candidates Overview
                3. Skills Analysis
                4. Recommendations
                
                Use proper markdown formatting with headers, bullet points, and emphasis.
                """,
                input_variables=["job_id", "skills", "summaries"]
            )
            
            response = self.llm.invoke(prompt.format(
                job_id=job_id,
                skills=", ".join(skills),
                summaries="\n\n".join(retrieved_summaries)
            ))
            
            return response.content
            
        except Exception as e:
            print(f"Report generation error: {e}")
            return f"# Candidate Search Report\n\nReport generation failed: {str(e)}"