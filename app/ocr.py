import pym`fitz  # PyMuPDF
import easyocr
import numpy as np
from PIL import Image
import io

reader = easyocr.Reader(['en'])

def extract_text_from_pdf(file_bytes: bytes) -> str:
    text = ""
    pdf = fitz.open(stream=file_bytes, filetype="pdf")
    
    for page in pdf:
        # First try direct text extraction
        page_text = page.get_text()
        
        if page_text.strip():
            # PDF has real text, use it directly
            text += page_text
        else:
            # PDF is a scanned image, use OCR
            pix = page.get_pixmap()
            img_bytes = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_bytes))
            img_array = np.array(img)
            results = reader.readtext(img_array)
            text += " ".join([result[1] for result in results])
    
    return text.strip()