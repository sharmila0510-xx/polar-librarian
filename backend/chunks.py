
import os
import json
import pymupdf

DOCUMENT_FOLDER = "documents"
CHUNK_FOLDER = "chunks"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


def extract_pages_from_pdf(pdf_path):
    """Extract text from each PDF page separately."""

    pdf = pymupdf.open(pdf_path)
    pages = []

    for page_number, page in enumerate(pdf, start=1):
        text = page.get_text()

        if text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })

    pdf.close()
    return pages


def split_into_chunks(text):
    """Split text into smaller overlapping chunks."""

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + CHUNK_SIZE
        chunk_text = " ".join(words[start:end])

        chunks.append(chunk_text)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def process_pdfs():

    os.makedirs(CHUNK_FOLDER, exist_ok=True)

    if not os.path.exists(DOCUMENT_FOLDER):
        print("Documents folder not found!")
        return

    pdf_files = [
        file for file in os.listdir(DOCUMENT_FOLDER)
        if file.lower().endswith(".pdf")
    ]

    if not pdf_files:
        print("No PDF files found!")
        return

    for filename in pdf_files:

        pdf_path = os.path.join(DOCUMENT_FOLDER, filename)

        print(f"\nProcessing: {filename}")

        if os.path.getsize(pdf_path) == 0:
            print("Skipping empty PDF!")
            continue

        try:
            pages = extract_pages_from_pdf(pdf_path)

            if not pages:
                print("No extractable text found!")
                continue

            data = []
            chunk_id = 1

            for page_data in pages:

                page_chunks = split_into_chunks(page_data["text"])

                for chunk in page_chunks:

                    data.append({
                        "chunk_id": chunk_id,
                        "source": filename,
                        "page": page_data["page"],
                        "text": chunk
                    })

                    chunk_id += 1

            output_file = os.path.join(
                CHUNK_FOLDER,
                os.path.splitext(filename)[0] + ".json"
            )

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)

            print(f"Created {len(data)} chunks")
            print(f"Saved to: {output_file}")

        except Exception as e:
            print(f"Error processing {filename}: {e}")


if __name__ == "__main__":
    process_pdfs()
