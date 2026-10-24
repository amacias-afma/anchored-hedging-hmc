"""Render the exploratory draft: template + numbers.json + tables -> markdown and self-contained HTML.

Placeholders in the template:
  {{n:path.to.key|fmt}}   a number from numbers.json, formatted with Python format spec (default .3f)
  {{table:name}}          the markdown table tables/<name>.md
  {{fig:name|caption}}    figures/<name>.png
Every number in the rendered draft comes from numbers.json or the tables, built from the CSVs.
"""
import base64, json, pathlib, re, sys

import markdown

DR = pathlib.Path(sys.argv[1])
tpl = (DR / "draft_template.md").read_text()
num = json.load(open(DR / "numbers.json"))


def get(path):
    # keys may contain dots (e.g. "anchor c=0.5"): take the longest matching prefix at each level
    cur, parts = num, path.split(".")
    while parts:
        for i in range(len(parts), 0, -1):
            k = ".".join(parts[:i])
            if isinstance(cur, dict) and k in cur:
                cur, parts = cur[k], parts[i:]
                break
        else:
            raise KeyError(path)
    return cur


def sub_n(m):
    path, _, spec = m.group(1).partition("|")
    try:
        val = get(path.strip())
    except KeyError:  # generator not finished yet
        print("pending:", path.strip())
        return "(pending)"
    return format(val, spec.strip() or ".3f") if isinstance(val, (int, float)) else str(val)


def sub_t(m):
    f = DR / "tables" / f"{m.group(1).strip()}.md"
    return f.read_text() if f.exists() else f"*Table {m.group(1).strip()}: pending (generator still running).*\n"


md_text = re.sub(r"\{\{n:([^}]+)\}\}", sub_n, tpl)
md_text = re.sub(r"\{\{table:([^}]+)\}\}", sub_t, md_text)
md_file = re.sub(r"\{\{fig:([^|}]+)\|([^}]+)\}\}", lambda m: f"![{m.group(2).strip()}](figures/{m.group(1).strip()}.png)\n\n*{m.group(2).strip()}*", md_text)
(DR / "draft.md").write_text(md_file)


def embed(m):
    data = base64.b64encode((DR / "figures" / f"{m.group(1).strip()}.png").read_bytes()).decode()
    return f'<figure><img alt="{m.group(2).strip()}" src="data:image/png;base64,{data}"/><figcaption>{m.group(2).strip()}</figcaption></figure>'


html_body = markdown.markdown(re.sub(r"\{\{fig:([^|}]+)\|([^}]+)\}\}", embed, md_text), extensions=["tables", "fenced_code"])
css = """
:root{--bg:#fbfbf9;--fg:#1d1d1b;--muted:#666;--rule:#d8d6cf;--code:#f0efe9}
@media (prefers-color-scheme: dark){:root{--bg:#161615;--fg:#e9e7e1;--muted:#a8a59c;--rule:#3a3935;--code:#24231f}
 img{filter:invert(.92) hue-rotate(180deg)}}
body{background:var(--bg);color:var(--fg);font:16px/1.55 Georgia,'Times New Roman',serif;max-width:860px;margin:0 auto;padding:24px 16px 80px}
h1,h2,h3{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;line-height:1.25}
h1{font-size:1.7rem} h2{font-size:1.3rem;border-top:1px solid var(--rule);padding-top:1rem;margin-top:2rem} h3{font-size:1.08rem}
table{border-collapse:collapse;display:block;overflow-x:auto;font:13px/1.4 -apple-system,'Segoe UI',Helvetica,Arial,sans-serif;margin:1rem 0}
th,td{border-bottom:1px solid var(--rule);padding:4px 8px;text-align:left;white-space:nowrap}
code{background:var(--code);padding:1px 4px;border-radius:3px;font-size:.9em}
figure{margin:1.2rem 0} img{max-width:100%;height:auto} figcaption{color:var(--muted);font-size:.9rem}
blockquote{border-left:3px solid var(--rule);margin:1rem 0;padding:.2rem 1rem;color:var(--muted)}
"""
(DR / "draft.html").write_text(f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>P3 exploratory draft</title><style>{css}</style>"
                               "<script>window.MathJax={tex:{inlineMath:[['$','$']]}};</script>"
                               "<script async src='https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-mml-chtml.js'></script>"
                               f"</head><body>{html_body}</body></html>")
print("rendered", DR / "draft.md", DR / "draft.html")
