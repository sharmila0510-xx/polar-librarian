
import pymupdf
import os

def extract_pdf_text(pdf_path):

    pdf_document = pymupdf.open(pdf_path)

    pages = []

    print("Starting PDF text extraction...\n")

    for page_number, page in enumerate(pdf_document, start=1):

        page_text = page.get_text()

        pages.append({
            "page": page_number,
            "text": page_text
        })

        print("Extracted page:", page_number)

    pdf_document.close()

    print("\nText extraction completed!")

    return pages
