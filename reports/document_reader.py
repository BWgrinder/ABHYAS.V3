
from io import BytesIO


def read_upload(uploaded_file):
    """
    Extract readable text from PDF, DOCX or TXT uploads.
    Accepts Streamlit UploadedFile objects.
    """

    filename = uploaded_file.name.lower()
    data = uploaded_file.getvalue()

    if filename.endswith(".pdf"):
        import fitz

        text_parts = []

        with fitz.open(stream=data, filetype="pdf") as pdf:
            for page in pdf:
                text_parts.append(page.get_text("text"))

        text = "\n".join(text_parts)

    elif filename.endswith(".docx"):
        from docx import Document

        document = Document(BytesIO(data))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        text = "\n".join(paragraphs)

        for table in document.tables:
            for row in table.rows:
                text += "\n" + " | ".join(
                    cell.text.strip() for cell in row.cells
                )

    elif filename.endswith(".txt"):
        text = data.decode("utf-8-sig", errors="replace")

    else:
        raise ValueError(
            "Unsupported file format. Upload PDF, DOCX or TXT."
        )

    if not text.strip():
        raise ValueError(
            "No readable text found. This may be a scanned PDF."
        )

    return text.strip()
