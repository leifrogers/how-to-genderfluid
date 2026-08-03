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
| `index.html` | **the accessible artifact.** Single page, phone-first, reflows, works with a screen reader, needs no app. Carries the license, the contribution note, and links to both PDFs |
| `zine-reading.pdf` | half-letter, pages in reading order — single-sided printing, or reading on a screen |
| `zine-booklet.pdf` | imposed 2-up on letter — **this is the one you print** |
| `zine.md` | everything concatenated, if you want one file |

These are not four equal options and shouldn't be offered as such. The booklet
PDF's page order is `[N-1, 0]`, `[1, N-2]` and so on, because that is what
saddle stitch requires — a screen reader walking it linearly reads the zine
scrambled. Point people at the web page; point printers at the booklet. The
site labels the routes by purpose for the same reason.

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
.github/
  workflows/      build + Pages deploy; weekly source check
  ISSUE_TEMPLATE/ correction form — requires a source and its date
metadata.yml      title, subtitle, tagline, edition, trim,
                  license, license_url, repo, contact
CONTRIBUTING.md   how to help, and how to help without a public trail
CHANGELOG.md      the correction log — every re-verification pass, dated
CODE_OF_CONDUCT.md
LICENSE           CC BY-NC-SA 4.0 + explicit print-shop permission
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

**Every re-verification gets a `CHANGELOG.md` entry**, including the ones where
nothing had changed. A gate nobody can see the output of is indistinguishable
from no gate; "re-checked, no change" is the entry that proves it runs.

**The bibliography is generated.** Don't hand-edit the list in
`content/91-sources.md` — the hand-written preamble there is kept, and the
`{{SOURCES}}` token is replaced at build time from `sources/sources.yml`.

**Tokens** expanded at build: `{{SOURCES}}`, `{{VERIFIED_DATE}}`,
`{{VERIFIED_ISO}}`, `{{EDITION}}`, `{{TITLE}}`, `{{LICENSE}}`, `{{REPO}}`,
`{{CONTACT}}`. An unexpanded token fails the build rather than printing braces,
and a token whose `metadata.yml` value is empty fails it too — an empty
expansion is how you ship a colophon reading "Corrections: ".

**Never hand-type a date into the prose.** The colophon once carried a literal
`[07-30-20226]` next to a `{{VERIFIED_DATE}}` token — five digits, in the one
field the whole document's credibility rests on. Dates come from front matter
through tokens, so the site and both PDFs cannot disagree.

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

### When a source is removed rather than moved

Federal LGBTQ guidance is being taken down, not relocated. When the publisher
has deleted its own page, don't drop the citation — point `url` at a Wayback
capture and add two fields:

```yaml
    url: https://web.archive.org/web/20250122032010/https://www.tsa.gov/...
    original_url: https://www.tsa.gov/...      # the dead address, for the record
    archived: 2025-01-22                       # the capture date
    date: 2025-01-22
```

`archived` makes the entry print with a hollow **◇** instead of a filled ◆, and
the difference is load-bearing: the page was an accepted source when it was
published and is not one now, because nobody at a counter will take a Wayback
link as current policy. Both glyphs are explained to the reader in the SOURCES
preamble — if you add a third, explain it there too.

Say in the `note` what happened and when. Find the last good capture with the
CDX index, which also dates the removal:

```bash
curl -s "http://web.archive.org/cdx/search/cdx?url=EXAMPLE.GOV/PATH&output=json&fl=timestamp,statuscode&collapse=digest"
```

The transition from `200` to `403`/`404` in that list is the date the page came
down, and it is often the most citable fact in the entry.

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

`build.yml` — verification gate, build, artifact upload on every push; GitHub
Pages deploy on `main`; attaches both PDFs to any tag you push as a release.

`sources.yml` — Mondays, 13:00 UTC. Checks every URL and every section's
staleness, and opens an issue labelled `sources` if either needs a person.

Incoming corrections come through `.github/ISSUE_TEMPLATE/correction.yml`,
which makes the source URL, the source's own date, and its kind required
fields. Without those a correction is a hunch, and a hunch can't be verified
before it ships to someone standing at a counter. The template labels its
issues `correction`; both labels should exist in the repo before launch.

---

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md), and read its first section before its
second. Git commits carry a name and an email, and the contributor graph is
public and permanently indexed — asking trans people to attach that to a trans
resource repo, in a document that argues selective disclosure is a safety
practice, is a contradiction the repo should not make readers notice on their
own. Private-email setting, throwaway accounts, issue-only contributions, and
an email route that needs no account are all documented and all supported.

Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Corrections land in
[CHANGELOG.md](CHANGELOG.md), credited by handle only if the contributor asks.

### Repository settings — not doable from this repo

None of this is in version control, so it's written down here instead. A
bad-faith pull request cannot land regardless of any of it — outside
contributors have no write access and merging is a maintainer's click. What
these settings actually protect is the audit trail and the publish path.

**Branch ruleset on `main`:** restrict deletions; block force pushes; require a
pull request with **0 required approvals**; require the `build` status check
and require branches to be up to date; require linear history; require
conversation resolution.

- *Zero approvals, not one.* You cannot approve your own pull request. With a
  single maintainer, requiring one approval either locks you out or trains you
  to bypass the rule on every merge. Zero still forces the PR and still runs
  the gate.
- *Leave admin bypass available.* If a crisis line number is wrong, the correct
  response is to fix it in ninety seconds. The escape hatch existing is not the
  risk; using it routinely is.
- *Do not require signed commits.* It is the right setting almost everywhere
  and the wrong one here — it would oblige a throwaway account to set up commit
  signing, which quietly undoes the anonymous contribution route above.
- *Require branches to be up to date* is what catches a pull request opened
  today and merged in seven weeks, whose section aged out in between.

**Tag ruleset on `v*`:** restrict updates and deletions. A tag is an edition —
`build.yml` attaches both PDFs to it. An unprotected tag can be moved, and then
`v1` is a different document with different claims under the same name.

**Actions → General:** set fork pull request workflows to *require approval for
all outside collaborators*, and default `GITHUB_TOKEN` permissions to
read-only. **Never change `build.yml`'s trigger from `pull_request` to
`pull_request_target`** — the first runs fork code with a read-only token and
no secrets, the second hands it write access to this repository.

**Environments → `github-pages`:** confirm deployment is restricted to `main`.
The deploy job already guards on `github.ref`; the environment rule is what
holds if a workflow is ever edited.

---

## License

CC BY-NC-SA 4.0. See [LICENSE](LICENSE).

The usual objection to NC on a harm-reduction document is that it can block a
print shop from charging for copies, which blocks the case the zine's own
distribution plan depends on. `LICENSE` answers that directly: an explicit
grant from the licensor letting print shops, copy centers, libraries, clinics,
and mutual aid groups charge for materials and labor. Nobody has to email
anyone before running forty copies.

The license is stated in three places on purpose — `LICENSE`, the printed
colophon, and the web footer. A print reader never sees a repo file, and the
instruction to copy the thing is worthless if permission to copy it only exists
somewhere they can't look.
