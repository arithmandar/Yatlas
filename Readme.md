# Yatlas

Yet another atlas: a World of Warcraft addon that shows the whole world at minimap detail.

Yatlas builds its maps from the game's minimap terrain tiles, not from the illustrated world map. The result is a seamless top-down view of each continent that you can zoom, with the same terrain, roads and coastlines you see on your minimap.

Yatlas can also draw that terrain on the game's own world map, over the illustrated art of zone and continent maps.

## Supported clients

| Client | Status |
|---|---|
| **Retail (Midnight, 12.1.7)** | Supported from v1.0.0 |
| **Mists of Pandaria Classic (5.5.4)** | Supported from v0.9.4 |
| **Anniversary / Burning Crusade (2.5.6)** | Supported from v1.0.0 |
| **Classic Era (1.15.9)** | Supported from v1.0.0 (Season of Discovery maps are not included) |
| **World of Warcraft: Forever (1.60.1)** | Supported from v1.1.0 (the new 1.60 dungeon and raid entrances from v1.3.0) |
| Other clients (Wrath, Cataclysm Classic) | Not supported |

One download works in all supported clients: Yatlas detects the game version and loads only the map data for that client.

Releases are published on [CurseForge](https://www.curseforge.com/wow/addons/yatlas). Releases older than v0.9.4 (up to 0.9.1 for WoW 5.2) do not work with current clients.

## Maps

| Client | Maps |
|---|---|
| Classic Era | Eastern Kingdoms, Kalimdor |
| World of Warcraft: Forever | Eastern Kingdoms, Kalimdor, Zephras Isle |
| Anniversary (TBC) | Eastern Kingdoms, Kalimdor, Outland |
| Mists of Pandaria Classic | Eastern Kingdoms, Kalimdor, Outland, Northrend, Pandaria, Deepholm, Tol Barad, Isle of Thunder, Darkmoon Island |
| Retail | Eastern Kingdoms (with Quel'Thalas), Kalimdor, Outland, Northrend, Deepholm, Tol Barad, Pandaria, Isle of Thunder, Draenor, Broken Isles, Argus, Zandalar, Kul Tiras, Nazjatar, The Shadowlands, Zereth Mortis, Dragon Isles, The Forbidden Reach, Zaralek Cavern, Emerald Dream, Khaz Algar (surface and underground), Undermine, Siren Isle, K'aresh, Harandar, Voidstorm, Darkmoon Island |

## Usage

Yatlas has two views:

- **Normal view** works much like Atlas: a window you can move around. You can open it in three ways:
  - Click the minimap button.
  - Type `/yatlas`.
  - Press the key binding.
- **Large view** is a bigger, centred map window, shown like the world map. Open it with `/bigyatlas` or its key binding. Press Esc or the binding again to close it.

Both views use the same controls:

- Click and drag to move the map. Use the mouse wheel to zoom.
- Choose a map or jump to a zone from the drop-down menus at the top.
- Hover over a point to see a tooltip.
- **Goto Player** centres the map on your character. Shift-click it to keep following you as you move.
- The title bar has three buttons: one switches between the normal and the large view, keeping the current map and position, one locks the window in place, and one closes it. From v3.0.0 they are lined up with the frame on Classic Era, Anniversary and Mists of Pandaria Classic too.

In **Options**, you can choose whether the minimap button opens the normal or large view. Right-clicking the minimap button always opens the options.

The options have their own window, opened with the **Options** button on the map or a right-click on the minimap button. From v3.0.0, the same settings are also in the game's own options, under **Options → AddOns → Yatlas**. Both places change the same settings, so use whichever you prefer.

You can set the key bindings under **Key Bindings → AddOns → Yatlas** (Toggle Yatlas Frame, Toggle Large Yatlas Frame).

### Points on the map

- Towns and landmarks, read live from the game
- Towns on every continent of Retail and in the new zones of WoW Forever (from v3.1.0)
- Other place names, such as lakes, peaks, valleys and ruins, with a signpost icon (Retail and WoW Forever, from v3.1.0). They are off by default. When they are on, the names of places, towns and capitals are written under their icons where there is room, and hidden when you zoom far out.
- Dungeon and raid entrances, using the game's own icons
- Smaller settlements, with localized names. From v3.0.0, Okril'lon Hold in the Blasted Lands (Retail) is shown as Dreadmaul Hold while you are in the past version of the zone (Zidormi), and Bronzebeard Encampment in Silithus only appears in the past.
- Flight paths for your faction. Undiscovered ones are dimmed.
- Delve entrances (Retail), including today's bountiful delves.
- Skyriding race start points (Retail).
- Party and raid members

You can turn each type of point on or off from the options menu. Landmarks have a submenu with separate switches for instances, capitals, towns, place names (Retail and WoW Forever), travel (boats, zeppelins and portals, Retail) and other landmarks.

### Minimap terrain on the world map

From v2.0.0, on every supported client, Yatlas can draw the minimap terrain on the game's world map:

- On zone maps, the minimap tiles cover the illustrated art, whether you have explored the area or not. Quest areas, flight paths and the other map icons stay on top.
- **Continents** (from v3.0.0): continent maps show the terrain too. They are made of hundreds of tiles, so they can take a moment to appear. Towns are not shown there.
- The world map itself, dungeons, multi-floor maps and Khaz Algar keep the original art.
- **Timelines** (Retail, from v3.0.0): Tirisfal Glades, Arathi Highlands, the Blasted Lands, Silithus, Dustwallow Marsh (Theramore) and Darkshore show the terrain of the past or the present, depending on the version of the zone you are in (Zidormi).
- **Towns** (from v2.1.0): the towns and capitals of the Yatlas map are shown on top of the terrain, as house icons with the name in a tooltip (default), as names with a black outline, or not at all.
- **Place names** (Retail and WoW Forever, from v3.1.0): lakes, peaks, ruins and other named areas of the zone can be added in the same style. Off by default. Names do not overlap: larger areas go first, and smaller ones appear as you zoom in.
- **Open sea** (from v2.1.0): the game has no minimap tiles there, so Yatlas fills the gaps with the sea colour of the surrounding tiles. The void around Outland is filled with black (from v3.0.0). Argus, the Khaz Algar underground and the Burning Crusade zones around Azuremyst Isle and Quel'Thalas keep the original art there.
- The **Yatlas world map button** sits in the row of world map buttons (placed by Krowi_WorldMapButtons). Left-click it to turn the terrain on or off. Right-click it to open the Yatlas options. The icon is grey while the terrain is off and dimmed on maps that keep the original art.
- If **World Map Tracking Enhanced** is installed, its world map menu gets a Yatlas entry with the same switch, the choice of how towns are shown, the place names switch, and a link to the Yatlas options.

The options dialog has three settings for this: **Show minimap terrain on the world map** and **Show the Yatlas button on the world map** (both on by default), and **Towns on the world map** (Icons, Names or Off; Icons by default). On Retail and WoW Forever there is a fourth one, **Also show other place names on the world map** (off by default).

### Known limitations

- Graveyards are not shown. The client files no longer contain graveyard locations, so this feature stays off until a reliable source is found.
- The old integrations with Gatherer, MapNotes and CT_MapMod are not loaded.
- The game does not report your position inside dungeons and raids, so Yatlas cannot track you there.

## Installation

1. Download the latest release from [CurseForge](https://www.curseforge.com/wow/addons/yatlas) or from [GitHub Releases](https://github.com/arithmandar/Yatlas/releases).
2. Extract it into the AddOns folder of your client, for example `World of Warcraft\_retail_\Interface\AddOns\Yatlas\`, `_classic_` (Mists), `_anniversary_` or `_classic_era_`.
3. Restart the game or reload the UI, then enable Yatlas in the AddOns list.

## Repository layout

| Path | Contents |
|---|---|
| `Yatlas.toc` | Addon metadata and load order |
| `Bindings.xml` | Key bindings (must stay in the addon root folder) |
| `Libs/` | `Libs.xml` loads LibStub, CallbackHandler-1.0, LibDataBroker-1.1, LibDBIcon-1.0 and Krowi_WorldMapButtons; the libraries themselves are fetched by the packager (`.pkgmeta` externals) |
| `Core/` | `Compat.lua` (wrappers for the modern API), `Constants.lua` (client detection `YATLAS_CLIENT`, addon metadata, texture paths, backdrops), `Options.lua` (option defaults, migrations and handlers), `Core.lua` (slash commands and frame switching), `MapFrame.lua` (map drawing and frame logic), `Points.lua` (point framework) |
| `UI/` | Frames built in Lua: `Templates.lua` (frame/button/slider factories, hover tooltip), `Yatlas.lua` (normal and large frames), `OptionsFrame.lua` (options window and the panel in the game's own options), `Button.lua` (minimap button through LibDBIcon-1.0) |
| `Modules/` | Point sets loaded by `Modules/index.xml` (landmarks, flight paths, delves, races, players, ...) and `worldmap.lua` (minimap terrain, towns and sea fill on the world map, the world map button and the World Map Tracking Enhanced entry) |
| `Data/` | `Data.xml` loads `Common.lua` (shared data), one generated `mapdb.lua` + `mapdb2.lua` per client in `ClassicEra/`, `Forever/`, `TBC/`, `Mists/`, `Mainline/` (minimap tiles, map areas, instances, towns, flight paths; each file returns at once on other clients) and `Localize.lua` |
| `Locale/` | UI strings: enUS (default), deDE, esES/esMX, frFR, itIT, koKR, ptBR, ruRU, zhCN, zhTW |
| `Images/` | Addon textures and icons (BLP, TGA) |
| `tools/` | Python scripts that regenerate the map data, and the load test in `tools/uitest/` (not included in releases) |
| `Docs/` | Changelog, data sources and the CurseForge description |

## Map data

The map data is generated from the client DB2 tables and map files (WDT and ADT) of each supported build, which can be browsed on wago.tools: [1.15.9.71313](https://wago.tools/db2?build=1.15.9.71313), [2.5.6.71321](https://wago.tools/db2?build=2.5.6.71321), [5.5.4.71317](https://wago.tools/db2?build=5.5.4.71317), [1.60.1.71619](https://wago.tools/db2?build=1.60.1.71619) and [12.1.7.71586](https://wago.tools/db2?build=12.1.7.71586). [`Docs/DataSources.md`](Docs/DataSources.md) describes where each table comes from and the API changes. [`tools/README.md`](tools/README.md) explains how to regenerate the files in `Data/`.

## License

Yatlas is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License, version 2, as published by the Free Software Foundation.
It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even
the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See
[`LICENSE`](LICENSE) for the full text.

Yatlas was originally written by Boo Diddly and is maintained by arithmandar.

World of Warcraft and its textures, icons and map data are the property of Blizzard
Entertainment; they are read from the game client at run time and are not covered by this
license.
