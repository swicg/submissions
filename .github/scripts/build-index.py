#!/usr/bin/env python3
"""Generate the root index.html for the built site.

Reads the Title metadata from each <dir>/index.bs in the repository root and
emits a small static landing page listing every specification in _site.
"""

from __future__ import annotations

import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "_site" / "index.html"

REPO_NAME = "swicg/submissions"
REPO_URL = "https://github.com/swicg/submissions"
GROUP_URL = "https://www.w3.org/community/socialcg/"


def title_of(source: pathlib.Path) -> str | None:
    for line in source.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^Title:\s*(.+?)\s*$", line)
        if m:
            return m.group(1)
    return None


def main() -> None:
    entries: list[tuple[str, str]] = []
    for spec_dir in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".")):
        source = spec_dir / "index.bs"
        if not source.is_file():
            continue
        title = title_of(source)
        if title:
            entries.append((spec_dir.name, title))

    rows = "\n".join(
        f'      <li><a href="{html.escape(slug)}/">{html.escape(title)}</a></li>'
        for slug, title in entries
    )
    listing = f"      <ul>\n{rows}\n      </ul>" if rows else "      <p>No specifications have been published yet.</p>"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SWICG Submissions</title>
    <meta name="description" content="Source material submitted to the W3C Social Web Incubator Community Group via {html.escape(REPO_URL)}.">
    <style>
      :root {{ color-scheme: light dark; font-family: system-ui, sans-serif; line-height: 1.6; }}
      body {{ max-width: 45rem; margin: 3rem auto; padding: 0 1.5rem; }}
      h1 {{ line-height: 1.2; }}
      a {{ color: light-dark(#164b9a, #9cc6ff); text-underline-offset: .15em; }}
    </style>
  </head>
  <body>
    <main>
      <h1>SWICG Submissions</h1>
      <p>Specifications and other source material submitted to the
      <a href="{GROUP_URL}">W3C Social Web Incubator Community Group</a>.
      Pull requests providing this material live in the
      <a href="{REPO_URL}">{REPO_URL}</a> repository; the
      <a href="{REPO_URL}">repository README</a> describes the submission process.</p>
      <h2>Specifications</h2>
{listing}
    </main>
  </body>
</html>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    sys.exit(main())
