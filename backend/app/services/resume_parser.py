from pathlib import Path

from pypdf import PdfReader
from docx import Document


def extract_resume_text(file_path: str) -> str:
    """
    Extract text from PDF, DOCX, or DOC files.
    """

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(path))

        text = []

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text.append(page_text)

        return "\n".join(text).strip()

    elif extension == ".docx":
        document = Document(str(path))

        paragraphs = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs).strip()

    elif extension == ".doc":
        raise ValueError(
            "Legacy .doc files are not supported yet. "
            "Please convert the document to .docx or PDF."
        )


    raise ValueError(
        f"Unsupported file type: {extension}"
    )