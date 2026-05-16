# PDF Tools Dashboard

A modern Streamlit-based web application for various PDF operations and conversions.

## Features
- **Convert**: Word to PDF, PDF to Word, PDF to Images (JPG/PNG), Images to PDF, PPTX to PDF, Excel to PDF, TIFF to PDF.
- **Tools**: Split PDF, Merge PDF, Compress PDF, Edit PDF (add text), Watermark PDF, Rotate PDF, PDF to Text extraction.

## Installation

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Install System Dependencies
- **LibreOffice**: Required for Word, Excel, and PPTX to PDF conversion.
  ```bash
  sudo apt install libreoffice
  ```
- **Poppler**: Required for `pdf2image`.
  ```bash
  sudo apt install poppler-utils
  ```

## Usage
Run the Streamlit app:
```bash
streamlit run app.py
```

## Project Structure
- `app.py`: Main UI and routing.
- `utils/pdf_tools.py`: Core PDF manipulation logic.
- `utils/converters.py`: Format conversion logic.
- `utils/file_helpers.py`: Temporary file and ZIP utilities.

## Notes
- **PDF to Word**: Layout preservation is limited as it uses basic text extraction.
- **Large Files**: The app handles files as large as the local memory/environment allows.
- **Security**: Files are processed using temporary directories which are cleaned up by the OS.
