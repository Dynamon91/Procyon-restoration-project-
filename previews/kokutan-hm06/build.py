#!/usr/bin/env python3
"""Build a narrow optional Rock Smash access patch from exact Procyon v0.20."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import pack
from zlib import crc32

BASE_SHA = '4c32dc6dd86a82c46c9cc67a11d32543239235b87e95215af3d400d53b4deb27'
FREE = 0x1FFC000
NPC_TEXT = 0x3848EE
NPC_SCRIPT = 0x1D2B430
CAPELLA = 0x825
HM06 = 0x2AF
RESULT = 0x800D
H = lambda n: pack('<H', n)
P = lambda n: pack('<I', 0x08000000 + n)
CHARS = {chr(65+i):187+i for i in range(26)} | {chr(97+i):213+i for i in range(26)}
CHARS |= {str(i):161+i for i in range(10)}
CHARS |= {' ':0, "'":0xb4, '.':0xad, '?':0xac, ',':0xb8, '\n':0xfe, '\f':0xfb}

def build(src):
    if sha256(src).hexdigest() != BASE_SHA:
        raise ValueError('Input is not exact Procyon Restoration v0.20.')
    if src[NPC_SCRIPT:NPC_SCRIPT+4] != P(NPC_TEXT):
        raise ValueError('Unexpected traveler script pointer.')
    old_msg = src[NPC_TEXT:NPC_TEXT+8]
    if old_msg[:2] != b'\x0f\x00' or old_msg[6:] != b'\x09\x02':
        raise ValueError('Unexpected old traveler dialogue.')
    area = bytearray()

    def put(data):
        off = FREE+len(area)
        area.extend(data)
        return off

    def msg(t, mode=4):
        off = put(bytes(CHARS[c] for c in t)+b'\xff')
        return b'\x0f\x00' + P(off) + bytes([9,mode])

    # Ordinary in-game scripts: no badge, world, encounter or sprite changes.
    # Return to native dialogue if too early or the HM is already in the Bag.
    def branch(which, off):
        return bytes([6,which])+P(off)

    end = b'\x6c\x02'
    receive = put(b'\x1a\x00\x80'+H(HM06)+b'\x1a\x01\x80\x01\x00\x09\x00'+end)
    choice = msg("I used Rock Smash on the trail.\nIt works on the rocks here, too.\fWould you like my spare HM06?", 5)
    decline = msg("No problem. Come back if you need it.")
    script = put(
        b'\x2b'+H(CAPELLA)+branch(0,NPC_TEXT)
        + b'\x47'+H(HM06)+H(1)+b'\x21'+H(RESULT)+H(1)+branch(1,NPC_TEXT)
        + b'\x6a\x5a' + old_msg[:6]+b'\x09\x04'
        + choice+b'\x21'+H(RESULT)+H(1)+branch(1,receive)+decline+end
    )
    if src[FREE:FREE+len(area)] != b'\xff'*len(area):
        raise ValueError('The reserved data range is not empty.')
    return [(NPC_SCRIPT,P(script)),(FREE,bytes(area))]

def bps_number(n):
    v=bytearray()
    while n>=128:
        v.append(n&127)
        n=(n>>7)-1
    v.append(n|128)
    return bytes(v)

def export(src,hunks):
    target=bytearray(src)
    patch=bytearray(b'BPS1'+bps_number(len(src))+bps_number(len(src))+b'\x80')
    offset=0
    for start,data in hunks:
        if start>offset:
            patch+=bps_number((start-offset-1)*4)
        patch+=bps_number((len(data)-1)*4+1)+data
        target[start:start+len(data)]=data
        offset=start+len(data)
    if offset<len(src):
        patch+=bps_number((len(src)-offset-1)*4)
    patch+=pack('<II',crc32(src),crc32(target))
    patch+=pack('<I',crc32(patch))
    return patch,target

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path)
    p.add_argument('patch',type=Path)
    p.add_argument('--qa-rom',type=Path,help='Optional local ROM for testing; do not distribute.')
    a=p.parse_args()
    base=a.base.read_bytes()
    patch,target=export(base,build(base))
    with a.patch.open('xb') as f:f.write(patch)
    if a.qa_rom:
        with a.qa_rom.open('xb') as f:f.write(target)
    print('BPS:',sha256(patch).hexdigest())
    print('Target:',sha256(target).hexdigest())
