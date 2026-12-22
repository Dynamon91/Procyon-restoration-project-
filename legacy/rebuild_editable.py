"""Rebuild v0.5/v0.6 from the editable sources and compare the old release."""
import hashlib
import pathlib
import subprocess
import sys
import zlib
from mapdata import unpack

def check(path, expected):
    data = pathlib.Path(path).read_bytes()
    actual = hashlib.sha1(data).hexdigest()
    if actual != expected:
        raise ValueError(f"{path}: expected {expected}, got {actual}")
    print(f"{path}: {actual}, CRC32 {zlib.crc32(data):08X}", flush=True)
    return data

if __name__ == "__main__":
    env = pathlib.Path
    base = check("verified.gba", "c2d5197fd798acac68d221091cb53aa90955ad3c")
    patch = env("Procyon-Rokusho-Isle-v0.4.bps").read_bytes()
    env("v04.gba").write_bytes(unpack(patch, base))
    check("v04.gba", "2583993ecb67255df6aecb19763d7fd16d149bb6")
    subprocess.run([sys.executable, "build_victory.py"], check=True)
    check("Procyon-Victory-v05.gba", "799976a749adee9993b7dbd94712aa28e54dc0c2")
    subprocess.run([sys.executable, "build_survey.py"], check=True)
    editable = check("Procyon-Victory-Survey-v06.gba", "fe1afcfcf4f4153c4c4ba0b9329f71e6e11b3293")
    deployed = check("verified-v06-bps.gba", "fe1afcfcf4f4153c4c4ba0b9329f71e6e11b3293")
    if editable != deployed:
        raise ValueError("Editable output differs from re-applied release")
    print("Editable output equals the re-applied v0.6 release byte for byte")
