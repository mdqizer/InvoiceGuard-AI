from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import fitz
import io

from PIL import Image


OUTPUT = Path("uploads/test_invoices")
OUTPUT.mkdir(parents=True, exist_ok=True)


def create_invoice(filename, title, details):
    path = OUTPUT / filename
    pdf = canvas.Canvas(str(path), pagesize=A4)

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, title)

    pdf.setFont("Helvetica", 11)

    y = 755
    for line in details:
        pdf.drawString(50, y, line)
        y -= 25

    pdf.save()
    print(f"Created: {path}")


# 1. Normal invoice
create_invoice(
    "01_normal_invoice.pdf",
    "SAMPLE INVOICE",
    [
        "Vendor: Sunrise Office Supplies",
        "Invoice Number: SUN-2026-101",
        "Invoice Date: 10/12/2026",
        "Due Date: 25/12/2026",
        "PO Number: PO-101",
        "Description: Office Paper",
        "Quantity: 10",
        "Unit Price: 100",
        "Line Total: 1000",
        "Subtotal: 1000",
        "Tax: 180",
        "Grand Total: 1180",
        "Currency: INR",
    ],
)


# 2. Missing invoice number
create_invoice(
    "02_missing_invoice_number.pdf",
    "SAMPLE INVOICE",
    [
        "Vendor: Green Valley Traders",
        "Invoice Date: 12/12/2026",
        "Due Date: 27/12/2026",
        "PO Number: PO-102",
        "Description: Stationery",
        "Quantity: 5",
        "Unit Price: 200",
        "Line Total: 1000",
        "Subtotal: 1000",
        "Tax: 180",
        "Grand Total: 1180",
        "Currency: INR",
    ],
)


# 3. Incorrect arithmetic
create_invoice(
    "03_arithmetic_error.pdf",
    "SAMPLE INVOICE",
    [
        "Vendor: Metro Equipment Services",
        "Invoice Number: MET-2026-103",
        "Invoice Date: 14/12/2026",
        "Due Date: 29/12/2026",
        "PO Number: PO-103",
        "Description: Computer Accessories",
        "Quantity: 2",
        "Unit Price: 500",
        "Line Total: 1000",
        "Subtotal: 1000",
        "Tax: 180",
        "Grand Total: 1500",
        "Currency: INR",
    ],
)


# 4. Messy formatting
create_invoice(
    "04_messy_format.pdf",
    "INVOICE",
    [
        "SUNSET TECHNOLOGIES",
        "Please process the following invoice.",
        "Due Date: 30/12/2026",
        "Reference: PO-104",
        "Invoice Date: 15/12/2026",
        "Invoice Number: SUN-2026-104",
        "Vendor: Sunset Technologies",
        "Description: Keyboard",
        "Quantity: 4",
        "Unit Price: 250",
        "Line Total: 1000",
        "Tax: 180",
        "Subtotal: 1000",
        "Grand Total: 1180",
        "Currency: INR",
    ],
)


# 5. Scanned PDF (image-only PDF)
original = OUTPUT / "01_normal_invoice.pdf"
scanned = OUTPUT / "05_scanned_invoice.pdf"

document = fitz.open(original)
page = document[0]

pixmap = page.get_pixmap(
    matrix=fitz.Matrix(2, 2),
    alpha=False
)

image = Image.open(
    io.BytesIO(pixmap.tobytes("png"))
)

image_buffer = io.BytesIO()
image.save(image_buffer, format="PNG")
image_buffer.seek(0)

new_pdf = fitz.open()
new_page = new_pdf.new_page(
    width=page.rect.width,
    height=page.rect.height
)

new_page.insert_image(
    new_page.rect,
    stream=image_buffer.getvalue()
)

new_pdf.save(scanned)
new_pdf.close()
document.close()

print(f"Created: {scanned}")
print("\nAll 5 test invoices generated successfully.")