#!/usr/bin/env python3
"""
build.py — assemble content/ into every output format.

Pipeline:

    content/*.md  ──┐
    sources.yml   ──┼─→  assembled markdown  ─→  pandoc  ─→  HTML fragment
    verify.py     ──┘                                          │
                                                    ┌──────────┴──────────┐
                                              style/web.css        style/print.css
                                                    │                     │
                                              dist/index.html      WeasyPrint
                                                                          │
                                                              dist/zine-reading.pdf
                                                                          │
                                                                  build/impose.py
                                                                          │
                                                              dist/zine-booklet.pdf

Targets:
    python3 build/build.py            # everything
    python3 build/build.py --web      # HTML only (fast, for iterating on copy)
    python3 build/build.py --pdf      # reading PDF only
    python3 build/build.py --md       # emit the single assembled markdown file
    python3 build/build.py --no-verify  # skip the staleness gate (don't ship this)
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import pathlib
import re
import shutil
import subprocess
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import render_sources  # noqa: E402
import verify  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
STYLE = ROOT / "style"
DIST = ROOT / "dist"
META = ROOT / "metadata.yml"

FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.S)


def strip_front_matter(text: str) -> str:
    return FRONT_MATTER.sub("", text, count=1)


def bare_url(url: object) -> str:
    """github.com/x/y — what you'd read aloud, and what fits a printed line."""
    return re.sub(r"^https?://", "", str(url or "")).rstrip("/")


def assemble(verified_floor: str) -> str:
    """Concatenate content files in filename order, expanding tokens."""
    meta = yaml.safe_load(META.read_text(encoding="utf-8"))
    chunks = []
    for path in sorted(CONTENT.glob("*.md")):
        chunks.append(strip_front_matter(path.read_text(encoding="utf-8")).strip())
    body = "\n\n---\n\n".join(chunks)

    # ISO in the front matter (sortable, machine-checkable); prose in the
    # printed zine. The two must never be maintained separately.
    d = dt.date.fromisoformat(verified_floor)
    prose_date = f"{d.strftime('%B')} {d.day}, {d.year}"

    tokens = {
        "{{SOURCES}}": render_sources.render(),
        "{{VERIFIED_DATE}}": prose_date,
        "{{VERIFIED_ISO}}": verified_floor,
        "{{EDITION}}": str(meta.get("edition", "")),
        "{{TITLE}}": str(meta.get("title", "")),
        "{{LICENSE}}": str(meta.get("license", "")),
        # Printed, not clicked. A bare host reads better on paper and is
        # still copyable from the web page.
        "{{REPO}}": bare_url(meta.get("repo", "")),
        "{{CONTACT}}": str(meta.get("contact", "")),
    }

    # An empty value would silently print "Corrections: ." — the same class of
    # failure as a malformed date, and just as load-bearing.
    used = {t for t in tokens if t in body}
    blank = sorted(t for t in used if not tokens[t].strip())
    if blank:
        raise SystemExit(
            f"metadata.yml is missing values for tokens used in content: {blank}"
        )

    for token, value in tokens.items():
        body = body.replace(token, value)

    leftover = re.findall(r"\{\{[A-Z_]+\}\}", body)
    if leftover:
        raise SystemExit(f"unexpanded tokens in output: {sorted(set(leftover))}")
    return body


