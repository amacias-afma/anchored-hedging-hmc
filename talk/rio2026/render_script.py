"""Render the spoken script: fill {{nMacro}} / {{abs:nMacro}} from slides/numbers.tex.

    python3 render_script.py        # writes out/rio2026-script.md

Numbers are never typed in script.in.md; build the deck first (make) so numbers.tex exists.
"""
import re
from pathlib import Path

HERE = Path(__file__).parent
nums = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", (HERE / "slides/numbers.tex").read_text()))


def sub(m):
    mode, name = m.group(1), m.group(2)
    v = nums[name]  # KeyError = unknown macro, on purpose
    if mode:
        return v.replace("$-$", "").replace("+", "")
    return v.replace("$-$", "−")


text = re.sub(r"\{\{(abs:)?(\w+)\}\}", sub, (HERE / "script.in.md").read_text())
main = text.split("## Backup")[0].split("## 1 · Title")[1]  # spoken part only (after the map)
body = re.sub(r"(?m)^(#|>|---).*$", "", main)
words = len(body.split())
out = HERE / "out/rio2026-script.md"
out.write_text(text.replace("@@WORDS@@", str(words)).replace("@@MIN@@", f"{words / 130:.0f}"))
print(out, words, "spoken words")
