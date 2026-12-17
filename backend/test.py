
import fitz

# Open our first Antarctic document
pdf_document = fitz.open("documents/document3.pdf")

print("PDF opened successfully!")

# Check how many pages are available
print("Total pages:", len(pdf_document))

# Read the first page
first_page = pdf_document[0]

# Extract the text
extracted_text = first_page.get_text()

print("\nFirst page content:")
print(extracted_text[:1000])

# Close the document
pdf_document.close()

print("\nPDF processing completed!")