def pandoc_html(markdown: str) -> str:
    pandoc_bin = shutil.which("pandoc")
    if not pandoc_bin:
        raise SystemExit(
            "missing dependency: pandoc\n"
            "install it with Homebrew: brew install pandoc\n"
            "or run make install and follow the note"
        )

    proc = subprocess.run(
        [
            pandoc_bin,
            "--from=markdown+smart+pipe_tables+yaml_metadata_block",
            "--to=html5",
            "--section-divs",
            "--id-prefix=z-",
        ],
        input=markdown,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise SystemExit(f"pandoc failed:\n{proc.stderr}")
    return wrap_cover(proc.stdout)


LEADING_RULES = re.compile(r"(?:\s*<hr\s*/?>)+\s*\Z")


def wrap_cover(fragment: str) -> str:
    """Give the cover a <section> of its own.

    00-cover.md carries no heading, so --section-divs has nothing to open a
    section on and pandoc emits the cover as loose paragraphs. Both stylesheets
    address the cover as `section:first-of-type` — which silently landed on the
    intro instead, costing the cover its display title in print and on screen,
    and its own page in the PDF. Cheaper to give them the section they expect
    than to teach two stylesheets about loose paragraphs.

    The trailing rules go too: one from the cover file, one from the joiner in
    assemble(). Print hides every <hr>; on screen they stacked into a double
    line under the title.
    """
    idx = fragment.find("<section")
    head, rest = (fragment[:idx], fragment[idx:]) if idx != -1 else (fragment, "")
    head = LEADING_RULES.sub("", head).strip()
    if not head:
        return fragment
    return f'<section id="z-cover" class="cover">\n{head}\n</section>\n{rest}'


def configure_weasyprint_library_path() -> None:
    """Help WeasyPrint find Homebrew-shipped shared libs on macOS."""
    if sys.platform != "darwin":
        return

    brew_lib_candidates = [
        pathlib.Path("/opt/homebrew/lib"),
        pathlib.Path("/usr/local/lib"),
    ]
    brew_libs = [str(path) for path in brew_lib_candidates if path.exists()]
    if not brew_libs:
        return

    current = os.environ.get("DYLD_FALLBACK_LIBRARY_PATH", "")
    existing = [part for part in current.split(":") if part]
    merged = brew_libs + [part for part in existing if part not in brew_libs]
    os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = ":".join(merged)


# Web-only chrome. The PDFs are siblings of index.html in dist/, so these are
# plain relative hrefs — they work on Pages and off a local file:// dist too.
#
# Labelled by purpose, not by format. The booklet PDF is imposed for saddle
# stitch — its page order is [N-1, 0], [1, N-2], so a screen reader walking it
# linearly reads the zine scrambled. This page is the accessible artifact and
# has to say so, rather than sitting in a row of three equal-looking options.
DOWNLOADS = [
    ("zine-booklet.pdf", "Print duplex and staple",
     "Imposed 2-up on letter. Print double-sided, flip on the short edge, "
     "100% scale. Fold once, staple the spine twice. This is the one you print."),
    ("zine-reading.pdf", "Print single-sided",
     "Half-letter, pages in reading order. Also the better PDF to read on a "
     "screen, though the web page above is better still."),
]


def downloads_bar() -> str:
    """Compact strip above the cover, for someone who came here to print it."""
    links = "\n".join(f'<a href="{href}">{label}</a>' for href, label, _ in DOWNLOADS)
    return f"""<nav class="downloads" aria-label="Read or print this zine">
<span class="downloads-label">You are reading the accessible version.</span>
{links}
</nav>"""


def site_footer(meta: dict) -> str:
    items = "\n".join(
        f'<li><a href="{href}">{label}</a><span>{note}</span></li>'
        for href, label, note in DOWNLOADS
    )
    repo = str(meta.get("repo", "")).strip()
    contact = str(meta.get("contact", "")).strip()

    # The no-account route. Everything else in this block asks a trans person
    # to attach a permanent, indexed, non-retractable public record to a trans
    # resource repo — which is the opposite of what §8 of the zine advises.
    anon_route = (
        f"""If you would rather send a correction with no account at all,
email <a href="mailto:{contact}">{contact}</a>. It will be applied without
attribution unless you ask for credit."""
        if contact else
        """Opening an issue is a complete contribution on its own — no pull
request, no commit, no name in the history."""
    )
    repo_block = f"""<h3>Where this comes from</h3>
<p><a href="{repo}">Source on GitHub</a> — markdown in, printable booklet out.
Every section declares when it was last checked against a live source and how
fast it goes stale. The build refuses to ship one that has aged past its
window, which is the only reason the date on the cover means anything.</p>
<p>Legal and medical ground moves faster than any one person can watch. Ways to
help, roughly in order of how much they matter:</p>
<ul class="help-list">
<li><strong>Re-verify a section.</strong> Read its sources again, fix what
changed, bump the date, open a pull request. The gate only checks that you
claimed to look — nothing can check that you did.</li>
<li><strong>Report a source that moved.</strong> Weekly CI catches the dead
links. It cannot catch a page that still loads and now says something
different, and a moved policy page usually means the policy moved too.</li>
<li><strong>Add a source</strong> — primary documents and agency guidance
first. That is the tier a clerk, a lawyer, or an HR department will actually
accept.</li>
<li><strong>Say where it is wrong.</strong> Open an issue. A section that is
merely current is not the same as a section that is right.</li>
<li><strong>Print a stack and leave it somewhere.</strong> A clinic, a shop
counter, a bathroom, a table at a meeting. That is the distribution plan.</li>
</ul>
<h3>Contributing without a public trail</h3>
<p>Everything above can be done without your name attached to it. Git records a
name and an email on every commit, and the contributor graph is public,
indexed, and not meaningfully retractable — so turn on GitHub's <em>Keep my
email address private</em> setting before your first push and it will
substitute a <code>users.noreply</code> address. A throwaway account is fine
and nobody will ask. {anon_route}</p>
<p>Section 8 of this zine argues that selective disclosure is a safety
practice. It would be strange to run the repository on any other terms.</p>""" if repo else ""

    license_name = str(meta.get("license", "")).strip()
    license_url = str(meta.get("license_url", "")).strip()
    license_link = (
        f'<a href="{license_url}">{license_name}</a>' if license_url else license_name
    )
    license_block = f"""<h3>Print it, copy it, hand it out</h3>
<p>Licensed {license_link}. Copy, print, translate, and adapt it for
non-commercial use, with credit, releasing what you make under the same terms.
Print shops and copy centers have explicit permission to charge for materials
and labor — nobody should have to ask permission to run forty copies.</p>""" if license_name else ""

    return f"""<footer class="colophon-web">
<h2>Take it with you</h2>
<p>This web page is the accessible version: it reflows, it works with a screen
reader, and it needs no app. The PDFs below are for putting it on paper.</p>
<ul class="downloads-list">
{items}
</ul>
{license_block}
{repo_block}
</footer>"""


def wrap(fragment: str, css_href: str, meta: dict,
         top: str = "", bottom: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{meta.get('title', '')}</title>
<meta name="description" content="{meta.get('subtitle', '')}">
<link rel="stylesheet" href="{css_href}">
</head>
<body>
<main class="zine">
{top}
{fragment}
{bottom}
</main>
</body>
</html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", action="store_true")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--no-verify", action="store_true")
    args = ap.parse_args()
    do_all = not (args.web or args.pdf or args.md)

    rows = verify.audit()
    stale = [r for r in rows if r["stale"]]
    if stale and not args.no_verify:
        print("BUILD BLOCKED — stale sections:", file=sys.stderr)
        for r in stale:
            print(f"  {r['file']}  ({r['age_days']}d old, limit {r['limit_days']}d)",
                  file=sys.stderr)
        print("\nRun: python3 build/verify.py", file=sys.stderr)
        print("Override (drafts only): --no-verify", file=sys.stderr)
        return 1
    if stale:
        print(f"WARNING: {len(stale)} stale section(s), building anyway (--no-verify)",
              file=sys.stderr)

    floor = verify.newest_verification(rows)
    meta = yaml.safe_load(META.read_text(encoding="utf-8"))
    DIST.mkdir(exist_ok=True)

    markdown = assemble(floor)
    words = len(markdown.split())

    if args.md or do_all:
        out = DIST / "zine.md"
        out.write_text(markdown, encoding="utf-8")
        print(f"  {out.relative_to(ROOT)}  ({words:,} words)")

    needs_html = args.web or args.pdf or do_all
    fragment = pandoc_html(markdown) if needs_html else ""

    if args.web or do_all:
        (DIST / "web.css").write_text((STYLE / "web.css").read_text(), encoding="utf-8")
        out = DIST / "index.html"
        out.write_text(
            wrap(fragment, "web.css", meta,
                 top=downloads_bar(), bottom=site_footer(meta)),
            encoding="utf-8",
        )
        print(f"  {out.relative_to(ROOT)}")

    if args.pdf or do_all:
        configure_weasyprint_library_path()
        try:
            from weasyprint import HTML  # imported late; heavy
        except OSError as exc:
            raise SystemExit(
                "weasyprint native dependency load failed on macOS.\n"
                "If you use Homebrew, ensure these are installed:\n"
                "  brew install glib pango cairo gdk-pixbuf\n"
                "Then rerun with:\n"
                "  DYLD_FALLBACK_LIBRARY_PATH=\"$(brew --prefix)/lib:${DYLD_FALLBACK_LIBRARY_PATH}\" make\n"
                f"\nOriginal error:\n{exc}"
            )

        html = wrap(fragment, (STYLE / "print.css").as_uri(), meta)
        out = DIST / "zine-reading.pdf"
        doc = HTML(string=html, base_url=str(ROOT)).render()
        doc.write_pdf(out)
        print(f"  {out.relative_to(ROOT)}  ({len(doc.pages)} pages, half-letter)")

    print(f"\nverification floor: {floor}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
