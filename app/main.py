from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response
from app.ocr import extract_text_from_pdf
from app.extractor import extract_invoice_fields
from app.validator import validate_invoice
from app.report import generate_report
from app.database import SessionLocal, Invoice
import uvicorn

app = FastAPI(title="Invoice Intelligence System")

@app.get("/")
def root():
    return {"message": "Invoice Intelligence System is running!"}

@app.post("/process-invoice")
async def process_invoice(file: UploadFile = File(...)):
    
    # Check file type
    if not file.filename.endswith(('.pdf', '.png', '.jpg', '.jpeg')):
        raise HTTPException(status_code=400, 
                          detail="Only PDF and image files supported")
    
    # Step 1: Read file
    file_bytes = await file.read()
    
    # Step 2: Extract text via OCR
    try:
        raw_text = extract_text_from_pdf(file_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR failed: {str(e)}")
    
    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="No text found in document")
    
    # Step 3: Extract fields via Gemini
    try:
        extracted = extract_invoice_fields(raw_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")
    
    # Step 4: Validate
    validation = validate_invoice(extracted)
    
    # Step 5: Save to database
    db = SessionLocal()
    try:
        invoice_record = Invoice(
            vendor_name=extracted.vendor_name,
            invoice_number=extracted.invoice_number,
            invoice_date=extracted.invoice_date,
            due_date=extracted.due_date,
            subtotal=extracted.subtotal,
            tax=extracted.tax,
            total=extracted.total,
            is_valid=validation.is_valid,
            confidence_score=extracted.confidence_score
        )
        db.add(invoice_record)
        db.commit()
        db.refresh(invoice_record)
    finally:
        db.close()
    
    return {
        "id": invoice_record.id,
        "extracted": extracted,
        "validation": validation,
        "message": "Invoice processed successfully"
    }

@app.get("/invoices")
def get_all_invoices():
    db = SessionLocal()
    try:
        invoices = db.query(Invoice).order_by(Invoice.created_at.desc()).all()
        return {"invoices": invoices, "count": len(invoices)}
    finally:
        db.close()

@app.get("/invoices/search")
def search_invoices(vendor: str = None, status: str = None):
    db = SessionLocal()
    try:
        query = db.query(Invoice)
        if vendor:
            query = query.filter(Invoice.vendor_name.ilike(f"%{vendor}%"))
        if status:
            query = query.filter(Invoice.is_valid == status)
        results = query.all()
        return {"invoices": results, "count": len(results)}
    finally:
        db.close()

@app.get("/invoice/{invoice_id}/report")
def download_report(invoice_id: int):
    db = SessionLocal()
    try:
        invoice_record = db.query(Invoice).filter(Invoice.id == invoice_id).first()
        if not invoice_record:
            raise HTTPException(status_code=404, detail="Invoice not found")
    finally:
        db.close()
    
    # Rebuild objects for report generation
    from app.models import ExtractedInvoice, ValidationResult
    extracted = ExtractedInvoice(
        vendor_name=invoice_record.vendor_name,
        invoice_number=invoice_record.invoice_number,
        invoice_date=invoice_record.invoice_date,
        due_date=invoice_record.due_date,
        subtotal=invoice_record.subtotal,
        tax=invoice_record.tax,
        total=invoice_record.total,
        confidence_score=invoice_record.confidence_score
    )
    validation = ValidationResult(is_valid=invoice_record.is_valid)
    
    pdf_bytes = generate_report(extracted, validation)
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{invoice_id}.pdf"}
    )

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True) 