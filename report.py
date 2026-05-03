"""
PDF report generation for medical triage system.
"""

from datetime import datetime
from typing import Dict, Any
from fpdf import FPDF


class MedicalReport(FPDF):
    """Custom PDF class for medical reports"""
    
    def header(self):
        """Add header to each page"""
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'AfriHealth - Medical Triage Report', new_x="LMARGIN", new_y="NEXT", align='C')
        self.ln(5)
    
    def footer(self):
        """Add footer to each page"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')
    
    def add_section_title(self, title: str):
        """Add a section title"""
        self.set_font('Arial', 'B', 14)
        self.set_fill_color(230, 230, 230)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT", align='L', fill=True)
        self.ln(2)
    
    def add_field(self, label: str, value: str):
        """Add a labeled field"""
        self.set_font('Arial', 'B', 11)
        self.cell(50, 8, f'{label}:', new_x="RIGHT", new_y="TOP")
        self.set_font('Arial', '', 11)
        remaining_width = self.w - self.l_margin - self.r_margin - 50
        self.multi_cell(remaining_width, 8, str(value), new_x="LMARGIN", new_y="NEXT")
    
    def add_list(self, items: list):
        """Add a bulleted list"""
        self.set_font('Arial', '', 11)
        indent = 10
        for item in items:
            self.set_x(self.l_margin + indent)  # Indent from left margin explicitly
            # Explicit width = page width minus both margins minus indent
            cell_width = self.w - self.l_margin - self.r_margin - indent
            # Using '-' instead of '•' to avoid Latin-1 encoding issue with Arial/Helvetica
            self.multi_cell(cell_width, 8, f'- {item}', new_x="LMARGIN", new_y="NEXT")


def generate_doctor_summary_pdf(
    patient_name: str,
    patient_age: int,
    symptoms: str,
    duration: str,
    triage_data: Dict[str, Any]
) -> bytes:
    """
    Generate a PDF report for the doctor with patient information and triage results.
    
    Args:
        patient_name: Patient's name
        patient_age: Patient's age
        symptoms: Description of symptoms
        duration: Duration of symptoms
        triage_data: Dictionary containing triage analysis from watsonx
    
    Returns:
        PDF file as bytes
    """
    pdf = MedicalReport()
    pdf.add_page()
    
    # Report metadata
    pdf.set_font('Arial', 'I', 10)
    pdf.cell(0, 8, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', new_x="LMARGIN", new_y="NEXT", align='R')
    pdf.ln(5)
    
    # Patient Information Section
    pdf.add_section_title('Patient Information')
    pdf.add_field('Name', patient_name)
    pdf.add_field('Age', f'{patient_age} years')
    pdf.ln(3)
    
    # Presenting Symptoms Section
    pdf.add_section_title('Presenting Symptoms')
    pdf.add_field('Duration', duration)
    pdf.add_field('Description', symptoms)
    pdf.ln(3)
    
    # Triage Assessment Section
    pdf.add_section_title('Triage Assessment')
    
    urgency = triage_data.get('urgency_level', 'unknown').upper()
    urgency_colors = {
        'LOW': (76, 175, 80),      # Green
        'MEDIUM': (255, 193, 7),   # Yellow/Amber
        'HIGH': (244, 67, 54)      # Red
    }
    
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(50, 8, 'Urgency Level:')
    
    # Add colored urgency indicator
    color = urgency_colors.get(urgency, (128, 128, 128))
    pdf.set_fill_color(*color)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 8, f' {urgency} ', new_x="LMARGIN", new_y="NEXT", align='C', fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)
    
    pdf.add_field('Care Recommendation', triage_data.get('care_recommendation', 'N/A'))
    pdf.ln(5)
    
    # Doctor Summary Section
    doctor_summary = triage_data.get('doctor_summary', {})
    
    if doctor_summary:
        pdf.add_section_title('Clinical Summary')
        
        # Chief Complaint
        if 'chief_complaint' in doctor_summary:
            pdf.add_field('Chief Complaint', doctor_summary['chief_complaint'])
            pdf.ln(2)
        
        # Assessment
        if 'assessment' in doctor_summary:
            pdf.add_field('Assessment', doctor_summary['assessment'])
            pdf.ln(2)
        
        # Recommended Actions
        if 'recommended_actions' in doctor_summary and doctor_summary['recommended_actions']:
            pdf.set_font('Arial', 'B', 11)
            pdf.cell(0, 8, 'Recommended Actions:', new_x="LMARGIN", new_y="NEXT")
            pdf.add_list(doctor_summary['recommended_actions'])
            pdf.ln(2)
        
        # Red Flags
        if 'red_flags' in doctor_summary and doctor_summary['red_flags']:
            pdf.set_font('Arial', 'B', 11)
            pdf.set_text_color(244, 67, 54)  # Red color for red flags
            pdf.cell(0, 8, 'Red Flags / Warning Signs:', new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
            pdf.add_list(doctor_summary['red_flags'])
            pdf.ln(2)
        
        # Follow-up
        if 'follow_up' in doctor_summary:
            pdf.add_field('Follow-up', doctor_summary['follow_up'])
    
    # Disclaimer
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 9)
    pdf.set_text_color(128, 128, 128)
    pdf.multi_cell(0, 6, 
        'DISCLAIMER: This report is generated by an AI-assisted triage system and is intended '
        'to support clinical decision-making. It should not replace professional medical judgment. '
        'All recommendations should be reviewed and validated by a qualified healthcare provider.'
    )
    
    # Return PDF as bytes
    return bytes(pdf.output())


def save_report_to_file(pdf_bytes: bytes, filename: str) -> str:
    """
    Save PDF bytes to a file.
    
    Args:
        pdf_bytes: PDF content as bytes
        filename: Output filename
    
    Returns:
        Path to saved file
    """
    with open(filename, 'wb') as f:
        f.write(pdf_bytes)
    return filename
