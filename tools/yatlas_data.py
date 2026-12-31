#!/usr/bin/env python3
"""Generate the Yatlas data files for one or more WoW client flavours.

    python3 yatlas_data.py                 # every flavour in flavors.py
    python3 yatlas_data.py Mists TBC       # only these

Writes ../Data/<Flavour>/mapdb.lua and ../Data/<Flavour>/mapdb2.lua.

Inputs
  * DB2 exports from wago.tools for the flavour's build (downloaded into tools/.cache/<build>/)
  * WDT files of the shown maps (MAID chunk = minimap tile FileDataIDs)
  * root ADT files (terrain) of the maps in `area_towns`: the AreaTable ID of every 33 yard square, for
    the towns without AreaPOI (Yatlas_cities) and the other place names (Yatlas_places)
    WDT and ADT files are read from the installed game (casc.py, folder in the environment variable
    YATLAS_WOW) when it has the same build as flavors.py; missing ones come from wago.tools
  * the original Yatlas data (git show bf9badf:mapdb2.lua) for the hand picked town list
  * tools/data/areatrigger_teleport_*.csv  which AreaTrigger enters which instance (server data)
  * tools/data/map_corpse_*.csv            Map.db2 Corpse_0/1 (instance entrance) of old clients
"""
import math, csv, hashlib, json, os, re, struct, subprocess, sys, time
from casc import LocalClient
from flavors import FLAVORS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(HERE, '.cache')
DATE = 'Dec. 31, 2026'
GAME = os.environ.get('YATLAS_WOW', r'C:\Games\World of Warcraft')
OLD_COMMIT = 'bf9badf'   # last commit with the original (pre-5.5.4) Yatlas data


# ---------------------------------------------------------------- helpers
def get(url, fn=None):
    a = ['curl', '-sfL', '-A', 'Mozilla/5.0', url] + (['-o', fn] if fn else [])
    r = subprocess.run(a, capture_output=True)
    if r.returncode:
        raise RuntimeError(f'download failed: {url}')
    return r.stdout


def luastr(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def num(v):
    s = f'{float(v):.6f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def is_retired_name(name):
    """Rows Blizzard left in the client data but renamed to "zzOLD..." / "zzOld - ..."."""
    return name.lower().startswith('zzold')


def old_source(name):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{OLD_COMMIT}:{name}'],
                          capture_output=True, check=True).stdout.decode('utf-8-sig')


def old_towns():
    src = old_source('mapdb2.lua')
    a = src.index('Yatlas_towns2')
    return src[a:src.index('\n}\n', a) + 3]


