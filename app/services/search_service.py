import os
from langchain_community.vectorstores import FAISS
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
import sqlite3
from config import *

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
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDINGS_MODEL)
        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            max_tokens=LLM_MAX_TOKENS,
            timeout=LLM_TIMEOUT,
            max_retries=LLM_MAX_RETRIES,
            api_key=GROQ_API_KEY
        )
        self.parser = JsonOutputParser(pydantic_object=CandidateScore)
        
    def search_resumes(self, job_id: str, skills: list, top_k: int = 10):
        """Search resumes based on job requirements and skills using database resume summaries"""
        try:
            # Query database for completed documents with summaries
            conn = sqlite3.connect(DATABASE_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT doc_id, filename, resume_summary 
                FROM documents 
                WHERE extraction_status = 'completed' AND resume_summary IS NOT NULL
            """)
            documents = cursor.fetchall()
            conn.close()
            
            if not documents:
                return [], None
            
            results = []
            summaries = []
            
            # Process each document
            for doc_id, filename, summary in documents:
                if summary:
                    # Use score_resume for detailed analysis
                    candidate_info = self._score_resume(summary, summary, skills, job_id)
                    if candidate_info:
                        candidate_info['doc_id'] = doc_id
                        candidate_info['filename'] = filename
                        candidate_info['resume_summary'] = summary
                        results.append(candidate_info)
                        summaries.append(f"**{filename}**: {summary[:200]}...")
            
            # Sort by match score and return top_k
            results.sort(key=lambda x: x.get('match_score', 0), reverse=True)
            # Generate report
            report = None
            if results:
                report_summaries = [f"**{r['name']} ({r['filename']})**: {r['resume_summary'][:200]}..." 
                                  for r in results[:5] if r.get('resume_summary')]
                if report_summaries:
                    report = self._generate_markdown_report(job_id, skills, report_summaries)
            
            return results[:top_k], report
            
        except Exception as e:
            print(f"Search error: {e}")
            return [], None
    

    

    
    def _score_resume(self, text: str, summary: str, required_skills: list, job_id: str):
        """Score resume using LLM with detailed analysis"""
        prompt = PromptTemplate(
            template="""
            Analyze this resume summary for the job: {job_id}
            Required skills: {skills}
            
            Resume summary: {summary}
            
            EXTRACT EXACTLY:
            - name: Full candidate name (look for "Name:", "Full Name:", or person's name at start)
            - phone: Phone number (look for "Phone:", mobile numbers, contact numbers)
            - email: Email address (look for "Email:", @ symbols, email patterns)
            - current_company: Current/recent employer (look for "Company:", "Current Company:", employer names)
            - experience_years: Total years of experience (look for "Experience:", "years", calculate from dates)
            - matching_skills: Skills from required list that appear in summary (comma-separated)
            - match_score: Score 0-100 based on skill matches and experience relevance
            
            Search thoroughly in the summary text. Use "Not found" only if truly missing.
            
            {format_instructions}
            """,
            input_variables=["summary", "skills", "job_id"],
            partial_variables={"format_instructions": self.parser.get_format_instructions()}
        )
        
        try:
            chain = prompt | self.llm | self.parser
            result = chain.invoke({
                "summary": summary[:MAX_SUMMARY_LENGTH],
                "skills": ", ".join(required_skills),
                "job_id": job_id
            })
            
            if isinstance(result, dict):
                # Ensure proper data types
                for key, value in result.items():
                    if key == 'match_score':
                        try:
                            result[key] = int(value)
                        except:
                            result[key] = 0
                    elif isinstance(value, list):
                        result[key] = ", ".join(str(v) for v in value)
                    else:
                        result[key] = str(value) if value is not None else "Not found"
                        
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
        """Generate crisp markdown report from resume summaries"""
        try:
            if not summaries:
                return "# Candidate Search Report\n\nNo candidates found."
            
            prompt = PromptTemplate(
                template="""
                Create a crisp executive report for: {job_id}
                Required Skills: {skills}
                
                Candidate Summaries:
                {summaries}
                
                Generate a concise markdown report with:
                ## Executive Summary
                - Total candidates analyzed
                - Key findings (2-3 bullet points)
                
                ## Top Candidates
                - List top 3-5 candidates with name and key strengths
                
                ## Skills Gap Analysis
                - Most common skills found
                - Missing critical skills
                
                ## Recommendation
                - One paragraph with hiring recommendation
                
                Keep it under 300 words total.
                """,
                input_variables=["job_id", "skills", "summaries"]
            )
            
            response = self.llm.invoke(prompt.format(
                job_id=job_id,
                skills=", ".join(skills),
                summaries="\n\n".join(summaries[:10])
            ))
            
            return response.content
            
        except Exception as e:
            return f"# Report Generation Failed\n\nError: {str(e)}"