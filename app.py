import streamlit as st
import pandas as pd

from core.extractor import (
    extract_pdf_text,
    extract_invoice_fields
)
from core.validator import validate_invoice
from core.duplicate_checker import check_duplicate
from core.database import (
    save_invoice,
    get_all_invoices,
    create_database
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="InvoiceGuard AI",
    page_icon="🛡️",
    layout="wide"
)

create_database()


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "invoice_data": None,
    "verification": None,
    "duplicate_result": None,
    "saved": False,
    "extracted_text": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# HEADER
# ==================================================

st.title("🛡️ InvoiceGuard AI")

st.caption(
    "Intelligent Invoice Verification & Risk Detection System"
)

st.write(
    """
    An invoice verification workspace designed to help
    accounts teams extract invoice information, identify
    financial inconsistencies and detect potential duplicates.
    
    Final payment decisions always remain with authorised staff.
    """
)

st.divider()


# ==================================================
# UPLOAD AND EXTRACTION
# ==================================================

st.subheader("1. Upload Invoice")

uploaded_file = st.file_uploader(
    "Choose an invoice PDF",
    type=["pdf"],
    help="Currently supports text-based PDF invoices."
)

if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    if st.button(
        "Extract Invoice Information",
        type="primary"
    ):

        try:

            file_bytes = uploaded_file.getvalue()

            extracted_text = extract_pdf_text(file_bytes)

            if not extracted_text.strip():

                st.session_state.invoice_data = None
                st.session_state.verification = None
                st.session_state.duplicate_result = None

                st.warning(
                    "No readable text was found. "
                    "This may be a scanned PDF. "
                    "OCR is not implemented yet."
                )

            else:

                extracted_fields = extract_invoice_fields(
                    extracted_text
                )

                st.session_state.invoice_data = extracted_fields
                st.session_state.extracted_text = extracted_text

                st.session_state.verification = None
                st.session_state.duplicate_result = None
                st.session_state.saved = False

                st.success(
                    "Invoice information extracted successfully."
                )

        except Exception as error:

            st.error(f"Extraction failed: {error}")


# ==================================================
# ORIGINAL PDF TEXT
# ==================================================

if st.session_state.extracted_text:

    with st.expander("View Original Extracted PDF Text"):

        st.text_area(
            "Extracted PDF content",
            st.session_state.extracted_text,
            height=250,
            disabled=True
        )


# ==================================================
# REVIEW AND EDIT EXTRACTED INFORMATION
# ==================================================

if st.session_state.invoice_data is not None:

    st.divider()

    st.subheader("2. Review Extracted Information")

    st.info(
        "Review every extracted value. Correct inaccurate "
        "information before running verification."
    )

    invoice = st.session_state.invoice_data

    currency_options = [
        "INR",
        "USD",
        "EUR",
        "GBP",
        "Other"
    ]

    detected_currency = invoice.get("currency")

    currency_index = (
        currency_options.index(detected_currency)
        if detected_currency in currency_options
        else 0
    )

    original_items = invoice.get("line_items") or []

    line_item_data = pd.DataFrame(
        original_items,
        columns=[
            "description",
            "quantity",
            "unit_price",
            "line_total"
        ]
    )

    with st.form("invoice_review_form"):

        st.markdown("#### Invoice Details")

        col1, col2 = st.columns(2)

        with col1:

            vendor = st.text_input(
                "Vendor / Supplier",
                value=invoice.get("vendor") or ""
            )

            invoice_number = st.text_input(
                "Invoice Number",
                value=invoice.get("invoice_number") or ""
            )

            invoice_date = st.text_input(
                "Invoice Date",
                value=invoice.get("invoice_date") or ""
            )

            po_number = st.text_input(
                "Purchase Order Number",
                value=invoice.get("po_number") or ""
            )

        with col2:

            due_date = st.text_input(
                "Due Date",
                value=invoice.get("due_date") or ""
            )

            currency = st.selectbox(
                "Currency",
                currency_options,
                index=currency_index
            )

            subtotal = st.text_input(
                "Subtotal",
                value=invoice.get("subtotal") or ""
            )

            tax = st.text_input(
                "Tax Amount",
                value=invoice.get("tax") or ""
            )

        total = st.text_input(
            "Grand Total",
            value=invoice.get("total") or ""
        )

        st.markdown("#### Invoice Line Items")

        edited_items = st.data_editor(
            line_item_data,
            num_rows="dynamic",
            use_container_width=True,
            key="invoice_line_items_editor"
        )

        verify_button = st.form_submit_button(
            "Verify Invoice",
            type="primary",
            use_container_width=True
        )

    # ==================================================
    # VERIFICATION
    # ==================================================

    if verify_button:

        invoice_record = {
            "vendor": vendor.strip(),
            "invoice_number": invoice_number.strip(),
            "invoice_date": invoice_date.strip(),
            "due_date": due_date.strip(),
            "po_number": po_number.strip(),
            "currency": currency,
            "subtotal": subtotal.strip(),
            "tax": tax.strip(),
            "total": total.strip(),
            "line_items": edited_items.to_dict(
                orient="records"
            )
        }

        validation_result = validate_invoice(
            invoice_record
        )

        existing_invoices = get_all_invoices()

        duplicate_result = check_duplicate(
            invoice_record,
            existing_invoices
        )

        st.session_state.invoice_data = invoice_record
        st.session_state.verification = validation_result
        st.session_state.duplicate_result = duplicate_result
        st.session_state.saved = False


