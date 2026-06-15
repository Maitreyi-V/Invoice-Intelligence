from app.models import ExtractedInvoice, ValidationResult

TOLERANCE = 0.01  # 1 paisa tolerance for rounding errors

def validate_invoice(invoice: ExtractedInvoice) -> ValidationResult:
    issues = []
    corrected_total = None

    # Check 1: Are required fields present?
    if not invoice.vendor_name:
        issues.append("Missing vendor name")
    if not invoice.invoice_number:
        issues.append("Missing invoice number")
    if not invoice.total:
        issues.append("Missing total amount")

    # Check 2: Does subtotal + tax = total?
    if invoice.subtotal and invoice.tax and invoice.total:
        expected_total = round(invoice.subtotal + invoice.tax, 2)
        actual_total = round(invoice.total, 2)
        
        if abs(expected_total - actual_total) > TOLERANCE:
            issues.append(
                f"Math error: subtotal({invoice.subtotal}) + "
                f"tax({invoice.tax}) = {expected_total}, "
                f"but invoice says {actual_total}"
            )
            corrected_total = expected_total

    # Check 3: Do line items add up to subtotal?
    if invoice.line_items and invoice.subtotal:
        line_items_sum = round(sum(item.amount for item in invoice.line_items), 2)
        if abs(line_items_sum - invoice.subtotal) > TOLERANCE:
            issues.append(
                f"Line items sum({line_items_sum}) "
                f"doesn't match subtotal({invoice.subtotal})"
            )

    # Check 4: Is total negative?
    if invoice.total and invoice.total < 0:
        issues.append("Total amount is negative")

    # Determine validity
    if len(issues) == 0:
        is_valid = "valid"
    elif invoice.total is None:
        is_valid = "invalid"
    else:
        is_valid = "warning"

    return ValidationResult(
        is_valid=is_valid,
        issues=issues,
        corrected_total=corrected_total
    )