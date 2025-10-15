import streamlit as st
import requests
import pandas as pd

# Configure page
st.set_page_config(page_title="HR Dashboard", page_icon="👔", layout="wide")

# API base URL
API_BASE_URL = "http://localhost:8000"

# Custom CSS
st.markdown("""
<style>
    .hr-header {
        text-align: center;
        color: #2e7d32;
        margin-bottom: 2rem;
    }
    .search-section {
        background-color: #f1f8e9;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .candidate-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4caf50;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="hr-header">👔 Welcome HR - Talent Scout Dashboard</h1>', unsafe_allow_html=True)

# Search Section
st.markdown('<div class="search-section">', unsafe_allow_html=True)
st.subheader("🔍 Find Perfect Candidates")

col1, col2 = st.columns([1, 1])

with col1:
    # Get job IDs from API
    try:
        response = requests.get(f"{API_BASE_URL}/job_ids")
        if response.status_code == 200:
            job_ids = response.json()["job_ids"]
        else:
            job_ids = ["DS001 - Senior Data Scientist", "DS002 - Machine Learning Engineer"]
    except:
        job_ids = ["DS001 - Senior Data Scientist", "DS002 - Machine Learning Engineer"]
    
    selected_job = st.selectbox("Select Job ID", job_ids)

with col2:
    # Predefined skills
    available_skills = [
        "Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch",
        "SQL", "Pandas", "NumPy", "Scikit-learn", "Data Analysis",
        "Statistics", "R", "Tableau", "Power BI", "AWS", "Azure",
        "Docker", "Kubernetes", "Git", "NLP", "Computer Vision"
    ]
    
    selected_skills = st.multiselect("Select Required Skills", available_skills)

# Custom skills input
custom_skills = st.text_input("Add custom skills (comma-separated)")
if custom_skills:
    custom_skill_list = [skill.strip() for skill in custom_skills.split(",")]
    selected_skills.extend(custom_skill_list)

# Number of candidates
top_k = st.slider("Number of candidates to show", 1, 20, 10)

st.markdown('</div>', unsafe_allow_html=True)

# Search button
if st.button("🚀 Search Candidates", type="primary"):
    if not selected_skills:
        st.error("Please select at least one skill!")
    else:
        # Create progress containers
        progress_container = st.container()
        
        with progress_container:
            progress_bar = st.progress(0)
            status_text = st.empty()
        
        try:
            # Step 1: Initialize search
            status_text.text("🔍 Initializing search parameters...")
            progress_bar.progress(10)
            
            search_data = {
                "job_id": selected_job,
                "skills": selected_skills,
                "top_k": top_k
            }
            
            # Step 2: Connecting to API
            status_text.text("🌐 Connecting to AI search engine...")
            progress_bar.progress(25)
            
            # Step 3: Vector search
            status_text.text("📊 Searching resume database...")
            progress_bar.progress(50)
            
            # Step 4: Processing candidates  
            status_text.text("⚡ Quick-scoring candidates...")
            progress_bar.progress(75)
            
            response = requests.post(f"{API_BASE_URL}/search_candidates", json=search_data)
            
            # Step 5: Finalizing
            status_text.text("📈 Ranking and preparing results...")
            progress_bar.progress(90)
                
            if response.status_code == 200:
                results = response.json()
                candidates = results["candidates"]
                
                # Complete progress
                status_text.text("✅ Search completed successfully!")
                progress_bar.progress(100)
                
                # Clear progress after short delay
                import time
                time.sleep(0.5)
                progress_container.empty()
                
                if candidates:
                    st.success(f"✅ {results['message']}")
                    
                    # Display results in table first
                    st.subheader("📊 Candidate Rankings")
                    
                    # Prepare data for table
                    table_data = []
                    for i, candidate in enumerate(candidates, 1):
                        table_data.append({
                            "Rank": i,
                            "Name": candidate["name"],
                            "Phone": candidate["phone"],
                            "Email": candidate["email"],
                            "Current Company": candidate["current_company"],
                            "Experience": candidate["experience_years"],
                            "Matching Skills": candidate["matching_skills"],
                            "Match Score": f"{candidate['match_score']}/100"
                        })
                    
                    df = pd.DataFrame(table_data)
                    st.dataframe(df, use_container_width=True)
                    
                    # Detailed candidate cards
                    st.subheader("👥 Detailed Candidate Profiles")
                    
                    for i, candidate in enumerate(candidates, 1):
                        with st.expander(f"#{i} - {candidate['name']} (Score: {candidate['match_score']})"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                st.write("**Contact Information:**")
                                st.write(f"📞 {candidate['phone']}")
                                st.write(f"📧 {candidate['email']}")
                            
                            with col2:
                                st.write("**Professional Details:**")
                                st.write(f"🏢 {candidate['current_company']}")
                                st.write(f"⏱️ {candidate['experience_years']}")
                            
                            with col3:
                                st.write("**Skills Match:**")
                                st.write(f"🎯 Score: {candidate['match_score']}/100")
                                st.write(f"💼 {candidate['matching_skills']}")
                            
                            # Resume Summary
                            if candidate.get('resume_summary'):
                                st.write("**Resume Summary:**")
                                st.write(candidate['resume_summary'])
                    
                    # Generate report on demand (after displaying candidates)
                    st.subheader("📝 Executive Search Report")
                    if st.button("📄 Generate Detailed Report"):
                        with st.spinner("Generating comprehensive report..."):
                            try:
                                report_response = requests.post(f"{API_BASE_URL}/generate_report", json=search_data)
                                if report_response.status_code == 200:
                                    report_data = report_response.json()
                                    st.markdown(report_data['markdown_report'])
                                else:
                                    st.error("Report generation failed")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                else:
                    st.warning("No matching candidates found. Try different skills or job requirements.")
                        
            else:
                progress_container.empty()
                st.error(f"Search failed: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            progress_container.empty()
            st.error(f"Connection error: {str(e)}")

# Statistics section
if 'results' in locals() and results and candidates:
    st.subheader("📈 Search Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Candidates", len(candidates))
    with col2:
        avg_score = sum(c["match_score"] for c in candidates) / len(candidates) if candidates else 0
        st.metric("Avg Match Score", f"{avg_score:.1f}")
    with col3:
        high_matches = sum(1 for c in candidates if c["match_score"] >= 80)
        st.metric("High Matches (80+)", high_matches)
    with col4:
        st.metric("Skills Searched", len(selected_skills))

# Footer
st.markdown("---")
st.markdown("**💡 Tip:** Use specific skills and job requirements for better candidate matching!")