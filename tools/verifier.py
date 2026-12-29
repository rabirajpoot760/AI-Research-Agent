import re
from collections import Counter


def normalize_text(text):
    """
    Convert text into simple normalized words.
    """

    if not text:
        return []

    text = text.lower()

    words = re.findall(r"\b[a-z]{4,}\b", text)

    stop_words = {
        "about",
        "after",
        "again",
        "also",
        "because",
        "being",
        "between",
        "could",
        "does",
        "during",
        "from",
        "have",
        "into",
        "more",
        "other",
        "over",
        "such",
        "than",
        "that",
        "their",
        "there",
        "these",
        "they",
        "this",
        "through",
        "using",
        "were",
        "which",
        "while",
        "with",
        "would"
    }

    return [
        word
        for word in words
        if word not in stop_words
    ]


def get_common_terms(text1, text2, minimum_terms=3):
    """
    Find important terms appearing in both texts.
    """

    words1 = set(normalize_text(text1))
    words2 = set(normalize_text(text2))

    common = words1.intersection(words2)

    return list(common)[:minimum_terms]


def compare_sources(source1, source2):
    """
    Compare two research sources.

    Returns a similarity score based on
    common research terms.
    """

    text1 = source1.get("clean_content", "")
    text2 = source2.get("clean_content", "")

    words1 = set(normalize_text(text1))
    words2 = set(normalize_text(text2))

    if not words1 or not words2:
        return 0

    common_words = words1.intersection(words2)

    smaller_source = min(
        len(words1),
        len(words2)
    )

    if smaller_source == 0:
        return 0

    score = (
        len(common_words) / smaller_source
    ) * 100

    return round(score, 2)


def verify_sources(
    sources,
    minimum_score=5
):
    """
    Cross-reference web sources.

    A source is considered supported when
    another independent source shares enough
    relevant terms.
    """

    verified_sources = []

    for index, source in enumerate(sources):

        support_count = 0
        supporting_sources = []

        for other_index, other_source in enumerate(sources):

            if index == other_index:
                continue

            score = compare_sources(
                source,
                other_source
            )

            if score >= minimum_score:

                support_count += 1

                supporting_sources.append({
                    "title": other_source.get(
                        "title",
                        ""
                    ),
                    "url": other_source.get(
                        "url",
                        ""
                    ),
                    "score": score
                })

        if support_count >= 1:

            verification_status = "SUPPORTED"

        else:

            verification_status = "WEAK"

        verified_sources.append({

            "title": source.get(
                "title",
                ""
            ),

            "url": source.get(
                "url",
                ""
            ),

            "content": source.get(
                "clean_content",
                ""
            ),

            "verification_status":
                verification_status,

            "support_count":
                support_count,

            "supporting_sources":
                supporting_sources
        })

    return verified_sources


def summarize_verification(results):
    """
    Create a simple verification summary.
    """

    total = len(results)

    supported = sum(
        1
        for result in results
        if result["verification_status"]
        == "SUPPORTED"
    )

    weak = sum(
        1
        for result in results
        if result["verification_status"]
        == "WEAK"
    )

    return {
        "total_sources": total,
        "supported_sources": supported,
        "weak_sources": weak
    }


if __name__ == "__main__":

    print("=" * 70)
    print("CROSS-REFERENCE VERIFIER TEST")
    print("=" * 70)

    # Sample research sources
    test_sources = [

        {
            "title":
                "Online Learning Challenges Study",

            "url":
                "https://example.com/source1",

            "clean_content":
                """
                Online learning can create challenges
                for students because of poor internet
                connectivity, limited digital devices,
                lack of digital skills, and reduced
                interaction with teachers.
                """
        },

        {
            "title":
                "Student Online Learning Research",

            "url":
                "https://example.com/source2",

            "clean_content":
                """
                Students may experience online learning
                difficulties because of poor internet
                connectivity, limited access to digital
                devices, technical problems, and lack
                of teacher interaction.
                """
        },

        {
            "title":
                "Online Education Benefits",

            "url":
                "https://example.com/source3",

            "clean_content":
                """
                Online education provides flexible
                learning opportunities and allows
                students to study from different
                locations.
                """
        }
    ]

    print("\nTesting cross-reference verification...")

    results = verify_sources(
        test_sources,
        minimum_score=5
    )

    summary = summarize_verification(
        results
    )

    print("\nVerification Results:")

    for index, result in enumerate(
        results,
        start=1
    ):

        print(
            f"\n{index}. {result['title']}"
        )

        print(
            "Status:",
            result["verification_status"]
        )

        print(
            "Supporting sources:",
            result["support_count"]
        )

    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)

    print(
        "Total sources:",
        summary["total_sources"]
    )

    print(
        "Supported sources:",
        summary["supported_sources"]
    )

    print(
        "Weak sources:",
        summary["weak_sources"]
    )

    print(
        "\nCross-reference verification "
        "test completed successfully!"
    )