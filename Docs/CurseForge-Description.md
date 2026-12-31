<!--
CurseForge project page text for Yatlas (project ID 2172).
Summary field (short description):
  Yet another atlas: browse the whole world on minimap terrain in Retail, Mists of Pandaria Classic, Anniversary, Classic Era and WoW Forever, with dungeon and raid entrances, towns and group members, and show that terrain on the world map too.
Paste everything below the line into the CurseForge description editor (Markdown mode).
-->

---

# Yatlas

**Yet another atlas: browse the whole world at minimap detail.**

Yatlas draws the world from the game's own minimap terrain tiles instead of the illustrated world map. You get a seamless, zoomable, top-down view of every continent, with the real terrain, roads and coastlines you see on your minimap.

The same terrain can also replace the illustrated art of the game's own world map on zone and continent maps, so the world map shows what your minimap shows, explored or not.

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

Version 1.0.0 adds Retail, Anniversary and Classic Era. The map data of every client is rebuilt from that client's own files.

## Maps

| Client | Maps |
|---|---|
| Classic Era | Eastern Kingdoms, Kalimdor |
| Anniversary (TBC) | Eastern Kingdoms, Kalimdor, Outland |
| WoW Forever | Eastern Kingdoms, Kalimdor, Zephras Isle |
| Mists of Pandaria Classic | Eastern Kingdoms, Kalimdor, Outland, Northrend, Pandaria, Deepholm, Tol Barad, Isle of Thunder, Darkmoon Island |
| Retail | Eastern Kingdoms (with Quel'Thalas), Kalimdor, Outland, Northrend, Deepholm, Tol Barad, Pandaria, Isle of Thunder, Draenor, Broken Isles, Argus, Zandalar, Kul Tiras, Nazjatar, The Shadowlands, Zereth Mortis, Dragon Isles, The Forbidden Reach, Zaralek Cavern, Emerald Dream, Khaz Algar (surface and underground), Undermine, Siren Isle, K'aresh, Harandar, Voidstorm, Darkmoon Island |

## Features

- **Two views**
  - **Normal view:** a movable window, similar to Atlas. Open it with the minimap button, `/yatlas`, or a key binding.
  - **Large view:** a bigger map window, shown like the world map. Open it with `/bigyatlas` or a key binding. Press Esc or the binding again to close it.
  - **Title bar buttons:** switch between the two views, lock the window in place, or close it. They now line up with the frame on Classic Era, Anniversary and Mists of Pandaria Classic too (fixed in v3.0.0).
- **Navigation:** click and drag to pan, use the mouse wheel to zoom, and pick a map or jump to a zone from the drop-down menus.
- **Goto Player:** click to centre the map on your character. Shift-click to keep following you as you move. The option "Zoom to Player on Show" centres on you every time the map opens.
- **Party and raid members** are shown on the map in real time.
- **Points of interest:**
  - Towns and landmarks, read live from the game
  - Towns on every continent of Retail and in the new zones of WoW Forever (new in v3.1.0)
  - Other place names, such as lakes, peaks, valleys and ruins, with a signpost icon (Retail and WoW Forever, new in v3.1.0). They are off by default. When they are on, the names of places, towns and capitals are written under their icons where there is room, and hidden when you zoom far out
  - Dungeon and raid entrances for every supported client
  - Smaller settlements and flight-path towns. In the Blasted Lands (Retail), Okril'lon Hold is shown as Dreadmaul Hold while you are in the past version of the zone, and Bronzebeard Encampment in Silithus only appears in the past (new in v3.0.0)
  - Flight paths for your faction, with undiscovered ones dimmed
  - Delve entrances (Retail), including today's bountiful delves
  - Skyriding race start points (Retail)
- **Tooltips** when you hover over a point.
- **Minimap terrain on the world map** (new in v2.0.0, all supported clients):
  - On zone maps, the minimap terrain is drawn over the illustrated map art, whether you have explored the area or not. Quest areas, flight paths and other map icons stay on top.
  - **Continents** (new in v3.0.0): continent maps show the terrain too. They are made of hundreds of tiles, so they can take a moment to appear.
  - The world map itself, dungeons, multi-floor maps and Khaz Algar keep the original art.
  - **Timelines** (Retail, new in v3.0.0): Tirisfal Glades, Arathi Highlands, the Blasted Lands, Silithus, Dustwallow Marsh (Theramore) and Darkshore show the terrain of the past or the present, depending on the version of the zone you are in (Zidormi).
  - **Towns** (new in v2.1.0): the towns and capitals of the Yatlas map appear on top of the terrain, as house icons with the name in a tooltip (default), as outlined names, or not at all.
  - **Place names** (Retail and WoW Forever, new in v3.1.0): lakes, peaks, ruins and other named areas of the zone can be added in the same style. Off by default. Names do not overlap: larger areas go first, and smaller ones appear as you zoom in.
  - **Open sea** (new in v2.1.0): where the game has no minimap tiles, Yatlas fills the gaps with the sea colour of the surrounding tiles, so coastlines no longer end in illustrated sea.
  - **Yatlas world map button:** left-click turns the terrain on or off, right-click opens the Yatlas options. The button lines up with the other world map buttons (Krowi_WorldMapButtons) and can be hidden in the options.
  - **World Map Tracking Enhanced:** if it is installed, its world map menu gets a Yatlas entry to turn the terrain on or off and to choose how towns and place names are shown, with a link to the Yatlas options.
- **Options:** transparency, icon size, which point types to show (landmarks split into instances, capitals, towns, place names, travel and other), the minimap button and its position, the minimap terrain on the world map, how towns and place names are shown on it, and the world map button.
  - Open the options window with the **Options** button on the map or by right-clicking the minimap button.
  - The same settings are also in the game's own options, under **Options → AddOns → Yatlas** (new in v3.0.0).

## Key bindings

Under **Key Bindings → AddOns → Yatlas**:

- Toggle Yatlas Frame
- Toggle Large Yatlas Frame

## Known limitations

- **Graveyards are not shown.** Graveyard locations are no longer in the client data, so this feature is turned off until a reliable source is found.
- **No support for Gatherer, MapNotes or CT_MapMod.** Those integrations were written for addons that are no longer maintained, and they are not loaded.
- The world map terrain covers zone and continent maps, except Khaz Algar. Towns are shown on zone maps only. On Argus, in the Khaz Algar underground and around Azuremyst Isle and Quel'Thalas (Burning Crusade zones), areas without map tiles still show the illustrated map.
- Inside dungeons and raids, positions are not available, so the map does not track you there.

## Feedback and source

- Source code and issue tracker: [github.com/arithmandar/Yatlas](https://github.com/arithmandar/Yatlas)
- Please report bugs on GitHub. Include your client version and the full Lua error text, for example from BugSack.

## Credits

- Original author: Boo Diddly
- Maintained by arithmandar

## License

Yatlas is released under the [GNU General Public License, version 2](https://github.com/arithmandar/Yatlas/blob/main/LICENSE).
