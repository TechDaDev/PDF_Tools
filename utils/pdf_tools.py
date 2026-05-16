import os
import fitz  # PyMuPDF
from pypdf import PdfReader, PdfWriter
import pikepdf
from pathlib import Path

def split_pdf(pdf_path, ranges_str, output_dir):
    """
    Splits PDF based on ranges like '1-3, 5, 7-10'.
    Returns a list of generated PDF paths.
    """
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    generated_files = []
    
    ranges = ranges_str.split(',')
    for i, r in enumerate(ranges):
        r = r.strip()
        if '-' in r:
            start, end = map(int, r.split('-'))
            start = max(1, start)
            end = min(total_pages, end)
        else:
            start = end = int(r)
            if start < 1 or start > total_pages:
                continue
        
        writer = PdfWriter()
        for page_num in range(start - 1, end):
            writer.add_page(reader.pages[page_num])
        
        output_filename = f"split_{i+1}_{start}-{end}.pdf" if start != end else f"split_{i+1}_page_{start}.pdf"
        output_path = os.path.join(output_dir, output_filename)
        with open(output_path, "wb") as f:
            writer.write(f)
        generated_files.append(output_path)
        
    return generated_files

def merge_pdfs(pdf_paths, output_path):
    """Merges multiple PDFs into one."""
    writer = PdfWriter()
    for path in pdf_paths:
        reader = PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
    
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path

def compress_pdf(pdf_path, output_path):
    """Compresses PDF using pikepdf."""
    try:
        with pikepdf.open(pdf_path) as pdf:
            pdf.save(output_path, compress_streams=True)
        return output_path
    except Exception as e:
        print(f"Compression failed: {e}")
        return None

def rotate_pdf(pdf_path, output_path, angle, pages_str="all"):
    """Rotates selected pages or all pages by an angle (90, 180, 270)."""
    reader = PdfReader(pdf_path)
    writer = PdfWriter()
    total_pages = len(reader.pages)
    
    target_pages = []
    if pages_str.lower() == "all":
        target_pages = list(range(total_pages))
    else:
        # Simple comma separated list
        try:
            target_pages = [int(p.strip()) - 1 for p in pages_str.split(',') if p.strip()]
        except:
            target_pages = list(range(total_pages))

    for i in range(total_pages):
        page = reader.pages[i]
        if i in target_pages:
            page.rotate(angle)
        writer.add_page(page)
        
    with open(output_path, "wb") as f:
        writer.write(f)
    return output_path

def watermark_pdf(pdf_path, output_path, text, font_size=36, opacity=0.3, position="center"):
    """Adds a text watermark to every page of the PDF."""
    doc = fitz.open(pdf_path)
    for page in doc:
        # Define rectangle for watermark
        rect = page.rect
        width = rect.width
        height = rect.height
        
        # Determine position
        if position == "center":
            p = fitz.Point(width/2, height/2)
        elif position == "top-left":
            p = fitz.Point(50, 50)
        elif position == "bottom-right":
            p = fitz.Point(width - 150, height - 50)
        else:
            p = fitz.Point(width/2, height/2)
            
        page.insert_text(p, text, fontsize=font_size, color=(0.5, 0.5, 0.5), fill_opacity=opacity, rotate=45 if position=="center" else 0)
        
    doc.save(output_path)
    return output_path

def edit_pdf_add_text(pdf_path, output_path, text, page_num, x, y, font_size=12):
    """Adds text to a specific page at x, y coordinates."""
    doc = fitz.open(pdf_path)
    if 0 <= page_num < len(doc):
        page = doc[page_num]
        page.insert_text(fitz.Point(x, y), text, fontsize=font_size, color=(0, 0, 0))
    doc.save(output_path)
    return output_path

def get_pdf_info(pdf_path):
    """Returns basic info about PDF: page count, metadata."""
    try:
        reader = PdfReader(pdf_path)
        return {
            "pages": len(reader.pages),
            "metadata": reader.metadata
        }
    except:
        return None
