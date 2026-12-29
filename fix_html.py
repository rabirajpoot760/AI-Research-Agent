"""
Fix HTML rendering in app.py for Streamlit 1.65+
Replaces st.markdown(html, unsafe_allow_html=True) with st.html(html)
for all pure-HTML blocks (non-f-string). Keeps CSS style block and
f-string dynamic blocks using st.markdown with unsafe_allow_html=True.
"""

import re

with open("app.py", "r", encoding="utf-8") as f:
    content = f.read()

print(f"Original file size: {len(content)} chars")

# Count before
before_uah = content.count("unsafe_allow_html=True")
print(f"unsafe_allow_html=True occurrences before: {before_uah}")

# Strategy:
# 1. Keep CSS <style> block as st.markdown (must inject into main DOM)
# 2. For non-f-string st.markdown(""" <html> """, unsafe_allow_html=True) -> st.html(""" <html> """)
# 3. For f-string st.markdown(f""" <html> """, unsafe_allow_html=True) -> st.html(f""" <html> """)
# Note: st.html() does NOT have unsafe_allow_html param - just call st.html(content)

# Pattern for non-f-string markdown with unsafe_allow_html
# st.markdown(\n    """\n    <...\n    """,\n    unsafe_allow_html=True\n)
# We use a regex that captures the triple-quoted string content

def replace_markdown_html(content):
    """Replace st.markdown(html, unsafe_allow_html=True) with st.html(html)
    but skip the CSS <style> block."""
    
    # Regex: match st.markdown( then capture the string arg + unsafe_allow_html=True
    # We need to handle both regular and f-string triple-quoted strings
    
    # Non-f-string pattern
    pattern_regular = re.compile(
        r'st\.markdown\(\s*'      # st.markdown(
        r'("""[\s\S]*?""")'       # capture triple-quoted string
        r'\s*,\s*'                # comma
        r'unsafe_allow_html=True' # flag
        r'\s*\)',                  # closing paren
        re.MULTILINE
    )
    
    # f-string pattern
    pattern_fstring = re.compile(
        r'st\.markdown\(\s*'      # st.markdown(
        r'(f"""[\s\S]*?""")'      # capture f-string triple-quoted string
        r'\s*,\s*'                # comma
        r'unsafe_allow_html=True' # flag
        r'\s*\)',                  # closing paren
        re.MULTILINE
    )
    
    replacements = 0
    skipped = 0
    
    def replace_match(m, is_fstring=False):
        nonlocal replacements, skipped
        full_match = m.group(0)
        string_content = m.group(1)
        
        # Skip CSS <style> block - keep as st.markdown
        if "<style>" in string_content:
            skipped += 1
            return full_match
        
        # Replace with st.html()
        replacements += 1
        return f"st.html(\n    {string_content}\n)"
    
    # Apply regular string replacement
    content = pattern_regular.sub(replace_match, content)
    
    # Apply f-string replacement
    content = pattern_fstring.sub(lambda m: replace_match(m, is_fstring=True), content)
    
    print(f"Replaced {replacements} st.markdown calls with st.html()")
    print(f"Skipped {skipped} CSS/style blocks (kept as st.markdown)")
    
    return content

new_content = replace_markdown_html(content)

after_uah = new_content.count("unsafe_allow_html=True")
after_html = new_content.count("st.html(")
print(f"unsafe_allow_html=True occurrences after: {after_uah}")
print(f"st.html() occurrences after: {after_html}")

# Write the fixed file
with open("app.py", "w", encoding="utf-8") as f:
    f.write(new_content)

print("app.py has been fixed successfully!")