# ==================================================
# VERIFICATION RESULTS
# ==================================================

if (
    st.session_state.verification is not None
    and st.session_state.duplicate_result is not None
):

    validation = st.session_state.verification
    duplicate = st.session_state.duplicate_result

    st.divider()

    st.subheader("3. Verification Results")

    col1, col2 = st.columns(2)

    with col1:

        if validation["issues"]:

            st.error("HUMAN REVIEW REQUIRED")

        else:

            st.success("READY FOR CLERK REVIEW")

    with col2:

        duplicate_status = duplicate["duplicate_status"]

        if duplicate_status == "NO MATCH FOUND":

            st.success("NO MATCH FOUND")

        elif duplicate_status == "POTENTIAL DUPLICATE":

            st.error("POTENTIAL DUPLICATE")

        else:

            st.warning(duplicate_status)

    # ----------------------------------------------
    # VALIDATION ISSUES
    # ----------------------------------------------

    if validation["issues"]:

        st.markdown("#### Verification Issues")

        for issue in validation["issues"]:
            st.error(issue)

    else:

        st.success(
            "No mathematical or required-field issues detected."
        )

    # ----------------------------------------------
    # WARNINGS
    # ----------------------------------------------

    if validation["warnings"]:

        st.markdown("#### Warnings")

        for warning in validation["warnings"]:
            st.warning(warning)

    # ----------------------------------------------
    # DUPLICATE INFORMATION
    # ----------------------------------------------

    st.markdown("#### Duplicate Detection")

    st.write(duplicate["message"])

    if duplicate["matched_invoice"]:

        st.write("Previously recorded matching invoice:")

        st.json(duplicate["matched_invoice"])

    # ----------------------------------------------
    # SAVE CONTROL
    # ----------------------------------------------

    can_save = (
        not validation["issues"]
        and duplicate_status == "NO MATCH FOUND"
    )

    if can_save and not st.session_state.saved:

        st.info(
            "Available checks passed. An authorised clerk "
            "must still review the invoice before any "
            "payment decision."
        )

        if st.button(
            "Save Invoice Record",
            type="primary"
        ):

            try:

                invoice_id = save_invoice(
                    st.session_state.invoice_data
                )

                st.session_state.saved = True

                st.success(
                    f"Invoice record saved successfully. ID: {invoice_id}"
                )

            except Exception as error:

                st.error(
                    f"Could not save invoice: {error}"
                )

    elif st.session_state.saved:

        st.success(
            "This invoice record has already been saved."
        )

    else:

        st.warning(
            "This invoice cannot be saved as a verified record. "
            "Resolve the issues or review the potential duplicate."
        )


# ==================================================
# INVOICE HISTORY
# ==================================================

st.divider()

st.subheader("4. Previously Recorded Invoices")

try:

    invoice_history = get_all_invoices()

    if invoice_history:

        st.dataframe(
            invoice_history,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Total recorded invoices: {len(invoice_history)}"
        )

    else:

        st.info("No invoice records have been saved yet.")

except Exception as error:

    st.error(f"Could not load invoice history: {error}")


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "InvoiceGuard AI | Human-in-the-loop invoice verification"
)


st.markdown("""
---

### Document Extraction & OCR

InvoiceGuard AI supports automated text extraction from digital PDFs and OCR-based extraction from scanned PDF documents.

Extraction accuracy may vary depending on document quality, scan resolution, formatting, and invoice layout. All extracted information must be verified by an authorized clerk before approval.

**Important:** InvoiceGuard AI assists human decision-making. It does not independently authorize, approve, or release payments.
""")
