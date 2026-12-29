# login.py
# Standalone modern AI SaaS Login Page UI for Research & Synthesis Agent.
# Connected with app.py via Streamlit session_state.

import streamlit as st


def render_login_page():
    """Render the modern AI SaaS Login Page and update session_state on login."""

    # ============================================================
    # CUSTOM CSS — MODERN AI & RESEARCH SAAS THEME
    # ============================================================

    st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* Hide default Streamlit chrome for a clean standalone login screen */
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }

    /* AI & Research-themed ambient gradient + subtle grid background */
    .stApp {
        background-color: #0b1120;
        background-image:
            radial-gradient(at 15% 15%, rgba(56, 189, 248, 0.16) 0px, transparent 50%),
            radial-gradient(at 85% 20%, rgba(99, 102, 241, 0.22) 0px, transparent 50%),
            radial-gradient(at 50% 90%, rgba(14, 165, 233, 0.14) 0px, transparent 55%),
            linear-gradient(rgba(148, 163, 184, 0.05) 1px, transparent 1px),
            linear-gradient(90deg, rgba(148, 163, 184, 0.05) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 100% 100%, 44px 44px, 44px 44px;
        min-height: 100vh;
    }

    /* Center the main container vertically & horizontally */
    .main .block-container,
    section[data-testid="stMain"] .block-container {
        max-width: 460px !important;
        padding-top: 3.5rem !important;
        padding-bottom: 3rem !important;
        padding-left: 1.25rem !important;
        padding-right: 1.25rem !important;
    }

    /* Login card container */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255, 255, 255, 0.97) !important;
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.65) !important;
        border-radius: 22px !important;
        padding: 2.1rem 2rem 1.85rem 2rem !important;
        box-shadow:
            0 25px 60px -12px rgba(2, 6, 23, 0.55),
            0 0 0 1px rgba(99, 102, 241, 0.08) !important;
        transition: box-shadow 0.3s ease, transform 0.3s ease;
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        box-shadow:
            0 30px 70px -14px rgba(2, 6, 23, 0.62),
            0 0 0 1px rgba(99, 102, 241, 0.16) !important;
    }

    /* Card Header & Logo */
    .login-brand {
        text-align: center;
        margin-bottom: 1.35rem;
    }

    .login-logo-wrap {
        width: 56px;
        height: 56px;
        margin: 0 auto 0.9rem auto;
        border-radius: 16px;
        background: linear-gradient(135deg, #2563eb 0%, #4f46e5 55%, #0ea5e9 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 10px 24px -6px rgba(79, 70, 229, 0.5);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }

    .login-logo-wrap:hover {
        transform: translateY(-2px) scale(1.03);
        box-shadow: 0 14px 28px -6px rgba(79, 70, 229, 0.6);
    }

    .login-app-name {
        font-size: 1.35rem;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: -0.025em;
        margin: 0;
        line-height: 1.25;
    }

    .login-tagline {
        font-size: 0.875rem;
        color: #64748b;
        margin-top: 0.35rem;
        margin-bottom: 0;
        font-weight: 400;
        line-height: 1.5;
    }

    .login-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #e2e8f0, transparent);
        margin: 1.15rem 0 1.25rem 0;
    }

    /* Field Labels */
    div[data-testid="stTextInput"] label p {
        color: #1e293b !important;
        font-size: 0.84rem !important;
        font-weight: 600 !important;
        letter-spacing: -0.005em;
    }

    /* Text Inputs */
    div[data-testid="stTextInput"] div[data-baseweb="input"] {
        border-radius: 12px !important;
        border: 1.5px solid #e2e8f0 !important;
        background-color: #f8fafc !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease !important;
    }

    div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
        border-color: #4f46e5 !important;
        background-color: #ffffff !important;
        box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.12) !important;
    }

    div[data-testid="stTextInput"] input {
        color: #0f172a !important;
        font-size: 0.92rem !important;
        padding: 0.68rem 0.9rem !important;
        background-color: transparent !important;
    }

    div[data-testid="stTextInput"] input::placeholder {
        color: #94a3b8 !important;
    }

    /* Checkbox styling */
    div[data-testid="stCheckbox"] label span,
    div[data-testid="stCheckbox"] label p {
        color: #475569 !important;
        font-size: 0.83rem !important;
        font-weight: 500 !important;
    }

    /* Forgot password link */
    .forgot-wrap {
        text-align: right;
        padding-top: 0.25rem;
    }

    .forgot-link {
        color: #4f46e5;
        font-size: 0.83rem;
        font-weight: 600;
        text-decoration: none;
        transition: color 0.2s ease;
    }

    .forgot-link:hover {
        color: #2563eb;
        text-decoration: underline;
    }

    /* Primary Login Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        height: 48px !important;
        font-size: 0.95rem !important;
        font-weight: 650 !important;
        letter-spacing: 0.01em !important;
        margin-top: 0.45rem !important;
        box-shadow: 0 10px 22px -6px rgba(79, 70, 229, 0.5) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
    }

    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1.5px) !important;
        box-shadow: 0 14px 28px -6px rgba(79, 70, 229, 0.62) !important;
        filter: brightness(1.04) !important;
    }

    div.stButton > button[kind="primary"]:active {
        transform: translateY(0px) !important;
        box-shadow: 0 6px 14px -4px rgba(79, 70, 229, 0.45) !important;
    }

    /* Footer create-account text inside card */
    .login-signup-row {
        text-align: center;
        font-size: 0.855rem;
        color: #64748b;
        margin-top: 1.15rem;
        margin-bottom: 0.15rem;
    }

    .login-signup-row a {
        color: #4f46e5;
        font-weight: 650;
        text-decoration: none;
        transition: color 0.2s ease;
    }

    .login-signup-row a:hover {
        color: #2563eb;
        text-decoration: underline;
    }

    /* Subtle bottom brand note outside card */
    .login-page-footer {
        text-align: center;
        color: rgba(148, 163, 184, 0.78);
        font-size: 0.75rem;
        margin-top: 1.35rem;
        letter-spacing: 0.02em;
    }

    /* Responsive tweaks for mobile */
    @media (max-width: 520px) {
        .main .block-container,
        section[data-testid="stMain"] .block-container {
            padding-top: 1.75rem !important;
            padding-left: 0.85rem !important;
            padding-right: 0.85rem !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            padding: 1.65rem 1.3rem 1.45rem 1.3rem !important;
            border-radius: 18px !important;
        }

        .login-app-name {
            font-size: 1.2rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


    # ============================================================
    # CENTERED LOGIN CARD
    # ============================================================

    with st.container(border=True):

        # Brand icon + Application Name
        st.html(
            """
            <div class="login-brand">
                <div class="login-logo-wrap" aria-label="Research & Synthesis Agent Logo">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="none"
                         xmlns="http://www.w3.org/2000/svg">
                        <circle cx="11" cy="11" r="6.5" stroke="white" stroke-width="2.1"/>
                        <path d="M16 16L20.5 20.5" stroke="white" stroke-width="2.1" stroke-linecap="round"/>
                        <path d="M11 7.6L11.85 9.85L14.1 10.7L11.85 11.55L11 13.8L10.15 11.55L7.9 10.7L10.15 9.85L11 7.6Z"
                              fill="white"/>
                    </svg>
                </div>
                <h1 class="login-app-name">Research &amp; Synthesis Agent</h1>
                <p class="login-tagline">Sign in to continue to your AI research workspace</p>
            </div>
            <div class="login-divider"></div>
            """
        )

        # Email Address
        email = st.text_input(
            "Email Address",
            placeholder="name@company.com",
            key="login_email",
        )

        # Password with Show/Hide toggle
        show_password = st.session_state.get("show_password_toggle", False)

        password = st.text_input(
            "Password",
            placeholder="Enter your password",
            type="default" if show_password else "password",
            key="login_password",
        )

        st.checkbox(
            "Show password",
            key="show_password_toggle",
        )

        # Remember Me + Forgot Password row
        remember_col, forgot_col = st.columns([1, 1], vertical_alignment="center")

        with remember_col:
            remember_me = st.checkbox(
                "Remember Me",
                value=st.session_state.get("remember_me_pref", False),
                key="login_remember_me",
            )

        with forgot_col:
            st.html(
                """
                <div class="forgot-wrap">
                    <a class="forgot-link" href="#forgot-password">Forgot Password?</a>
                </div>
                """
            )

        # Prominent Login Button
        login_clicked = st.button(
            "Login",
            type="primary",
            width="stretch",
            key="login_submit_btn",
        )

        if login_clicked:
            if not email.strip() or not password.strip():
                st.warning("Please enter both your email address and password.")
            else:
                st.session_state["logged_in"] = True
                st.session_state["user_email"] = email.strip()
                st.session_state["remember_me_pref"] = bool(remember_me)
                st.rerun()

        # Create an Account prompt
        st.html(
            """
            <p class="login-signup-row">
                Don't have an account? <a href="#create-account">Create an Account</a>
            </p>
            """
        )


    # Subtle footer below the card
    st.html(
        """
        <div class="login-page-footer">
            Research &amp; Synthesis Agent &bull; AI-Powered Research Intelligence
        </div>
        """
    )


if __name__ == "__main__":
    import os
    import sys

    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    # Always delegate to app.py when run directly so Login -> Dashboard works seamlessly
    import runpy
    runpy.run_path(os.path.join(project_root, "app.py"), run_name="__main__")
