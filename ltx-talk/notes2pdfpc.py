#!/usr/bin/env python3
"""Turn the <jobname>.notes file written by \\speakernote into <jobname>.pdfpc for pdfpc.

Usage: notes2pdfpc.py talk.notes   (writes talk.pdfpc next to it; build.sh runs this)

Each line of the .notes file is a PDF page number (1-based), a space and the note's LaTeX source.
pdfpc renders notes as Markdown, so the commonest LaTeX markup is translated;
one note on a page stays a paragraph, several become a bullet list.
"""

import json
import re
import sys
from pathlib import Path

INLINE = {"emph": "*", "textit": "*", "textbf": "**", "alert": "**", "texttt": "`"}
INLINE_RE = re.compile(r"\\(" + "|".join(INLINE) + r")\s*\{([^{}]*)\}")
ESCAPE_RE = re.compile(r"\\([%&#_$}{])")
UNKNOWN_RE = re.compile(r"\\[A-Za-z]+")
untranslated: set[str] = set()


def to_markdown(tex: str) -> str:
    """Translate the LaTeX \\write gives back (e.g. '\\emph {x}') into Markdown."""
    text = tex
    while True:
        text, n = INLINE_RE.subn(lambda m: INLINE[m[1]] + m[2] + INLINE[m[1]], text)
        if not n:
            break
    text = re.sub(r"\\par\b\s*", "\n\n", text)
    text = re.sub(r"\\\\\s*", "  \n", text)
    text = ESCAPE_RE.sub(r"\1", text).replace("~", "\u00a0")
    text = text.replace("``", "\u201c").replace("''", "\u201d")
    untranslated.update(UNKNOWN_RE.findall(text))
    return text.strip()


def main() -> None:
    notes_path = Path(sys.argv[1])
    pages: dict[int, list[str]] = {}
    for line in notes_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        page, _, tex = line.partition(" ")
        pages.setdefault(int(page), []).append(to_markdown(tex))
    for cmd in sorted(untranslated):
        print(f"notes2pdfpc: {cmd} left untranslated in a note", file=sys.stderr)

    out = notes_path.with_suffix(".pdfpc")
    if not pages:
        print(f"notes2pdfpc: no speaker notes; {out.name} not written")
        return
    entries = []
    for page, notes in sorted(pages.items()):
        note = notes[0] if len(notes) == 1 else "\n".join(f"- {n}" for n in notes)
        # No label: pdfpc then places the note by page index alone
        entries.append({"idx": page - 1, "note": note})
    data = {"pdfpcFormat": 2, "disableMarkdown": False, "pages": entries}
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"notes2pdfpc: {out.name}, notes on {len(entries)} pages")


if __name__ == "__main__":
    main()
