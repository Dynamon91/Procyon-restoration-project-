"""Cold-boot ordinary Continue on the preserved, unmodified v0.20 checkpoint."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from build import TARGET_SHA256

ROOT = Path(__file__).resolve().parents[1]
SAVE = ROOT / "campaign" / "fresh-v020-main-rokusho-frost-cleared.sav"
SAVE_HASH = "7426fb576b6b8bbd1bb0014382b88d06c8c0e4af6bfddac7fefc77b37f98fdd3"
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", type=Path)
    ap.add_argument("core", type=Path, help="compatible Linux mGBA libretro core")
    ap.add_argument("screenshot", type=Path)
    args = ap.parse_args()
    for path, digest in [(args.rom, TARGET_SHA256), (SAVE, SAVE_HASH)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            ap.error(f"unexpected SHA-256 for {path.name}")
    seq = [{"run": 64}, {"key": "A", "repeat": 16, "wait": 22}, {"run": 220},
           {"expect": [13,11,47,0]}, {"tap": "S", "wait": 90},
           {"tap": "R", "wait": 90}, {"tap": "A", "wait": 170}]
    names = ("SAVE", "SAVERAM", "FROM")
    en = {k:v for k,v in os.environ.items() if k not in names}
    en.update(ROM=str(args.rom.resolve()), MGBACORE=str(args.core.resolve()),
              LOADRAM=str(SAVE), AUTO=json.dumps(seq), LAST=str(args.screenshot.resolve()))
    subprocess.run([sys.executable, str(ROOT / "tools" / "em_campaign.py")], env=en, check=True)
    if hashlib.sha256(SAVE.read_bytes()).hexdigest() != SAVE_HASH:
        raise RuntimeError("archive save unexpectedly changed")
if __name__ == "__main__":
    main()
