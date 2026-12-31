# Yatlas ChangeLog

### v3.1.0 (Jan. 01, 2027)

**Towns**

- Retail: towns are now also shown on the newer continents, from Pandaria and Draenor to Khaz Algar and Midnight's Quel'Thalas, together with their capitals. Missing towns on the older continents were added too
- WoW Forever: the settlements of the new zones (Mount Hyjal, Riverglades, Shen'dralas and Zephras Isle) were added, together with missing settlements of the old world
- Mists of Pandaria Classic: the towns of Pandaria were added, with the Shrine of Seven Stars and the Shrine of Two Moons as capitals, together with missing towns on the older continents
- Classic Era and Burning Crusade Classic (Anniversary): missing settlements were added
- Retail and Mists of Pandaria Classic: removed old towns that no longer exist since the Cataclysm (Kolkar Village, The Talondeep Path, Mirage Raceway, Ironstone Camp, The Weathered Nook, Roguefeather Den, and Dalaran, which is now Dalaran Crater)
- Retail and Mists of Pandaria Classic: Magram Territory (Desolace), Valormok (Azshara) and Rut'theran Village (Teldrassil) are shown where they are now
- Every client: corrected the positions of Jaedenar (Felwood) and Grimtotem Compound (Feralas)

**Place names (every client)**

- New: other named areas such as lakes, peaks, valleys, ruins and farms can be shown with a signpost icon. They are off by default
- Yatlas map: switch on "Place names" in the landmarks submenu. The names of places, towns and capitals are then written under their icons, where there is room. They are hidden when you zoom far out
- World map: switch on "Also show other place names on the world map" in the options or in the World Map Tracking Enhanced menu. They follow the towns setting (icons, names or off)
- To keep the world map readable, only the names of the shown zone are used and names never overlap: towns and larger areas go first, and smaller ones appear as you zoom in
- Town names on the world map are at least 12 points high

**Fixes**

- Yatlas map: the check marks in the "Show points" menu no longer disappear while the menu is open, and its entries are drawn as check boxes

**Data tools**

- Data generator: finds the middle of each area in the terrain files, read from the installed game when it has the same build, and downloaded otherwise

### v3.0.0 (Dec. 31, 2026)

**World map: continents**

- The minimap terrain can now also be shown on continent maps (Kalimdor, Eastern Kingdoms, Outland, Northrend and so on), on every client, with the same option and world map button as the zone maps
- A continent has hundreds of map tiles, so it can take a moment to appear. Towns are only shown on zone maps, and Khaz Algar keeps the Blizzard art because its map shows two levels side by side

**World map: open sea**

- The colour of open sea now matches the map tiles around it in Kalimdor and the Eastern Kingdoms (it was too dark on every client except WoW Forever), and on Deepholm and Darkmoon Island in Mists of Pandaria Classic
- Areas without map tiles are now also filled in Retail's Eastern Kingdoms (sea) and in Outland (black void), instead of showing the Blizzard map

**Retail: zones with a past and a present (Zidormi)**

- Tirisfal Glades, Arathi Highlands, the Blasted Lands, Silithus, Dustwallow Marsh (Theramore) and Darkshore now show the terrain of the timeline you are in, on the Yatlas map and the world map
- Tirisfal Glades: your position and the world map terrain now also work in the present
- Blasted Lands: Okril'lon Hold is shown under its present name, and as Dreadmaul Hold while you are in the past
- Silithus: Bronzebeard Encampment is only shown while you are in the past, as it no longer exists in the present

**Options**

- The Yatlas options are now also in the game's own options panel (Options → AddOns → Yatlas), on every client. The separate options window stays; both show the same settings and stay in sync
- "Zoom to Player on Show", transparency and icon size are refreshed every time the options window opens

**Map window**

- Fixed: the close, lock and size buttons in the title bar were out of their slots on Classic Era, Burning Crusade Classic (Anniversary) and Mists of Pandaria Classic, in the normal and the large view

**Fixed towns**

- Hearthglen (Western Plaguelands) is shown at its correct position on every client; it was drawn too far west
- Dreadmaul Hold (Blasted Lands) is shown on Classic Era, Burning Crusade Classic (Anniversary) and WoW Forever; it was placed far outside the map

**Data tools**

- Data generator: writes the list of continent maps (`Yatlas_ContinentMaps`), skips retired `zzOLD` areas automatically, and has new options for continents (`continent_skip`, `continent_crop`) and timelines (`phase_maps`, `renamed_towns`, `past_towns`)
- `tools/worldmap_sea_colors.py` measures the tiles of each client's own build instead of the newest one

### v2.1.0 (Dec. 17, 2026)

- World map: the towns and capitals of the Yatlas map are shown over the minimap terrain on zone maps, as house icons with the name in a tooltip (default) or as names with a black outline, or not at all. Option "Towns on the world map" in the options dialog and in the World Map Tracking Enhanced menu
- World map: open sea without minimap tiles is filled with the sea colour of the tiles around it, instead of showing the hand drawn sea of the Blizzard map. Outland, Argus, the Khaz Algar underground and Retail's Eastern Kingdoms keep the Blizzard art there (their tiles have no single sea colour)
- The world map towns and the sea fill are available on every client: Classic Era, Burning Crusade Classic (Anniversary), Mists of Pandaria Classic, WoW Forever and Retail

### v2.0.0 (Dec. 17, 2026)

- World map: the Blizzard world map can show the minimap terrain on zone maps, drawn over the hand drawn art whether the area is explored or not (option "Show minimap terrain on the world map", on by default). World and continent maps, dungeons and multi-floor maps keep the Blizzard art
- World Map Tracking Enhanced: when it is installed, Yatlas adds its own entry to its world map button menu to toggle the minimap terrain, with a link to the Yatlas options
- World map: new Yatlas button on the world map (Krowi_WorldMapButtons, new embedded library): left-click toggles the minimap terrain, right-click opens the options. Option "Show the Yatlas button on the world map", on by default
- The world map terrain, the button and the World Map Tracking Enhanced entry are available on every client: Classic Era, Burning Crusade Classic (Anniversary), Mists of Pandaria Classic, WoW Forever and Retail

### v1.3.0 (Dec. 16, 2026)

- WoW Forever: added the entrances of the nine new dungeons (The Hall of Thanes, Ruins of Lordaeron, Excavation Site: Wetlands, City of Dalaran, The Drowned City, Krol'dok Stronghold, Alcaz Prison, Blackmaw Hold, The Shaper's Terrace) and the two new raids (Hyjal Summit, The Barrow Deeps, Winterspring and Mount Hyjal doors)
- WoW Forever: removed three retired Riverglades flight paths (`zzOLD` nodes) from the data
- Data generator: new `zone_entrances` option to place instance entrances from zone map coordinates

### v1.2.2 (Nov. 24, 2026)

- Added an option to open the large view with the minimap button; the normal view remains the default
- Display current transparency and icon size values next to their sliders
- Centralized option defaults, migrations and dialog handlers in `Core\Options.lua`

### v1.2.1 (Nov. 12, 2026)

- Updated LibDataBroker external url

### v1.2.0 (Nov. 11, 2026)

**Minimap button**

- The minimap button is now handled by LibDBIcon-1.0 (with LibDataBroker-1.1), so it follows square and other custom minimap shapes and can be managed by minimap button collector addons
- New icon: `Images\Icons\Yatlas.blp`
- Left-click opens Yatlas, right-click opens the options, drag (left button) moves the button
- The saved button visibility and position are carried over to the new button (`YatlasOptions.Minimap`)
- Also available as a LibDataBroker launcher (`Yatlas`) for broker display addons

### v1.1.2 (Nov. 08, 2026)

- Removed redundant old data

### v1.1.1 (Nov. 07, 2026)

- Added auto-packaging support for WowInterface archives

### v1.1.0 (Nov. 05, 2026)

**World of Warcraft: Forever**

- Yatlas now runs on World of Warcraft: Forever (1.60.1) with Eastern Kingdoms, Kalimdor and
  Zephras Isle, built from the Forever game files
- Instance entrances of the original dungeons and raids, flight paths, capitals and towns
- The new Forever dungeons are not shown yet: the game files have no entrance positions for them

**Internal**

- The frames are now built in Lua (`UI\Templates.lua`, `Yatlas.lua`, `OptionsFrame.lua`, `Button.lua`)
  instead of XML; map tile textures are created on demand; the map frame logic moved to `Core\MapFrame.lua`
- Less work in the background: map point rebuilds caused by game events (area POIs, flight paths,
  loading screens) are combined into one per frame and skipped while the map is closed, then done
  when it opens; atlas lookups are cached; group member icons are only restyled when they change
- The zone drop-down picks the smallest zone under the centre of the view, so it no longer changes
  between sessions where zones overlap
- Mainline / Forever: the "Travel" landmark category is also offered on Forever
- Fixed: icons in the map tooltip (landmarks, flight paths, delves) were drawn larger than their
  line on Retail and ran into the name and the next line; they are now centred in a fixed slot
- Fixed: after hovering a delve or a spot with several landmarks, the next tooltip icons could show
  as a blurry square (the reused tooltip line kept the crop of the previous icon)
- Fixed: hovering the top left corner of the map could list hidden points in the tooltip; group
  member positions could be drawn against the other Yatlas frame
- Fixed: thin lines between map tiles while panning, and stray coloured strips left at the right /
  bottom edge of the view after zooming out. The map is now a grid of full size tiles on a canvas
  that the view clips at its edges, instead of tiles cropped one by one
- Panning is lighter: within one map tile only the canvas moves (tile textures and map points are
  rebuilt only when the view crosses into another tile, zooms or changes map); points at the edge of
  the view are now cut off by the view instead of popping in and out
- Removed the unused MapNotes / GatherMate hooks (the GatherMate one would have broken that addon)
  and unused cursor coordinate code


### v1.0.0 (Oct. 26, 2026)

**One download for every client**

- Yatlas now runs on Retail (12.1.5), Mists of Pandaria Classic (5.5.4), Anniversary (2.5.6) and
  Classic Era (1.15.9). Each client uses map data built from its own game files
- On a client that is not supported, Yatlas shows a short message instead of Lua errors

**Maps**

- Retail: new maps for Draenor, Broken Isles, Argus, Zandalar, Kul Tiras, Nazjatar, The Shadowlands,
  Zereth Mortis, Dragon Isles, The Forbidden Reach, Zaralek Cavern, Emerald Dream, Khaz Algar
  (surface and underground), Undermine, Siren Isle, K'aresh, Harandar, Voidstorm, and Quel'Thalas
  on the Eastern Kingdoms map
- The map menu lists the maps in expansion order
- The map zooms out about four times further, and the mouse wheel and +/- buttons zoom in
  smoother steps
- The empty ocean filler tiles around the maps are gone

**Points on the map**

- Towns and capitals now show on every client, with the same icons as the world map; on Retail,
  capitals use the Alliance and Horde icons
- Retail: delve entrances, including bountiful delves
- Retail: skyriding race start points
- Landmarks can be filtered: instances, capitals, towns, travel (Retail: boats, zeppelins and
  portals) and other landmarks each have their own switch
- Tooltips show an extra line like the world map, for example "Undiscovered Flightpoint"
- Retail: dungeon, raid and flight path icons are sized to match the world map, and undiscovered
  flight paths are easier to see
- Retail: flight paths that depend on your character's progress (for example in Quel'Thalas or
  Teldrassil) only show when the world map shows them too
