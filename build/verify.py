#!/usr/bin/env python3
"""
verify.py — the staleness gate.

The zine's credibility rests on a printed claim that every legal, medical,
and crisis-resource statement was checked against a live source on a
specific date. This script is the machine version of that promise.

Each file in content/ carries front matter:

    verified: 2026-07-30
    volatility: high | medium | low

Volatility sets how long a check stays good (see policy.max_age_days in
sources/sources.yml). If a section is past its window, this exits nonzero
and the build stops. That is the point: you should not be able to ship a
PDF that claims a verification date it hasn't earned.

Usage:
    python3 build/verify.py              # gate; nonzero exit if stale
    python3 build/verify.py --report     # print status, always exit 0
    python3 build/verify.py --json       # machine-readable, for CI
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SOURCES = ROOT / "sources" / "sources.yml"

FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def read_front_matter(path: pathlib.Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = FRONT_MATTER.match(text)
    if not m:
        raise SystemExit(f"{path.name}: missing front matter")
    fm = yaml.safe_load(m.group(1)) or {}
    for key in ("title", "verified", "volatility"):
        if key not in fm:
            raise SystemExit(f"{path.name}: front matter missing '{key}'")
    return fm


def load_policy() -> dict:
    data = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    return data.get("policy", {}).get(
        "max_age_days", {"high": 45, "medium": 180, "low": 730}
    )


def as_date(value) -> dt.date:
    if isinstance(value, dt.date):
        return value
    return dt.date.fromisoformat(str(value))


def audit(today: dt.date | None = None) -> list[dict]:
    today = today or dt.date.today()
    policy = load_policy()
    rows = []
    for path in sorted(CONTENT.glob("*.md")):
        fm = read_front_matter(path)
        verified = as_date(fm["verified"])
        vol = str(fm["volatility"]).lower()
        limit = policy.get(vol, policy.get("low", 730))
        age = (today - verified).days
        rows.append(
            {
                "file": path.name,
                "title": fm["title"],
                "volatility": vol,
                "verified": verified.isoformat(),
                "age_days": age,
                "limit_days": limit,
                "stale": age > limit,
                "days_left": limit - age,
            }
        )
    return rows


def newest_verification(rows: list[dict]) -> str:
    """The date printed in the colophon: the OLDEST check, not the newest.

    Printing the newest would overstate. If Section 9 was checked in July
    and Section 4 in March, the honest claim is March.
    """
    return min(r["verified"] for r in rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", action="store_true", help="print and always exit 0")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    rows = audit()

    if args.json:
        print(json.dumps({"sections": rows, "floor": newest_verification(rows)}, indent=2))
        return 0

    stale = [r for r in rows if r["stale"]]
    soon = [r for r in rows if not r["stale"] and r["days_left"] <= 14]

    width = max(len(r["file"]) for r in rows)
    print(f"{'FILE':<{width}}  {'VOL':<6}  {'CHECKED':<10}  {'AGE':>4}  STATUS")
    print("-" * (width + 34))
    for r in rows:
        if r["stale"]:
            status = f"STALE by {r['age_days'] - r['limit_days']}d"
        elif r["days_left"] <= 14:
            status = f"due in {r['days_left']}d"
        else:
            status = "ok"
        print(
            f"{r['file']:<{width}}  {r['volatility']:<6}  "
            f"{r['verified']:<10}  {r['age_days']:>4}  {status}"
        )

    print()
    print(f"Colophon date (oldest check across all sections): {newest_verification(rows)}")

    if soon and not stale:
        print(f"\n{len(soon)} section(s) come due within two weeks.")

    if stale:
        print(f"\n{len(stale)} section(s) are past their re-verification window:")
        for r in stale:
            print(f"  - {r['file']}  ({r['title']})")
        print(
            "\nRe-check the claims against the sources in sources/sources.yml,\n"
            "then update the `verified:` date in that file's front matter.\n"
            "Do not just bump the date."
        )
        if args.report:
            return 0
        return 1

    print("\nAll sections within their verification window.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
