from decimal import Decimal, InvalidOperation


TOLERANCE = Decimal("0.01")


def to_decimal(value):
    """Convert a value into a safe decimal number."""

    try:
        if value is None or str(value).strip() == "":
            return None

        number = Decimal(
            str(value)
            .replace(",", "")
            .replace("₹", "")
            .replace("Rs.", "")
            .replace("INR", "")
            .strip()
        )

        if not number.is_finite():
            return None

        return number

    except (InvalidOperation, ValueError, TypeError):
        return None


def validate_invoice(invoice: dict) -> dict:
    """
    Validate invoice fields, financial values
    and mathematical calculations.
    """

    issues = []
    warnings = []

    if not isinstance(invoice, dict):
        return {
            "status": "HUMAN REVIEW REQUIRED",
            "issues": ["Invalid invoice data format."],
            "warnings": []
        }

    # 1. Check required fields
    required_fields = [
        "vendor",
        "invoice_number",
        "invoice_date",
        "total"
    ]

    for field in required_fields:
        if not invoice.get(field):
            issues.append(f"Missing required field: {field}")

    # 2. Validate invoice total
    total = to_decimal(invoice.get("total"))

    if total is None:
        issues.append("Invoice total is missing or invalid.")

    elif total <= 0:
        issues.append("Invoice total must be greater than zero.")

    # 3. Validate line items
    line_items = invoice.get("line_items", [])

    if not isinstance(line_items, list):
        issues.append("Line items must be provided as a list.")
        line_items = []

    calculated_subtotal = Decimal("0.00")

    for index, item in enumerate(line_items, start=1):

        if not isinstance(item, dict):
            issues.append(
                f"Line item {index}: Invalid item format."
            )
            continue

        quantity = to_decimal(item.get("quantity"))
        unit_price = to_decimal(item.get("unit_price"))
        line_total = to_decimal(item.get("line_total"))

        if quantity is None or unit_price is None:
            issues.append(
                f"Line item {index}: Missing or invalid quantity/unit price."
            )
            continue

        if quantity <= 0:
            issues.append(
                f"Line item {index}: Quantity must be greater than zero."
            )
            continue

        if unit_price < 0:
            issues.append(
                f"Line item {index}: Unit price cannot be negative."
            )
            continue

        expected_line_total = quantity * unit_price

        if item.get("line_total") not in (None, ""):

            if line_total is None:
                issues.append(
                    f"Line item {index}: Invalid line total."
                )
                continue

            if line_total < 0:
                issues.append(
                    f"Line item {index}: Line total cannot be negative."
                )
                continue

            if abs(expected_line_total - line_total) > TOLERANCE:
                issues.append(
                    f"Line item {index}: Quantity multiplied by "
                    f"unit price does not match line total."
                )

            calculated_subtotal += line_total

        else:
            calculated_subtotal += expected_line_total

    # 4. Validate subtotal
    subtotal = to_decimal(invoice.get("subtotal"))

    if invoice.get("subtotal") not in (None, ""):

        if subtotal is None:
            issues.append("Subtotal is invalid.")

        elif subtotal < 0:
            issues.append("Subtotal cannot be negative.")

        elif line_items and abs(
            calculated_subtotal - subtotal
        ) > TOLERANCE:
            issues.append(
                "Subtotal does not match the calculated line item amounts."
            )

    elif line_items:
        warnings.append(
            "Subtotal was not provided separately."
        )

    # 5. Validate tax
    tax = to_decimal(invoice.get("tax"))

    if invoice.get("tax") not in (None, ""):

        if tax is None:
            issues.append("Tax amount is invalid.")

        elif tax < 0:
            issues.append("Tax amount cannot be negative.")

    # 6. Verify subtotal + tax = grand total
    if (
        subtotal is not None
        and tax is not None
        and total is not None
    ):

        expected_total = subtotal + tax

        if abs(expected_total - total) > TOLERANCE:
            issues.append(
                "Subtotal plus tax does not match the grand total."
            )

    elif total is not None:
        warnings.append(
            "Complete subtotal and tax breakdown is unavailable."
        )

    # 7. Determine review status
    if issues:
        status = "HUMAN REVIEW REQUIRED"
    else:
        status = "READY FOR CLERK REVIEW"

    return {
        "status": status,
        "issues": issues,
        "warnings": warnings
    }
