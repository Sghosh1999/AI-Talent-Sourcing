import streamlit as st
import requests
import json
from datetime import datetime
import time

# Configure page
st.set_page_config(
    page_title="AI Talent Scout - Document Processor",
    page_icon="📄",
    layout="wide"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .status-pending { color: #ff9800; }
    .status-processing { color: #2196f3; }
    .status-completed { color: #4caf50; }
    .status-failed { color: #f44336; }
    .upload-section {
        background-color: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🎯 AI Talent Scout - Document Processor</h1>', unsafe_allow_html=True)

# Initialize session state
if 'uploaded_docs' not in st.session_state:
    st.session_state.uploaded_docs = []

# Upload Section
st.markdown('<div class="upload-section">', unsafe_allow_html=True)
st.subheader("📤 Upload Resumes")

uploaded_files = st.file_uploader("Choose PDF files", type="pdf", accept_multiple_files=True, key="file_uploader")

col1, col2 = st.columns([1, 4])
with col1:
    upload_btn = st.button("Upload Documents", type="primary")

if upload_btn and uploaded_files:
    with st.spinner(f"Uploading {len(uploaded_files)} document(s)..."):
        try:
            files = [("files", (file.name, file.getvalue(), "application/pdf")) for file in uploaded_files]
            response = requests.post(f"{API_BASE_URL}/upload_documents", files=files)
            
            if response.status_code == 200:
                results = response.json()
                success_count = 0
                for result in results:
                    if result['extraction_status'] == 'pending':
                        st.session_state.uploaded_docs.append(result)
                        success_count += 1
                    else:
                        st.warning(f"⚠️ {result['message']}")
                
                if success_count > 0:
                    st.success(f"✅ Successfully uploaded {success_count} document(s)")
                    st.balloons()
            else:
                st.error(f"❌ Upload failed: {response.json().get('detail', 'Unknown error')}")
        except Exception as e:
            st.error(f"❌ Connection error: {str(e)}")

st.markdown('</div>', unsafe_allow_html=True)

# Documents Status Section
if st.session_state.uploaded_docs:
    st.subheader("📋 Document Status")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔄 Refresh Status"):
            st.rerun()
    with col2:
        if st.button("⚡ Process All Pending"):
            with st.spinner("Processing all pending documents..."):
                try:
                    response = requests.post(f"{API_BASE_URL}/process_all_pending")
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"✅ Processed {result['processed']} documents")
                        st.rerun()
                    else:
                        st.error("❌ Bulk processing failed")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    for doc in st.session_state.uploaded_docs:
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
            
            with col1:
                st.write(f"**📄 {doc['filename']}**")
                st.caption(f"ID: {doc['doc_id'][:8]}...")
            
            with col2:
                # Get current status
                try:
                    status_response = requests.get(f"{API_BASE_URL}/documents/{doc['doc_id']}")
                    if status_response.status_code == 200:
                        current_status = status_response.json()['extraction_status']
                        doc['extraction_status'] = current_status  # Update local state
                    else:
                        current_status = doc['extraction_status']
                except:
                    current_status = doc['extraction_status']
                
                # Status with color
                status_class = f"status-{current_status}"
                st.markdown(f'<span class="{status_class}">●</span> {current_status.title()}', 
                           unsafe_allow_html=True)
            
            with col3:
                upload_time = datetime.fromisoformat(doc['upload_time'].replace('Z', '+00:00'))
                st.caption(f"⏰ {upload_time.strftime('%H:%M:%S')}")
            
            with col4:
                if current_status == 'pending':
                    if st.button(f"🚀 Process", key=f"process_{doc['doc_id']}"):
                        with st.spinner("Processing document..."):
                            try:
                                process_response = requests.post(f"{API_BASE_URL}/process_documents/{doc['doc_id']}")
                                if process_response.status_code == 200:
                                    st.success("Processing started!")
                                    time.sleep(1)
                                    st.rerun()
                                else:
                                    st.error("Processing failed!")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                elif current_status == 'processing':
                    st.info("⏳ Processing...")
                elif current_status == 'completed':
                    st.success("✅ Done")
                else:
                    st.error("❌ Failed")
            
            st.divider()

# Statistics
if st.session_state.uploaded_docs:
    st.subheader("📊 Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_docs = len(st.session_state.uploaded_docs)
    pending_docs = sum(1 for doc in st.session_state.uploaded_docs if doc['extraction_status'] == 'pending')
    processing_docs = sum(1 for doc in st.session_state.uploaded_docs if doc['extraction_status'] == 'processing')
    completed_docs = sum(1 for doc in st.session_state.uploaded_docs if doc['extraction_status'] == 'completed')
    
    with col1:
        st.metric("Total Documents", total_docs)
    with col2:
        st.metric("Pending", pending_docs)
    with col3:
        st.metric("Processing", processing_docs)
    with col4:
        st.metric("Completed", completed_docs)

# Footer
st.markdown("---")
st.markdown("**💡 Tip:** Upload multiple PDF resumes at once and use 'Process All Pending' for bulk processing!")