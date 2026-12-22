"""Re-create the exact v0.20 game from a locally supplied Raizen ROM or patch."""
import argparse
import hashlib
from pathlib import Path
from mapdata import unpack

ROOT = Path(__file__).resolve().parents[1]
FIRERED_SHA1 = "41cb23d8dccc8ebd7c649cd8fbb58eeace6e2fdc"
RAIZEN_SHA1 = "c2d5197fd798acac68d221091cb53aa90955ad3c"
TARGET_SHA256 = "4c32dc6dd86a82c46c9cc67a11d32543239235b87e95215af3d400d53b4deb27"
PATCH_SHA256 = "476b0408d882631fb1c353eae51b29efab9cdebce13b7229c2042efa6b7eb842"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="exact Raizen English ROM, or clean FireRed Rev0 with --raizen")
    parser.add_argument("output", type=Path, help="new .gba path; refuses to overwrite an existing one")
    parser.add_argument("--raizen", type=Path, help="original Raizen English BPS; only with FireRed Rev0")
    args = parser.parse_args()
    base = args.base.read_bytes()
    if args.raizen:
        if hashlib.sha1(base).hexdigest() != FIRERED_SHA1:
            parser.error("--raizen requires byte-exact FireRed English Rev0")
        base = unpack(args.raizen.read_bytes(), base)
    if hashlib.sha1(base).hexdigest() != RAIZEN_SHA1:
        parser.error("base must be exact Raizen English, not the Japanese beta or a previous release")
    patch = (ROOT / "release" / "Procyon-v0.20.bps").read_bytes()
    if hashlib.sha256(patch).hexdigest() != PATCH_SHA256:
        parser.error("saved v0.20 patch failed verification")
    result = unpack(patch, base)
    if hashlib.sha256(result).hexdigest() != TARGET_SHA256:
        parser.error("rebuilt v0.20 game failed verification")
    with args.output.open("xb") as file:
        file.write(result)
    print(f"{TARGET_SHA256}  {args.output}")

if __name__ == "__main__":
    main()
