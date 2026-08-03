# Contributing

The zine's promise is that every legal, medical, and crisis-resource claim was
checked against a live source on a stated date. That promise decays in weeks.
Keeping it true is the work, and it is work that scales with people.

---

## Contributing without a public trail

**Read this first if you are trans.** Everything below can be done without your
name attached to it.

Git records a name and an email address on every commit. The contributor graph
is public, permanently indexed by search engines and by everything that scrapes
them, and not meaningfully retractable once it exists. This repository is a
trans resource. Section 8 of the zine itself argues that selective disclosure
is a safety practice, and Section 3 tells readers not to keep a gender log on
any system an employer could image. It would be strange to run the repo on
different terms than the document advises.

So:

- **Turn on GitHub's *Keep my email address private* setting before your first
  push.** It substitutes a `users.noreply` address into every commit. Set your
  local `user.name` to whatever you want appearing in the history.
- **A throwaway account is fine.** Nobody will ask, and nobody will check.
- **Opening an issue is a complete contribution.** It does not need to become a
  pull request. Reporting that a claim has gone stale is worth as much as
  fixing it.
- **Or use no account at all.** Email a correction to leif@leifrogers.com and
  it will be applied without attribution unless you ask for credit.

Credit is opt-in, in every direction. If you want your handle on a change, say
so. If you want it removed later, say so, and it comes off the changelog.

---

## What helps most

Roughly in order.

### 1. Re-verify a section

The highest-value contribution and the least glamorous.

1. Open the section in `content/`. Its front matter says when it was last
   verified and how fast it goes stale.
2. Open every source in `sources/sources.yml` that lists that section in its
   `sections:` field. Read them. Not the summary — the source.
3. Fix what moved. Update the source's `accessed:` date, and its `date:` if the
   source itself was revised.
4. Bump the section's `verified:` date.
5. Add a line to [CHANGELOG.md](CHANGELOG.md) saying what changed. If nothing
   changed, say that too — "re-checked, no change" is information.

**Do not bump a `verified:` date without re-reading the sources.** The gate
only checks that you claimed to look. Nothing can check that you did. This is
the one rule in the repo that the tooling cannot enforce, and the whole
document rests on it.

### 2. Report a source that moved

Weekly CI catches dead links. It cannot catch a page that still returns 200 and
now says something different, and a moved policy page usually means the policy
moved too. That one needs a person. Open an issue — the **Correction** template
asks for the source, its date, and its kind, which is what makes a report
actionable rather than a thing somebody has to go re-derive.

### 3. Add a source

Primary documents and agency guidance first — the statute, the court order, the
agency's own page. That is the tier a clerk, a lawyer, or an HR department will
actually accept. Press citations are for things with no other public record.
The format is in `sources/sources.yml`; every field is documented at the top of
that file.

### 4. Say where it is wrong

Current and correct are not the same thing. A section can be freshly verified
and still be misleading, badly ordered, or missing the thing a reader actually
needed at the counter. Open an issue.

### 5. Print a stack and leave it somewhere

A clinic, a shop counter, a bathroom, a table at a meeting. `dist/zine-booklet.pdf`
is imposed for saddle stitch: print duplex, flip on the short edge, 100% scale,
fold once, staple the spine twice. Ask before leaving stacks — a counter is
somebody's counter.

---

## Ground rules for changes

- **One technique, one file.** Don't merge sections to tidy up.
- **Plain voice.** The zine doesn't argue and doesn't reassure. It states the
  number, names the source, and says when it was checked.
- **No claim without a source.** If it isn't in `sources/sources.yml`, it
  doesn't go in the text.
- **The bibliography is generated.** Don't hand-edit the list in
  `content/91-sources.md`.
- **The build must pass.** `make check` runs the staleness gate; `make links`
  checks every URL. CI runs both.

## Running it locally

```bash
brew install pandoc
pip install -r requirements.txt
make          # everything into dist/
make web      # HTML only, fast, while writing
make verify   # which sections need re-checking
```

More detail, including macOS troubleshooting, is in the [README](README.md).

---

Conduct expectations are in [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Licensing
is in [LICENSE](LICENSE) — contributions are accepted under CC BY-NC-SA 4.0.
