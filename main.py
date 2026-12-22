#!/usr/bin/env python3
"""Entry for the make.fun competition "Corgi Astronaut Slurping Ramen
in Zero Gravity".

The picture shows a cheerful corgi in a tiny orange-and-white astronaut
suit, floating beside a huge round station window over Earth, slurping
instant ramen while the escaped noodles ring the floating cup like
Saturn's rings, a shrimp and half an egg drift past, and one green onion
ring lands on the corgi's nose.

Running this program validates the bundled picture and writes it to
/output/entry.png, the path the competition gate reads. The gate wants
a whole PNG or JPEG of at most 1024x1024 pixels and 1 MiB, so the
program parses the JPEG header itself, checks both caps, and verifies
the written copy byte for byte before it reports success.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "corgi.jpg")
# The grader reads /output/entry.png; ENTRY_OUTPUT only exists so the
# program can be smoke-tested on a machine without a writable /output.
OUTPUT = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def jpeg_size(data):
    """Return (width, height) parsed from a JPEG byte string."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("corgi.jpg does not start with a JPEG signature")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("corgi.jpg is truncated: no end-of-image marker")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start-of-frame markers
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        segment = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + segment
    raise ValueError("no start-of-frame marker found in corgi.jpg")


def main():
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"corgi.jpg is {len(data)} bytes, over the 1 MiB cap")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"corgi.jpg is {width}x{height}, over 1024x1024")
    parent = os.path.dirname(OUTPUT)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    with open(OUTPUT, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise SystemExit("the written entry does not match corgi.jpg")
    print(f"wrote {OUTPUT}: {width}x{height} JPEG, {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
