from pypdf import PdfReader


def extract_pdf_text(pdf_path):
    """
    Extract text from all pages of a PDF.
    """

    reader = PdfReader(pdf_path)

    all_text = []

    for page_number, page in enumerate(reader.pages, start=1):

        try:
            text = page.extract_text()

            if text:
                all_text.append(
                    f"\n--- Page {page_number} ---\n{text}"
                )

        except Exception as error:
            print(
                f"Could not read page {page_number}: {error}"
            )

    return "\n".join(all_text)


def create_chunks(text, chunk_size=4000, overlap=500):
    """
    Split PDF text into overlapping chunks.

    chunk_size = approximate number of characters
    overlap = repeated characters between chunks
    """

    if not text:
        return []

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start = end - overlap

        if start < 0:
            start = 0

    return chunks


if __name__ == "__main__":

    pdf_path = input("Enter PDF path: ").strip()

    print("\nReading PDF...")

    text = extract_pdf_text(pdf_path)

    if not text:
        print("\nNo text could be extracted from this PDF.")
        print("The PDF may be scanned/image-based.")

    else:

        print("\nPDF text extracted successfully!")

        print("\nTotal characters:", len(text))

        chunks = create_chunks(text)

        print("Total chunks:", len(chunks))

        print("\nFirst chunk:\n")
        print(chunks[0][:2000])