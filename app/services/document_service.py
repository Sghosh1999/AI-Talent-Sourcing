import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from config import *

class DocumentService:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDINGS_MODEL)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        self.llm = ChatGroq(
                model=LLM_MODEL,
                temperature=LLM_TEMPERATURE,
                api_key=GROQ_API_KEY
            )
        self.vectorstore_path = VECTORSTORE_PATH
        
    async def process_document(self, file_path: str, doc_id: str) -> tuple:
        """Process PDF document and append to common vector store"""
        try:
            # Load PDF
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            
            # Generate resume summary
            full_text = " ".join([doc.page_content for doc in documents])
            summary = self._generate_resume_summary(full_text)
            
            # Split text
            texts = self.text_splitter.split_documents(documents)
            
            # Add doc_id as metadata
            for text in texts:
                text.metadata['doc_id'] = doc_id
            
            # Create or load existing vector store
            os.makedirs("vector_stores", exist_ok=True)
            
            if os.path.exists(self.vectorstore_path):
                # Load existing vectorstore and add new documents
                vectorstore = FAISS.load_local(self.vectorstore_path, self.embeddings, allow_dangerous_deserialization=True)
                vectorstore.add_documents(texts)
            else:
                # Create new vectorstore
                vectorstore = FAISS.from_documents(texts, self.embeddings)
            
            # Save updated vector store
            vectorstore.save_local(self.vectorstore_path)
            
            return True, summary
            
        except Exception as e:
            print(f"Error processing document: {e}")
            return False, None
    
    def _generate_resume_summary(self, text: str) -> str:
        """Generate detailed resume summary using LLM"""
        try:
        
            
            prompt = PromptTemplate(
                input_variables=["text"],
                template="""
                Extract and summarize this resume with CLEAR identification of:
                
                CONTACT INFO:
                - Full Name: [Extract exact name]
                - Phone: [Extract phone number with country code if available]
                - Email: [Extract email address]
                
                PROFESSIONAL INFO:
                - Current Company: [Extract current/most recent employer]
                - Job Title: [Extract current/recent position]
                - Total Experience: [Calculate years of experience]
                - Key Skills: [List technical skills, programming languages, tools]
                
                BACKGROUND:
                - Education details
                - Notable achievements
                - Career progression
                
                Resume text: {text}
                
                Format as a comprehensive summary ensuring contact details and professional info are clearly stated.
                """
            )
            
            response = self.llm.invoke(prompt.format(text=text[:MAX_SUMMARY_LENGTH*2]))
            return response.content if response.content else "Summary not available"
            
        except Exception as e:
            print(f"Summary generation error: {e}")
            return "Summary not available"