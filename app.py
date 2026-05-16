import streamlit as st
import os
import tempfile
from pathlib import Path
from utils.file_helpers import save_uploaded_file, create_zip, cleanup_directory
from utils.converters import (
    pdf_to_text, pdf_to_word, pdf_to_images, images_to_pdf, 
    tiff_to_pdf, libreoffice_convert_to_pdf, is_libreoffice_available
)
from utils.pdf_tools import (
    split_pdf, merge_pdfs, compress_pdf, rotate_pdf, 
    watermark_pdf, edit_pdf_add_text, get_pdf_info
)

# Page configuration
st.set_page_config(page_title="PDF Tools Dashboard", page_icon="📄", layout="wide")

# Custom CSS for modern UI and Card Grid
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .tool-card {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        text-align: center;
        transition: transform 0.2s, box-shadow 0.2s;
        cursor: pointer;
        border: 1px solid #eee;
        height: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .tool-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 15px rgba(0,0,0,0.1);
        border-color: #007bff;
    }
    .tool-icon {
        font-size: 40px;
        margin-bottom: 10px;
    }
    .tool-category {
        font-size: 12px;
        text-transform: uppercase;
        color: #6c757d;
        font-weight: bold;
        margin-bottom: 5px;
    }
    .tool-name {
        font-size: 18px;
        font-weight: bold;
        color: #343a40;
    }
    
    /* Card Colors */
    .bg-blue { background-color: #e7f3ff !important; }
    .bg-purple { background-color: #f3e8ff !important; }
    .bg-orange { background-color: #fff4e6 !important; }
    .bg-green { background-color: #e6fffa !important; }
    .bg-cyan { background-color: #e0fcff !important; }
    .bg-pink { background-color: #fff0f6 !important; }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #eee;
    }
    
    .stButton>button {
        width: 100%;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Define tools
TOOLS = [
    {"id": "pdf_to_text", "name": "PDF to Text", "icon": "📄", "category": "Tools", "color": "bg-blue"},
    {"id": "word_to_pdf", "name": "Word to PDF", "icon": "📝", "category": "Convert", "color": "bg-green"},
    {"id": "pdf_to_word", "name": "PDF to Word", "icon": "📘", "category": "Convert", "color": "bg-blue"},
    {"id": "pdf_to_jpg", "name": "PDF to JPG", "icon": "🖼️", "category": "Convert", "color": "bg-purple"},
    {"id": "jpg_to_pdf", "name": "JPG to PDF", "icon": "📷", "category": "Convert", "color": "bg-purple"},
    {"id": "pdf_to_png", "name": "PDF to PNG", "icon": "🖼️", "category": "Convert", "color": "bg-purple"},
    {"id": "png_to_pdf", "name": "PNG to PDF", "icon": "🖼️", "category": "Convert", "color": "bg-purple"},
    {"id": "tiff_to_pdf", "name": "TIFF to PDF", "icon": "📷", "category": "Convert", "color": "bg-purple"},
    {"id": "pptx_to_pdf", "name": "PPTX to PDF", "icon": "📊", "category": "Convert", "color": "bg-orange"},
    {"id": "excel_to_pdf", "name": "Excel to PDF", "icon": "📈", "category": "Convert", "color": "bg-green"},
    {"id": "split_pdf", "name": "Split PDF", "icon": "✂️", "category": "Tools", "color": "bg-orange"},
    {"id": "merge_pdf", "name": "Merge PDF", "icon": "🔗", "category": "Tools", "color": "bg-cyan"},
    {"id": "compress_pdf", "name": "Compress PDF", "icon": "🗜️", "category": "Tools", "color": "bg-pink"},
    {"id": "edit_pdf", "name": "Edit PDF", "icon": "✍️", "category": "Tools", "color": "bg-blue"},
    {"id": "watermark_pdf", "name": "Watermark PDF", "icon": "💧", "category": "Tools", "color": "bg-blue"},
    {"id": "rotate_pdf", "name": "Rotate PDF", "icon": "🔄", "category": "Tools", "color": "bg-pink"},
]

def main():
    st.title("PDF Tools Dashboard")
    st.markdown("Select a tool below to get started.")

    # State management for tool selection
    if "selected_tool" not in st.session_state:
        st.session_state.selected_tool = None

    # Sidebar for tool operations
    with st.sidebar:
        if st.session_state.selected_tool:
            tool = next(t for t in TOOLS if t["id"] == st.session_state.selected_tool)
            st.header(f"{tool['icon']} {tool['name']}")
            st.button("Back to Dashboard", on_click=lambda: setattr(st.session_state, 'selected_tool', None))
            st.divider()
            
            # File Upload Section
            uploaded_file = None
            uploaded_files = None
            
            multi_file_tools = ["merge_pdf", "jpg_to_pdf", "png_to_pdf"]
            
            if tool["id"] in multi_file_tools:
                uploaded_files = st.file_uploader("Upload Files", accept_multiple_files=True)
            elif tool["id"] == "word_to_pdf":
                uploaded_file = st.file_uploader("Upload Word File", type=["doc", "docx"])
            elif tool["id"] == "pptx_to_pdf":
                uploaded_file = st.file_uploader("Upload PPTX File", type=["pptx"])
            elif tool["id"] == "excel_to_pdf":
                uploaded_file = st.file_uploader("Upload Excel File", type=["xls", "xlsx"])
            elif tool["id"] in ["jpg_to_pdf", "png_to_pdf", "tiff_to_pdf"]:
                ext = "tif" if tool["id"] == "tiff_to_pdf" else tool["id"].split("_")[0]
                uploaded_file = st.file_uploader(f"Upload {ext.upper()} File", type=[ext, ext+"f"])
            else:
                uploaded_file = st.file_uploader("Upload PDF File", type=["pdf"])

            if uploaded_file or (uploaded_files and len(uploaded_files) > 0):
                # Process Upload
                with tempfile.TemporaryDirectory() as tmp_dir:
                    input_paths = []
                    if uploaded_file:
                        input_path = save_uploaded_file(uploaded_file, tmp_dir)
                        input_paths.append(input_path)
                        st.info(f"File: {uploaded_file.name} ({uploaded_file.size/1024:.1f} KB)")
                        
                        # PDF Info
                        if uploaded_file.name.lower().endswith(".pdf"):
                            info = get_pdf_info(input_path)
                            if info:
                                st.caption(f"Pages: {info['pages']}")
                    else:
                        for f in uploaded_files:
                            input_paths.append(save_uploaded_file(f, tmp_dir))
                        st.info(f"{len(uploaded_files)} files uploaded.")

                    st.divider()
                    
                    # Tool Settings
                    output_file_path = None
                    output_files = []
                    
                    if tool["id"] == "pdf_to_text":
                        if st.button("Extract Text"):
                            with st.spinner("Extracting..."):
                                text = pdf_to_text(input_paths[0])
                                st.session_state.result_text = text
                                output_file_path = os.path.join(tmp_dir, "extracted_text.txt")
                                with open(output_file_path, "w") as f:
                                    f.write(text)

                    elif tool["id"] == "word_to_pdf":
                        if is_libreoffice_available():
                            if st.button("Convert to PDF"):
                                with st.spinner("Converting..."):
                                    output_file_path = libreoffice_convert_to_pdf(input_paths[0], tmp_dir)
                        else:
                            st.error("LibreOffice not found. Please install it to use this tool.")

                    elif tool["id"] == "pdf_to_word":
                        if st.button("Convert to Word"):
                            with st.spinner("Converting..."):
                                output_file_path = os.path.join(tmp_dir, "converted.docx")
                                pdf_to_word(input_paths[0], output_file_path)

                    elif tool["id"] == "pdf_to_jpg" or tool["id"] == "pdf_to_png":
                        fmt = "jpg" if tool["id"] == "pdf_to_jpg" else "png"
                        if st.button(f"Convert to {fmt.upper()}"):
                            with st.spinner("Converting..."):
                                imgs = pdf_to_images(input_paths[0], tmp_dir, format=fmt)
                                output_file_path = create_zip(imgs, f"converted_images.zip", tmp_dir)

                    elif tool["id"] in ["jpg_to_pdf", "png_to_pdf"]:
                        if st.button("Convert to PDF"):
                            with st.spinner("Converting..."):
                                output_file_path = os.path.join(tmp_dir, "converted.pdf")
                                images_to_pdf(input_paths, output_file_path)

                    elif tool["id"] == "tiff_to_pdf":
                        if st.button("Convert to PDF"):
                            with st.spinner("Converting..."):
                                output_file_path = os.path.join(tmp_dir, "converted.pdf")
                                tiff_to_pdf(input_paths[0], output_file_path)

                    elif tool["id"] == "pptx_to_pdf" or tool["id"] == "excel_to_pdf":
                        if is_libreoffice_available():
                            if st.button("Convert to PDF"):
                                with st.spinner("Converting..."):
                                    output_file_path = libreoffice_convert_to_pdf(input_paths[0], tmp_dir)
                        else:
                            st.error("LibreOffice not found.")

                    elif tool["id"] == "split_pdf":
                        ranges = st.text_input("Enter ranges (e.g. 1-2, 4)", "1")
                        if st.button("Split PDF"):
                            with st.spinner("Splitting..."):
                                splits = split_pdf(input_paths[0], ranges, tmp_dir)
                                if len(splits) == 1:
                                    output_file_path = splits[0]
                                else:
                                    output_file_path = create_zip(splits, "split_pdfs.zip", tmp_dir)

                    elif tool["id"] == "merge_pdf":
                        if st.button("Merge PDFs"):
                            with st.spinner("Merging..."):
                                output_file_path = os.path.join(tmp_dir, "merged.pdf")
                                merge_pdfs(input_paths, output_file_path)

                    elif tool["id"] == "compress_pdf":
                        if st.button("Compress"):
                            with st.spinner("Compressing..."):
                                output_file_path = os.path.join(tmp_dir, "compressed.pdf")
                                compress_pdf(input_paths[0], output_file_path)
                                if output_file_path:
                                    orig_size = os.path.getsize(input_paths[0])
                                    new_size = os.path.getsize(output_file_path)
                                    st.success(f"Compressed: {orig_size/1024:.1f}KB -> {new_size/1024:.1f}KB")

                    elif tool["id"] == "edit_pdf":
                        page_num = st.number_input("Page Number", min_value=1, value=1) - 1
                        text_to_add = st.text_input("Text to add", "Sample Text")
                        x_coord = st.number_input("X coordinate", value=100)
                        y_coord = st.number_input("Y coordinate", value=100)
                        font_size = st.number_input("Font Size", value=12)
                        if st.button("Add Text"):
                            with st.spinner("Editing..."):
                                output_file_path = os.path.join(tmp_dir, "edited.pdf")
                                edit_pdf_add_text(input_paths[0], output_file_path, text_to_add, page_num, x_coord, y_coord, font_size)

                    elif tool["id"] == "watermark_pdf":
                        wm_text = st.text_input("Watermark Text", "DRAFT")
                        wm_size = st.number_input("Font Size", value=50)
                        wm_opacity = st.slider("Opacity", 0.1, 1.0, 0.3)
                        wm_pos = st.selectbox("Position", ["center", "top-left", "bottom-right"])
                        if st.button("Apply Watermark"):
                            with st.spinner("Applying..."):
                                output_file_path = os.path.join(tmp_dir, "watermarked.pdf")
                                watermark_pdf(input_paths[0], output_file_path, wm_text, wm_size, wm_opacity, wm_pos)

                    elif tool["id"] == "rotate_pdf":
                        angle = st.selectbox("Angle", [90, 180, 270])
                        target_pages = st.text_input("Pages (e.g. 1, 2 or 'all')", "all")
                        if st.button("Rotate"):
                            with st.spinner("Rotating..."):
                                output_file_path = os.path.join(tmp_dir, "rotated.pdf")
                                rotate_pdf(input_paths[0], output_file_path, angle, target_pages)

                    # Download Section
                    if output_file_path and os.path.exists(output_file_path):
                        st.divider()
                        with open(output_file_path, "rb") as f:
                            st.download_button(
                                label="Download Result",
                                data=f,
                                file_name=os.path.basename(output_file_path),
                                mime="application/octet-stream"
                            )
            else:
                st.info("Please upload a file to proceed.")
        else:
            st.info("Select a tool from the dashboard to see options.")

    # Main Grid View
    if not st.session_state.selected_tool:
        cols = st.columns(4)
        for i, tool in enumerate(TOOLS):
            with cols[i % 4]:
                card_html = f"""
                <div class="tool-card {tool['color']}">
                    <div class="tool-icon">{tool['icon']}</div>
                    <div class="tool-category">{tool['category']}</div>
                    <div class="tool-name">{tool['name']}</div>
                </div>
                """
                st.markdown(card_html, unsafe_allow_html=True)
                if st.button(f"Select {tool['name']}", key=f"btn_{tool['id']}"):
                    st.session_state.selected_tool = tool["id"]
                    st.rerun()
    else:
        # Show a preview or result in the main area
        tool = next(t for t in TOOLS if t["id"] == st.session_state.selected_tool)
        st.subheader(f"Working on: {tool['name']}")
        
        if tool["id"] == "pdf_to_text" and "result_text" in st.session_state:
            st.text_area("Extracted Text Preview", st.session_state.result_text, height=400)
        else:
            st.write("Configure settings in the sidebar and click the action button to process your file.")
            
            # Simple Instructions
            st.info("The output will be available for download in the sidebar once processing is complete.")

if __name__ == "__main__":
    main()
