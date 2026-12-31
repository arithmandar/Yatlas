"""Read files of an installed WoW client straight from its local CASC storage (read only).

Only what the data generator needs: find a file by FileDataID in the installed build of a product
and unpack it. Nothing outside the Python standard library is used.

    L = LocalClient(r'C:\\Games\\World of Warcraft', 'wow')
    L.version        # e.g. 12.1.7.71586, None when the product is not installed
    L.read(777832)   # bytes, None when the file is not (completely) on this computer

A client only downloads part of its files up front, so a missing file is normal; the caller gets it
from wago.tools instead.
"""
import bisect, glob, hashlib, os, re, struct, zlib


def blte(d):
    """Unpack a BLTE container; None when a block is encrypted or of an unknown type."""
    if d[:4] != b'BLTE': return None
    size = struct.unpack_from('>I', d, 4)[0]
    if size:
        parts, p = [], size
        for i in range(int.from_bytes(d[9:12], 'big')):
            n = struct.unpack_from('>I', d, 12 + i * 24)[0]
            parts.append(d[p:p + n]); p += n
    else:
        parts = [d[8:]]
    out = []
    for b in parts:
        if b[:1] == b'N': out.append(b[1:])
        elif b[:1] == b'Z': out.append(zlib.decompress(b[1:]))
        else: return None
    return b''.join(out)


class Storage:
    """The archives in <game>/Data/data, shared by every installed client."""
    def __init__(self, game):
        self.data = os.path.join(game, 'Data')
        newest = {}                                    # <bucket><version>.idx, the highest version is in use
        for fn in glob.glob(os.path.join(self.data, 'data', '*.idx')):
            n = os.path.basename(fn)[:-4]
            newest[n[:2]] = max(newest.get(n[:2], ('', '')), (n[2:], fn))
        self.index = {}
        for _, fn in newest.values():
            with open(fn, 'rb') as f: d = f.read()
            p = (8 + struct.unpack_from('<I', d, 0)[0] + 15) & ~15
            end = p + 8 + struct.unpack_from('<I', d, p)[0]
            for o in range(p + 8, end - 17, 18):       # 9 bytes key, 5 bytes archive + offset, 4 bytes size
                self.index.setdefault(d[o:o + 9], d[o + 9:o + 18])

    def has(self, ekey):
        return ekey[:9] in self.index

    def read(self, ekey):
        e = self.index.get(ekey[:9])
        if not e: return None
        at = int.from_bytes(e[:5], 'big'); size = struct.unpack_from('<I', e, 5)[0]
        with open(os.path.join(self.data, 'data', f'data.{at >> 30:03d}'), 'rb') as f:
            f.seek((at & 0x3fffffff) + 30)             # 30 bytes of header before the BLTE data
            return blte(f.read(size - 30))


class LocalClient:
    _storages = {}

    def __init__(self, game, product):
        self.version = None
        fn = os.path.join(game, '.build.info')
        if not os.path.exists(fn): return
        with open(fn, encoding='utf-8') as f: lines = f.read().splitlines()
        cols = [c.split('!')[0] for c in lines[0].split('|')]
        row = next((r for r in (dict(zip(cols, l.split('|'))) for l in lines[1:]) if r.get('Product') == product), None)
        if not row: return
        if game not in self._storages: self._storages[game] = Storage(game)
        self.store = self._storages[game]
        key = row['Build Key']
        with open(os.path.join(game, 'Data', 'config', key[:2], key[2:4], key), encoding='utf-8') as f:
            cfg = dict(re.findall(r'^(\S+) = (.*)$', f.read(), re.M))
        self._encoding(self.store.read(bytes.fromhex(cfg['encoding'].split()[1])))
        self._root(self.read_ckey(bytes.fromhex(cfg['root'].split()[0])))
        self.version = row['Version']

    def _encoding(self, d):
        """content key -> encoding keys"""
        self.enc = d
        self.page = struct.unpack_from('>H', d, 5)[0] * 1024
        n, spec = struct.unpack_from('>I', d, 9)[0], struct.unpack_from('>I', d, 18)[0]
        p = 22 + spec
        self.first = [d[p + i * 32:p + i * 32 + 16] for i in range(n)]
        self.pages = p + n * 32

    def _ekeys(self, ckey):
        i = bisect.bisect_right(self.first, ckey) - 1
        if i < 0: return []
        d, p = self.enc, self.pages + i * self.page
        end = p + self.page
        while p < end and d[p]:
            if d[p + 6:p + 22] == ckey:
                return [d[p + 22 + j * 16:p + 38 + j * 16] for j in range(d[p])]
            p += 22 + 16 * d[p]
        return []

    def _root(self, d):
        """FileDataID -> content key"""
        size, ver = struct.unpack_from('<II', d, 4)
        if size in (0x14, 0x18) and ver in (1, 2):
            p = size; total, named = struct.unpack_from('<II', d, 12)
        else:                                          # before 10.1.7: no header size and version
            p = 12; total, named = size, ver; ver = 0
        self.files = {}
        while p < len(d):
            if ver == 2:
                n, _, f1, f2, f3 = struct.unpack_from('<IIIIB', d, p); flags = f1 | f2 | f3 << 17; p += 17
            else:
                n, flags, _ = struct.unpack_from('<III', d, p); p += 12
            keys, fid = p + 4 * n, -1
            for j, delta in enumerate(struct.unpack_from(f'<{n}i', d, p)):
                fid += delta + 1
                self.files.setdefault(fid, d[keys + 16 * j:keys + 16 * j + 16])
            p = keys + 16 * n
            if total == named or not flags & 0x10000000: p += 8 * n     # name hashes

    def read_ckey(self, ckey):
        for e in self._ekeys(ckey):
            d = self.store.read(e) if self.store.has(e) else None
            if d is not None and hashlib.md5(d).digest() == ckey: return d      # the content key is its MD5
        return None

    def read(self, fdid):
        ckey = self.files.get(fdid)
        return self.read_ckey(ckey) if ckey else None