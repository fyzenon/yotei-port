"""Unwrap a decrypted PS5 SELF (fake-signed / dumped) into a plain ELF.

SELF layout (same rules as AstroHybrid's SelfUnwrapper.cs): records at 0x40, 0x20 bytes each
(flags, file offset, size, size); bit 0x800 marks a segment record, flags >> 20 is the ELF program
header index. The inner ELF header + program headers follow the record table.
"""
import math, struct, sys
from collections import Counter

def entropy(b):
    n = len(b)
    return -sum(c / n * math.log2(c / n) for c in Counter(b).values()) if n else 0.0

def unwrap(data):
    assert struct.unpack_from('<I', data, 0)[0] == 0x1D3D154F, 'not a PS5 SELF'
    records, off = [], 0x40
    while off + 0x20 <= 0x400:
        flags, seg, size, size2 = struct.unpack_from('<qqqq', data, off)
        if size == 0 or size != size2 or seg < 0x350 or seg % 0x10 or seg + size > len(data):
            break
        records.append((flags, seg, size)); off += 0x20
    inner = data.find(b'\x7fELF')
    phoff, = struct.unpack_from('<Q', data, inner + 0x20)
    phnum, = struct.unpack_from('<H', data, inner + 0x38)
    phdrs = [struct.unpack_from('<IIQQQQQQ', data, inner + phoff + i * 56) for i in range(phnum)]
    end = max(p[2] + p[5] for p in phdrs)  # offset + filesz
    out = bytearray(end)
    head = inner + phoff + phnum * 56
    out[0:head - inner] = data[inner:head]
    placed = set()
    for flags, seg, size in records:
        idx = flags >> 20
        if not flags & 0x800 or idx >= phnum or idx in placed or phdrs[idx][5] != size:
            continue
        chunk = data[seg:seg + size]
        if size >= 0x10000 and entropy(chunk[:0x10000]) > 7.5:
            sys.exit(f'segment {idx} looks encrypted (entropy > 7.5): dump is not decrypted')
        o = phdrs[idx][2]
        out[o:o + size] = chunk; placed.add(idx)
    missing = [i for i, p in enumerate(phdrs) if p[0] == 1 and p[5] and i not in placed]
    if missing:
        sys.exit(f'PT_LOAD segments with no record: {missing}')
    return bytes(out), phdrs, placed

if __name__ == '__main__':
    out, phdrs, placed = unwrap(open(sys.argv[1], 'rb').read())
    open(sys.argv[2], 'wb').write(out)
    for i, p in enumerate(phdrs):
        print(f'{i:2} type=0x{p[0]:08x} flags={p[1]} off=0x{p[2]:x} vaddr=0x{p[3]:x} filesz=0x{p[5]:x} memsz=0x{p[6]:x}{"  placed" if i in placed else ""}')
    print('wrote', sys.argv[2], len(out), 'bytes')
