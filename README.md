# How to Genderfluid

A practical harm-reduction zine. Markdown in, print-ready booklet and web page out.

Half-letter (5.5" × 8.5"), saddle-stitched. Currently 36 pages / 9 sheets.

---

## Why this is a repo and not a document

The zine makes a promise on its cover page: every legal, medical, and
crisis-resource claim was checked against a live source on a stated date.
Identity-document and public-accommodation law in the US is moving fast enough
that this promise decays in weeks, not years. A document can't keep that
promise. A repo can, if the build enforces it.

So two things are automated that normally aren't:

**The staleness gate.** Every file in `content/` declares when it was last
verified and how fast it goes stale. `build/verify.py` compares those against
the policy in `sources/sources.yml` and **fails the build** if a section is
past its window. You cannot ship a PDF claiming a verification date it hasn't
earned. The date printed in the colophon is the *oldest* check across all
sections, not the newest — printing the newest would overstate.

**The source registry.** `sources/sources.yml` is the single source of truth
for both the printed bibliography and a weekly CI link check. Adding a citation
puts it in the zine *and* under monitoring. When a government page moves, an
issue opens — because a moved policy page usually means the policy moved too.

Everything else here is ordinary tooling.

---

## Quick start

```bash
# system deps
brew install pandoc          # or: apt install pandoc
pip install -r requirements.txt

make            # build everything into dist/
make web        # HTML only — fast, use this while writing
make verify     # which sections need re-checking
make links      # are all the sources still reachable
```

### macOS troubleshooting

If `make` fails with `No such file or directory: 'pandoc'`:

```bash
brew install pandoc
```

If `make` fails with a WeasyPrint import error mentioning
`libgobject-2.0-0` or `WeasyPrint could not import some external libraries`:

```bash
brew install glib pango cairo gdk-pixbuf
```

The build script now auto-configures Homebrew library paths on macOS. If you
still hit a local loader issue, run with an explicit fallback path:

```bash
DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix)/lib:${DYLD_FALLBACK_LIBRARY_PATH}" make
```

Outputs land in `dist/`:

| file | what it is |
|:--|:--|
| `index.html` | web version, single page, phone-first — links to both PDFs and to the repo (`repo:` in `metadata.yml`) |
| `zine-reading.pdf` | half-letter, sequential pages — for screen or single-sided |
| `zine-booklet.pdf` | imposed 2-up on letter — **this is the one you print** |
| `zine.md` | everything concatenated, if you want one file |

**Printing:** `zine-booklet.pdf`, duplex, **flip on short edge**, scale 100% /
actual size. Fold the stack once, staple the spine twice. If facing pages come
out upside down relative to each other, you flipped on the long edge.

---

## Layout

```
content/          one file per section, filename order = print order
  07-documents.md     ← front matter declares verified date + volatility
sources/
  sources.yml     citation registry — drives bibliography AND link check
style/
  print.css       half-letter page, CSS Paged Media
  web.css         screen
  fonts/          drop real faces here; add @font-face to print.css
build/
  verify.py       staleness gate
  render_sources.py   sources.yml → printed bibliography
  build.py        assemble → pandoc → HTML → WeasyPrint → PDF
  impose.py       saddle-stitch imposition
  linkcheck.py    URL monitoring
metadata.yml      title, edition, trim
```

---

## Editing

**Copy.** Edit the file in `content/`. Filenames set order; renumber to
reorder. Section files are plain markdown after the front matter.

**Front matter** is required on every content file:

```yaml
---
title: "Documents & systems"
slug: 07-documents
verified: 2026-07-30
volatility: high        # high | medium | low
---
```

`volatility` sets the re-verification window — 45 / 180 / 730 days by default,
configurable in `sources/sources.yml` under `policy.max_age_days`. The three
`high` sections are documents, public space, and mental health, because those
are where a stale claim can put someone in front of a cop, a judge, or a
locked door.

**Do not bump a `verified:` date without re-reading the sources.** The gate
only checks that you claimed to look. Nothing can check that you did.

**The bibliography is generated.** Don't hand-edit the list in
`content/91-sources.md` — the hand-written preamble there is kept, and the
`{{SOURCES}}` token is replaced at build time from `sources/sources.yml`.

**Tokens** expanded at build: `{{SOURCES}}`, `{{VERIFIED_DATE}}`,
`{{EDITION}}`, `{{TITLE}}`. An unexpanded token fails the build rather than
printing braces.

---

## Adding a source

```yaml
- id: some-slug
  title: The thing as it should print
  publisher: Who published it
  url: https://...
  kind: primary        # primary | agency | advocacy | study | press | community
  date: 2026-06-16     # of the source
  accessed: 2026-07-30 # when a human last read it
  sections: [10-public]
  note: >-
    Printed after the citation, in the zine's voice. Say what the reader
    should know about using it, not what it contains.
```

`kind` does real work. `primary` and `agency` sources print with a ◆ and are
the tier that fails CI when unreachable — they're what a clerk, a lawyer, or an
HR department will actually accept. `press` is listed only where it's the sole
public record of something.

---

## Page count

`make pages` reports the maths. Saddle-stitch needs a multiple of four; the
imposer pads with blanks at the back if you're short.

```
content pages : 36
padded to     : 36  (0 blank)
sheets of paper: 9  (printed both sides)
```

At 36 pages this is a fat zine — comfortably stapleable, but at the top of
what folds cleanly on ordinary paper. If you go past ~48, either move to a
thinner stock or split it: `content/` is already sectioned in a way that would
let §1–5 and §6–12 become two volumes, and the documents half is the one that
would need reprinting on its own schedule anyway.

---

## CI

`build.yml` — verification gate, build, artifact upload on every push; optional
GitHub Pages deploy on `main` when the `ENABLE_GITHUB_PAGES` repository variable
is set to `true`; attaches both PDFs to any tag you push as a release.

`sources.yml` — Mondays, 13:00 UTC. Checks every URL and every section's
staleness, and opens an issue if either needs a person.

---

## License

`metadata.yml` currently declares CC BY-NC-SA 4.0 — pick deliberately before
first release and add the actual `LICENSE` file. For a harm-reduction zine the
usual argument is that the text should be as freely copyable as possible,
including commercially, so that a clinic or a mutual aid group can print a
hundred without asking. That argues for CC BY-SA over BY-NC-SA. Your call, but
make it a decision rather than a default.