class Build:
    def __init__(self, build, product=None, log=sys.stdout):
        self.build = build
        self.roots = {}              # [Directory] = {(column, row): FileDataID of the root ADT}, see wdt_tiles
        self.read = [0, 0]           # files read from the installed game / downloaded
        self.local = LocalClient(GAME, product) if product else None
        if self.local and self.local.version != build:
            print(f'  installed {product}: {self.local.version}, not {build}; files come from wago.tools', file=log)
            self.local = None
        self.dir = os.path.join(CACHE, build)
        os.makedirs(os.path.join(self.dir, 'wdt'), exist_ok=True)

    def table(self, name):
        fn = os.path.join(self.dir, f'{name}.csv')
        if not os.path.exists(fn) or os.path.getsize(fn) < 64:
            get(f'https://wago.tools/db2/{name}/csv?build={self.build}', fn)
        with open(fn, encoding='utf-8') as f:
            head = f.read(64)
        if head.startswith('{'):
            raise RuntimeError(f'{name} not available for {self.build}')
        return list(csv.DictReader(open(fn, encoding='utf-8')))

    def file(self, fdid):
        """A file of this build: from the installed game, else from wago.tools (one at a time, it limits the rate)."""
        d = self.local.read(fdid) if self.local else None
        if d is not None:
            self.read[0] += 1
            return d
        for wait in (0.5, 5, 20):
            try:
                d = get(f'https://wago.tools/api/casc/{fdid}?version={self.build}&download')
                time.sleep(0.5)
                self.read[1] += 1
                return d
            except RuntimeError:
                time.sleep(wait)
        raise RuntimeError(f'file {fdid} not available for {self.build}')

    def area_ids(self, fdid):
        """The AreaTable IDs (256 uint32) of the MCNK chunks of a root ADT, 16 rows of 16.

        Kept in .cache/adt by content key: clients share many files, and a stopped download can go on."""
        ckey = self.local.files.get(fdid) if self.local else None
        fn = os.path.join(CACHE, 'adt', ckey.hex() + '.bin') if ckey else None
        if fn and os.path.exists(fn):
            with open(fn, 'rb') as f: return f.read()
        d = self.file(fdid); ids = [0] * 256; p = 0
        if ckey and hashlib.md5(d).digest() != ckey:
            raise RuntimeError(f'file {fdid}: not the version of {self.build}')
        while p + 8 <= len(d):
            size = struct.unpack_from('<I', d, p + 4)[0]
            if d[p:p + 4] == b'KNCM':
                ix, iy = struct.unpack_from('<II', d, p + 12)
                ids[iy * 16 + ix] = struct.unpack_from('<I', d, p + 8 + 0x34)[0]
            p += 8 + size
        out = struct.pack('<256I', *ids)
        if fn:
            os.makedirs(os.path.dirname(fn), exist_ok=True)
            with open(fn + '.tmp', 'wb') as f: f.write(out)
            os.replace(fn + '.tmp', fn)
        return out

    def area_squares(self, directory):
        """{AreaTable ID: [(worldY, worldX)]}: the squares (33 yards) of ground of every area of a map.

        Every root ADT (533 yards) has 16 x 16 MCNK chunks with the AreaTable ID at 0x34 of the header.
        Only those IDs are kept in the cache."""
        fn = os.path.join(self.dir, 'areas', f'{directory}.bin')
        if not os.path.exists(fn):
            os.makedirs(os.path.dirname(fn), exist_ok=True)
            out = []
            for (col, row), fdid in sorted(self.roots[directory].items()):
                out.append(struct.pack('<2H', col, row) + self.area_ids(fdid))
            with open(fn + '.tmp', 'wb') as f: f.write(b''.join(out))
            os.replace(fn + '.tmp', fn)
        with open(fn, 'rb') as f: d = f.read()
        squares = {}
        for p in range(0, len(d), 1028):
            col, row, *ids = struct.unpack_from('<2H256I', d, p)
            for i, a in enumerate(ids):
                if a: squares.setdefault(a, []).append(((32 - col - (i % 16 + .5) / 16) * 1600 / 3,
                                                        (32 - row - (i // 16 + .5) / 16) * 1600 / 3))
        return squares

    def area_centers(self, directory):
        """{AreaTable ID: (worldY, worldX, squares)}: the middle of the ground of every area of a map."""
        out = {}
        for a, l in self.area_squares(directory).items():
            y, x = (sum(q[i] for q in l) / len(l) for i in (0, 1))
            if min(math.hypot(q[0] - y, q[1] - x) for q in l) > 1600 / 48:      # bent area: stay on its ground
                y, x = min(l, key=lambda q: math.hypot(q[0] - y, q[1] - x))
            out[a] = (y, x, len(l))
        return out

    def wdt_tiles(self, mapid, directory, fdid=None):
        fn = os.path.join(self.dir, 'wdt', f'{directory}.wdt')
        if not os.path.exists(fn):
            if not fdid:
                path = f'world/maps/{directory.lower()}/{directory.lower()}.wdt'
                j = json.loads(get(f'https://wago.tools/api/files?search={path}') or b'{}')
                fd = [k for k, v in j.items() if v == path]
                if not fd:
                    raise RuntimeError(f'no WDT for {mapid} {directory}')
                fdid = int(fd[0])
            d = self.file(fdid)
            with open(fn, 'wb') as f: f.write(d)
            open(fn + '.fdid', 'w').write(str(fdid))
        fdid = int(open(fn + '.fdid').read()) if os.path.exists(fn + '.fdid') else fdid
        b = open(fn, 'rb').read(); p = 0; tiles = {}
        roots = self.roots[directory] = {}
        while p + 8 <= len(b):
            tag = b[p:p + 4][::-1].decode('latin1'); sz = struct.unpack('<I', b[p + 4:p + 8])[0]
            data = b[p + 8:p + 8 + sz]
            if tag == 'MAID':
                for i in range(min(4096, sz // 32)):
                    e = struct.unpack('<8I', data[i * 32:i * 32 + 32])
                    if e[0]: roots[(i % 64, i // 64)] = e[0]
                    if e[7]:
                        tiles[(i % 64, i // 64)] = e[7]   # minimap texture FileDataID
            p += 8 + sz
        return fdid, tiles


def bounds(a):
    """WorldMapArea style {LocLeft, LocRight, LocTop, LocBottom} for the full 0..1 UiMap."""
    u0, u1, U0, U1 = (float(a[k]) for k in ('UiMin_0', 'UiMin_1', 'UiMax_0', 'UiMax_1'))
    x0, y0, x1, y1 = (float(a[k]) for k in ('Region_0', 'Region_1', 'Region_3', 'Region_4'))
    # UI x grows towards -worldY, UI y grows towards -worldX
    sy = (y1 - y0) / (U0 - u0); sx = (x1 - x0) / (U1 - u1)
    left = y1 + u0 * sy; right = left - sy
    top = x1 + u1 * sx; bottom = top - sx
    return left, right, top, bottom


def continent_layers(UiMap, UiA, mapids, skip, crops):
    """[(uiMapID, [(MapID, (col0, row0, col1, row1), (x0, y0, x1, y1)), ...])] of the world map continents.

    Only maps whose own assignment (OrderIndex 0) fills the whole map: Khaz Algar shows its surface and its
    underground as two parts of one painting and has no such assignment."""
    out = []
    for uid in sorted(UiMap):
        if int(UiMap[uid]['Type']) != 2 or int(UiMap[uid]['System']) != 0: continue
        layers = []
        for a in sorted((a for a in UiA if int(a['UiMapID']) == uid), key=lambda a: int(a['OrderIndex'])):
            mid = int(a['MapID'])
            ui = tuple(float(a[k]) for k in ('UiMin_0', 'UiMin_1', 'UiMax_0', 'UiMax_1'))
            if not layers and (ui != (0, 0, 1, 1) or mid not in mapids): break
            if int(a['AreaID']) or int(a['WMOGroupID']) or int(a['WMODoodadPlacementID']): continue
            if mid not in mapids or mid in skip.get(uid, ()) or mid in [l[0] for l in layers]: continue
            x0, y0, x1, y1 = (float(a[k]) for k in ('Region_0', 'Region_1', 'Region_3', 'Region_4'))
            rect = tuple(32 - v * 3 / 1600 for v in (y1, x1, y0, x0))
            crop = crops.get(uid, {}).get(mid)
            if crop:                               # keep only these tiles, at the same place on the map
                ui = tuple(ui[i % 2] + (crop[i] - rect[i % 2]) * (ui[i % 2 + 2] - ui[i % 2]) / (rect[i % 2 + 2] - rect[i % 2])
                           for i in range(4))
                rect = crop
            layers.append((mid, rect, ui))
        if layers: out.append((uid, layers))
    return out


# ---------------------------------------------------------------- towns (hand picked list of the original Yatlas)
TOWN_CONTINENT = {'Azeroth': 0, 'Kalimdor': 1, 'Expansion01': 530, 'Northrend': 571, 'HawaiiMainLand': 870}
# old name -> AreaTable ID, used only when the old name has no exact match in the flavour
TOWN_RENAMED = {
    'Magram Village': 4797,             # now "Magram Territory" (Desolace)
    'Sandsorrow Warch': 979,            # typo, "Sandsorrow Watch" (Tanaris)
    'Dalaran': 279,                     # "Dalaran Crater" (city left for Northrend)
    'Stromgarde': 324,                  # "Stromgarde Keep"
    'Azurlode Mine': 288,               # typo, "Azurelode Mine"
    'Ruins of Andorhal': 193,           # "Andorhal"
}
# name -> (worldY, worldX), corrections of wrong positions in the old list
TOWN_MOVED = {
    'Hearthglen': (-1516, 2877),        # the old list has worldY 1516 (missing minus sign)
    'Dreadmaul Hold': (-2729, -10931),  # the old list has worldX -108524; position of AreaPOI 2561 (MoP / Retail)
}


TOWN_OFF = 120              # yards; a town further than this from its own ground is moved there

def towns_block(Area, mapids, log, cities=(), renamed={}, past={}, gone=(), ground={}):
    """(Lua code, {AreaTable IDs in it}); cities = [(MapID, worldY, worldX, AreaTable ID)] already in Yatlas_cities;
    gone = names that no longer exist in this client; ground = {MapID: (Build.area_squares, Build.area_centers)}"""
    def norm(x): return re.sub(r'[^a-z0-9]', '', x.lower())
    idx = {}
    for r in Area.values():
        idx.setdefault((int(r['ContinentID']), norm(r['AreaName_lang'])), []).append(r)

    def parents(r):
        out = set()
        while r is not None:
            out.add(norm(r['AreaName_lang'])); r = Area.get(int(r['ParentAreaID']))
        return out

    out, cur, zone, missing, keep, dup, used = [], None, None, [], True, [], set()
    away, noground = [], []
    for line in old_towns().split('\n'):
        m = re.match(r'\t\["(\w+)"\] = \{', line)
        if m:
            cur = m.group(1); keep = TOWN_CONTINENT.get(cur) in mapids
        if not keep:
            if re.match(r'\t\},?\s*$', line): keep = True
            continue
        m = re.match(r'\s*--\s*(.+?)\s*--\s*$', line)
        if m: zone = norm(m.group(1))
        m = re.match(r'(\s*)\{"([^"]+)",(\s*-?[\d.]+),(\s*-?[\d.]+)\}(.*)$', line)
        if m and cur in TOWN_CONTINENT:
            ind, name, y, x, tail = m.groups()
            if name in gone: continue
            if name in TOWN_MOVED:              # keep the column spacing, replace the numbers
                y, x = (re.sub(r'-?[\d.]+$', str(v), s) for s, v in zip((y, x), TOWN_MOVED[name]))
            cands = idx.get((TOWN_CONTINENT[cur], norm(name)), [])
            if zone:
                cands = [c for c in cands if zone in parents(c)] or cands
            aid = int(cands[0]['ID']) if cands else None
            if aid is None and name in TOWN_RENAMED and TOWN_RENAMED[name] in Area:
                aid = TOWN_RENAMED[name]
                name = Area[aid]['AreaName_lang']
            squares, centers = ground.get(TOWN_CONTINENT[cur], ({}, {}))
            if aid in squares:                  # the place moved, or the old position is not exact
                if min(math.hypot(q[0] - float(y), q[1] - float(x)) for q in squares[aid]) > TOWN_OFF:
                    y, x = (re.sub(r'-?[\d.]+$', str(round(v)), s) for s, v in zip((y, x), centers[aid]))
                    away.append(name)
            elif aid and squares:
                noground.append(name)
            if name in renamed:                 # the place has a new name in this client (flavors.py)
                new, uimap, art = renamed[name]
                name = Area[new]['AreaName_lang']
                # 5th - 7th field: old AreaTable ID, uiMapID of the zone, its map art in the past
                aid = f'{new}, {aid}, {uimap}, {art}' if aid else new
            if aid is None:
                missing.append(name); continue       # no longer in this client
            if name in past:                    # only exists in the past (flavors.py); 8th field = 1
                aid = '{0}, {0}, {1}, {2}, 1'.format(aid, *past[name])
            if any(c == TOWN_CONTINENT[cur] and (ca == aid or math.hypot(cy - float(y), cx - float(x)) < 80)
                   for c, cy, cx, ca in cities):
                dup.append(name); continue           # also a world map town (Yatlas_cities)
            used.update(int(v) for v in str(aid).split(', ')[:2])
            line = f'{ind}{{"{name}",{y},{x}, {aid}}}{tail}'
        out.append(line)
    if missing:
        print('  towns without AreaTable match (dropped):', missing, file=log)
    if away: print('  towns moved to their own ground:', away, file=log)
    if noground: print('  old towns without ground (indoors, or gone: gone_towns):', noground, file=log)
    if dup:
        print('  towns also in Yatlas_cities (dropped):', dup, file=log)
    return '\n'.join(out).rstrip() + '\n', used


# ---------------------------------------------------------------- towns and capitals (AreaPOI.db2)
# The world map town / capital markers of the old continents. Classic Era and Anniversary still
# return them from C_AreaPoiInfo; MoP Classic and Retail keep the rows but flag them hidden (512),
# so they are written to the data for every client and drawn with the game's town / city atlas.
#   Flags without 512 (hidden) and 128:  13 = town, 29 = capital; Forever and Retail lost the 8 on most
#   towns (5), there the icon tells them from the small places (icon 6 / 7): POI_FLAG5_ICONS
#   Icon (Interface\Minimap\POIIcons index): town 4 (Era/TBC) or 5 (MoP/Retail); capital 5 (Era/TBC),
#   6, or the faction capital icons 46-49 (Retail). Other icons with these flags are events
#   (e.g. the Darkmoon Faire, icon 181) and are skipped.
POI_TOWN_ICON = {'1': 4, '2': 4}            # by major build version; default 5

POI_FLAG5_ICONS = {'1.60': (4,), '12.1': (0, 5)}

def city_rows(POI, Area, mapids, build, log):
    """{MapID: [(name, worldY, worldX, AreaPOI ID, kind, AreaTable ID, icon)]}"""
    def norm(x): return re.sub(r'[^a-z0-9]', '', x.lower())
    town_icon = POI_TOWN_ICON.get(build.split('.')[0], 5)
    flag5 = POI_FLAG5_ICONS.get('.'.join(build.split('.')[:2]), ())
    idx = {}
    for r in Area.values():
        idx.setdefault((int(r['ContinentID']), norm(r['AreaName_lang'])), []).append(int(r['ID']))
    lists, n = {}, [0, 0]
    for r in sorted(POI, key=lambda r: int(r['ID'])):
        cont, flags, icon = int(r['ContinentID']), int(r['Flags']), int(r['Icon'])
        if cont not in mapids or r['UiTextureAtlasMemberID'] != '0' or r['PlayerConditionID'] != '0':
            continue
        base = flags & ~(512 | 128)
        if base == 13 or (base == 5 and icon in flag5) or (base == 29 and icon == town_icon):
            kind = 1
            icon = icon or town_icon
        elif base == 29 and icon in (5, 6, 46, 47, 48, 49):
            kind = 2
        else:
            continue
        name = r['Name_lang']
        # AreaPOI.AreaID is the zone the marker is in (not the town), so match the name and only
        # use the zone to pick between areas of the same name
        zone = int(r['AreaID'] or 0)
        if zone > 0 and (zone not in Area or int(Area[zone]['ContinentID']) != cont):
            continue        # the zone moved to another map (e.g. Eversong Woods in Midnight)
        if zone > 0 and re.search(r'\(.+\)$', Area[zone]['AreaName_lang']):
            continue        # legacy copy, e.g. "Silvermoon City (Burning Crusade)" in Midnight
        base_name = re.sub(r'^The ', '', name)
        c = []
        for nm in (name, base_name, re.sub(r' City$', '', name), name + ' City', base_name + ' City'):
            c = idx.get((cont, norm(nm)))
            if c: break
        if c and len(c) > 1 and zone > 0:
            c = [a for a in c if zone in (a, int(Area[a]['ParentAreaID']))] or c
        aid = c[0] if c else 0
        lists.setdefault(cont, []).append((name, float(r['Pos_1']), float(r['Pos_0']), int(r['ID']), kind, aid, icon))
        n[kind - 1] += 1
    print(f'  towns {n[0]}, capitals {n[1]} (AreaPOI)', file=log)
    return lists


# ---------------------------------------------------------------- towns of the newer continents (AreaTable + terrain)
# The world map has no town markers after Northrend. AreaTable.db2 marks the towns with Flags_0 0x200000
# (MoP Classic and Retail); where they are comes from the area IDs in the terrain (Build.area_centers).
AREA_TOWN = 0x200000

def area_towns(B, Area, Dir, mapids, cfg, known, moved, log):
    """[(MapID, row like city_rows)]; known = [(MapID, worldY, worldX, AreaTable ID)] of the towns we already have;
    moved = {AreaTable ID: (worldY, worldX)} instead of the middle of the ground"""
    skip, extra, capitals = (set(cfg.get(k, ())) for k in ('area_skip', 'area_extra', 'area_capitals'))
    out, noground = [], []
    for mid in cfg.get('area_towns', ()):
        if mid not in mapids: continue
        centers = B.area_centers(Dir[mid])
        ids = [a for a, r in Area.items() if int(r['ContinentID']) == mid and a not in skip
               and (int(r['Flags_0']) & AREA_TOWN or a in extra or a in capitals)
               and not is_retired_name(r['AreaName_lang'])]
        for a in sorted(ids, key=lambda a: (-centers.get(a, (0, 0, 0))[2], a)):     # biggest first
            name = Area[a]['AreaName_lang']
            if a not in centers:
                noground.append(f'{name} ({a})'); continue       # indoors, only the building has the area ID
            y, x, n = centers[a]
            y, x = moved.get(a, (y, x))
            if any(c == mid and (ka == a or math.hypot(ky - y, kx - x) < 80 or
                                 (ka in Area and Area[ka]['AreaName_lang'] == name and math.hypot(ky - y, kx - x) < 1000))
                   for c, ky, kx, ka in known): continue
            known.append((mid, y, x, a))
            out.append((mid, (name, round(y, 1), round(x, 1), 0, 2 if a in capitals else 1, a, 6 if a in capitals else 5), n))
    if noground: print('  towns without ground of their own (skipped):', noground, file=log)
    print(f'  towns {len(out)} (AreaTable + terrain)', file=log)
    if os.environ.get('YATLAS_LIST'):
        for mid, r, n in out:
            print('   ', Dir[mid], r[0], r[5], Area.get(int(Area[r[5]]['ParentAreaID']), {}).get('AreaName_lang'), n, file=log)
    return [o[:2] for o in out]


# ---------------------------------------------------------------- place names (AreaTable + terrain)
# Every other named area with ground of its own: lakes, peaks, valleys, ruins, farms, crossroads ... The client
# has no type for them, so they share one icon.
PLACE_MIN = 4               # squares of 33 yards; smaller areas are mostly a single building
PLACE_BAD = re.compile(r'unused|\btest\b|\bdnt\b|\[ph\]|\bph\b|do not|don.t use|deprecated|hackathon|interactive|programmer'
                       r'|designer|\bgm\b|generic|placeholder|scenario|phase|\bsubzone\b|\(cin\)|[_<>\[]|\d'
                       r'|^the (great|veiled|forbidding) sea$|^south seas$', re.I)        # open sea

def area_places(B, Area, Dir, mapids, cfg, known, capitals, zones, log):
    """{MapID: [(name, worldY, worldX, AreaTable ID, AreaTable ID of its zone or 0)]}, biggest area first; known =
    towns and capitals; capitals, zones = AreaTable IDs of the capitals (their districts are left out) and of the zones"""
    norm = lambda n: re.sub(r'^the ', '', n.lower())
    skip = set(cfg.get('place_skip', ()))
    towns = {k[3] for k in known}
    lists, total = {}, 0
    for mid in cfg.get('area_towns', ()):
        if mid not in mapids: continue
        centers = B.area_centers(Dir[mid])
        here = [(k[1], k[2], norm(Area[k[3]]['AreaName_lang']) if k[3] in Area else '') for k in known if k[0] == mid]
        rows = []
        for a, (y, x, n) in sorted(centers.items(), key=lambda c: (-c[1][2], c[0])):        # biggest first
            r = Area.get(a)
            if r is None or n < PLACE_MIN or a in towns or a in zones or int(r['ContinentID']) != mid: continue
            name, up, chain = r['AreaName_lang'], int(r['ParentAreaID']), {a}
            if not name or not up or is_retired_name(name) or PLACE_BAD.search(name): continue
            zone = 0
            while up and up not in chain:
                if not zone and up in zones: zone = up
                chain.add(up); up = int(Area[up]['ParentAreaID']) if up in Area else 0
            if chain & skip or chain & capitals: continue
            if any(c != a and c in Area and Area[c]['AreaName_lang'] == name for c in chain): continue
            if any(math.hypot(ky - y, kx - x) < 80 or (kn == norm(name) and math.hypot(ky - y, kx - x) < 1000)
                   for ky, kx, kn in here): continue
            here.append((y, x, norm(name)))
            rows.append((name, round(y), round(x), a, zone))
        if rows: lists[mid] = rows
        total += len(rows)
    print(f'  place names {total} (AreaTable + terrain)', file=log)
    if os.environ.get('YATLAS_LIST'):
        zone = lambda a: Area.get(int(Area[a]['ParentAreaID']), {}).get('AreaName_lang')
        for mid, l in lists.items():
            for z in sorted({zone(r[3]) for r in l}):
                print(f'    {Dir[mid]} / {z}:', ', '.join(f'{r[0]} {r[3]}' for r in l if zone(r[3]) == z), file=log)
    return lists


def places_block(lists, Dir):
    out = ['-- Other named areas (lakes, peaks, ruins, farms ...) of AreaTable.db2, in the middle of their ground\n',
           '-- (terrain files), biggest first: {name, worldY, worldX, AreaTableID, AreaTableID of the zone (0 = none)}\n',
           'Yatlas_places = {\n']
    for cont in sorted(lists):
        out.append(f'\t[{luastr(Dir[cont])}] = {{\n')
        out += [f'\t\t{{{luastr(n)}, {y}, {x}, {a}, {z}}},\n' for n, y, x, a, z in lists[cont]]
        out.append('\t},\n')
    out.append('};\n\n')
    return ''.join(out)


def cities_block(lists, Dir):
    out = ['-- Towns (kind 1) and capitals (kind 2) of the world map, from AreaPOI.db2\n',
           '-- {name, worldY, worldX, AreaPOI ID, kind, AreaTableID (0 = keep the name), POIIcons index}\n',
           '-- AreaPOI ID 0: a town of AreaTable.db2, in the middle of its ground (terrain files)\n',
           'Yatlas_cities = {\n']
    for cont in sorted(lists):
        out.append(f'\t[{luastr(Dir[cont])}] = {{\n')
        for name, y, x, pid, kind, aid, icon in lists[cont]:
            out.append(f'\t\t{{{luastr(name)}, {num(y)}, {num(x)}, {pid}, {kind}, {aid}, {icon}}},\n')
        out.append('\t},\n')
    out.append('};\n\n')
    return ''.join(out)


# ---------------------------------------------------------------- one flavour
def generate(name, cfg, log=sys.stdout):
    BUILD = cfg['build']
    print(f'== {name} ({BUILD})', file=log)
    B = Build(BUILD, cfg.get('product'), log)
    Map = {int(r['ID']): r for r in B.table('Map')}
    Dir = {k: v['Directory'] for k, v in Map.items()}
    Area = {int(r['ID']): r for r in B.table('AreaTable')}
    UiMap = {int(r['ID']): r for r in B.table('UiMap')}
    UiA = B.table('UiMapAssignment')
    WORLD = cfg['world']
    WORLD_IDS = [w[0] for w in WORLD]
    WANT = {}
    for w in WORLD: WANT.setdefault(w[0], w[1])
    out1, out2 = [], []
    w1, w2 = out1.append, out2.append

    # ------------------------------------------------ Map.db2
    w1('-- Map data extracted from Map.db2\n')
    w1('-- [Directory] = MapID (instanceID, as returned by UnitPosition / GetInstanceInfo)\n')
    w1('Yatlas_WorldMapIds2 = {\n')
    for k in sorted(Map):
        w1(f'\t[{luastr(Dir[k])}] = {k},\n')
    w1('};\n\n')

    # ------------------------------------------------ minimap tiles (WDT MAID)
    w1('-- Minimap tile textures (FileDataIDs) from the MAID chunk of world\\maps\\<Directory>\\<Directory>.wdt\n')
    w1('-- Key "XXxYY" = minimap tile mapXX_YY. Value is a FileDataID usable with Texture:SetTexture(fileID).\n')
    w1('Yatlas_mapdb1 = {\n')
    stats = {}
    for mid in WORLD_IDS:
        d = Dir[mid]
        fdid, real = B.wdt_tiles(mid, d, int(Map[mid].get('WdtFileDataID') or 0) or None)
        w1(f'\t[{luastr(d)}] = {{ -- MapID {mid}, WDT FileDataID {fdid}\n')
        for k in sorted(real):
            w1(f'\t\t["{k[0]:02d}x{k[1]:02d}"] = {real[k]},\n')
        w1('\t},\n')
        stats[d] = len(real)
    w1('};\n\n')
    print('  tiles', stats, file=log)

    # ------------------------------------------------ present version of zones with two timelines
    if cfg.get('phase_maps'):
        w1('-- [MapID] = zones whose present version is a map of its own (Zidormi), same coordinates as `map`:\n')
        w1('-- map = Directory it belongs to, past = uiMapIDs of the past version, tiles = drawn over those of `map`\n')
        w1('-- art = C_Map.GetMapArtID of the zone in the past, when both timelines use the same uiMapID\n')
        w1('Yatlas_PhaseMaps = {\n')
        for mid, (base, past, *art) in cfg['phase_maps'].items():
            art = f' art = {art[0]},' if art else ''
            fdid, real = B.wdt_tiles(mid, Dir[mid], int(Map[mid].get('WdtFileDataID') or 0) or None)
            w1(f'\t[{mid}] = {{ -- {Map[mid]["MapName_lang"]}, WDT FileDataID {fdid}\n')
            w1(f'\t\tmap = {luastr(Dir[base])}, past = {{{", ".join(map(str, past))}}},{art}\n\t\ttiles = {{\n')
            for k in sorted(real):
                w1(f'\t\t\t["{k[0]:02d}x{k[1]:02d}"] = {real[k]},\n')
            w1('\t\t},\n\t},\n')
            print('  phase map', mid, len(real), 'tiles', file=log)
        w1('};\n\n')

    # ------------------------------------------------ continents of the world map
    w1('-- [uiMapID] = continents of the world map (UiMap.db2 Type 2) as layers of tile maps, drawn in this order:\n')
    w1('-- {Directory, first column, first row, last column, last row (tile coordinates, UiMapAssignment.db2),\n')
    w1('--  left, top, right, bottom (where that rectangle is on the map, 0-1)}\n')
    w1('Yatlas_ContinentMaps = {\n')
    for uid, layers in continent_layers(UiMap, UiA, WORLD_IDS, cfg.get('continent_skip', {}),
                                        cfg.get('continent_crop', {})):
        w1(f'\t[{uid}] = {{ -- {UiMap[uid]["Name_lang"]}\n')
        for mid, rect, ui in layers:
            w1(f'\t\t{{{luastr(Dir[mid])}, {", ".join(f"{v:.4f}" for v in rect)}, {", ".join(f"{v:g}" for v in ui)}}},\n')
        w1('\t},\n')
        print('  continent', uid, UiMap[uid]['Name_lang'], [Dir[l[0]] for l in layers], file=log)
    w1('};\n\n')

    # ------------------------------------------------ AreaTable.db2 (only areas of the shown maps)
    w1('-- Data from AreaTable.db2 (areas of the maps above)\n')
    w1('-- enUS names; localized at load time through C_Map.GetAreaInfo() (see Data/Localize.lua)\n')
    w1('Yatlas_areadb = \n{\n')
    shown = set(WORLD_IDS)
    for k in sorted(Area):
        n = Area[k]['AreaName_lang']
        if is_retired_name(n): continue
        if n and (int(Area[k]['ContinentID']) in shown or name != 'Mainline'):
            w1(f'\t[{k}] = {luastr(n)},\n')
    w1('};\n\n')

    # ------------------------------------------------ UiMap / UiMapAssignment (replaces WorldMapArea)
    by_ui = {}
    for a in UiA: by_ui.setdefault(int(a['UiMapID']), []).append(a)
    for v in by_ui.values(): v.sort(key=lambda a: int(a['OrderIndex']))
    mapareas, uimapids = {}, {}
    # the continent entry of every shown map is the WORLD uiMap
    for mid, uid in WANT.items():
        for a in by_ui.get(uid, []):
            if int(a['MapID']) == mid and not int(a['AreaID']) and not int(a['WMOGroupID']):
                mapareas.setdefault(mid, {})[0] = (bounds(a), uid, UiMap[uid]['Name_lang'])
                uimapids.setdefault(mid, {})[0] = uid
                break
    for uid in sorted(UiMap):
        u = UiMap[uid]; typ = int(u['Type'])
        if typ not in (2, 3, 6) or uid not in by_ui: continue
        a = by_ui[uid][0]                      # OrderIndex 0 = the UiMap's own map
        mid = int(a['MapID'])
        if typ == 6 and mid not in WORLD_IDS: continue
        if name == 'Mainline' and mid not in WORLD_IDS: continue
        if int(a['WMOGroupID']) or int(a['WMODoodadPlacementID']): continue
        if typ == 2:
            aid = 0
            if mid in WANT and WANT[mid] in UiMap and int(UiMap[WANT[mid]]['Type']) == 2: continue
        else:
            aid = int(a['AreaID'])
            if not aid: continue
        d = mapareas.setdefault(mid, {})
        if aid in d: continue                  # first (lowest) UiMap wins (phased copies come later)
        d[aid] = (bounds(a), uid, u['Name_lang'])
        uimapids.setdefault(mid, {})[aid] = uid

    w1('-- Map ID from Map.db2; Area ID mapped to AreaTable.db2\n')
    w1('-- Coordination from UiMapAssignment.db2 (WorldMapArea.dbc was removed in 8.0; values are\n')
    w1('-- {LocLeft, LocRight, LocTop, LocBottom} = {maxWorldY, minWorldY, maxWorldX, minWorldX}\n')
    w1('-- extrapolated to the full 0..1 UiMap rectangle, i.e. identical to the old WorldMapArea layout)\n')
    w1('Yatlas_mapareas = {\n')
    for mid in sorted(mapareas):
        w1(f'\t-- Map ID: {mid}\n\t[{luastr(Dir.get(mid, str(mid)))}] = {{\n')
        for aid in sorted(mapareas[mid]):
            (l, r, t, b), uid, nm = mapareas[mid][aid]
            w1(f'\t\t[{aid}] = {{{num(l)}, {num(r)}, {num(t)}, {num(b)}}}, -- {nm} (uiMapID {uid})\n')
        w1('\t},\n')
    w1('};\n\n')
    w1('-- [Directory] = { [areaID] = uiMapID }   ([0] = continent UiMap). For C_Map.* calls.\n')
    w1('Yatlas_UiMapIds = {\n')
    for mid in sorted(uimapids):
        w1(f'\t[{luastr(Dir.get(mid, str(mid)))}] = {{')
        w1(', '.join(f'[{a}]={u}' for a, u in sorted(uimapids[mid].items())))
        w1('},\n')
    w1('};\n')

    # ------------------------------------------------ mapdb2: map list
    w2('-- Maps shown in the map drop-down: [display name] = {Map.db2 Directory}.\n')
    w2('-- Display names come from the client (C_Map.GetMapInfo / GetRealZoneText), so they are localized.\n')
    w2('YA_MAPS = {\n')
    for w in WORLD:
        mid, uid, en = w[:3]
        if len(w) > 3 and w[3] == 'map':
            w2(f'\t[Yatlas_MapName({mid}, {luastr(en)})] = {{{luastr(Dir[mid])}}},\n')
        else:
            w2(f'\t[Yatlas_UiMapName({uid}, {luastr(en)})] = {{{luastr(Dir[mid])}}},\n')
    w2('};\n\n')
    w2('-- Drop-down order of the maps above (Map.db2 Directory)\n')
    w2('YA_MAPS_ORDER = {' + ', '.join(luastr(Dir[w[0]]) for w in WORLD) + '};\n\n')
    w2('-- [Directory] = uiMapID of the map shown for it (continent, or the zone for single-zone maps).\n')
    w2('Yatlas_WorldMapIds = {\n')
    for w in WORLD:
        w2(f'\t[{luastr(Dir[w[0]])}] = {w[1]},\n')
    w2('};\n\n')

    # zones whose terrain lives on each tile map (grouped by MapID, not by UI parent)
    zone_ids = {}
    for mid in WORLD_IDS:
        lst = {}
        for uid in sorted(UiMap):
            u = UiMap[uid]
            if int(u['Type']) not in (3, 6) or uid not in by_ui: continue
            a = by_ui[uid][0]; aid = int(a['AreaID'])
            if int(a['MapID']) == mid and aid and aid not in lst and aid in mapareas.get(mid, {}) \
                    and mapareas[mid][aid][1] == uid:
                lst[aid] = Area[aid]['AreaName_lang'] if aid in Area else u['Name_lang']
        zone_ids[mid] = ([0] if 0 in mapareas.get(mid, {}) else []) + sorted(lst, key=lambda k: lst[k])
    w2(f'-- Zones per tile map, from UiMap.db2 + UiMapAssignment.db2; [1] = 0 is the continent itself\n')
    w2('-- (order is alphabetical by enUS name)\n')
    w2('Yatlas_ZoneIds = {\n')
    for mid, l in zone_ids.items():
        if not l: continue
        w2(f'\t-- Map ID = {mid}\n\t[{luastr(Dir[mid])}] = {{\n\t\t')
        w2(', '.join(str(x) for x in l))
        w2(',\n\t},\n')
    w2('};\n\n')

    # ------------------------------------------------ instance entrances
    entries = {mid: [] for mid in WORLD_IDS}
    found = set()
    retired = cfg.get('retired', set())
    sources = []
    if cfg.get('journal'):
        JI = {int(r['ID']): r for r in B.table('JournalInstance')}
        for r in B.table('JournalInstanceEntrance'):
            cont = int(r['MapID']); ji = JI.get(int(r['JournalInstanceID']))
            if cont not in entries or not ji: continue
            tmap = int(ji['MapID'])
            if tmap not in Map or int(Map[tmap]['InstanceType']) not in (1, 2): continue
            entries[cont].append((tmap, float(r['Position_1']), float(r['Position_0']),
                                  f'JournalInstanceEntrance {r["ID"]}'))
            found.add(tmap)
        sources.append('the client JournalInstanceEntrance.db2 (entrance position + JournalInstance.MapID)')
    if cfg.get('teleports'):
        AT = {int(r['ID']): r for r in B.table('AreaTrigger')}
        fn = os.path.join(HERE, 'data', f'areatrigger_teleport_{cfg["teleports"]}.csv')
        for r in csv.DictReader(open(fn, encoding='utf-8')):
            tid, tmap = int(r['AreaTriggerID']), int(r['TargetMapID'])
            if tid not in AT or tmap not in Map or tmap in retired: continue
            if int(Map[tmap]['InstanceType']) not in (1, 2): continue
            a = AT[tid]; cont = int(a['ContinentID'])
            if cont not in entries: continue
            e = (tmap, float(a['Pos_1']), float(a['Pos_0']), f'AreaTrigger {tid}')
            if not any(x[0] == e[0] and x[1:3] == e[1:3] for x in entries[cont]):
                entries[cont].append(e)
            found.add(tmap)
        sources.append(f'the client AreaTrigger.db2 row that teleports into the instance '
                       f'(trigger -> instance from {os.path.basename(fn)})')
    if cfg.get('corpse'):
        if cfg['corpse'] == 'self':
            old = Map; tag = BUILD
        else:
            tag = cfg['corpse']
            old = {int(r['ID']): r for r in csv.DictReader(open(os.path.join(HERE, 'data', f'map_corpse_{tag}.csv'),
                                                                 encoding='utf-8'))}
        for k, r in Map.items():
            if int(r['InstanceType']) not in (1, 2) or k in retired or k in found: continue
            o = old.get(k)
            if o and int(o['CorpseMapID']) in entries and (float(o['Corpse_0']) or float(o['Corpse_1'])):
                entries[int(o['CorpseMapID'])].append((k, float(o['Corpse_1']), float(o['Corpse_0']),
                                                       f'Map.db2 {tag} Corpse'))
                found.add(k)
        sources.append(f'Map.db2 Corpse_0/Corpse_1 (entrance) of build {tag}')
    for cont, tmap, y, x, src in cfg.get('instance_fixes', []):
        entries[cont].append((tmap, y, x, src)); found.add(tmap)
    # entrances known only as zone map coordinates (e.g. /way from guides): converted to world
    # coordinates with the zone's UiMapAssignment, so they follow the build's map layout
    zone_fixed = 0
    for tmap, uid, zx, zy, src in cfg.get('zone_entrances', []):
        if tmap not in Map or tmap in retired:
            print(f'  zone entrance: instance {tmap} not in Map.db2, skipped', file=log); continue
        a = next((a for a in by_ui.get(uid, []) if int(a['MapID']) in entries
                  and not int(a['WMOGroupID'])), None)
        if a is None:
            print(f'  zone entrance: uiMap {uid} is not on a shown map, {tmap} skipped', file=log); continue
        l, r, t, b = bounds(a)
        y, x = l + zx / 100 * (r - l), t + zy / 100 * (b - t)
        entries[int(a['MapID'])].append((tmap, y, x, f'{UiMap[uid]["Name_lang"]} {zx}, {zy}: {src}'))
        found.add(tmap); zone_fixed += 1
    if zone_fixed:
        sources.append('zone map coordinates of the entrance (guides, see flavors.py) where the client has none')

    w2('-- Instances (entrances)\n')
    for i, s in enumerate(sources):
        w2(f'-- {"Primary source" if i == 0 else "Fallback"}: {s}\n')
    w2('-- {name, worldY, worldX, instanceMapID, instanceType}; name is localized at load time via GetRealZoneText(mapID)\n')
    w2('-- instanceType from Map.db2 InstanceType: 1 = dungeon (party), 2 = raid\n')
    w2('Yatlas_instances = {\n')
    total = 0
    for mid in WORLD_IDS:
        rows = sorted(entries[mid], key=lambda r: (r[0], r[3]))
        kept = []
        for r in rows:
            if any(k[0] == r[0] and abs(k[1] - r[1]) < 150 and abs(k[2] - r[2]) < 150 for k in kept): continue
            kept.append(r)
        if not kept: continue
        total += len(kept)
        w2(f'\t[{luastr(Dir[mid])}] = {{\n')
        for tmap, y, x, src in kept:
            w2(f'\t\t{{{luastr(Map[tmap]["MapName_lang"])}, {num(y)}, {num(x)}, {tmap}, {int(Map[tmap]["InstanceType"])}}}, -- {src}\n')
        w2('\t},\n')
    w2('};\n\n')
    print('  instances', total, file=log)

    # ------------------------------------------------ taxi nodes (flight paths)
    # TaxiNodes.db2 Flags: 0x1 = shown on the Alliance map, 0x2 = shown on the Horde map,
    # 0x80 = hidden from the world map UI. Pos_0 = world X, Pos_1 = world Y.
    taxi = {mid: [] for mid in WORLD_IDS}
    for r in B.table('TaxiNodes'):
        cont, fl = int(r['ContinentID']), int(r['Flags'])
        if cont not in taxi or not (fl & 3) or (fl & 0x80): continue
        if is_retired_name(r['Name_lang']): continue    # retired nodes left in the client data
        faction = 0 if (fl & 3) == 3 else (2 if fl & 1 else 1)
        # conditional: the node depends on a PlayerCondition (quest, phase, expansion unlock), so it is
        # only drawn when the client lists it. ConditionID gates using the node, VisibilityConditionID
        # showing it (e.g. 12.0 Quel'Thalas: 145598, before the Midnight intro: 145597)
        vis = int(r.get('VisibilityConditionID') or 0)
        cond = 1 if (int(r['ConditionID']) or vis) else 0
        taxi[cont].append((int(r['ID']), r['Name_lang'], float(r['Pos_1']), float(r['Pos_0']), faction, cond))
    w2('-- Flight paths, from TaxiNodes.db2\n')
    w2('-- {name, worldY, worldX, taxiNodeID, faction (0 neutral, 1 horde, 2 alliance), conditional}\n')
    w2('-- name is localized at runtime from C_TaxiMap.GetTaxiNodesForMap (see Modules/taxinodes.lua)\n')
    w2('Yatlas_taxinodes = {\n')
    for mid in WORLD_IDS:
        if not taxi[mid]: continue
        w2(f'\t[{luastr(Dir[mid])}] = {{\n')
        for nid, nm, y, x, fac, cond in sorted(taxi[mid]):
            w2(f'\t\t{{{luastr(nm)}, {num(y)}, {num(x)}, {nid}, {fac}, {cond}}},\n')
        w2('\t},\n')
    w2('};\n\n')
    print('  taxi nodes', sum(len(v) for v in taxi.values()), file=log)

    # ------------------------------------------------ towns
    w2('-- Towns: the hand picked list of the original Yatlas, matched to AreaTable IDs of this client\n')
    w2('-- {name, worldY, worldX, AreaTableID}; name is localized at load time via C_Map.GetAreaInfo\n')
    lists = city_rows(B.table('AreaPOI'), Area, set(WORLD_IDS), BUILD, log)
    known = [(c, r[1], r[2], r[5]) for c, l in lists.items() for r in l]
    ground = {mid: (B.area_squares(Dir[mid]), B.area_centers(Dir[mid]))
              for mid in cfg.get('area_towns', ()) if mid in TOWN_CONTINENT.values() and mid in WORLD_IDS}
    towns_lua, used = towns_block(Area, set(WORLD_IDS), log, known, cfg.get('renamed_towns', {}), cfg.get('past_towns', {}),
                                  cfg.get('gone_towns', ()), ground)
    w2(towns_lua)

    # ------------------------------------------------ towns and capitals
    known += [(int(Area[a]['ContinentID']), 1e9, 1e9, a) for a in used if a in Area]
    moved = {}
    for aid, (uid, zx, zy, _) in cfg.get('area_pos', {}).items():
        l, r, t, b = bounds(next(a for a in by_ui[uid] if int(a['MapID']) == int(Area[aid]['ContinentID'])
                                 and not int(a['WMOGroupID'])))
        moved[aid] = (l + zx / 100 * (r - l), t + zy / 100 * (b - t))
    for mid, row in area_towns(B, Area, Dir, set(WORLD_IDS), cfg, known, moved, log):
        lists.setdefault(mid, []).append(row)
    w2(cities_block(lists, Dir))
    if cfg.get('area_towns'):
        zones = {aid for d in mapareas.values() for aid in d}
        capitals = {r[5] for l in lists.values() for r in l if r[4] == 2} - {0}
        w2(places_block(area_places(B, Area, Dir, set(WORLD_IDS), cfg, known, capitals, zones, log), Dir))
    print(f'  files: {B.read[0]} from the installed game, {B.read[1]} downloaded', file=log)

    # ------------------------------------------------ write
    head = (f'-- Yatlas map database for {cfg["label"]} ({BUILD})\n'
            f'-- {DATE}: generated by tools/yatlas_data.py from wago.tools DB2 exports and the map files of the client.\n'
            f'-- See Docs/DataSources.md for the source of every table.\n'
            f'if not (YATLAS_CLIENT and YATLAS_CLIENT.{cfg["check"]}) then return end\n\n')
    od = os.path.join(ROOT, 'Data', name); os.makedirs(od, exist_ok=True)
    open(os.path.join(od, 'mapdb.lua'), 'w', encoding='utf-8').write(head + ''.join(out1))
    open(os.path.join(od, 'mapdb2.lua'), 'w', encoding='utf-8').write(head + ''.join(out2))
    print('  written', od, file=log)


if __name__ == '__main__':
    names = sys.argv[1:] or list(FLAVORS)
    for n in names:
        generate(n, FLAVORS[n])
