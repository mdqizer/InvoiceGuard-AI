from rapidfuzz import fuzz


def normalize_text(value):
    """Normalize text for consistent comparison."""

    if value is None:
        return ""

    return " ".join(str(value).lower().strip().split())


def check_duplicate(new_invoice: dict, existing_invoices: list) -> dict:
    """
    Compare a new invoice against previously recorded invoices.

    Exact matches are flagged as potential duplicates.
    Similar matches require human review.
    """

    new_vendor = normalize_text(new_invoice.get("vendor"))
    new_number = normalize_text(new_invoice.get("invoice_number"))
    new_total = normalize_text(new_invoice.get("total"))

    for old_invoice in existing_invoices:

        old_vendor = normalize_text(old_invoice.get("vendor"))
        old_number = normalize_text(old_invoice.get("invoice_number"))
        old_total = normalize_text(old_invoice.get("total"))

        # Exact duplicate check
        if (
            new_vendor == old_vendor
            and new_number == old_number
            and new_number != ""
        ):
            return {
                "duplicate_status": "POTENTIAL DUPLICATE",
                "message": "Same vendor and invoice number already exist.",
                "matched_invoice": old_invoice
            }

        # Similarity check
        vendor_similarity = fuzz.ratio(new_vendor, old_vendor)
        number_similarity = fuzz.ratio(new_number, old_number)

        if (
            vendor_similarity >= 85
            and number_similarity >= 80
            and new_number != ""
            and old_number != ""
        ):
            return {
                "duplicate_status": "SIMILAR INVOICE - HUMAN REVIEW",
                "message": "This invoice looks similar to a previously recorded invoice.",
                "matched_invoice": old_invoice
            }

    return {
        "duplicate_status": "NO MATCH FOUND",
        "message": "No matching invoice was found in the available records.",
        "matched_invoice": None
    }