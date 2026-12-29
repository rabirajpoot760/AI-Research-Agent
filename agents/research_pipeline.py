import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from tools.pdf_reader import extract_pdf_text, create_chunks
from tools.pdf_relevance import find_relevant_chunks
from tools.question_analyzer import (
    detect_question_type,
    get_question_instruction
)
from agents.query_decomposer import decompose_query
from tools.web_search import (
    search_multiple_queries,
    remove_duplicate_urls
)
from tools.content_cleaner import clean_search_results


def run_research(
    question,
    pdf_path=None,
    number_of_queries=5,
    web_results_per_query=3
):

    print("\n" + "=" * 70)
    print("RESEARCH & SYNTHESIS AGENT")
    print("=" * 70)

    # 1. Question Analysis
    print("\n[1/6] Analyzing research question...")

    question_type = detect_question_type(question)

    research_instruction = get_question_instruction(
        question_type
    )

    print("Question Type:", question_type)
    print("Research Focus:", research_instruction)

    # 2. PDF Processing
    pdf_text = ""
    pdf_chunks = []
    relevant_pdf_chunks = []

    if pdf_path:

        print("\n[2/6] Reading PDF...")

        if not os.path.exists(pdf_path):

            print("PDF not found:", pdf_path)

        else:

            pdf_text = extract_pdf_text(pdf_path)

            if pdf_text:

                pdf_chunks = create_chunks(pdf_text)

                print(
                    "PDF text extracted:",
                    len(pdf_text),
                    "characters"
                )

                print(
                    "PDF chunks:",
                    len(pdf_chunks)
                )

                relevant_pdf_chunks = find_relevant_chunks(
                    question,
                    pdf_chunks,
                    top_k=3
                )

                print(
                    "Relevant PDF chunks:",
                    len(relevant_pdf_chunks)
                )

            else:

                print("No text extracted from PDF.")

    else:

        print("\n[2/6] No PDF provided.")

    # 3. Query Decomposition
    print("\n[3/6] Generating multiple search queries...")

    queries = decompose_query(
        question,
        number_of_queries=number_of_queries
    )

    print("\nGenerated Queries:")

    for index, query in enumerate(queries, start=1):

        print(f"{index}. {query}")

    # 4. Web Search
    print("\n[4/6] Performing multi-query web search...")

    web_results = search_multiple_queries(
        queries,
        max_results=web_results_per_query
    )

    print(
        "\nRaw web results:",
        len(web_results)
    )

    # 5. Duplicate Removal
    print("\n[5/6] Removing duplicate sources...")

    unique_results = remove_duplicate_urls(
        web_results
    )

    print(
        "Unique web sources:",
        len(unique_results)
    )

    # 6. Noise Cleaning
    print("\n[6/6] Cleaning web content...")

    cleaned_results = clean_search_results(
        unique_results,
        min_length=200
    )

    print(
        "\nClean research sources:",
        len(cleaned_results)
    )

    # Final package
    research_package = {

        "question": question,

        "question_type": question_type,

        "research_instruction":
            research_instruction,

        "pdf": {

            "path": pdf_path,

            "total_characters":
                len(pdf_text),

            "total_chunks":
                len(pdf_chunks),

            "relevant_chunks":
                relevant_pdf_chunks
        },

        "search_queries": queries,

        "web_sources": cleaned_results
    }

    print("\n" + "=" * 70)
    print("RESEARCH PIPELINE COMPLETED")
    print("=" * 70)

    print("\nQuestion:", question)
    print("Type:", question_type)

    print(
        "Relevant PDF chunks:",
        len(relevant_pdf_chunks)
    )

    print(
        "Search queries:",
        len(queries)
    )

    print(
        "Clean web sources:",
        len(cleaned_results)
    )

    return research_package


if __name__ == "__main__":

    print("=" * 70)
    print("RESEARCH PIPELINE TEST")
    print("=" * 70)

    question = input(
        "\nEnter your research question: "
    ).strip()

    pdf_path = input(
        "\nEnter PDF path "
        "(press Enter for no PDF): "
    ).strip()

    if not pdf_path:
        pdf_path = None

    result = run_research(
        question=question,
        pdf_path=pdf_path,
        number_of_queries=5,
        web_results_per_query=3
    )

    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)

    print("\nQuestion:")
    print(result["question"])

    print("\nQuestion Type:")
    print(result["question_type"])

    print("\nSearch Queries:")

    for query in result["search_queries"]:

        print("-", query)

    print(
        "\nRelevant PDF Chunks:",
        len(result["pdf"]["relevant_chunks"])
    )

    print(
        "Clean Web Sources:",
        len(result["web_sources"])
    )