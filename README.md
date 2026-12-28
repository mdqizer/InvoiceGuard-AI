# The Invoice That Almost Got Paid: InvoiceGuard AI — Mohammad Qizar Ahmed

## The problem, in my words

Invoice processing is not simply a matter of reading a PDF and copying numbers into a payment system.

The real risk is that an invoice may look legitimate while containing missing information, incorrect calculations, or details that have already appeared in a previously processed invoice.

A duplicate payment can happen when the process depends too heavily on manual data entry and human memory.

I approached this challenge as a verification problem rather than just an OCR problem.

InvoiceGuard AI is designed to extract invoice information, perform consistency checks, identify potential duplicates, and direct questionable invoices to human review before payment processing.

## Questions I asked (and the answers), and questions I'd still ask

The challenge brief did not provide answers to operational questions about the council's actual accounts workflow. I have therefore documented these as questions for the customer rather than assuming answers.

Questions I would ask:

1. How are invoices currently received, registered, reviewed, and approved?
2. What caused the previous duplicate payment?
3. Are invoices matched against purchase orders and goods-received records?
4. What percentage of invoices arrive as scanned PDFs?
5. Are multiple currencies, languages, and invoice formats involved?
6. How should credit notes, revised invoices, and partial invoices be handled?
7. Who has authority to approve or reject a flagged invoice?
8. What are the council's requirements for data retention, access control, and audit logs?
9. Is the use of third-party AI or cloud-based document processing permitted?
10. Which payment or accounting system would eventually receive verified invoice data?

These answers would influence the production architecture and verification rules.

## Assumptions I made

Because the challenge did not specify the council's complete workflow, I made the following assumptions:

- The application receives invoices in PDF format.
- Both digital PDFs and image-based scanned PDFs need to be considered.
- Vendor, invoice number, invoice date, and total are important verification fields.
- Previously recorded invoices can be used for duplicate comparison.
- Financial calculations can be checked using deterministic rules.
- Similarity matches should be treated as warnings, not automatic proof of fraud.
- An authorized clerk must retain final approval authority.
- Synthetic invoice data is appropriate for development and testing.

These are design assumptions, not confirmed council policies.

## What I built and how to run it

InvoiceGuard AI is a Python and Streamlit application.

### Main capabilities

**1. Document extraction**
- Extracts text from digital PDFs using PyMuPDF.
- Uses Tesseract OCR as a fallback for scanned PDF pages.
- Extracts available invoice fields, including vendor, invoice number, dates, purchase order reference, financial totals, and supported line-item information.

**2. Financial verification**
- Checks mandatory fields.
- Validates positive invoice totals.
- Checks quantity multiplied by unit price against line totals.
- Compares calculated line-item amounts with the subtotal.
- Checks whether subtotal plus tax matches the grand total.
- Uses decimal arithmetic with a tolerance of INR 0.01.

**3. Duplicate detection**
- Compares vendor names and invoice numbers.
- Detects exact matches.
- Uses fuzzy similarity matching to identify potentially similar invoices.
- Sends potential matches for human review instead of automatically declaring them fraudulent.

**4. Record storage**
- Uses SQLite to store invoice records.
- Retrieves previously saved records for duplicate comparison.

**5. Human-in-the-loop verification**
- Displays extracted information for review.
- Highlights missing information and financial inconsistencies.
- Prevents questionable invoices from being saved as verified records.
- Does not independently authorize or release payments.

### Technology stack

- Python
- Streamlit
- PyMuPDF
- Tesseract OCR
- Pytesseract
- Pillow
- RapidFuzz
- SQLite
- Unittest

### Run locally

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd InvoiceGuard-AI
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Tesseract OCR separately and configure its executable path in the extraction module.

Start the application:

```bash
streamlit run app.py
```

The application will open in the browser, normally at:

```text
http://localhost:8501
```

### Project structure

```text
InvoiceGuard-AI/
│
├── app.py
├── create_test_invoices.py
├── requirements.txt
├── README.md
│
├── core/
│   ├── extractor.py
│   ├── validator.py
│   ├── duplicate_checker.py
│   └── database.py
│
├── data/
│   └── invoices.db
│
├── docs/
│   └── VERIFICATION_LOG.md
│
├── tests/
│
└── uploads/
    └── test_invoices/
```

## How I checked it works

I created synthetic invoice PDFs to test different document conditions.

The verification log records six scenarios:

1. Normal invoice extraction.
2. Missing invoice number.
3. Incorrect subtotal, tax, and grand total relationship.
4. Unusual invoice information ordering.
5. Scanned PDF processed using OCR.
6. Previously saved invoice uploaded again to test duplicate detection.

The application test suite was also executed using Python's unittest framework.

Detailed observations and results are documented in `docs/VERIFICATION_LOG.md`.

## How I used AI tools

I used AI as an analytical and coding assistant during development
## How I Used AI Tools

I used AI as a critical reviewer, research partner, and testing collaborator. I asked it to challenge my assumptions, evaluate my decisions, identify overlooked risks, and question whether my approach actually solved the problem. I challenged its suggestions, questioned its assumptions, pushed it to explore alternatives, and tested its reasoning against actual application behaviour.

I used AI for research, debugging, code reviews, and test-case generation, but never treated its first answer as the final answer. I made it explain, reconsider, and improve its suggestions whenever the results did not meet the requirements.

**I wanted AI to challenge my thinking, but I also wanted to challenge AI. The final decisions, testing, corrections, and responsibility for the solution remained mine.**
## What I'd do next with more time

The current application is a working prototype, not a production-ready financial control system.

My next priorities would be:

1. Improve extraction across different invoice layouts using structured document understanding.
2. Add field-level confidence scores and links to the original document evidence.
3. Verify supplier identity against an approved supplier master database.
4. Introduce purchase-order and goods-received matching.
5. Improve duplicate detection using invoice dates, amounts, supplier identifiers, and document fingerprints.
6. Add audit logs recording extracted values, corrections, verification decisions, and user actions.
7. Introduce authentication, role-based permissions, and secure document retention.
8. Evaluate performance using a larger, representative collection of invoices.
9. Integrate with the council's existing accounts-payable system after understanding its workflow and security requirements.

My central design principle is that automation should reduce repetitive work without creating false confidence. An invoice that cannot be verified reliably should be escalated, not silently passed forward.

## Demo: <link to a 3–5 minute video>

Demo video link will be added after recording