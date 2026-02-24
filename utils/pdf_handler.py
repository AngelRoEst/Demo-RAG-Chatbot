from pypdf import PdfReader
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter



def get_pdf_text(uploaded_files):
    """
    Extracts text from all pages of uploaded PDF files.

    Compatible with:
    - Streamlit UploadedFile objects
    - Local file paths (str or Path)
    - Open binary files

    Example:
    - Page 1: "Hello from page one."
    - Page 2: "This is page two."
    - Result: "Hello from page one.This is page two."
    """
    text = ""

    for file in uploaded_files:
        try:
            # Caso 1: ruta local (string o Path)
            if isinstance(file, (str, Path)):
                reader = PdfReader(str(file))

            # Caso 2: archivo subido por Streamlit
            else:
                # Resetear puntero por seguridad
                if hasattr(file, "seek"):
                    file.seek(0)
                reader = PdfReader(file)

            # Extraer texto de todas las páginas
            for page in reader.pages:
                text += page.extract_text() or ""

        except Exception as e:
            print(f"Error reading PDF {file}: {e}")

    return text



def get_text_chunks(text):
  """
  Splits large text into overlapping chunks for LLM context.

  Example:
  If text = "abcdefg", chunk_size=4, overlap=2:
  - ["abcd", "cdef", "efg"]
  """
  splitter = RecursiveCharacterTextSplitter(chunk_size=5000, chunk_overlap=500)
  return splitter.split_text(text)
