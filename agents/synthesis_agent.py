# agents/synthesis_agent.py

import json
import logging
import os
import re
import requests
from typing import List

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))


# ============================================================
# REPORT DATA MODEL
# ============================================================

class ResearchReport(BaseModel):

    question: str

    question_type: str = "GENERAL"

    definition: str = ""

    problem_statement: str = ""

    summary: str = ""

    objectives: List[str] = Field(
        default_factory=list
    )

    key_findings: List[str] = Field(
        default_factory=list
    )

    discussion: str = ""

    limitations: List[str] = Field(
        default_factory=list
    )

    sources: List[str] = Field(
        default_factory=list
    )

    conclusion: str = ""


# ============================================================
# LLAMA 3.2
# ============================================================

def generate_with_llama(prompt: str):

    url = OLLAMA_URL

    payload = {

        "model": OLLAMA_MODEL,

        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],

        "stream": False,

        "format": "json",

        "options": {

            "temperature": 0.1,

            # Large enough to avoid truncating full JSON reports
            "num_predict": 1024,

            # Keep context manageable for CPU speed
            "num_ctx": 4096
        }
    }

    try:

        logger.info(
            "Sending synthesis request to Ollama model=%s url=%s timeout=%ss",
            OLLAMA_MODEL,
            url,
            OLLAMA_TIMEOUT
        )

        response = requests.post(
            url,
            json=payload,
            timeout=OLLAMA_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        if "message" not in data:

            logger.error("Unexpected Ollama response keys: %s", list(data.keys()))
            raise RuntimeError(
                "Ollama returned an unexpected response."
            )

        content = data["message"].get(
            "content",
            ""
        )

        if not content.strip():

            logger.error("Ollama returned empty content. Full payload keys: %s", list(data.keys()))
            raise RuntimeError(
                "Llama returned an empty response."
            )

        if data.get("done_reason") == "length":
            logger.warning(
                "Ollama response hit token limit (done_reason=length, eval_count=%s). JSON may be truncated.",
                data.get("eval_count")
            )

        logger.info(
            "Ollama synthesis completed (chars=%d, done_reason=%s, eval_count=%s)",
            len(content),
            data.get("done_reason"),
            data.get("eval_count")
        )

        return content

    except requests.exceptions.Timeout as error:

        logger.error("Ollama request timed out after %ss: %s", OLLAMA_TIMEOUT, error)
        raise RuntimeError(
            f"Llama ({OLLAMA_MODEL}) timed out after {OLLAMA_TIMEOUT}s while generating the report."
        )

    except requests.exceptions.ConnectionError as error:

        logger.error("Cannot connect to Ollama at %s: %s", url, error)
        raise RuntimeError(
            f"Cannot connect to Ollama at {url}. "
            "Make sure Ollama is running."
        )

    except requests.exceptions.HTTPError as error:

        logger.error("Ollama HTTP error: %s", error)
        raise RuntimeError(
            f"Ollama API error: {error}"
        )

    except Exception as error:

        logger.exception("Llama synthesis error")
        raise RuntimeError(
            f"Llama synthesis error: {error}"
        )


# ============================================================
# CLEAN JSON
# ============================================================

def clean_json_response(text: str) -> str:

    if not text:

        return "{}"

    text = text.strip()

    # Remove Markdown code fences
    text = re.sub(
        r"```json",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"```",
        "",
        text
    )

    text = text.strip()

    # Find JSON object
    start = text.find("{")

    end = text.rfind("}")

    if start != -1 and end != -1:

        return text[start:end + 1]

    return text


# ============================================================
# UNWRAP REPORT
# ============================================================

def unwrap_report(data):

    if not isinstance(data, dict):

        return data

    if "research_report" in data:

        return data["research_report"]

    if "report" in data:

        return data["report"]

    return data


# ============================================================
# PDF EVIDENCE
# ============================================================

def format_pdf_evidence(pdf_evidence):

    if not pdf_evidence:

        return "No PDF evidence available."

    formatted = []

    for index, item in enumerate(
        pdf_evidence[:3],
        start=1
    ):

        if isinstance(item, dict):

            text = (
                item.get("text")
                or item.get("content")
                or ""
            )

            score = item.get(
                "score",
                ""
            )

            # Keep evidence compact
            text = str(text)[:1400]

            formatted.append(
                f"""
PDF EVIDENCE {index}

Relevance Score: {score}

{text}
"""
            )

        else:

            formatted.append(
                f"""
PDF EVIDENCE {index}

{str(item)[:1400]}
"""
            )

    return "\n".join(
        formatted
    )


# ============================================================
# WEB EVIDENCE
# ============================================================

def format_web_evidence(web_evidence):

    if not web_evidence:

        return "No web evidence available."

    formatted = []

    for index, source in enumerate(
        web_evidence[:5],
        start=1
    ):

        if not isinstance(source, dict):

            continue

        title = source.get(
            "title",
            "Untitled"
        )

        url = source.get(
            "url",
            ""
        )

        content = (
            source.get("clean_content")
            or source.get("cleaned_content")
            or source.get("content")
            or source.get("text")
            or ""
        )

        verification = source.get(
            "verification",
            source.get(
                "status",
                "Not specified"
            )
        )

        # Keep web evidence compact
        content = str(content)[:900]

        formatted.append(
            f"""
WEB SOURCE {index}

Title:
{title}

URL:
{url}

Verification:
{verification}

Evidence:
{content}
"""
        )

    return "\n".join(
        formatted
    )


# ============================================================
# SYNTHESIS PROMPT
# ============================================================

def build_synthesis_prompt(
    question,
    question_type,
    pdf_evidence,
    web_evidence
):

    pdf_text = format_pdf_evidence(
        pdf_evidence
    )

    web_text = format_web_evidence(
        web_evidence
    )

    prompt = f"""
You are a professional research synthesis AI.

Answer the research question using ONLY the
evidence supplied below.

RESEARCH QUESTION:
{question}

QUESTION TYPE:
{question_type}

RULES:

1. Use only the supplied evidence.
2. Do not invent facts.
3. Do not invent statistics.
4. Do not invent researchers or dates.
5. Do not invent URLs.
6. Remove irrelevant or promotional information.
7. Prefer information supported by multiple sources.
8. If evidence is insufficient, say so.
9. Use clear professional English.
10. Answer the question directly.
11. Return ONLY valid JSON.
12. Do not use Markdown.
13. Sources must use URLs provided in the evidence.

==================================================
PDF EVIDENCE
==================================================

{pdf_text}

==================================================
WEB EVIDENCE
==================================================

{web_text}

==================================================
REQUIRED JSON
==================================================

{{
    "question": "{question}",

    "question_type": "{question_type}",

    "definition": "Clear definition.",

    "problem_statement": "Clear problem statement.",

    "summary": "Short evidence-based summary.",

    "objectives": [
        "Objective 1",
        "Objective 2",
        "Objective 3"
    ],

    "key_findings": [
        "Finding 1",
        "Finding 2",
        "Finding 3"
    ],

    "discussion": "Evidence-based discussion.",

    "limitations": [
        "Limitation 1",
        "Limitation 2"
    ],

    "sources": [
        "actual URL from evidence"
    ],

    "conclusion": "Direct evidence-based conclusion."
}}

IMPORTANT:

- objectives = JSON list
- key_findings = JSON list
- limitations = JSON list
- sources = JSON list
- all other fields = strings
- Return JSON only
"""

    return prompt


# ============================================================
# SYNTHESIZE RESEARCH
# ============================================================

def synthesize_research(
    question,
    question_type="GENERAL",
    pdf_evidence=None,
    web_evidence=None
):

    prompt = build_synthesis_prompt(

        question=question,

        question_type=question_type,

        pdf_evidence=pdf_evidence,

        web_evidence=web_evidence
    )

    # --------------------------------------------------------
    # CALL LLAMA
    # --------------------------------------------------------

    result = generate_with_llama(
        prompt
    )

    # --------------------------------------------------------
    # CLEAN JSON
    # --------------------------------------------------------

    cleaned_result = clean_json_response(
        result
    )

    # --------------------------------------------------------
    # PARSE JSON
    # --------------------------------------------------------

    try:

        report_data = json.loads(
            cleaned_result
        )

    except json.JSONDecodeError:

        # One simple recovery attempt
        start = result.find("{")

        end = result.rfind("}")

        if start == -1 or end == -1:

            raise RuntimeError(
                "Llama did not return valid JSON."
            )

        try:

            report_data = json.loads(
                result[start:end + 1]
            )

        except json.JSONDecodeError as error:

            raise RuntimeError(
                f"Could not parse Llama JSON: {error}"
            )


    # --------------------------------------------------------
    # UNWRAP & NORMALIZE
    # --------------------------------------------------------

    report_data = unwrap_report(
        report_data
    )

    if isinstance(report_data, dict):
        report_data.setdefault("question", question)
        report_data.setdefault("question_type", question_type)

        for str_field in (
            "question",
            "question_type",
            "definition",
            "problem_statement",
            "summary",
            "discussion",
            "conclusion"
        ):
            if report_data.get(str_field) is None:
                report_data[str_field] = ""
            elif not isinstance(report_data.get(str_field), str):
                report_data[str_field] = str(report_data[str_field])

        for list_field in (
            "objectives",
            "key_findings",
            "limitations",
            "sources"
        ):
            value = report_data.get(list_field)
            if value is None:
                report_data[list_field] = []
            elif isinstance(value, str):
                report_data[list_field] = [value] if value.strip() else []
            elif isinstance(value, list):
                report_data[list_field] = [str(item) for item in value if item is not None]
            else:
                report_data[list_field] = [str(value)]


    # --------------------------------------------------------
    # PYDANTIC VALIDATION
    # --------------------------------------------------------

    try:

        report = ResearchReport.model_validate(
            report_data
        )

    except Exception as error:

        logger.error(
            "Research report validation failed: %s | raw_data=%s",
            error,
            str(report_data)[:1000]
        )
        raise RuntimeError(
            f"Research report validation failed: {error}"
        )


    return report


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    question = (
        "What is the impact of online learning "
        "on student engagement?"
    )

    question_type = "IMPACT"

    pdf_evidence = [
        {
            "text": """
Online learning provides flexible access to
educational materials. Student engagement can
be influenced by interaction, feedback,
collaboration and instructional design.
""",
            "score": 3
        }
    ]

    web_evidence = [

        {
            "title":
            "Online Learning Research",

            "url":
            "https://eric.ed.gov/",

            "cleaned_content":
            """
Research indicates that online learning
engagement can be affected by interaction,
feedback and course design.
""",

            "verification":
            "SUPPORTED"
        },

        {
            "title":
            "Online Education Research",

            "url":
            "https://www.ncbi.nlm.nih.gov/",

            "cleaned_content":
            """
Research suggests that learner interaction
and effective instructional design can
support engagement in online education.
""",

            "verification":
            "SUPPORTED"
        }
    ]


    try:

        report = synthesize_research(

            question=question,

            question_type=question_type,

            pdf_evidence=pdf_evidence,

            web_evidence=web_evidence
        )

        print("\n")
        print("=" * 70)
        print("SYNTHESIS SUCCESSFUL")
        print("=" * 70)

        print(
            json.dumps(
                report.model_dump(),
                indent=2,
                ensure_ascii=False
            )
        )

    except Exception as error:

        print("\n")
        print("=" * 70)
        print("SYNTHESIS FAILED")
        print("=" * 70)

        print(error)