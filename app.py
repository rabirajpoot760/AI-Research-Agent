# app.py

import logging
import os
import sys
import traceback
from io import BytesIO
from html import escape

import streamlit as st


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.abspath(__file__)
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# ERROR LOGGING
# ============================================================

LOG_DIR = os.path.join(PROJECT_ROOT, "output")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "app_errors.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
    ],
    force=True,
)
logger = logging.getLogger(__name__)


# ============================================================
# IMPORT PROJECT MODULES
# ============================================================

from tools.pdf_reader import (
    extract_pdf_text,
    create_chunks
)

from tools.pdf_relevance import (
    find_relevant_chunks
)

from tools.question_analyzer import (
    detect_question_type
)

from tools.web_search import (
    search_multiple_queries,
    remove_duplicate_urls
)

from tools.content_cleaner import (
    clean_search_results
)

from tools.verifier import (
    verify_sources
)

from agents.query_decomposer import (
    decompose_query
)

from agents.synthesis_agent import (
    synthesize_research
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Research & Synthesis Agent",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# LOGIN GATE (SESSION STATE)
# ============================================================

from login import render_login_page

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    render_login_page()
    st.stop()


# ============================================================
# LOGOUT BAR (TOP RIGHT)
# ============================================================

_user_col, _logout_col = st.columns([6, 1], vertical_alignment="center")

with _user_col:
    _signed_in_email = escape(str(st.session_state.get("user_email", "")))
    if _signed_in_email:
        st.html(
            f'<div style="text-align:right; color:#64748b; font-size:13px; padding-right:4px;">'
            f'Signed in as <strong>{_signed_in_email}</strong>'
            f'</div>'
        )

with _logout_col:
    if st.button("Logout", key="logout_btn", width="stretch"):
        keep_email = st.session_state.get("remember_me_pref", False)
        saved_email = st.session_state.get("user_email", "")
        st.session_state["logged_in"] = False
        st.session_state.pop("user_email", None)
        st.session_state.pop("login_password", None)
        st.session_state.pop("show_password_toggle", None)
        if keep_email and saved_email:
            st.session_state["login_email"] = saved_email
        else:
            st.session_state.pop("login_email", None)
        st.rerun()


# ============================================================
# PROFESSIONAL CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ================================
       GLOBAL
    ================================= */

    .block-container {
        max-width: 1120px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }

    .stApp {
        background: #ffffff;
    }


    /* ================================
       HEADER
    ================================= */

    .hero {
        text-align: center;
        padding: 18px 20px 30px 20px;
    }

    .hero-icon {
        font-size: 34px;
    }

    .hero-title {
        font-size: 34px;
        font-weight: 750;
        color: #172033;
        margin-top: 5px;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
    }

    .hero-subtitle {
        color: #687386;
        font-size: 15px;
        line-height: 1.7;
        max-width: 720px;
        margin: auto;
    }


    /* ================================
       WORKSPACE
    ================================= */

    .workspace {
        margin-top: 15px;
        margin-bottom: 25px;
    }

    .workspace-title {
        font-size: 23px;
        font-weight: 700;
        color: #172033;
        margin-bottom: 5px;
    }

    .workspace-subtitle {
        color: #758094;
        font-size: 14px;
        margin-bottom: 18px;
    }


    /* ================================
       INPUT CARDS
    ================================= */

    .input-card {
        border: 1px solid #e4e8ef;
        border-radius: 16px;
        padding: 18px;
        background: #ffffff;
        min-height: 205px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    }

    .input-title {
        font-size: 16px;
        font-weight: 700;
        color: #202939;
        margin-bottom: 5px;
    }

    .input-subtitle {
        font-size: 13px;
        color: #7b8494;
        margin-bottom: 12px;
    }


    /* ================================
       STREAMLIT INPUT
    ================================= */

    div[data-testid="stTextArea"] textarea {
        border-radius: 12px !important;
        border: 1px solid #dfe4ec !important;
        background: #f8fafc !important;
        font-size: 15px !important;
        padding: 14px !important;
    }

    div[data-testid="stTextArea"] textarea:focus {
        border-color: #64748b !important;
        box-shadow: 0 0 0 1px #64748b !important;
    }


    /* ================================
       UPLOAD
    ================================= */

    div[data-testid="stFileUploader"] {
        background: #f8fafc;
        border-radius: 12px;
        border: 1px dashed #cbd5e1;
        padding: 8px;
    }


    /* ================================
       GENERATE BUTTON
    ================================= */

    div.stButton > button {
        border-radius: 11px;
        height: 48px;
        font-size: 15px;
        font-weight: 650;
    }

    .generate-space {
        height: 10px;
    }


    /* ================================
       REPORT HEADER
    ================================= */

    .report-header {
        margin-top: 42px;
        margin-bottom: 20px;
        padding: 28px 30px;
        border-radius: 18px;
        border: 1px solid #e2e7ef;
        background: linear-gradient(
            135deg,
            #f8fafc,
            #ffffff
        );
        box-shadow: 0 5px 18px rgba(15, 23, 42, 0.04);
    }

    .report-small {
        color: #64748b;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .report-main-title {
        font-size: 28px;
        font-weight: 750;
        color: #172033;
        margin-bottom: 8px;
    }

    .report-description {
        color: #718096;
        font-size: 14px;
    }


    /* ================================
       QUESTION CARD
    ================================= */

    .question-card {
        padding: 20px 24px;
        border-radius: 15px;
        background: #f8fafc;
        border: 1px solid #e5e9f0;
        margin-bottom: 18px;
    }

    .question-label {
        color: #64748b;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .question-value {
        color: #172033;
        font-size: 18px;
        font-weight: 600;
        line-height: 1.6;
    }


    /* ================================
       REPORT CARDS
    ================================= */

    .report-card {
        background: #ffffff;
        border: 1px solid #e4e8ef;
        border-radius: 16px;
        padding: 25px 27px;
        margin-top: 15px;
        margin-bottom: 15px;
        box-shadow: 0 3px 13px rgba(15, 23, 42, 0.035);
    }

    .section-number {
        color: #64748b;
        font-size: 11px;
        font-weight: 750;
        letter-spacing: 1.4px;
        margin-bottom: 5px;
    }

    .section-title {
        color: #172033;
        font-size: 20px;
        font-weight: 720;
        margin-bottom: 13px;
    }

    .section-text {
        color: #3f4a5a;
        font-size: 15px;
        line-height: 1.85;
    }


    /* ================================
       FINDINGS
    ================================= */

    .finding {
        background: #f8fafc;
        border-left: 3px solid #64748b;
        border-radius: 7px;
        padding: 12px 15px;
        margin: 9px 0;
        color: #3f4a5a;
        font-size: 14px;
        line-height: 1.7;
    }


    /* ================================
       LIST
    ================================= */

    .report-list {
        color: #3f4a5a;
        font-size: 14px;
        line-height: 1.8;
        padding-left: 21px;
    }

    .report-list li {
        margin-bottom: 7px;
    }


    /* ================================
       SOURCES
    ================================= */

    .source-item {
        padding: 13px 15px;
        margin: 8px 0;
        border-radius: 9px;
        background: #f8fafc;
        border: 1px solid #e6eaf0;
        word-break: break-word;
    }

    .source-number {
        font-weight: 700;
        color: #475569;
        margin-right: 7px;
    }

    .source-item a {
        color: #334155;
        text-decoration: none;
        font-size: 13px;
    }

    .source-item a:hover {
        text-decoration: underline;
    }


    /* ================================
       DOWNLOAD
    ================================= */

    .download-area {
        margin-top: 35px;
        padding-top: 10px;
    }

    .download-title {
        font-size: 21px;
        font-weight: 700;
        color: #172033;
        margin-bottom: 5px;
    }

    .download-subtitle {
        color: #758094;
        font-size: 14px;
        margin-bottom: 15px;
    }


    /* ================================
       FOOTER
    ================================= */

    .footer {
        text-align: center;
        color: #9aa3b2;
        font-size: 12px;
        margin-top: 50px;
        padding-top: 20px;
        border-top: 1px solid #edf0f4;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.html(
    """
    <div class="hero">

        <div class="hero-icon">🔎</div>

        <div class="hero-title">
            Research & Synthesis Agent
        </div>

        <div class="hero-subtitle">
            Ask a research question, attach a PDF if needed,
            and generate a verified professional research report
            using AI-powered research and synthesis.
        </div>

    </div>
    """
)


# ============================================================
# WORKSPACE TITLE
# ============================================================

st.html(
    """
    <div class="workspace">

        <div class="workspace-title">
            💬 Ask a Research Question
        </div>

        <div class="workspace-subtitle">
            Enter your question and optionally attach a research PDF.
        </div>

    </div>
    """
)


# ============================================================
# QUESTION + PDF IN SAME ROW
# ============================================================

question_col, pdf_col = st.columns(
    [2.2, 1],
    gap="large"
)


# ============================================================
# QUESTION
# ============================================================

with question_col:

    st.html(
    """
        <div class="input-title">
            Research Question
        </div>

        <div class="input-subtitle">
            What would you like to research?
        </div>
        """
)

    question = st.text_area(
        "Research Question",
        placeholder=(
            "Example: What is the impact of online learning "
            "on student engagement?"
        ),
        height=145,
        label_visibility="collapsed"
    )


# ============================================================
# PDF UPLOAD
# ============================================================

with pdf_col:

    st.html(
    """
        <div class="input-title">
            📎 Upload PDF
        </div>

        <div class="input-subtitle">
            Optional • Research paper, report or book chapter
        </div>
        """
)

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        label_visibility="collapsed"
    )


