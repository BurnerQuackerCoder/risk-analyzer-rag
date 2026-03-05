import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from app.utils.pdf_generator import generate_risk_pdf
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="Risk Intelligence Dashboard", layout="wide")

st.title("📊 Enterprise Risk Intelligence Dashboard")
st.markdown("Upload a risk assessment report to automatically extract insights, visualize threat levels, and query the document.")

# Sidebar for Upload and Chat
with st.sidebar:
    st.header("1. Upload Document")
    uploaded_file = st.file_uploader("Choose a PDF report", type="pdf")
    
    if st.button("Analyze Report") and uploaded_file is not None:
        with st.spinner("1. Extracting text and creating vectors..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
            # FIX: Capture the response
            upload_res = requests.post(f"{API_URL}/upload", files=files)
            
        if upload_res.status_code == 201:
            with st.spinner("2. Running AI Risk Intelligence Analysis..."):
                analysis_res = requests.get(f"{API_URL}/analyze")
                if analysis_res.status_code == 200:
                    analysis_data = analysis_res.json()
                    st.session_state['risk_data'] = analysis_data
                    st.session_state['document_loaded'] = True
                    
                    # NEW: Pre-generate PDF and store in session state
                    st.session_state['pdf_report'] = generate_risk_pdf(analysis_data)
                    
                    st.success("Analysis Complete!")
                else:
                    st.error(f"Analysis Failed: {analysis_res.text}")
        else:
            st.error(f"Upload Failed: {upload_res.text}")
                
    st.divider()
    
    # RAG Chat Interface in the sidebar
    st.header("2. Deep-Dive Query")
    user_query = st.text_input("Ask a specific question about the report:")
    if st.button("Ask") and user_query:
        if 'document_loaded' not in st.session_state:
            st.warning("Please upload a document first.")
        else:
            with st.spinner("Searching document..."):
                res = requests.post(f"{API_URL}/ask", json={"question": user_query})
                if res.status_code == 200:
                    st.info(res.json()["answer"])
                else:
                    st.error("Failed to get an answer.")

# Main Dashboard Area (We will populate this with LLM data in the next step)
if 'risk_data' in st.session_state:
    data = st.session_state['risk_data']
    
    # Check if the backend sent an error instead of the data
    if "error" in data:
        st.error(f"The AI failed to generate structured data: {data['error']}")
        st.warning("Raw output from AI:")
        st.code(data.get("raw_response", "No response captured"))
    else:
        # 1. Metric Row
        col1, col2, col3 = st.columns(3)
        col1.metric("Risk Score", f"{data.get('overall_risk_score', 0)}/100")
        col2.metric("Risks Identified", data.get('total_risks_found', 0))
        col3.metric("Critical Threats", data.get('critical_threats_count', 0))
        
        st.divider()
        
        # 2. Executive Summary
        st.subheader("Executive Summary")
        st.info(data.get('executive_summary', "No summary provided."))

        # IMPROVED: Only show button if PDF bytes exist in session state
        if 'pdf_report' in st.session_state and st.session_state['pdf_report']:
            st.download_button(
                label="📄 Download Full PDF Report",
                data=st.session_state['pdf_report'],
                file_name=f"Risk_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf"
            )
        
        # 3. Risk Heatmap
        st.subheader("Risk Distribution Heatmap")
        distribution = data.get('risk_distribution', [])

        # DEFENSIVE CHECK: Ensure distribution is a list of dictionaries
        if isinstance(distribution, list) and len(distribution) > 0:
            try:
                df = pd.DataFrame(distribution)
                
                # Double-check that required columns exist in the DF
                required_cols = {'category', 'severity', 'description'}
                if required_cols.issubset(df.columns):
                    fig = px.scatter(df, x="category", y="severity", 
                                     color="severity", size=[10]*len(df),
                                     hover_data=['description'],
                                     color_discrete_map={"High": "red", "Medium": "orange", "Low": "green"},
                                     category_orders={"severity": ["High", "Medium", "Low"]})
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"AI returned data but was missing columns. Found: {list(df.columns)}")
            except Exception as e:
                st.error(f"Error rendering chart: {e}")
        else:
            st.write("No specific risks found or data format was invalid.")
else:
    st.info("Upload a document and click 'Analyze' to populate the intelligence dashboard.")