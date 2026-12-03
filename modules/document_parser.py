"""
SkillMatchAI Document Parser Module
Validates uploaded PDF/DOCX files and extracts clean text using PyMuPDF
for PDF and python-docx (with stdlib zipfile+XML fallback) for DOCX.
"""

from pathlib import Path
import re
import uuid
import xml.etree.ElementTree as ET
import zipfile
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


def is_allowed_file(filename):
    """Check whether filename has an allowed extension (.pdf or .docx)."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def get_file_extension(filename):
    """Return lowercase file extension without dot."""
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def clean_extracted_text(raw_text):
    """Normalize whitespace and line breaks while preserving readable structure."""
    if not raw_text:
        return ""
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text_from_pdf(file_path):
    """Extract text from a PDF file using PyMuPDF."""
    import pymupdf

    text_chunks = []
    with pymupdf.open(str(file_path)) as doc:
        for page in doc:
            page_text = page.get_text("text")
            if page_text:
                text_chunks.append(page_text)
    return clean_extracted_text("\n".join(text_chunks))


def extract_text_from_docx(file_path):
    """
    Extract text from a DOCX file.
    Uses python-docx when available, and falls back to built-in zipfile + XML parsing
    if lxml native DLLs are blocked by host security policies.
    """
    try:
        import docx

        document = docx.Document(str(file_path))
        parts = [p.text for p in document.paragraphs if p.text and p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)
        return clean_extracted_text("\n".join(parts))
    except ImportError:
        parts = []
        with zipfile.ZipFile(str(file_path), "r") as zf:
            if "word/document.xml" not in zf.namelist():
                return ""
            xml_bytes = zf.read("word/document.xml")
        root = ET.fromstring(xml_bytes)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        for para in root.findall(".//w:p", ns):
            texts = [node.text for node in para.findall(".//w:t", ns) if node.text]
            line = "".join(texts).strip()
            if line:
                parts.append(line)
        return clean_extracted_text("\n".join(parts))


def extract_text_from_file(file_path, file_type):
    """Dispatch text extraction based on validated file extension."""
    ext = file_type.lower()
    if ext == "pdf":
        return extract_text_from_pdf(file_path)
    if ext == "docx":
        return extract_text_from_docx(file_path)
    raise ValueError(f"Unsupported file type: {file_type}")


def save_and_parse_upload(file_storage, upload_dir, prefix="doc"):
    """
    Validate a Werkzeug FileStorage upload, save it safely to upload_dir,
    and extract text + metadata. Returns a dict or raises ValueError.
    """
    if not file_storage or not file_storage.filename:
        raise ValueError("Please choose a PDF or DOCX file to upload.")

    original_name = secure_filename(file_storage.filename)
    if not is_allowed_file(original_name):
        raise ValueError("Invalid file format. Only PDF and DOCX files are allowed.")

    file_storage.seek(0, 2)
    file_size = file_storage.tell()
    file_storage.seek(0)

    if file_size <= 0:
        raise ValueError("The uploaded file is empty.")
    if file_size > MAX_FILE_SIZE_BYTES:
        raise ValueError("File is too large. Maximum allowed size is 5 MB.")

    upload_path = Path(upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)

    unique_name = f"{prefix}_{uuid.uuid4().hex[:10]}_{original_name}"
    saved_path = upload_path / unique_name
    file_storage.save(str(saved_path))

    file_type = get_file_extension(original_name)
    try:
        extracted_text = extract_text_from_file(saved_path, file_type)
    except Exception as exc:
        if saved_path.exists():
            saved_path.unlink()
        raise ValueError(f"Could not read {file_type.upper()} document: {exc}") from exc

    if not extracted_text:
        if saved_path.exists():
            saved_path.unlink()
        raise ValueError(
            "No readable text was found in this document. Please upload a text-based PDF or DOCX."
        )

    words = extracted_text.split()
    return {
        "filename": original_name,
        "stored_path": str(saved_path),
        "file_type": file_type.upper(),
        "file_size": file_size,
        "extracted_text": extracted_text,
        "word_count": len(words),
        "char_count": len(extracted_text),
    }
