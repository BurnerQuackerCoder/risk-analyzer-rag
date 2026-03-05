📊 Enterprise Risk Intelligence Dashboard
An AI-powered RAG (Retrieval-Augmented Generation) application designed to transform unstructured risk assessment reports into structured, actionable insights. This tool automates the manual review process for risk analysts and underwriters by extracting key risk metrics, generating executive summaries, and visualizing threat distributions.

🚀 Core Features
Automated Risk Extraction: Instantly identifies risk scores, total vulnerabilities, and critical threats from uploaded PDF reports.

Intelligence Dashboard: A reactive UI featuring executive KPI metrics and an interactive Plotly Heatmap (Severity vs. Category).

Deep-Dive Copilot: A RAG-powered sidebar chat allowing users to query the document for specific evidence or technical details.

Professional Reporting: One-click PDF report generation to export AI-generated findings into a formal document.

Local-First & Secure: Processes data locally using Ollama, ensuring sensitive financial or cyber-risk data never leaves your infrastructure.

🛠️ Tech Stack
Frontend: Streamlit (Dashboard UI & State Management)

Backend: FastAPI (Asynchronous API & Business Logic)

LLM Engine: Ollama (Running Llama 3.1 8B)

Vector Database: Qdrant (High-performance vector similarity search)

Data Processing: PyMuPDF (Extraction), LangChain (Chunking & Embedding)

Visualization: Plotly (Interactive Charts) & FPDF2 (PDF Generation)

📂 Project Structure
Plaintext
risk-analyzer-rag/
├── app/
│   ├── api/
│   │   └── router.py         # FastAPI endpoints (upload, ask, analyze)
│   ├── services/
│   │   ├── llm_service.py    # RAG logic & LLM prompt engineering
│   │   ├── vector_store.py   # Qdrant integration & embeddings
│   │   └── pdf_service.py    # PDF parsing & text chunking
│   ├── utils/
│   │   └── pdf_generator.py  # Exporting results to professional PDF
│   └── main.py               # FastAPI entry point
├── data/                     # Local storage for uploaded documents
├── frontend.py               # Streamlit dashboard application
├── requirements.txt          # Python dependencies
└── README.md

⚙️ Installation & Setup
1. Prerequisites
Python 3.10+

Ollama installed and running (ollama serve)

Llama 3.1 model downloaded: ollama pull llama3.1

2. Environment Setup
Bash
# Clone the repository
git clone <your-repo-link>
cd risk-analyzer-rag

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
3. Running the Application
You need to run the backend and frontend simultaneously in two separate terminals:

Terminal 1 (Backend):

Bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Terminal 2 (Frontend):

Bash
streamlit run frontend.py
📈 Roadmap (Future Improvements)
[ ] Multi-Document Support: Enable batch uploading to compare risks across multiple company filings.

[ ] Pydantic Validation: Implement strict schema enforcement using JsonOutputParser for 100% reliable JSON extraction.

[ ] Source Citations: Highlight the exact page and paragraph in the PDF where the AI found a specific risk.

[ ] User Authentication: Secure login for different underwriting teams.

⚖️ Disclaimer
This tool is intended for assistive use in risk analysis. All AI-generated scores and summaries should be verified by a qualified human analyst.