from fpdf import FPDF
from datetime import datetime

def generate_risk_pdf(data: dict) -> bytes:
    """Generates a professional PDF report and returns it explicitly as bytes."""
    try:
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font("Arial", "B", 20)
        pdf.cell(0, 10, "Enterprise Risk Intelligence Report", ln=True, align="C")
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 10, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True, align="C")
        pdf.ln(10)

        # Metrics Section
        pdf.set_fill_color(240, 240, 240)
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, " Executive Summary Metrics", ln=True, fill=True)
        pdf.set_font("Arial", "", 12)
        pdf.ln(2)
        pdf.cell(0, 8, f"Overall Risk Score: {data.get('overall_risk_score', 'N/A')}/100", ln=True)
        pdf.cell(0, 8, f"Total Risks Found: {data.get('total_risks_found', 0)}", ln=True)
        pdf.cell(0, 8, f"Critical Threats: {data.get('critical_threats_count', 0)}", ln=True)
        pdf.ln(5)

        # Executive Summary
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, " Analyst Findings", ln=True, fill=True)
        pdf.set_font("Arial", "", 11)
        pdf.multi_cell(0, 7, str(data.get('executive_summary', "No summary provided.")))
        pdf.ln(10)

        # Risk Table
        pdf.set_font("Arial", "B", 14)
        pdf.cell(0, 10, " Detailed Risk Distribution", ln=True, fill=True)
        pdf.ln(2)
        
        # Simple list instead of a complex table for better stability
        pdf.set_font("Arial", "", 10)
        for risk in data.get('risk_distribution', []):
            cat = risk.get('category', 'N/A')
            sev = risk.get('severity', 'N/A')
            desc = risk.get('description', 'N/A')
            pdf.set_font("Arial", "B", 10)
            pdf.cell(0, 8, f"[{sev}] {cat}", ln=True)
            pdf.set_font("Arial", "", 10)
            pdf.multi_cell(0, 6, desc)
            pdf.ln(2)

        # CRITICAL FIX: Convert bytearray to bytes
        return bytes(pdf.output())
    
    except Exception as e:
        print(f"PDF Generation Error: {e}")
        return b"" # Return empty bytes on failure