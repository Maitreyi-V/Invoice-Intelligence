from pydantic import BaseModel
from typing import Optional, List

class LineItem(BaseModel):
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: float

class ExtractedInvoice(BaseModel):
    vendor_name: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    line_items: List[LineItem] = []
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total: Optional[float] = None
    confidence_score: Optional[float] = None

class ValidationResult(BaseModel):
    is_valid: str  # "valid", "invalid", "warning"
    issues: List[str] = []
    corrected_total: Optional[float] = None