content = open("app.py", "r", encoding="utf-8").read()

# Check the remaining unsafe_allow_html lines
lines = content.split("\n")
for i, line in enumerate(lines):
    if "unsafe_allow_html" in line:
        print(f"Line {i+1}: {line}")
        # Show context
        start = max(0, i-3)
        end = min(len(lines), i+2)
        for j in range(start, end):
            print(f"  {j+1}: {lines[j]}")
        print("---")

# Also replace the single-quote spacer
import re
pattern = re.compile(
    r"st\.markdown\(\s*'<div class=\"generate-space\"></div>'\s*,\s*unsafe_allow_html=True\s*\)"
)
count = len(pattern.findall(content))
print(f"Found {count} spacer pattern(s)")
content = pattern.sub('st.html(\'<div class="generate-space"></div>\')', content)
open("app.py", "w", encoding="utf-8").write(content)
print("Done")
