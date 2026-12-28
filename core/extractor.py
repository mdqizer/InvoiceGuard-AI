import re
import io
import pymupdf
import pytesseract

from PIL import Image


# Tesseract OCR installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\qizar\AppData\Local\Programs"
    r"\Tesseract-OCR\tesseract.exe"
)


def extract_pdf_text(file_bytes: bytes) -> str:
    """Extract text from PDFs, using OCR when necessary."""

    try:
        document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        pages = []

        try:
            for page in document:
                text = page.get_text("text").strip()

                if len(text) < 40:
                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(3, 3),
                        alpha=False
                    )

                    image = Image.open(
                        io.BytesIO(pix.tobytes("png"))
                    )

                    try:
                        ocr_text = pytesseract.image_to_string(
                            image,
                            lang="eng"
                        ).strip()

                        if len(ocr_text) > len(text):
                            text = ocr_text

                    finally:
                        image.close()

                pages.append(text)

        finally:
            document.close()

        return "\n".join(pages).strip()

    except Exception as error:
        raise ValueError(
            f"Could not read PDF or perform OCR: {error}"
        )



def find_field(patterns: list, text: str):
    """
    Find a field only when a valid value exists.
    Avoid treating the next field label as the current field value.
    """

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    known_labels = (
        "vendor", "supplier", "invoice number",
        "invoice no", "invoice date", "due date",
        "po number", "purchase order", "subtotal",
        "tax", "total", "grand total", "currency",
        "description", "quantity", "unit price",
        "line total"
    )

    for pattern in patterns:
        for index, line in enumerate(lines):

            match = re.search(
                pattern,
                line,
                re.IGNORECASE
            )

            if not match:
                continue

            value = (
                match.group(1).strip()
                if match.lastindex
                else ""
            )

            if value:
                return value

            if index + 1 < len(lines):
                next_line = lines[index + 1].strip()
                normalized = next_line.lower().rstrip(":").strip()

                if any(
                    normalized.startswith(label)
                    for label in known_labels
                ):
                    continue

                return next_line

    return None



def clean_amount(value):
    """Normalize extracted financial amounts."""

    if not value:
        return None

    match = re.search(
        r"[\d,]+(?:\.\d{1,2})?",
        str(value)
    )

    if not match:
        return None

    return match.group().replace(",", "")


def find_labeled_amount(text: str, label_pattern: str):
    """Find an amount on the same or following line."""

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    amount_pattern = re.compile(
        r"(?:[₹$€£]|Rs\.?|INR|I)?\s*"
        r"([\d,]+(?:\.\d{1,2})?)\s*$",
        re.IGNORECASE
    )

    for index, line in enumerate(lines):

        label_match = re.search(
            label_pattern,
            line,
            re.IGNORECASE
        )

        if not label_match:
            continue

        remainder = line[label_match.end():]

        amount_match = amount_pattern.search(remainder)

        if amount_match:
            return amount_match.group(1).replace(",", "")

        if index + 1 < len(lines):
            next_match = amount_pattern.search(
                lines[index + 1]
            )

            if next_match:
                return next_match.group(1).replace(",", "")

    return None


def detect_currency(text: str):
    """Detect invoice currency."""

    currency = find_field(
        [r"Currency\s*[:\-]\s*([A-Z]{3})"],
        text
    )

    if currency:
        return currency.upper()

    if re.search(r"₹|\bINR\b|\bRs\.?", text, re.IGNORECASE):
        return "INR"

    if re.search(r"\bUSD\b|\$", text, re.IGNORECASE):
        return "USD"

    if re.search(r"\bEUR\b|€", text, re.IGNORECASE):
        return "EUR"

    if re.search(r"\bGBP\b|£", text, re.IGNORECASE):
        return "GBP"

    return None


def extract_line_items(text: str) -> list:
    """Extract line items from a vertically arranged table."""

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    start_index = None

    for index in range(len(lines) - 3):

        headers = [
            item.lower()
            for item in lines[index:index + 4]
        ]

        if headers == [
            "description",
            "quantity",
            "unit price",
            "line total"
        ]:
            start_index = index + 4
            break

    if start_index is None:
        return []

    quantity_pattern = re.compile(
        r"^\d+(?:\.\d+)?$"
    )

    amount_pattern = re.compile(
        r"^(?:[₹$€£]|Rs\.?|INR|I)?\s*"
        r"[\d,]+(?:\.\d{1,2})?$",
        re.IGNORECASE
    )

    line_items = []
    index = start_index

    while index + 3 < len(lines):

        description = lines[index]
        quantity = lines[index + 1]
        unit_price = lines[index + 2]
        line_total = lines[index + 3]

        if (
            quantity_pattern.fullmatch(quantity)
            and amount_pattern.fullmatch(unit_price)
            and amount_pattern.fullmatch(line_total)
        ):

            line_items.append({
                "description": description,
                "quantity": quantity,
                "unit_price": clean_amount(unit_price),
                "line_total": clean_amount(line_total)
            })

            index += 4

        else:
            index += 1

    return line_items


def extract_invoice_fields(text: str) -> dict:
    """Extract important invoice information."""

    vendor = find_field(
        [
            r"Vendor\s*[:\-]\s*(.*)",
            r"Supplier\s*[:\-]\s*(.*)"
        ],
        text
    )

    invoice_number = find_field(
        [
            r"Invoice\s*(?:Number|No\.?|#)\s*[:\-]?\s*(.*)",
            r"Bill\s*(?:Number|No\.?)\s*[:\-]?\s*(.*)"
        ],
        text
    )

    invoice_date = find_field(
        [
            r"Invoice\s*Date\s*[:\-]?\s*(.*)",
            r"Date\s*[:\-]?\s*(.*)"
        ],
        text
    )

    due_date = find_field(
        [
            r"Due\s*Date\s*[:\-]?\s*(.*)"
        ],
        text
    )

    po_number = find_field(
        [
            r"(?:Purchase\s*Order|PO)\s*"
            r"(?:Number|No\.?|#)?\s*[:\-]?\s*(.*)"
        ],
        text
    )

    subtotal = find_labeled_amount(
        text,
        r"Sub\s*Total"
    )

    tax = find_labeled_amount(
        text,
        r"(?:Tax|GST|VAT)(?:\s*\(\s*\d+(?:\.\d+)?%\s*\))?"
    )

    total = find_labeled_amount(
        text,
        r"(?:Grand\s*Total|Invoice\s*Total|Total\s*Due|Amount\s*Due)"
    )

    date_pattern = re.compile(
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
    )

    if invoice_date:
        date_match = date_pattern.search(invoice_date)
        invoice_date = date_match.group() if date_match else None

    if due_date:
        date_match = date_pattern.search(due_date)
        due_date = date_match.group() if date_match else None

    if invoice_number:
        invoice_number = invoice_number.strip()

    if vendor:
        vendor = vendor.strip()

    if po_number:
        po_number = po_number.strip()

    return {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "po_number": po_number,
        "currency": detect_currency(text),
        "line_items": extract_line_items(text),
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "extraction_method": "PDF text extraction / OCR"
    }
