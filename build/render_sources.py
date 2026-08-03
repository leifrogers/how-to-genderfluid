#!/usr/bin/env python3
"""
render_sources.py — turns sources/sources.yml into the printed SOURCES section.

Called by build.py to replace the {{SOURCES}} token in
content/91-sources.md. Do not hand-edit the bibliography; edit the YAML.

The grouping mirrors the zine's own section order, so a reader tracing a
specific claim looks under the section they read it in.

Usage:
    python3 build/render_sources.py            # print markdown to stdout
"""
from __future__ import annotations

import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources" / "sources.yml"

# Printed heading for each content slug, in print order.
GROUPS = [
    ("__federal__", "Federal policy, underlying Sections 6, 7, and 9"),
    ("02-foundations", "§1 — Foundations"),
    ("05-body", "§4 — Wardrobe, body, and care"),
    ("06-cost", "§5 — What this costs"),
    ("07-documents", "§6 — Documents and systems"),
    ("08-encounter", "§7 — When someone is holding your documents"),
    ("10-public", "§9 — Public space and safety"),
    ("12-mental", "§11 — Mental health"),
    ("13-resources", "§12 — Resources"),
]

# Sources tagged with this id go in the __federal__ group regardless of
# how many sections cite them.
FEDERAL_IDS = {"eo-14168"}


def fmt(src: dict) -> str:
    bits = []
    if src.get("author"):
        bits.append(str(src["author"]).rstrip(".") + ".")
    bits.append(f"*{src['title'].strip()}*.")
    if src.get("publisher"):
        bits.append(str(src["publisher"]).rstrip(".") + ".")
    if src.get("date"):
        bits.append(f"{src['date']}.")
    line = " ".join(bits)
    if src.get("url"):
        line += f" — <{src['url']}>"
    # Mark the sources a clerk, lawyer, or HR department will actually accept.
    # A leading glyph rather than bold: bold would nest inside the italic
    # title and produce ambiguous *** runs.
    #
    # An archived source gets the hollow diamond instead. It was that tier
    # when it was published and is not that tier now: nobody at a counter
    # will accept a Wayback capture as current policy. Saying so in the
    # glyph matters more than usual here, because the reason these pages
    # are archived rather than live is that agencies removed them.
    if src.get("archived"):
        line = "◇ " + line
    elif src.get("kind") in ("primary", "agency"):
        line = "◆ " + line
    out = line
    if src.get("note"):
        note = " ".join(str(src["note"]).split())
        out += f"\n\n  {note}"
    return out


def render() -> str:
    data = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    sources = data.get("sources", [])
    uncited = data.get("uncited", [])

    seen: set[str] = set()
    out: list[str] = []

    for slug, heading in GROUPS:
        if slug == "__federal__":
            group = [s for s in sources if s["id"] in FEDERAL_IDS]
        else:
            group = [
                s
                for s in sources
                if slug in (s.get("sections") or [])
                and s["id"] not in FEDERAL_IDS
                and s["id"] not in seen
            ]
        if not group:
            continue
        seen.update(s["id"] for s in group)
        out.append(f"### {heading}\n")
        for s in group:
            out.append(fmt(s) + "\n")

    orphans = [s for s in sources if s["id"] not in seen]
    if orphans:
        out.append("### Also cited\n")
        for s in orphans:
            out.append(fmt(s) + "\n")

    if uncited:
        out.append("---\n")
        out.append("### A note on what isn't cited\n")
        for item in uncited:
            out.append(" ".join(str(item).split()) + "\n")

    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.write(render())