# ============================================================
# ATTACHED FILE
# ============================================================

if uploaded_file:

    st.success(
        f"📄 {uploaded_file.name}"
    )


# ============================================================
# GENERATE BUTTON
# ============================================================

st.html('<div class="generate-space"></div>')

generate_button = st.button(
    "🔎  Generate Research Report",
    type="primary",
    use_container_width=True
)


# ============================================================
# MAIN RESEARCH
# ============================================================

if generate_button:

    # --------------------------------------------------------
    # QUESTION CHECK
    # --------------------------------------------------------

    if not question.strip():

        st.error(
            "Please enter a research question first."
        )

        st.stop()


    question = question.strip()

    pdf_evidence = []
    web_evidence = []

    pdf_path = None


    # --------------------------------------------------------
    # SAVE PDF
    # --------------------------------------------------------

    if uploaded_file:

        pdf_folder = os.path.join(
            PROJECT_ROOT,
            "pdf"
        )

        os.makedirs(
            pdf_folder,
            exist_ok=True
        )

        pdf_path = os.path.join(
            pdf_folder,
            uploaded_file.name
        )

        with open(
            pdf_path,
            "wb"
        ) as file:

            file.write(
                uploaded_file.getbuffer()
            )


    # --------------------------------------------------------
    # RESEARCH
    # --------------------------------------------------------

    with st.spinner(
        "Researching and preparing your professional report..."
    ):

        current_step = "Initialization"

        try:

            # ==================================================
            # QUESTION TYPE
            # ==================================================

            current_step = "Question Analysis"
            logger.info("Step: %s | question=%r", current_step, question)

            question_type = detect_question_type(
                question
            )


            # ==================================================
            # PDF RESEARCH
            # ==================================================

            if pdf_path:

                current_step = "PDF Extraction"
                logger.info("Step: %s | pdf_path=%s", current_step, pdf_path)

                pdf_text = extract_pdf_text(
                    pdf_path
                )

                if pdf_text:

                    pdf_chunks = create_chunks(
                        pdf_text
                    )

                    pdf_evidence = find_relevant_chunks(
                        question,
                        pdf_chunks,
                        top_k=3
                    )


            # ==================================================
            # QUERY DECOMPOSITION
            # ==================================================

            current_step = "Query Decomposition"
            logger.info("Step: %s", current_step)

            queries = decompose_query(
                question,
                3
            )

            if not queries:

                queries = [
                    question,
                    f"{question} research evidence",
                    f"{question} academic findings"
                ]


            # ==================================================
            # WEB SEARCH
            # ==================================================

            current_step = "Web Search (Tavily)"
            logger.info("Step: %s | queries=%s", current_step, queries)

            web_results = search_multiple_queries(
                queries,
                max_results=3
            )


            # ==================================================
            # REMOVE DUPLICATES
            # ==================================================

            current_step = "Duplicate Removal"

            unique_results = remove_duplicate_urls(
                web_results
            )


            # ==================================================
            # CLEAN CONTENT
            # ==================================================

            current_step = "Content Cleaning"

            cleaned_results = clean_search_results(
                unique_results,
                min_length=200
            )


            # ==================================================
            # VERIFY SOURCES
            # ==================================================

            current_step = "Source Verification"

            verified_results = verify_sources(
                cleaned_results,
                minimum_score=5
            )


            # ==================================================
            # PREPARE WEB EVIDENCE
            # ==================================================

            for source in verified_results[:5]:

                content = (
                    source.get("clean_content")
                    or source.get("cleaned_content")
                    or source.get("content")
                    or ""
                )

                web_evidence.append(
                    {
                        "title": source.get(
                            "title",
                            ""
                        ),

                        "url": source.get(
                            "url",
                            ""
                        ),

                        "content": content[:900],

                        "verification": source.get(
                            "verification_status",
                            source.get(
                                "status",
                                "SUPPORTED"
                            )
                        )
                    }
                )


            # ==================================================
            # FALLBACK WEB SOURCES
            # ==================================================

            if not web_evidence:

                for source in cleaned_results[:5]:

                    content = (
                        source.get("clean_content")
                        or source.get("cleaned_content")
                        or source.get("content")
                        or ""
                    )

                    web_evidence.append(
                        {
                            "title": source.get(
                                "title",
                                ""
                            ),

                            "url": source.get(
                                "url",
                                ""
                            ),

                            "content": content[:900],

                            "verification": "FALLBACK"
                        }
                    )


            # ==================================================
            # AI SYNTHESIS
            # ==================================================

            current_step = "AI Synthesis (Ollama)"
            logger.info(
                "Step: %s | web_evidence=%d | pdf_evidence=%d",
                current_step,
                len(web_evidence),
                len(pdf_evidence)
            )

            report = synthesize_research(
                question=question,
                question_type=question_type,
                pdf_evidence=pdf_evidence,
                web_evidence=web_evidence
            )


        except Exception as error:

            error_details = traceback.format_exc()
            logger.error(
                "Report generation failed during '%s': %s\n%s",
                current_step,
                error,
                error_details
            )

            st.error(
                f"The research report could not be generated during "
                f"**{current_step}**: {error}"
            )

            with st.expander("Technical Error Details"):
                st.code(error_details, language="text")

            st.caption(f"Full error log saved to: `{LOG_FILE}`")

            st.stop()


    # ========================================================
    # REPORT HEADER
    # ========================================================

    st.html(
    """
        <div class="report-header">

            <div class="report-small">
                AI Research Report
            </div>

            <div class="report-main-title">
                📑 Research Report
            </div>

            <div class="report-description">
                Evidence-based synthesis from verified research sources.
            </div>

        </div>
        """
)


    # ========================================================
    # RESEARCH QUESTION
    # ========================================================

    safe_question = escape(
        str(report.question)
    )

    st.html(
    f"""
        <div class="question-card">

            <div class="question-label">
                Research Question
            </div>

            <div class="question-value">
                {safe_question}
            </div>

        </div>
        """
)


    # ========================================================
    # METRICS
    # ========================================================

    metric1, metric2, metric3 = st.columns(3)

    with metric1:

        st.metric(
            "Question Type",
            report.question_type
        )

    with metric2:

        st.metric(
            "Web Sources",
            len(web_evidence)
        )

    with metric3:

        st.metric(
            "PDF Evidence",
            len(pdf_evidence)
        )


    # ========================================================
    # HELPER FOR SAFE TEXT
    # ========================================================

    def safe_text(value):

        if value is None:
            return ""

        return escape(
            str(value)
        ).replace(
            "\n",
            "<br>"
        )


    # ========================================================
    # 01 DEFINITION
    # ========================================================

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                01
            </div>

            <div class="section-title">
                Definition
            </div>

            <div class="section-text">
                {safe_text(report.definition)}
            </div>

        </div>
        """
)


    # ========================================================
    # 02 PROBLEM STATEMENT
    # ========================================================

    problem = report.problem_statement

    if not problem or not str(problem).strip():

        problem = (
            "The available evidence does not provide "
            "a specific problem statement."
        )

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                02
            </div>

            <div class="section-title">
                Problem Statement
            </div>

            <div class="section-text">
                {safe_text(problem)}
            </div>

        </div>
        """
)


    # ========================================================
    # 03 SUMMARY
    # ========================================================

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                03
            </div>

            <div class="section-title">
                Summary
            </div>

            <div class="section-text">
                {safe_text(report.summary)}
            </div>

        </div>
        """
)


    # ========================================================
    # 04 OBJECTIVES
    # ========================================================

    objectives_html = ""

    for objective in report.objectives:

        objectives_html += (
            f"<li>{safe_text(objective)}</li>"
        )

    if not objectives_html:

        objectives_html = (
            "<li>No specific objectives were identified "
            "from the available evidence.</li>"
        )

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                04
            </div>

            <div class="section-title">
                Objectives
            </div>

            <ul class="report-list">
                {objectives_html}
            </ul>

        </div>
        """
)


    # ========================================================
    # 05 KEY FINDINGS
    # ========================================================

    findings_html = ""

    for finding in report.key_findings:

        findings_html += (
            f"""
            <div class="finding">
                {safe_text(finding)}
            </div>
            """
        )

    if not findings_html:

        findings_html = (
            '<div class="section-text">'
            'No specific findings were identified.'
            '</div>'
        )

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                05
            </div>

            <div class="section-title">
                Key Findings
            </div>

            {findings_html}

        </div>
        """
)


    # ========================================================
    # 06 DISCUSSION
    # ========================================================

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                06
            </div>

            <div class="section-title">
                Discussion
            </div>

            <div class="section-text">
                {safe_text(report.discussion)}
            </div>

        </div>
        """
)


    # ========================================================
    # 07 LIMITATIONS
    # ========================================================

    limitations_html = ""

    for limitation in report.limitations:

        limitations_html += (
            f"<li>{safe_text(limitation)}</li>"
        )

    if not limitations_html:

        limitations_html = (
            "<li>No specific limitations were identified "
            "from the available evidence.</li>"
        )

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                07
            </div>

            <div class="section-title">
                Limitations
            </div>

            <ul class="report-list">
                {limitations_html}
            </ul>

        </div>
        """
)


    # ========================================================
    # 08 SOURCES
    # ========================================================

    sources_html = ""

    for index, source in enumerate(
        report.sources,
        start=1
    ):

        source = str(source).strip()

        if not source:
            continue

        safe_url = escape(source)

        sources_html += (
            f"""
            <div class="source-item">

                <span class="source-number">
                    {index}.
                </span>

                <a href="{safe_url}" target="_blank">
                    {safe_url}
                </a>

            </div>
            """
        )

    if not sources_html:

        sources_html = (
            '<div class="section-text">'
            'No sources were returned.'
            '</div>'
        )

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                08
            </div>

            <div class="section-title">
                Sources
            </div>

            {sources_html}

        </div>
        """
)


    # ========================================================
    # 09 CONCLUSION
    # ========================================================

    st.html(
    f"""
        <div class="report-card">

            <div class="section-number">
                09
            </div>

            <div class="section-title">
                Conclusion
            </div>

            <div class="section-text">
                {safe_text(report.conclusion)}
            </div>

        </div>
        """
)


    # ========================================================
    # RESEARCH EVIDENCE
    # ========================================================

    with st.expander(
        "🔎 View Research Evidence"
    ):

        if pdf_evidence:

            st.markdown(
                "### 📄 PDF Evidence"
            )

            for index, item in enumerate(
                pdf_evidence,
                start=1
            ):

                st.markdown(
                    f"**PDF Evidence {index}**"
                )

                pdf_text = (
                    item.get("text")
                    or item.get("content")
                    or ""
                )

                st.write(
                    pdf_text[:1500]
                )


        st.markdown(
            "### 🌐 Web Evidence"
        )

        for index, source in enumerate(
            web_evidence,
            start=1
        ):

            title = source.get(
                "title",
                "Web Source"
            )

            url = source.get(
                "url",
                ""
            )

            content = source.get(
                "content",
                ""
            )

            st.markdown(
                f"**{index}. {title}**"
            )

            if url:

                st.markdown(
                    f"[Open Source]({url})"
                )

            st.write(
                content[:1000]
            )


    # ========================================================
    # MARKDOWN REPORT
    # ========================================================

    def create_markdown_report(report):

        md = f"""# Research & Synthesis Report

## Research Question

{report.question}

## Question Type

{report.question_type}

## 1. Definition

{report.definition}

## 2. Problem Statement

{report.problem_statement}

## 3. Summary

{report.summary}

## 4. Objectives

"""

        for objective in report.objectives:

            md += f"- {objective}\n"

        md += "\n## 5. Key Findings\n\n"

        for finding in report.key_findings:

            md += f"- {finding}\n"

        md += f"""

## 6. Discussion

{report.discussion}

## 7. Limitations

"""

        for limitation in report.limitations:

            md += f"- {limitation}\n"

        md += "\n## 8. Sources\n\n"

        for source in report.sources:

            md += f"- {source}\n"

        md += f"""

## 9. Conclusion

{report.conclusion}

---

Generated by Research & Synthesis Agent
"""

        return md


    # ========================================================
    # PDF REPORT
    # ========================================================

    def create_pdf_report(report):

        from reportlab.lib.pagesizes import A4

        from reportlab.lib.styles import (
            getSampleStyleSheet,
            ParagraphStyle
        )

        from reportlab.lib.enums import TA_CENTER

        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            ListFlowable,
            ListItem
        )

        from xml.sax.saxutils import escape as xml_escape

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=45,
            bottomMargin=45
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=20,
            spaceAfter=20
        )

        heading_style = ParagraphStyle(
            "ReportHeading",
            parent=styles["Heading2"],
            fontSize=14,
            spaceBefore=15,
            spaceAfter=8
        )

        body_style = ParagraphStyle(
            "ReportBody",
            parent=styles["BodyText"],
            fontSize=10,
            leading=15,
            spaceAfter=8
        )

        story = []

        story.append(
            Paragraph(
                "Research & Synthesis Report",
                title_style
            )
        )

        story.append(
            Paragraph(
                f"<b>Research Question:</b> "
                f"{xml_escape(str(report.question))}",
                body_style
            )
        )

        story.append(
            Paragraph(
                f"<b>Question Type:</b> "
                f"{xml_escape(str(report.question_type))}",
                body_style
            )
        )

        sections = [
            (
                "1. Definition",
                report.definition
            ),
            (
                "2. Problem Statement",
                report.problem_statement
            ),
            (
                "3. Summary",
                report.summary
            ),
            (
                "6. Discussion",
                report.discussion
            ),
            (
                "9. Conclusion",
                report.conclusion
            )
        ]

        for heading, content in sections:

            story.append(
                Paragraph(
                    heading,
                    heading_style
                )
            )

            story.append(
                Paragraph(
                    xml_escape(str(content)),
                    body_style
                )
            )


        # Objectives

        story.append(
            Paragraph(
                "4. Objectives",
                heading_style
            )
        )

        items = []

        for objective in report.objectives:

            items.append(
                ListItem(
                    Paragraph(
                        xml_escape(str(objective)),
                        body_style
                    )
                )
            )

        if items:

            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet"
                )
            )


        # Findings

        story.append(
            Paragraph(
                "5. Key Findings",
                heading_style
            )
        )

        items = []

        for finding in report.key_findings:

            items.append(
                ListItem(
                    Paragraph(
                        xml_escape(str(finding)),
                        body_style
                    )
                )
            )

        if items:

            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet"
                )
            )


        # Limitations

        story.append(
            Paragraph(
                "7. Limitations",
                heading_style
            )
        )

        items = []

        for limitation in report.limitations:

            items.append(
                ListItem(
                    Paragraph(
                        xml_escape(str(limitation)),
                        body_style
                    )
                )
            )

        if items:

            story.append(
                ListFlowable(
                    items,
                    bulletType="bullet"
                )
            )


        # Sources

        story.append(
            Paragraph(
                "8. Sources",
                heading_style
            )
        )

        items = []

        for source in report.sources:

            items.append(
                ListItem(
                    Paragraph(
                        xml_escape(str(source)),
                        body_style
                    )
                )
            )

        if items:

            story.append(
                ListFlowable(
                    items,
                    bulletType="1"
                )
            )


        document.build(
            story
        )

        buffer.seek(0)

        return buffer.getvalue()


    # ========================================================
    # WORD REPORT
    # ========================================================

    def create_word_report(report):

        from docx import Document
        from docx.shared import Pt

        document = Document()

        document.add_heading(
            "Research & Synthesis Report",
            0
        )

        document.add_paragraph(
            f"Research Question: {report.question}"
        )

        document.add_paragraph(
            f"Question Type: {report.question_type}"
        )

        document.add_heading(
            "1. Definition",
            level=1
        )

        document.add_paragraph(
            report.definition
        )

        document.add_heading(
            "2. Problem Statement",
            level=1
        )

        document.add_paragraph(
            report.problem_statement
        )

        document.add_heading(
            "3. Summary",
            level=1
        )

        document.add_paragraph(
            report.summary
        )

        document.add_heading(
            "4. Objectives",
            level=1
        )

        for objective in report.objectives:

            document.add_paragraph(
                objective,
                style="List Bullet"
            )

        document.add_heading(
            "5. Key Findings",
            level=1
        )

        for finding in report.key_findings:

            document.add_paragraph(
                finding,
                style="List Bullet"
            )

        document.add_heading(
            "6. Discussion",
            level=1
        )

        document.add_paragraph(
            report.discussion
        )

        document.add_heading(
            "7. Limitations",
            level=1
        )

        for limitation in report.limitations:

            document.add_paragraph(
                limitation,
                style="List Bullet"
            )

        document.add_heading(
            "8. Sources",
            level=1
        )

        for source in report.sources:

            document.add_paragraph(
                source,
                style="List Number"
            )

        document.add_heading(
            "9. Conclusion",
            level=1
        )

        document.add_paragraph(
            report.conclusion
        )

        document.add_paragraph(
            "Generated by Research & Synthesis Agent"
        )

        for paragraph in document.paragraphs:

            for run in paragraph.runs:

                run.font.size = Pt(10)

        buffer = BytesIO()

        document.save(
            buffer
        )

        buffer.seek(0)

        return buffer.getvalue()


    # ========================================================
    # CREATE FILES
    # ========================================================

    markdown_data = create_markdown_report(
        report
    )

    pdf_data = create_pdf_report(
        report
    )

    word_data = create_word_report(
        report
    )


    # ========================================================
    # DOWNLOAD AREA
    # ========================================================

    st.html(
    """
        <div class="download-area">

            <div class="download-title">
                📥 Download Report
            </div>

            <div class="download-subtitle">
                Save your completed research report.
            </div>

        </div>
        """
)

    download1, download2, download3 = st.columns(3)

    with download1:

        st.download_button(
            "📄 Markdown",
            data=markdown_data,
            file_name="research_report.md",
            mime="text/markdown",
            use_container_width=True
        )

    with download2:

        st.download_button(
            "📕 PDF",
            data=pdf_data,
            file_name="research_report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    with download3:

        st.download_button(
            "📝 Word",
            data=word_data,
            file_name="research_report.docx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
            use_container_width=True
        )


# ============================================================
# FOOTER
# ============================================================

st.html(
    """
    <div class="footer">
        Research & Synthesis Agent
        • Multi-hop Web Research
        • PDF Evidence
        • Noise Removal
        • Cross-Reference Verification
        • AI Synthesis
    </div>
    """
)