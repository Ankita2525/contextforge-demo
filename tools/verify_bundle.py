#!/usr/bin/env python3
"""Verify a static-site directory byte-for-byte against the approved BUNDLE.json (stdlib only).

    python3 verify_bundle.py <site-dir> <BUNDLE.json>

Exit 0 only if the directory contains EXACTLY the listed files with the listed sizes and SHA-256
digests, and nothing else (no extra file, no missing file, no change). Run it before every deploy
so that what is published is exactly what was reviewed and approved.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def verify(site: Path, bundle: dict) -> list[str]:  # type: ignore[type-arg]
    problems: list[str] = []
    if site.is_symlink() or not site.is_dir():
        return ["site must be a real directory"]
    if bundle.get("bundle_schema") != "contextforge.publication.bundle/1":
        return ["unsupported bundle schema"]
    files = bundle.get("files")
    if not isinstance(files, list) or not files:
        return ["manifest must list at least one file"]
    listed = {f["path"]: f for f in files}
    if len(listed) != len(files) or bundle.get("file_count") != len(files):
        problems.append("duplicate paths or incorrect file count")
    if bundle.get("total_bytes") != sum(f["bytes"] for f in files):
        problems.append("incorrect total byte count")
    present = {}
    for p in site.rglob("*"):
        rel = p.relative_to(site).as_posix()
        if p.is_symlink():
            problems.append(f"symbolic link: {rel}")
        elif p.is_file():
            present[rel] = p
        elif not p.is_dir():
            problems.append(f"not a regular file: {rel}")
    for extra in sorted(set(present) - set(listed)):
        problems.append(f"unlisted file: {extra}")
    for rel, f in sorted(listed.items()):
        p = present.get(rel)
        if p is None:
            problems.append(f"missing file: {rel}")
            continue
        data = p.read_bytes()
        if len(data) != f["bytes"]:
            problems.append(f"wrong size: {rel}")
        elif hashlib.sha256(data).hexdigest() != f["sha256"]:
            problems.append(f"hash mismatch: {rel}")
    if bundle.get("hygiene_problems") != []:
        problems.append("the bundle was recorded with hygiene problems")
    return problems


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    problems = verify(Path(argv[1]), json.loads(Path(argv[2]).read_text()))
    for p in problems:
        print(f"FAIL {p}")
    print("OK: the directory matches the approved bundle" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
