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
SAVE = ROOT / "campaign" / "fresh-v020-main-rokusho-finale-cleared.sav"
SAVE_HASH = "0485ef55a92cdd559e8112b4704c01d51e960f03f0a219ae964ad467ce14c8b3"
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
           {"expect": [5,7,47,4]}, {"tap": "U", "wait": 5},
           {"tap": "A", "wait": 170}, {"run": 600},
           {"tap": "A", "wait": 170}, {"run": 600},
           {"tap": "A", "wait": 170}, {"run": 600}]
    names = ("SAVE", "SAVERAM", "FROM")
    en = {k:v for k,v in os.environ.items() if k not in names}
    en.update(ROM=str(args.rom.resolve()), MGBACORE=str(args.core.resolve()),
              LOADRAM=str(SAVE), AUTO=json.dumps(seq), LAST=str(args.screenshot.resolve()))
    subprocess.run([sys.executable, str(ROOT / "tools" / "em_campaign.py")], env=en, check=True)
    if hashlib.sha256(SAVE.read_bytes()).hexdigest() != SAVE_HASH:
        raise RuntimeError("archive save unexpectedly changed")
if __name__ == "__main__":
    main()
