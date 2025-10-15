import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate

class DocumentService:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        self.llm = ChatGroq(
                model="llama-3.1-8b-instant",
                temperature=0,
                api_key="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"
            )
        self.vectorstore_path = "vector_stores/resume_vectorstore"
        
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
                Create a detailed professional summary of this resume including:
                - Name and contact information
                - Professional title/role
                - Years of experience
                - Key skills and technologies
                - Education background
                - Notable achievements
                - Current/recent company
                
                Resume text: {text}
                
                Provide a comprehensive summary in paragraph format.
                """
            )
            
            response = self.llm.invoke(prompt.format(text=text[:4000]))  # Limit text length
            return response.content if response.content else "Summary not available"
            
        except Exception as e:
            print(f"Summary generation error: {e}")
            return "Summary not available"