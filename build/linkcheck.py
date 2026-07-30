#!/usr/bin/env python3
"""
linkcheck.py — check every URL in sources/sources.yml.

Runs weekly in CI. A dead link in this zine is not a broken-link problem,
it's a signal that a policy page moved or an organization restructured,
which usually means the underlying facts moved too. Treat failures as a
prompt to re-read the source, not just to fix the URL.

Exit codes:
    0  all reachable, or only non-strict sources failed
    1  a strict-tier source failed (primary / agency / study by default)

Usage:
    python3 build/linkcheck.py
    python3 build/linkcheck.py --timeout 20
    python3 build/linkcheck.py --json
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import pathlib
import sys
import urllib.error
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources" / "sources.yml"

UA = (
    "Mozilla/5.0 (compatible; how-to-genderfluid-linkcheck/1.0; "
    "+https://github.com/)"
)


def check(url: str, timeout: int) -> tuple[int | str, str]:
    """Return (status, final_url). HEAD first, GET on failure."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.geturl()
        except urllib.error.HTTPError as e:
            if method == "GET" or e.code not in (403, 405, 501):
                return e.code, url
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if method == "GET":
                return f"ERR {type(e).__name__}", url
    return "ERR", url


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    data = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    strict = set(
        data.get("policy", {}).get(
            "linkcheck_strict_kinds", ["primary", "agency", "study"]
        )
    )
    targets = [s for s in data.get("sources", []) if s.get("url")]
    no_url = [s for s in data.get("sources", []) if not s.get("url")]

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = {
            pool.submit(check, s["url"], args.timeout): s for s in targets
        }
        for fut in concurrent.futures.as_completed(futures):
            s = futures[fut]
            status, final = fut.result()
            ok = isinstance(status, int) and 200 <= status < 400
            results.append(
                {
                    "id": s["id"],
                    "kind": s.get("kind", "unknown"),
                    "url": s["url"],
                    "status": status,
                    "final_url": final,
                    "ok": ok,
                    "redirected": ok and final.rstrip("/") != s["url"].rstrip("/"),
                    "strict": s.get("kind") in strict,
                }
            )

    results.sort(key=lambda r: (r["ok"], r["id"]))

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        width = max(len(r["id"]) for r in results)
        for r in results:
            mark = "ok  " if r["ok"] else "FAIL"
            note = "  → redirected" if r["redirected"] else ""
            print(f"{mark} {r['id']:<{width}}  {r['status']}{note}")
            if r["redirected"]:
                print(f"       now: {r['final_url']}")
        for s in no_url:
            print(f"--   {s['id']:<{width}}  (no URL: {s.get('publisher','')})")

    failed = [r for r in results if not r["ok"]]
    redirected = [r for r in results if r["redirected"]]
    strict_failed = [r for r in failed if r["strict"]]

    print(
        f"\n{len(results)} checked, {len(failed)} failed, "
        f"{len(redirected)} redirected, {len(no_url)} without URLs"
    )
    if redirected:
        print("Redirects usually mean a page moved. Re-read it before updating the URL.")
    if strict_failed:
        print(f"\n{len(strict_failed)} primary/agency/study source(s) unreachable:")
        for r in strict_failed:
            print(f"  {r['id']}  {r['url']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
