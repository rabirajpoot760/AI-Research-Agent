"""
Revert app.py: replace st.html() back to st.markdown(unsafe_allow_html=True)
because st.html() renders in a sandboxed iframe and CSS classes won't apply.
st.markdown(unsafe_allow_html=True) is the correct API for custom-styled HTML in Streamlit.
"""
import re

with open("app.py", "r", encoding="utf-8") as f:
    content = f.read()

before_html = content.count("st.html(")
print(f"st.html() calls before: {before_html}")

# Revert: st.html(\n    """..."""\n) -> st.markdown(\n    """...""",\n    unsafe_allow_html=True\n)
# Pattern for triple-quoted
pattern_triple = re.compile(
    r'st\.html\(\s*'           # st.html(
    r'((?:f)?"""[\s\S]*?""")'  # capture triple-quoted (possibly f-string)
    r'\s*\)',                   # closing paren
    re.MULTILINE
)

def revert_to_markdown(m):
    string_content = m.group(1)
    return f"st.markdown(\n    {string_content},\n    unsafe_allow_html=True\n)"

content = pattern_triple.sub(revert_to_markdown, content)

# Also revert single-quote st.html
pattern_single = re.compile(
    r"st\.html\('([^']+)'\)"
)
content = pattern_single.sub(
    lambda m: f"st.markdown(\n    '{m.group(1)}',\n    unsafe_allow_html=True\n)",
    content
)

after_html = content.count("st.html(")
after_uah = content.count("unsafe_allow_html=True")
print(f"st.html() calls after: {after_html}")
print(f"unsafe_allow_html=True after: {after_uah}")

with open("app.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Reverted successfully!")
