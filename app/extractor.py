from google import genai
from google.genai import types
import os
import json
from dotenv import load_dotenv
from app.models import ExtractedInvoice

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extract_invoice_fields(raw_text: str) -> ExtractedInvoice:
    
    prompt = f"""
    You are an invoice parsing assistant.
    Extract the following fields from this invoice text and return ONLY a JSON object.
    No explanation, no markdown, just raw JSON.
    
    Fields to extract:
    - vendor_name (string)
    - invoice_number (string)
    - invoice_date (string)
    - due_date (string)
    - line_items (list of objects with: description, quantity, unit_price, amount)
    - subtotal (float)
    - tax (float)
    - total (float)
    - confidence_score (float between 0 and 1, how confident you are in the extraction)
    
    If a field is missing from the invoice, set it to null.
    
    Invoice text:
    {raw_text}
    """
    
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
)
    
    # Clean response - remove markdown if Gemini adds it
    cleaned = response.text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
    
    data = json.loads(cleaned)
    return ExtractedInvoice(**data) 