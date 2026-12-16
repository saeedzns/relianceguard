"""Build the report: resolve {{source-key}} citations against research/source_register.csv,
append a numbered bibliography, render HTML with pandoc and print to PDF with headless Chromium
(scripts/html_to_pdf.js, Playwright for Node).

Only sources in the verified register (plus the static legal reference below) can be cited; an
unknown key is an error. Usage: python scripts/build_report.py
"""

from __future__ import annotations

import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
STATIC = {
    "EUAIAct": "European Parliament and Council (2024). Regulation (EU) 2024/1689 (Artificial "
               "Intelligence Act), Article 14. Official Journal of the European Union.",
}
CSS = """
body{font-family:'DejaVu Serif',Georgia,serif;max-width:46em;margin:auto;font-size:10.5pt;
line-height:1.42;color:#191919}
h1,h2,h3{font-family:'DejaVu Sans',sans-serif;line-height:1.2}
h1.title{font-size:16pt;margin-bottom:.2em} p.subtitle{font-size:11pt;color:#444;margin-top:0}
h2{font-size:12.5pt;margin-top:1.3em} h3{font-size:11pt}
blockquote{border-left:3px solid #999;margin-left:0;padding-left:1em;color:#333}
table{border-collapse:collapse;font-size:9.5pt;margin:.6em 0} th,td{border-bottom:1px solid #ccc;
padding:2px 8px;text-align:left} figure{margin:.8em 0;text-align:center;break-inside:avoid}
figcaption{font-size:9pt;color:#444} img{max-width:100%} code{font-size:9pt}
ol.refs li{font-size:9pt;margin-bottom:2px}
@page{size:A4;margin:16mm 16mm 18mm 16mm}
"""


def _authors(a: str) -> str:
    names = [n.strip() for n in a.split(";") if n.strip()]
    if len(names) > 3:
        return f"{names[0]} et al."
    return ", ".join(names)


def resolve(md: str, register: dict[str, dict[str, str]]) -> str:
    order: list[str] = []

    def cite(m: re.Match[str]) -> str:
        key = m.group(1)
        if key == "BIBLIOGRAPHY":
            return m.group(0)
        if key not in register and key not in STATIC:
            sys.exit(f"unknown citation key: {key}")
        if key not in order:
            order.append(key)
        return f"[{order.index(key) + 1}]"

    md = re.sub(r"\{\{([^}]+)\}\}", cite, md)
    md = md.replace("(EU AI Act, Art. 14(4)(b))", "(EU AI Act, Art. 14(4)(b) [EU])")
    refs = []
    for key in order:
        r = register.get(key)
        if r is None:
            refs.append(STATIC[key])
            continue
        ident = f"https://doi.org/{key}" if key.startswith("10.") else key
        refs.append(f"{_authors(r['authors'])} ({r['year']}). {r['title']}. *{r['venue']}*. {ident}")
    bib = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(refs))
    if "[EU]" in md:
        bib += f"\n\n[EU] {STATIC['EUAIAct']}"
    return md.replace("{{BIBLIOGRAPHY}}", bib)


def main() -> None:
    with open(ROOT / "research" / "source_register.csv", newline="") as f:
        register = {r["id"]: r for r in csv.DictReader(f)}
    for name in ("report", "one_page_summary"):
        src = REPORT / f"{name}.md"
        if not src.exists():
            continue
        md = resolve(src.read_text(), register)
        built = REPORT / "build"
        built.mkdir(exist_ok=True)
        (built / f"{name}.resolved.md").write_text(md)
        compact = ("body{font-size:8.6pt;line-height:1.3} h1.title{font-size:13pt} "
                   "table{font-size:8.2pt} ol.refs li,li{margin-bottom:0}"
                   if name == "one_page_summary" else "")
        (built / "style.css").write_text(CSS + compact)
        html = REPORT / f"{name}.html"
        subprocess.run(["pandoc", str(built / f"{name}.resolved.md"),
                        "-f", "markdown+lists_without_preceding_blankline", "-s", "-o", str(html),
                        "--css", "build/style.css", "--embed-resources", "--resource-path",
                        str(REPORT), "--metadata", "lang=en"], check=True, cwd=REPORT)
        subprocess.run(["node", str(ROOT / "scripts" / "html_to_pdf.js"), str(html),
                        str(REPORT / f"{name}.pdf")], check=True)
        print("built", name)


if __name__ == "__main__":
    main()
