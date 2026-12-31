#!/usr/bin/env python3
"""Measure the sea colour of each continent for the world map sea fill (Modules/worldmap.lua).

The minimap tiles have no file where the WDT has no ADT (open sea). For every continent of
Data/<flavour>/mapdb.lua this script takes up to N tiles next to such a hole, downloads them from
wago.tools (the build of tools/flavors.py), and reads the 4 pixel strip of each side facing a hole. It prints the median colour
and how many strips are more than 6 steps away from it: SEA_COLORS only lists the continents
where at least 80% of the strips are within that range.

Needs Pillow (BLP2 support). wago.tools rate limits downloads, the script waits and retries.

    python3 tools/worldmap_sea_colors.py [--per-map 8] [--cache /tmp/yatlas-tiles]
"""

import argparse
import os
import random
import re
import statistics
import subprocess
import time

from PIL import Image

from flavors import FLAVORS

FLAVOURS = ["ClassicEra", "TBC", "Mists", "Forever", "Mainline"]
SIDES = ((1, 0, "R"), (-1, 0, "L"), (0, 1, "B"), (0, -1, "T"))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_maps(flavour):
    text = open(os.path.join(ROOT, "Data", flavour, "mapdb.lua"), encoding="utf-8").read()
    text = text[text.index("Yatlas_mapdb1 = {"):]
    maps = {}
    for m in re.finditer(r'\n\t\["([^"]+)"\] = \{ -- MapID[^\n]*\n(.*?)\n\t\},', text, re.S):
        tiles = {tuple(map(int, k.split("x"))): int(v)
                 for k, v in re.findall(r'\["(\d+x\d+)"\] = (\d+)', m.group(2))}
        if tiles and m.group(1) == "Expansion01":
            # Outland and, east of the empty column 39, Azuremyst Isle and Quel'Thalas
            maps["Expansion01 Outland"] = {k: v for k, v in tiles.items() if k[0] < 40}
            maps["Expansion01 east"] = {k: v for k, v in tiles.items() if k[0] >= 40}
        elif tiles:
            maps[m.group(1)] = tiles
    return maps


def download(fdid, build, cache):
    # without a version wago.tools returns the file of the newest build, which can be a test client
    path = os.path.join(cache, f"{build}_{fdid}.blp")
    for _ in range(4):
        if os.path.exists(path) and os.path.getsize(path) > 1000:
            return path
        subprocess.run(["curl", "-s", "-L", "-o", path,
                        f"https://wago.tools/api/casc/{fdid}?version={build}"], check=False)
        if os.path.getsize(path) > 1000:
            time.sleep(0.7)
            return path
        time.sleep(20)  # rate limited
    return None


def strip(image, side):
    w, h = image.size
    box = {"R": (w - 4, 0, w, h), "L": (0, 0, 4, h), "B": (0, h - 4, w, h), "T": (0, 0, w, 4)}[side]
    px = list(image.crop(box).getdata())
    return tuple(statistics.mean(p[i] for p in px) for i in range(3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-map", type=int, default=8)
    ap.add_argument("--cache", default="/tmp/yatlas-tiles")
    args = ap.parse_args()
    os.makedirs(args.cache, exist_ok=True)
    random.seed(1)

    for flavour in FLAVOURS:
        for name, tiles in read_maps(flavour).items():
            edge = [k for k in tiles if any((k[0] + dx, k[1] + dy) not in tiles for dx, dy, _ in SIDES)]
            random.shuffle(edge)
            strips = []
            for key in edge[:args.per_map]:
                path = download(tiles[key], FLAVORS[flavour]["build"], args.cache)
                if path is None:
                    continue
                try:
                    image = Image.open(path).convert("RGB")
                except OSError:
                    continue
                for dx, dy, side in SIDES:
                    if (key[0] + dx, key[1] + dy) not in tiles:
                        strips.append(strip(image, side))
            if not strips:
                print(f"{flavour:10} {name:20} no samples")
                continue
            med = tuple(round(statistics.median(s[i] for s in strips)) for i in range(3))
            off = sum(1 for s in strips if max(abs(s[i] - med[i]) for i in range(3)) > 6)
            flat = off <= len(strips) * 0.2
            print(f"{flavour:10} {name:20} strips={len(strips):3} median={med} off={off} "
                  f"{'fill' if flat else 'keep the Blizzard art'}")


if __name__ == "__main__":
    main()
