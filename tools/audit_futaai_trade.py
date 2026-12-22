#!/usr/bin/env python3
"""Read-only check of the named but unfinished Futaai trade species."""
import argparse
import hashlib
from pathlib import Path
import struct

JP_SHA1 = '9245bb00cdea9b963910a3e1d4b9ae1a98c53921'
STATS = 0x21118C
NAMES = 0x1060BA0
TRADES = 0x22D2F8
ASSETS = (0x1F4690, 0x1F5B30, 0x1F68F0)

def u16(data, at):
    return struct.unpack_from('<H', data, at)[0]

def asset_pointers(data, slot):
    return tuple(struct.unpack_from('<I', data, table + 8 * slot)[0]
                 for table in ASSETS)

def name_slot(data, slot):
    start = NAMES + slot * 8
    return data[start:start + 8].split(b'\xff', 1)[0]

def species_stats(data, slot):
    start = STATS + slot * 28
    return data[start:start + 28]

def check(rom):
    if hashlib.sha1(rom).hexdigest() != JP_SHA1:
        raise ValueError('Use the exact original April 2018 Japanese Procyon ROM.')
    row = TRADES + 60
    assert u16(rom, row + 56) == 210  # Requested: メアドア
    assert u16(rom, row + 12) == 164  # Offered: シュンプー
    assert name_slot(rom, 210) == bytes.fromhex('72 51 95 51')
    assert name_slot(rom, 164) == bytes.fromhex('5c 85 7e 9d ae')
    empty = (165, 211)
    missing = (164, 210)
    assert all(not name_slot(rom, slot) for slot in empty)
    assert all(species_stats(rom, slot) == bytes(28) for slot in empty + missing)
    fallback = asset_pointers(rom, empty[0])
    assert all(asset_pointers(rom, slot) == fallback for slot in empty + missing)
    # A positive control distinguishes shared fallback records from native art.
    assert species_stats(rom, 219) != bytes(28)
    assert all(x != y for x, y in zip(asset_pointers(rom, 219), fallback))
    print('Japanese Futaai trade: Meadoa (210) -> Shunpu (164)')
    print('Both named slots have blank stats and the same front/back/palette pointers as unnamed slots 165 and 211.')
    print('Native Rubball slot 219 is populated and does not use any of those pointers.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    try:
        check(parser.parse_args().rom.read_bytes())
    except (OSError, ValueError, AssertionError) as error:
        parser.exit(1, f'Audit failed: {error}\n')
