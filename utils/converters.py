import os
import subprocess
import fitz  # PyMuPDF
from PIL import Image
from docx import Document
import img2pdf
from pathlib import Path

def pdf_to_text(pdf_path):
    """Extracts text from PDF."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def pdf_to_word(pdf_path, output_docx_path):
    """Converts PDF to Word (basic text extraction)."""
    doc = fitz.open(pdf_path)
    word_doc = Document()
    for i, page in enumerate(doc):
        word_doc.add_heading(f'Page {i+1}', level=1)
        text = page.get_text()
        word_doc.add_paragraph(text)
    word_doc.save(output_docx_path)
    return output_docx_path

def pdf_to_images(pdf_path, output_dir, format="png"):
    """Converts PDF pages to images (JPG or PNG)."""
    doc = fitz.open(pdf_path)
    image_paths = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap()
        img_path = os.path.join(output_dir, f"page_{i+1}.{format}")
        pix.save(img_path)
        image_paths.append(img_path)
    return image_paths

def images_to_pdf(image_paths, output_pdf_path):
    """Converts multiple images to a single PDF."""
    with open(output_pdf_path, "wb") as f:
        f.write(img2pdf.convert(image_paths))
    return output_pdf_path

def tiff_to_pdf(tiff_path, output_pdf_path):
    """Converts TIFF (can be multi-page) to PDF."""
    with Image.open(tiff_path) as img:
        img_list = []
        try:
            while True:
                img_list.append(img.convert('RGB'))
                img.seek(img.tell() + 1)
        except EOFError:
            pass
        
        if img_list:
            img_list[0].save(output_pdf_path, save_all=True, append_images=img_list[1:])
    return output_pdf_path

def libreoffice_convert_to_pdf(file_path, output_dir):
    """Uses LibreOffice CLI to convert Word, Excel, PPTX to PDF."""
    try:
        cmd = [
            'libreoffice',
            '--headless',
            '--convert-to', 'pdf',
            '--outdir', output_dir,
            file_path
        ]
        subprocess.run(cmd, check=True)
        # The output filename will be the same as input but with .pdf extension
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        pdf_path = os.path.join(output_dir, f"{base_name}.pdf")
        if os.path.exists(pdf_path):
            return pdf_path
        return None
    except Exception as e:
        print(f"LibreOffice conversion failed: {e}")
        return None

def is_libreoffice_available():
    """Checks if LibreOffice is installed."""
    try:
        subprocess.run(['libreoffice', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except:
        return False
