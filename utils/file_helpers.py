import os
import zipfile
import shutil
import tempfile
from pathlib import Path

def save_uploaded_file(uploaded_file, directory):
    """Saves an uploaded file to a specific directory."""
    path = Path(directory) / uploaded_file.name
    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return str(path)

def create_zip(files, zip_name, directory):
    """Creates a ZIP file from a list of files."""
    zip_path = Path(directory) / zip_name
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for file in files:
            zipf.write(file, arcname=os.path.basename(file))
    return str(zip_path)

def cleanup_directory(directory):
    """Removes a directory and its contents."""
    if os.path.exists(directory):
        shutil.rmtree(directory)
