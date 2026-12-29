import re


def normalize_words(text):
    """
    Convert text into simple lowercase words.
    """

    if not text:
        return []

    text = text.lower()

    words = re.findall(r"\b[a-zA-Z]{3,}\b", text)

    return words


def find_relevant_chunks(question, chunks, top_k=3):
    """
    Find the most relevant PDF chunks for a question.

    Relevance is calculated using keyword overlap.
    """

    question_words = set(normalize_words(question))

    # Common words that are not useful for matching
    stop_words = {
        "what",
        "are",
        "the",
        "and",
        "how",
        "does",
        "this",
        "that",
        "with",
        "from",
        "which",
        "why",
        "for",
        "about",
        "online",
        "learning"
    }

    question_words = question_words - stop_words

    scored_chunks = []

    for index, chunk in enumerate(chunks):

        chunk_words = set(normalize_words(chunk))

        matched_words = question_words.intersection(chunk_words)

        score = len(matched_words)

        scored_chunks.append({
            "chunk_id": index + 1,
            "score": score,
            "matched_words": list(matched_words),
            "text": chunk
        })

    # Highest score first
    scored_chunks.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Return only useful chunks
    relevant = [
        item
        for item in scored_chunks[:top_k]
        if item["score"] > 0
    ]

    return relevant


if __name__ == "__main__":

    from pdf_reader import extract_pdf_text, create_chunks

    pdf_path = "pdf/Research report rabia.pdf"

    print("=" * 60)
    print("PDF RELEVANCE TEST")
    print("=" * 60)

    print("\nReading PDF...")

    text = extract_pdf_text(pdf_path)

    if not text:

        print("\nCould not extract PDF text.")

    else:

        chunks = create_chunks(text)

        print(f"\nTotal chunks: {len(chunks)}")

        question = input(
            "\nEnter your research question: "
        ).strip()

        relevant_chunks = find_relevant_chunks(
            question,
            chunks,
            top_k=3
        )

        print("\n" + "=" * 60)
        print("RELEVANT PDF CHUNKS")
        print("=" * 60)

        if not relevant_chunks:

            print("\nNo relevant chunks found.")

        else:

            for item in relevant_chunks:

                print(
                    f"\nChunk {item['chunk_id']} "
                    f"(Score: {item['score']})"
                )

                print(
                    "Matched words:",
                    ", ".join(item["matched_words"])
                )

                print("\nText:")
                print(item["text"][:1500])

                print("\n" + "-" * 60)