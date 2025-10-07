# In attachment_parser.py

from PyPDF2 import PdfReader

def extract_text_from_pdf(file_path):
    """
    Opens a PDF file and extracts the text from all pages.
    """
    try:
        print(f"Parsing PDF: {file_path}")
        reader = PdfReader(file_path)
        pdf_text = ""
        for page in reader.pages:
            pdf_text += page.extract_text()
        return pdf_text
    except Exception as e:
        print(f"Could not read PDF file {file_path}. Error: {e}")
        return "" # Return empty string if parsing fails