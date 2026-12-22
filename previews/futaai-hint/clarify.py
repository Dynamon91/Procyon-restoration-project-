"""One text-only candidate correction; no changes to encounters, items, or progression."""
import argparse
import hashlib
from pathlib import Path
import re
import struct
import zlib

BASE = "4c32dc6dd86a82c46c9cc67a11d32543239235b87e95215af3d400d53b4deb27"
OFFSET = 0x38A544
ORIGINAL = bytes.fromhex("c2e1e1b000d3e3e900d8e3e2b4e800dcd5ead900d9e2e3e9dbdcb800d8e300ede3e9acfbc7bfccc3bdc900d7d5e6e6ed00bcc3c100c7cfcdc2ccc9c9c7cdb800e7e300d7e3e1d9fed6d5d7df00e3e2d7d900ede3e9b4ead900dbe3e8e8d9e200e7e3e1d9adff")
TEXT = "You need two Big Mushrooms.\fWild Shretainer sometimes hold\nBig Mushrooms."

def varint(value):
    out = bytearray()
    while value >= 128:
        out.append(value & 127)
        value = (value >> 7) - 1
    out.append(value | 128)
    return bytes(out)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("charmap", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = args.rom.read_bytes()
    assert hashlib.sha256(base).hexdigest() == BASE
    assert base[OFFSET:OFFSET+len(ORIGINAL)] == ORIGINAL
    chars = {c: int(v, 16) for c, v in re.findall(r"^'([^'\n])'\s*=\s*([0-9A-F]{2})\s*(?:@.*)?$",args.charmap.read_text().split("@ Hiragana")[0],re.M)}
    chars.update({" ": 0, "\n": 0xFE, "\f": 0xFB})
    new = bytes(chars[c] for c in TEXT) + b"\xFF"
    assert len(new) <= len(ORIGINAL)
    target = base[:OFFSET] + new + base[OFFSET + len(new):]
    patch = b"BPS1" + varint(len(base)) + varint(len(target)) + varint(0)
    patch += varint((OFFSET-1)*4) + varint((len(new)-1)*4+1) + new
    patch += varint((len(base)-OFFSET-len(new)-1)*4)
    patch += struct.pack("<II", zlib.crc32(base),zlib.crc32(target))
    patch += struct.pack("<I",zlib.crc32(patch))
    with args.output.open("xb") as f:
        f.write(patch)
    print("ROM SHA-256:",hashlib.sha256(target).hexdigest(),"; changed bytes:",sum(x!=y for x,y in zip(base,target)))

if __name__ == "__main__":
    main()
