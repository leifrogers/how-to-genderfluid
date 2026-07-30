#!/usr/bin/env python3
"""
impose.py — saddle-stitch booklet imposition.

Takes the reading PDF (half-letter, sequential pages) and reorders it 2-up
onto landscape letter so that printing duplex, folding the stack once, and
stapling the spine produces a correctly ordered zine.

Page order for a saddle-stitched signature of N pages (N divisible by 4),
zero-indexed, sheet i of N/4:

    front of sheet i:  [ N-1-2i , 2i     ]   (left, right)
    back  of sheet i:  [ 2i+1   , N-2-2i ]

Blank pages are appended to reach a multiple of 4. Where they land is not
arbitrary — with this scheme they fall at the back of the booklet, which is
where you want them.

Usage:
    python3 build/impose.py dist/zine-reading.pdf dist/zine-booklet.pdf
    python3 build/impose.py --check dist/zine-reading.pdf     # report only

Printing:
    Duplex, flip on SHORT edge, scale 100% / actual size. If your pages come
    out upside down relative to each other, you flipped on the long edge.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from pypdf import PageObject, PdfReader, PdfWriter, Transformation

HALF_LETTER = (396.0, 612.0)   # 5.5in x 8.5in, in points
LANDSCAPE_LETTER = (792.0, 612.0)  # 11in x 8.5in


def booklet_order(n_pages: int) -> list[tuple[int | None, int | None]]:
    """Return a list of (left, right) index pairs, one per printed side."""
    padded = n_pages + (-n_pages % 4)
    sides: list[tuple[int | None, int | None]] = []
    for i in range(padded // 4):
        sides.append((padded - 1 - 2 * i, 2 * i))      # front of sheet i
        sides.append((2 * i + 1, padded - 2 - 2 * i))  # back of sheet i
    # Mark padded slots as blank
    return [
        (None if l >= n_pages else l, None if r >= n_pages else r)
        for l, r in sides
    ]


def impose(src: pathlib.Path, dst: pathlib.Path) -> tuple[int, int, int]:
    reader = PdfReader(str(src))
    n = len(reader.pages)

    first = reader.pages[0]
    w = float(first.mediabox.width)
    h = float(first.mediabox.height)
    if abs(w - HALF_LETTER[0]) > 2 or abs(h - HALF_LETTER[1]) > 2:
        print(
            f"warning: source pages are {w:.0f}x{h:.0f}pt, expected "
            f"{HALF_LETTER[0]:.0f}x{HALF_LETTER[1]:.0f}pt (half-letter). "
            "Imposing anyway without scaling; check the result.",
            file=sys.stderr,
        )

    writer = PdfWriter()
    order = booklet_order(n)
    blanks = sum(1 for pair in order for slot in pair if slot is None)

    for left, right in order:
        sheet = PageObject.create_blank_page(
            width=LANDSCAPE_LETTER[0], height=LANDSCAPE_LETTER[1]
        )
        if left is not None:
            sheet.merge_transformed_page(
                reader.pages[left], Transformation().translate(tx=0, ty=0)
            )
        if right is not None:
            sheet.merge_transformed_page(
                reader.pages[right], Transformation().translate(tx=w, ty=0)
            )
        writer.add_page(sheet)

    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "wb") as fh:
        writer.write(fh)
    return n, len(order), blanks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=pathlib.Path)
    ap.add_argument("dst", type=pathlib.Path, nargs="?")
    ap.add_argument("--check", action="store_true", help="report page maths only")
    args = ap.parse_args()

    n = len(PdfReader(str(args.src)).pages)
    padded = n + (-n % 4)

    if args.check:
        print(f"content pages : {n}")
        print(f"padded to     : {padded}  ({padded - n} blank)")
        print(f"sheets of paper: {padded // 4}  (printed both sides)")
        if padded != n:
            print(
                f"\nTo lose the {padded - n} blank page(s), cut or add roughly "
                f"{(padded - n)} half-letter page(s) of copy."
            )
        return 0

    if not args.dst:
        ap.error("dst required unless --check")

    n, sides, blanks = impose(args.src, args.dst)
    print(f"  {args.dst}")
    print(f"  {n} content pages → {sides} printed sides "
          f"({sides // 2} sheets, {blanks} blank)")
    print("\n  Print duplex, flip on SHORT edge, scale 100%. Fold once, staple spine.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