- The point menu always lists the point types in the same order

**Minimap button**

- New look: the world map icon in a round frame, like other minimap buttons
- Retail: the button circles the minimap correctly again

**Other**

- Yatlas is now licensed under the GNU General Public License, version 2

### v0.9.6 (Oct. 26, 2026)

- Reorganized the addon folders: Core/, Data/, UI/, Modules/ (was sets/), Images/ (was images/)
- Textures converted from TGA to BLP; texture paths now use Images\
- Bindings.xml stays in the addon root folder (WoW only loads it from there)
- New Core/Constants.lua collects the constants: addon metadata, texture paths, coordinate scale,
  frame option defaults and backdrops
- Title, version, author, website and release date now all come from the TOC
  (new ## Author, ## X-Credits for the original author Boo Diddly, and ## X-Date: @project-date-iso@); the author e-mail field was removed
- Player position uses the game's world map arrow (Interface\WorldMap\WorldMapArrow) and turns
  with the facing (GetPlayerFacing); position and facing update every 0.05 s while Yatlas is open
- Party and raid members use the game's WhiteCircle-RaidBlips dot in class colour
  (Icon-PartyUnit is kept only as a fallback)
- The big frame is now called the "large" frame in the key binding and tooltips (it is not fullscreen),
  in all 10 languages
- New tooltips for the lock/unlock button (shows the current state), the close buttons,
  the Show Points button (bottom right) and the zoom button (bottom left)
- New tooltips for Goto Player (in both frames; also shows when the map is following you)
  and the Options button
- Version text moved left so it no longer overlaps the switch, lock and close buttons
- Fixed: "Outland" was the only continent not localized in the map menu. It used uiMapID 101,
  which does not exist in 5.5.4; Outland is uiMapID 1467 there (987 is an orphan copy outside the
  world map tree). This also fixes the continent-level flight path and landmark lookups for Outland
- Fixed: pressing Esc in the large frame caused ADDON_ACTION_FORBIDDEN (RunBinding() is protected).
  The large frame no longer captures the keyboard; Esc closes it through the game's own panel handling,
  and the toggle and screenshot keys go straight to their normal bindings

### v0.9.5 (Oct. 26, 2026)

- Town names (Yatlas_towns2) are now localized from the client AreaTable
- Map icons use the game's own atlases: Dungeon (blue) / Raid (green) for instance entrances, poi-town for towns (old Yatlas icons kept as fallback)
- New point set: Flight Paths, from the client TaxiNodes.db2 (5.5.4.70579);
  names / discovered state from C_TaxiMap.GetTaxiNodesForMap when available,
  icons TaxiNode_Neutral / Horde / Alliance, only neutral and own-faction nodes shown
- Fixed: the Show Points menu toggles had no effect. The modern UIDropDownMenu
  switches the check mark before calling the handler, so the stored state was inverted
- Translations for all client languages: deDE, esES/esMX, frFR, itIT, koKR, ptBR, ruRU,
  zhCN, zhTW (new: esES, frFR, itIT, koKR, ptBR, ruRU, zhTW); deDE keys renamed from the
  obsolete YATLAS_OVERLAY_* to YATLAS_POINTS_*; TOC Notes in every language
- TOC Version is now @project-version@ (filled in by the packager; shows "dev" when unpackaged)
- New button to switch between the normal and the fullscreen view (keeps the map and
  the centre of the view); Blizzard UI-Panel-Bigger/SmallerButton textures
- Fixed: the map and zone menus of the fullscreen view (/bigyatlas) changed the hidden
  normal frame instead, because both menus were hard-wired to YatlasFrame
- Readme.md rewritten (usage, installation, repository layout, data and release notes); old Docs/README.txt removed

### v0.9.4 (Oct. 26, 2026)

- Map data regenerated for WoW MoP Classic 5.5.4.70579 (see Docs/DataSources-5.5.4.md)
- Yatlas_mapdb1 now stores minimap tile FileDataIDs read from the 5.5.4 WDT files
- Yatlas_mapareas rebuilt from UiMapAssignment (WorldMapArea no longer exists)
- Instance entrances rebuilt from AreaTrigger; MoP dungeons/raids added
- Graveyards disabled: WorldSafeLocs is server-side only, no client data source in 5.5.4
- Area / map / instance names localized from the client instead of LibBabble-SubZone-3.0
- Draenor removed; Deepholm, Tol Barad, Isle of Thunder and Darkmoon Island added
- Minimap tiles drawn with CLAMP wrap and pixel snapping disabled to avoid seams
- Tile data cross-checked against DandyMap 1.6.3 data (tools/compare_dandymap.py)
- API migration for the modern Classic client (new Compat.lua):
  - player / party / raid positions from UnitPosition (C_Map fallback)
  - landmarks from C_AreaPoiInfo instead of GetMapLandmarkInfo
  - GetMapInfo / SetMapZoom / WORLD_MAP_UPDATE removed; GROUP_ROSTER_UPDATE
  - BackdropTemplate, SOUNDKIT, C_AddOns.GetAddOnMetadata, C_Minimap.GetPOITextureCoords
  - OnKeyDown / OnEvent no longer use the global arg1
  - fixed undefined YF_GetZoneIDs and a leaked global
- TOC Interface 50504; LibBabble-SubZone-3.0 / AceLocale-3.0 / LibStub removed

### v0.9.1 (Feb. XX, 2013)

- TOC update to support WoW 5.2

### v0.9.0 (September XX, 2012)

- TOC update to support WoW 5.0

### v0.8.5 (August 15, 2011)

- Tag for official release

### v0.8.5 beta 2 (July 17, 2011)

- Enable no-libs packaging in CurseForge

### v0.8.5 beta 1 (June 28, 2011) - never release

- TOC update to support WoW 4.2

### v0.8.4 beta 1, 2 (June 08, 2011)

- Map data update to WoW 4.1

### v0.8.3 (8/5/2009)

- Updated world map for 3.2

### v0.8.0 (12/24/2008)

Update for WoW 3.0 (smexy)

- Quick and dirty updates to make it work again, not sure if all bugs have been burnt.

### v0.7.8 (11/25/2007)

- Update for WoW 2.3.x  As a result of updating, the complete area ids are no longer stored, and thus the detection of the current zone is less accurate.
- Update German localization (blackrat)

### v0.7.7 (07/16/2007)

- Update for WoW 2.1.x
- NOTE: Much of the support for other AddOns might not work at this point in time.

### v0.7.6 (01/09/2007)

- Update for WoW 2.0.3
- Update German localization (Singler)

### v0.7.5 (12/26/2006)

- Fix a bug with CT_MapMod support

### v0.7.4 (12/24/2006)

- Update for WoW 2.0

### v0.7.3 (08/24/2006)

- Fix the fullscreen window on certain screen resolutions

### v0.7.2 (08/22/2006)

- Update map information for 1.12

### v0.7.1 (06/23/2006)

- Minor bugfixes (Reported by Hevanus, Maniacski)
- Fix German localization (PsyZo, AbuDun)

### v0.7 (06/21/2006)

- Rewrite of point handling code for consistancy and expandability, including a way to setup points specifically to be moved.
- Add Party and Raid positions
- Add some raid boss data in backend (not yet used!)
- Button+pulldown for zooming without a mouse scrollwheel
- New tooltip that shows icons in addition to names.
- The main YatlasFrame's popout has been removed in favor of a seperate options window, and mouseover point tooltips.
- Runtime generation of point frames instead of preallocating.
- Goto button will now continuously track if shift clicked.
- Addition of an option to automatically seek player on show.
- myAddOns data will now correctly show release date
- Minor bugfixes
- Minor xml validity fixes
- Some of the icons have been tweaked.
- Addition of a new README.txt file
- German localization added (antikleia.wow@ffohol.de)
- Update map table for WoW 1.11
- Drastically decrease the size of the generated map table

### v0.6.3 (03/28/2006)

- Fix an issue where Gatherer minimap icons would become misplaced if the Yatlas frame was open.
- Update map table for WoW 1.10

### v0.6.2 (01/16/2006)

- Fix bug where jump to player would fail to find the player.

### v0.6.1 (01/06/2006)

- Fix bug where the fullscreen yatlas view would partially fall offscreen at some resolutions.
- Fix bug where player location would not be updated properly
- Fix bug where position slider tooltip would show when it shouldn't
- Update the slider when the mouse is dragged.

### v0.6 (01/06/2006)

- Add a dropdown to control which points to show
- Add myAddons support
- Modularize the way "overlays" work
- Make icons resizable
- In the normal YatlasFrame, clicking on points on the lengend causes them to blink on the map.
- Switch from using POI data to getting landmarks data during runtime.  Add extra points by hand.
- Add a option to display cursor coordinates in the YatlasFrame
- Fix a bug for when the map would be dragged, closed, then reopened, the map would continue being "stuck" to the cursor
- Add zooming using the mouse scroll button
- Make it easier to create new Yatlas Frames
- Add a "Big" world map view.  This is similar to the World Map window ('m' key).  To show either use the /bigyatlas command or set the key binding.
- Increase the number of displayable points
- Minor speed increases by lazily generating area ids, and not querying for them while dragging the map.
- Add compatibility for WoW 1.9
- Show CTMapMod points

### v0.5 (10/26/2005)

- Show player's location (backend partially exists for raid/party members)
- Add a button to allow jumping to the player's location
- Dropdown bugfixes.
- Pull data "on the fly" from MapNotes and Gatherer.
- Allow map movement by left mouse button as well as right now.
- Right-clicking and dragging on the minimap button moves it around.
- Show graveyards
- Increase number of textures and properly handle having a limit of textures.

### v0.4 (10/11/2005)

- Introduction of this ChangeLog.
- Add key binding.
- Add alpha transparency.
- Add a pulldown for zones to replace the zone text field.
- Update textures translation table for WoW 1.8 content patch.
- Other minor bug fixes.
