# InvoiceGuard AI — Verification Log

## Testing Objective

The purpose of testing was to evaluate invoice extraction, OCR processing, financial validation, missing-field detection, and duplicate invoice identification.

All test invoices used fictional data.

## Test Results

### Test 1 — Normal Invoice
- Vendor: Sunrise Office Supplies
- Invoice Number: SUN-2026-101
- Expected Total: INR 1,180
- Result: Normal invoice information was extracted and displayed for review.
- Status: PASS

### Test 2 — Missing Invoice Number
- Scenario: Invoice number intentionally omitted.
- Expected Behaviour: Detect missing mandatory information.
- Actual Result: Verification Issues displayed the missing invoice number.
- Status: PASS

### Test 3 — Arithmetic Mismatch
- Scenario: Subtotal INR 1,000 + Tax INR 180, but Grand Total INR 1,500.
- Expected Behaviour: Flag the financial inconsistency.
- Actual Result: Application displayed "Subtotal plus tax does not match the grand total."
- Status: PASS

### Test 4 — Messy Formatting
- Scenario: Invoice information presented in an unusual order.
- Expected Behaviour: Extract available fields and validate financial information.
- Actual Result: No mathematical or required-field issues were detected.
- Status: PASS

### Test 5 — Scanned PDF / OCR
- Scenario: Image-based scanned invoice.
- Expected Behaviour: Extract readable invoice information using OCR.
- Actual Result: Vendor, invoice number, and invoice information were successfully extracted and reviewed.
- Status: PASS

### Test 6 — Duplicate Invoice
- Scenario: Previously saved invoice uploaded again.
- Expected Behaviour: Identify an existing invoice with the same vendor and invoice number.
- Actual Result: Application displayed a potential duplicate warning and prevented saving it as a new verified record.
- Status: PASS

## Observations and Limitations

- OCR performance depends on scan quality and document readability.
- Unusual invoice layouts may affect extraction accuracy.
- Similarity-based duplicate detection requires human confirmation.
- The application does not independently approve or release payments.
- Testing with synthetic invoices does not establish production-level accuracy.

## Conclusion

The tests demonstrated that InvoiceGuard AI can extract invoice information, identify missing mandatory fields, detect financial inconsistencies, process a scanned PDF, and flag previously recorded invoices.

The application is designed to support human verification rather than replace the judgement of an authorized accounts clerk.