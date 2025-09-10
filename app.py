# Import required libraries
from flask import Flask, render_template, request, send_file  # Flask tools for web app
import os  # For file handling
from werkzeug.utils import secure_filename  # To save uploaded files safely
from PyPDF2 import PdfReader  # To read PDF files
from docx import Document  # To create and read DOCX files
from reportlab.pdfgen import canvas  # To create PDF files from text

# Create Flask app
app = Flask(__name__)

# Define folders for uploads and outputs
UPLOAD_FOLDER = "uploads"  # Folder where uploaded files go
OUTPUT_FOLDER = "outputs"  # Folder where converted files are saved

# Create folders if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Route for home page
@app.route("/")  
def index():
    return render_template("index.html")  # Load the HTML upload form

# Route for handling file conversion
@app.route("/convert", methods=["POST"])  
def convert():
    file = request.files["file"]  # Get the uploaded file from the form

    # Check if a file was uploaded
    if file.filename == "":
        return "No file selected!"

    # Make filename safe for saving
    filename = secure_filename(file.filename)  
    filepath = os.path.join(UPLOAD_FOLDER, filename)  # Full path for uploaded file
    file.save(filepath)  # Save the uploaded file

    # Check file type and call appropriate conversion function
    if filename.lower().endswith(".pdf"):  # If uploaded file is PDF
        OUTPUT_PATH = os.path.join(OUTPUT_FOLDER, filename.replace(".pdf", ".docx"))  # Output DOCX path
        pdf_to_docx(filepath, OUTPUT_PATH)  # Convert PDF to DOCX

    elif filename.lower().endswith(".docx"):  # If uploaded file is DOCX
        OUTPUT_PATH = os.path.join(OUTPUT_FOLDER, filename.replace(".docx", ".pdf"))  # Output PDF path
        docx_to_pdf(filepath, OUTPUT_PATH)  # Convert DOCX to PDF

    else:
        return "Only PDF & DOCX files are supported!"  # Handle unsupported file types

    # Optional: delete the uploaded file to keep folder clean
    try:
        os.remove(filepath)
    except:
        pass

    # Send the converted file to user for download
    return send_file(OUTPUT_PATH, as_attachment=True)

# Function to convert PDF → DOCX
def pdf_to_docx(pdf_path, docx_path):
    reader = PdfReader(pdf_path)  # Open PDF file
    doc = Document()  # Create a new DOCX document

    has_text = False  # Flag to check if PDF has text
    for page in reader.pages:  # Loop through each page
        text = page.extract_text()  # Extract text from page
        if text:  # If text exists on page
            doc.add_paragraph(text)  # Add text to DOCX
            has_text = True

    if not has_text:  # If PDF has no selectable text
        doc.add_paragraph("[No selectable text found in PDF]")  # Add placeholder

    doc.save(docx_path)  # Save the DOCX file

# Function to convert DOCX → PDF
def docx_to_pdf(docx_path, pdf_path):
    doc = Document(docx_path)  # Open existing DOCX file
    c = canvas.Canvas(pdf_path)  # Create blank PDF

    y = 800  # Starting height for writing text in PDF
    for para in doc.paragraphs:  # Loop through each paragraph in DOCX
        text = para.text
        if text.strip():  # Skip empty lines
            c.drawString(50, y, text)  # Write text on PDF
            y -= 20  # Move down for next line
            if y < 50:  # If page bottom reached
                c.showPage()  # Create new PDF page
                y = 800  # Reset height for new page

    c.save()  # Save the PDF file

# Run the app
if __name__ == "__main__":
    app.run(debug=True)  # Start Flask app in debug mode
