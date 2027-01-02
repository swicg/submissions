#!/usr/bin/env python3
"""Build the root landing page for the published site.

Renders README.md as index.html (kebab-case dirs linkable from the spec list
appended below) and appends a compact list of the built specifications.
"""

from __future__ import annotations

import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SITE = ROOT / "_site"

REPO_NAME = "swicg/submissions"
REPO_URL = "https://github.com/swicg/submissions"

STYLES = """
:root { color-scheme: light dark; font-family: system-ui, sans-serif; line-height: 1.6; }
body { max-width: 45rem; margin: 3rem auto; padding: 0 1.5rem; }
h1, h2 { line-height: 1.2; }
a { color: light-dark(#164b9a, #9cc6ff); text-underline-offset: .15em; }
pre { overflow-x: auto; }
"""


def spec_titles(root: pathlib.Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for spec_dir in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        source = spec_dir / "index.bs"
        if not source.is_file():
            continue
        m = re.search(r"^Title:\s*(.+?)\s*$", source.read_text(encoding="utf-8"), re.MULTILINE)
        if m:
            entries.append((spec_dir.name, m.group(1)))
    return entries


def render_readme() -> str:
    import markdown2  # provided via `uv --with markdown2` in CI

    body = markdown2.markdown((ROOT / "README.md").read_text(encoding="utf-8"))
    return body


def page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{html.escape(title)}</title>
    <style>{STYLES}</style>
  </head>
  <body>
{body}
  </body>
</html>
"""


def main() -> None:
    readme_html = render_readme()
    specs = spec_titles(ROOT)
    if specs:
        rows = "\n".join(
            f'    <li><a href="{html.escape(slug)}/">{html.escape(title)}</a></li>'
            for slug, title in specs
        )
        readme_html += f"\n<h2>Rendered specifications</h2>\n<ul>\n{rows}\n</ul>\n"

    (SITE / "index.html").write_text(page("SocialCG Submissions", readme_html), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
