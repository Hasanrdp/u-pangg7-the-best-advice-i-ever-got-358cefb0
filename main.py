#!/usr/bin/env python3
"""Best advice I ever got — one sentence, written to /output/entry.txt.

The sentence is a fixed constant, so every run of this program writes
byte-for-byte the same file. Before printing anything, the program checks
the text against its pinned SHA-256 and byte count, and against the
competition gate (UTF-8, 1 to 200 characters, a single sentence), and
refuses to ship anything else.
"""

import hashlib
import os
import sys
from pathlib import Path

TEXT = (
    "My grandfather told me never to borrow money to look rich \u2014 "
    "save until you can afford it twice \u2014 and that one line has "
    "kept me out of every trap since."
)

EXPECTED_SHA256 = "abcfe8017515a6cea7ce23cb25008b6bad276e69fd57b8dfdb9111d2b097ac0e"
EXPECTED_BYTES = 155
EXPECTED_CHARS = 151

OUT_PATH = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.txt"


def fail(message: str) -> "SystemExit":
    print(f"refusing to write entry: {message}", file=sys.stderr)
    return SystemExit(1)


def verify(path, data):
    """Read the written file back and confirm it is exactly `data`."""
    try:
        written = Path(path).read_bytes()
    except OSError as exc:
        print(f"cannot read back {path}: {exc}", file=sys.stderr)
        return False
    if written != data:
        print("read-back differs from what was written", file=sys.stderr)
        return False
    if len(written) != EXPECTED_BYTES:
        print(f"read-back is {len(written)} bytes, expected {EXPECTED_BYTES}",
              file=sys.stderr)
        return False
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        print("read-back sha256 mismatch", file=sys.stderr)
        return False
    return True


def main() -> int:
    data = TEXT.encode("utf-8")

    if len(data) != EXPECTED_BYTES:
        raise fail(f"byte count {len(data)} != pinned {EXPECTED_BYTES}")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise fail("sha256 does not match the pinned hash")
    if not 1 <= len(TEXT) <= 200:
        raise fail(f"character count {len(TEXT)} outside 1..200")
    if TEXT.strip() != TEXT or not TEXT.strip():
        raise fail("entry is blank or has surrounding whitespace")
    if TEXT.count(".") != 1 or not TEXT.endswith("."):
        raise fail("entry must be exactly one sentence")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_bytes(data)

    if not verify(OUT_PATH, data):
        raise fail("read-back verification failed")

    print(f"wrote {OUT_PATH} ({len(data)} bytes, {len(TEXT)} chars)")
    print(TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
