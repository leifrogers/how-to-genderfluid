# Changelog

Every re-verification pass and every correction, dated.

This file exists because the zine claims its sections are checked on a schedule
and blocked when they age out. A claim like that is only worth anything if the
record of checks is public. If a section was re-read and nothing had changed,
that is an entry too — "re-checked, no change" is the outcome that proves the
gate is running rather than the one that proves it caught something.

**Format.** Newest first. One heading per pass, dated ISO. Under it:

- **What moved** — one line per change, naming the source.
- **What didn't** — one line, for the sections re-read that came back clean.
- **Print impact** — if someone printed an earlier copy, what page is now wrong.

Credit contributors by handle if they want it and silently if they don't. See
[CONTRIBUTING.md](CONTRIBUTING.md).

---

## 2026-08-03 — TSA source removed from tsa.gov, relinked to the archive

**What moved:** `tsa-gender` — TSA's *Transgender, Non-Binary, and Gender
Nonconforming Passengers* page returns 404. Wayback's index shows it captured
intact on 2025-01-22, returning 403 by 2025-02-01, and never restored: twelve
days between the last good capture and EO 14168. Repointed at the 2025-01-22
capture rather than dropped, because the procedures it describes — the officer's
binary selection at the scanner, pat-down conduct, the right to private
screening with a companion — are still what happens at the checkpoint, and are
cited in §9.

**What didn't:** none of §9's claims changed. The archived page supports every
TSA statement in the section as written, including private screening with a
companion of your choice.

**New in the registry:** `archived` and `original_url` fields, and a hollow ◇
for sources the publisher has taken down. A removed page was an accepted source
when published and is not one now; the glyph says so. Both marks are now
explained in the SOURCES preamble, which never explained ◆ either.

**Print impact:** none to the advice. Page 34 of a copy printed before today
lists a tsa.gov URL that 404s.

**Also corrected, and not the same problem:** `lusardi` and `selina-s` both
pointed at `eeoc.gov/federal-sector/decisions`, which 404s. This one was not a
removal — that path has no Wayback capture in the archive's entire history,
while `/federal-sector/appellate-decisions` has been live and captured since
2020. The URL was wrong from the first edition, not taken down. Worth being
precise about, because "the government deleted it" and "we mistyped it" call
for different responses.

- `lusardi` now points at the full decision text, direct from the Commission:
  `eeoc.gov/decisions/0120133395.txt`. Federal sector decisions are addressable
  by appeal number. Verified the served text is Lusardi v. McHugh, Appeal No.
  0120133395. Its `date:` is unchanged — the file EEOC serves carries no date
  block, so 2015-04-01 could not be confirmed against the primary document.
- `selina-s` has no retrievable full text: not at the per-decision path, and no
  Wayback capture. Points at the appellate decisions index with a note saying
  to search by appeal number and to request the decision from the Commission
  if it is needed for a filing.

---

## 2026-07-30 — first edition

All sections verified against live sources. No prior edition to diff against.

**Print impact:** none. This is the first printing.
