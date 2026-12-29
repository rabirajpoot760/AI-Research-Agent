import json
import logging
import ollama

logger = logging.getLogger(__name__)


def decompose_query(question, number_of_queries=5):
    prompt = f"""
You are a research query planning agent.

User research question:
{question}

Break this question into {number_of_queries} different,
focused web-search queries.

Requirements:
- Each query must investigate a different aspect.
- Queries must be specific and useful for research.
- Avoid duplicate queries.
- Do not add explanations.
- Return ONLY valid JSON.

Required format:
{{
    "queries": [
        "query 1",
        "query 2",
        "query 3",
        "query 4",
        "query 5"
    ]
}}
"""

    try:
        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            format="json",
            options={
                "temperature": 0.2
            }
        )

        content = response["message"]["content"].strip()

        # Remove markdown formatting if Llama adds it
        if content.startswith("```"):
            content = content.replace("```json", "")
            content = content.replace("```", "")
            content = content.strip()

        data = json.loads(content)

        queries = data.get("queries", [])

        if not isinstance(queries, list):
            raise ValueError("Queries must be a list.")

        # Remove empty queries
        queries = [
            q.strip()
            for q in queries
            if isinstance(q, str) and q.strip()
        ]

        # Remove duplicates
        queries = list(dict.fromkeys(queries))

        return queries[:number_of_queries]

    except Exception as error:
        logger.exception("Query decomposition error: %s", error)
        print("Query decomposition error:", error)
        return [question]


if __name__ == "__main__":

    question = input("Enter your research question: ")

    queries = decompose_query(question)

    print("\nGenerated Search Queries:\n")

    for index, query in enumerate(queries, start=1):
        print(f"{index}. {query}")