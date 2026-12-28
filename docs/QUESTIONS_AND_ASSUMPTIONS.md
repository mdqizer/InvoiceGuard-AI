# Questions & Assumptions — InvoiceGuard AI

## 1. Questions I Would Ask the Council Accounts Team

1. **Invoice sources:** Are invoices received only as PDFs, or also as scanned images and email attachments?
2. **Duplicate identification:** Should duplicate detection consider only an exact vendor and invoice-number match, or also similar invoice numbers and amounts?
3. **Purchase orders:** Is every supplier invoice expected to include a purchase order number?
4. **Tax handling:** Are there different tax rules or rates depending on the supplier or invoice type?
5. **Approval authority:** Who is responsible for reviewing flagged invoices and making the final payment decision?
6. **Historical records:** Is there an existing invoice database that could be used to check previously processed invoices?

## 2. Assumptions Made

- The initial version accepts PDF invoices.
- Invoices may contain selectable digital text or scanned pages.
- Extracted information is not automatically trusted; it must pass validation and clerk review.
- Vendor name and invoice number are the primary identifiers for duplicate checking.
- Similarity-based matches are warnings for human review, not proof of fraud or duplication.
- Basic arithmetic checks are performed using the extracted line items, subtotal, tax, and grand total when available.
- The application uses synthetic invoice data for testing.
- The application does not connect to banking systems or initiate payments.
- The clerk retains responsibility for the final approval decision.

## 3. Decisions That Need Customer Confirmation

Before production use, I would confirm the council's duplicate-matching policy, tax and purchase-order rules, data-retention requirements, user access permissions, and integration requirements.

These decisions could materially affect the reliability and suitability of the system in a real accounts-payable workflow.