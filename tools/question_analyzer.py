import re


QUESTION_TYPES = {
    "what": "WHAT",
    "how": "HOW",
    "why": "WHY",
    "when": "WHEN",
    "where": "WHERE",
    "who": "WHO",
    "which": "WHICH",
    "compare": "COMPARE",
    "comparison": "COMPARE",
    "impact": "IMPACT",
    "effect": "IMPACT",
    "effects": "IMPACT",
    "cause": "CAUSES",
    "causes": "CAUSES",
    "reason": "CAUSES",
    "reasons": "CAUSES",
    "solution": "SOLUTIONS",
    "solutions": "SOLUTIONS",
    "recommendation": "SOLUTIONS",
    "recommendations": "SOLUTIONS",
}


def detect_question_type(question):
    """
    Detect the main type of a research question.
    """

    if not question:
        return "GENERAL"

    question = question.strip().lower()

    # First word of the question
    words = re.findall(r"\b[a-z]+\b", question)

    if not words:
        return "GENERAL"

    first_word = words[0]

    # Direct WH-question detection
    if first_word in QUESTION_TYPES:
        return QUESTION_TYPES[first_word]

    # Search for important research terms
    for word, question_type in QUESTION_TYPES.items():

        if re.search(r"\b" + re.escape(word) + r"\b", question):
            return question_type

    return "GENERAL"


def get_question_instruction(question_type):
    """
    Give the query decomposer instructions according
    to the detected question type.
    """

    instructions = {

        "WHAT":
            "Focus on definition, meaning, characteristics, evidence, and key facts.",

        "HOW":
            "Focus on process, mechanisms, methods, implementation, and factors.",

        "WHY":
            "Focus on causes, reasons, influencing factors, and explanations.",

        "WHEN":
            "Focus on timing, conditions, situations, stages, and circumstances.",

        "WHERE":
            "Focus on locations, contexts, environments, institutions, and settings.",

        "WHO":
            "Focus on people, groups, users, stakeholders, and beneficiaries.",

        "WHICH":
            "Focus on alternatives, comparison, selection, and strongest factors.",

        "COMPARE":
            "Focus on similarities, differences, advantages, disadvantages, and outcomes.",

        "IMPACT":
            "Focus on effects, outcomes, benefits, risks, and measurable changes.",

        "CAUSES":
            "Focus on causes, reasons, risk factors, and contributing variables.",

        "SOLUTIONS":
            "Focus on solutions, interventions, recommendations, and best practices.",

        "GENERAL":
            "Identify the main research aspects and investigate the question from multiple angles."
    }

    return instructions.get(
        question_type,
        instructions["GENERAL"]
    )


if __name__ == "__main__":

    print("=" * 60)
    print("RESEARCH QUESTION ANALYZER")
    print("=" * 60)

    question = input(
        "\nEnter your research question: "
    ).strip()

    question_type = detect_question_type(question)

    instruction = get_question_instruction(
        question_type
    )

    print("\nQuestion:")
    print(question)

    print("\nDetected Question Type:")
    print(question_type)

    print("\nResearch Focus:")
    print(instruction)

    print("\nQuestion analysis completed successfully!")