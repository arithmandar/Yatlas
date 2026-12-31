-- Minimap terrain on the Blizzard world map (every client Yatlas has map data for: Classic Era,
-- TBC Anniversary, Mists Classic, WoW Forever and Retail, all use the MapCanvas world map).
--
-- The minimap tiles of the zone or continent shown in WorldMapFrame are drawn over the hand drawn
-- map art, whether the area is explored or not. Covered are zone maps (Enum.UIMapType.Zone) that
-- are not part of a map group (multi-floor maps), have world coordinates and have minimap tiles in
-- Yatlas_mapdb1, and the continents of Yatlas_ContinentMaps. Every other map (world, dungeons,
-- micro and orphan maps, and Khaz Algar, whose map shows two levels side by side) keeps the
-- Blizzard art.
--
-- A continent takes 400 to 1400 tiles (130 KB each, 34 KB on Era, TBC and Mists) where a zone
-- takes a few dozen. The client loads them in the background; they are released when the map
-- closes or changes.
--
-- The tiles sit on a plain frame on the map canvas (WorldMapFrame:GetCanvas()), at the frame
-- level the pin frame levels manager reserves for the exploration overlays, plus their range,
-- so they cover the art and the exploration overlays but stay below the fog of war, the quest
-- blobs and every pin. Nothing is registered with the map (no data provider, no pin pool), and
-- the Blizzard tables are only read, to keep the world map free of taint.
--
-- Option: YatlasOptions.WorldMapTerrain (nil = on), "Show minimap terrain on the world map".
-- Also adds a world map button (Krowi_WorldMapButtons) and an entry in the World Map Tracking
-- Enhanced menu to toggle it, see below.

if not YATLAS_WORLDMAP_TERRAIN then
    return
end

local TILE = YATLAS_MINI2BIG_X
-- Open sea: the minimap tiles have no file where the WDT has no ADT. The tiles next to these
-- holes end in a flat sea colour of their continent, so a plain colour behind the tiles
-- fills the holes without seams instead of letting the hand drawn sea of the Blizzard map show through.
-- The colours (RGB 0-255) are the median of the 4 pixel strips facing the holes, measured on up
-- to 8 tiles per continent of each client (30 for Azeroth and Kalimdor; wago.tools, Dec. 2026,
-- tools/worldmap_sea_colors.py). Continents without one flat colour (80% of the strips within 6
-- steps of the median) are left out and keep the Blizzard art: Argus and 2601 (Khaz Algar
-- underground). The tile map of Outland (Expansion01) also has Azuremyst Isle and Quel'Thalas, east
-- of the empty tile column 39: the void around Outland is black, those two keep the Blizzard art.
local SEA_COLORS = {
    ["Azeroth"]             = {0, 29, 40},
    ["Kalimdor"]            = {0, 29, 40},
    ["Expansion01"]         = {0, 0, 0},        -- Outland only, see OUTLAND_END
    ["Northrend"]           = {29, 58, 90},
    ["Deephome"]            = {109, 112, 109},  -- Deepholm: the rock around the map
    ["TolBarad"]            = {0, 0, 13},
    ["HawaiiMainLand"]      = {5, 20, 24},      -- Pandaria
    ["MoguIslandDailyArea"] = {2, 2, 2},        -- Isle of Thunder
    ["DarkmoonFaire"]       = {29, 57, 90},
    ["Draenor"]             = {8, 26, 61},
    ["Troll Raid"]          = {0, 29, 40},
    ["Zandalar"]            = {0, 29, 40},
    ["KulTiras"]            = {0, 29, 40},
    ["Nazjatar"]            = {0, 29, 40},
    ["AbandonedMines"]      = {0, 29, 40},
    ["2222"]                = {0, 0, 0},
    ["2374"]                = {109, 112, 109},  -- Zereth Mortis
    ["2444"]                = {0, 29, 40},
    ["2454"]                = {0, 0, 0},
    ["2548"]                = {0, 29, 40},
    ["2552"]                = {16, 42, 69},
    ["2570"]                = {32, 53, 77},
    ["2694"]                = {0, 0, 0},
    ["2706"]                = {0, 0, 0},
    ["2738"]                = {0, 0, 0},
    ["2771"]                = {0, 0, 0},
    ["2991"]                = {0, 0, 0},        -- Forever: Zephras Isle
}
if(YATLAS_CLIENT.isForever) then
    -- Forever has darker tiles of the old continents
    SEA_COLORS["Azeroth"] = {5, 6, 6}
    SEA_COLORS["Kalimdor"] = {5, 6, 6}
elseif(YATLAS_CLIENT.isMists) then
    SEA_COLORS["Deephome"] = {240, 244, 240}
    SEA_COLORS["DarkmoonFaire"] = {53, 74, 64}
end

-- tile columns of Expansion01 west of this one are Outland
local OUTLAND_END = 40

-- the sea colour (r, g, b 0-1) of a Yatlas map directory, nil = no fill; col0, col1 = the tile
-- columns shown
function Yatlas_WorldMapSeaColor(dir, col0, col1)
    if(dir == "Expansion01" and not (col0 and (col0 + col1) / 2 < OUTLAND_END)) then
        return nil
    end
    local c = YATLAS_WORLDMAP_SEAFILL and SEA_COLORS[dir]
    if(c) then
        return c[1] / 255, c[2] / 255, c[3] / 255
    end
end
local LEVEL_BELOW = "PIN_FRAME_LEVEL_MAP_EXPLORATION"

local overlay           -- the frame on the canvas
local textures = {}     -- tile textures, created on demand
local hooked = false
local createbutton      -- the world map button, below
local refreshtowns      -- the towns, below

function Yatlas_WorldMapTerrainEnabled()
    return YatlasOptions == nil or YatlasOptions.WorldMapTerrain ~= false
end

-- the parts of a map to draw are layers {dir, col0, row0, col1, row1, x0, y0, x1, y1, phase = tiles}:
-- the tile rectangle of a Yatlas map directory and where it is on the map (0-1), later ones on top

-- world position of a normalized map position as Yatlas tile coordinates (column, row)
local function tilepos(uimap, x, y)
    local instance, world = C_Map.GetWorldPosFromMapPos(uimap, CreateVector2D(x, y))
    if(instance == nil or world == nil) then
        return nil
    end
    local wx, wy = world:GetXY()
    -- bigx = world Y, bigy = world X (Core\Compat.lua)
    local col, row = Yatlas_Big2Mini_Coord(wy, wx)
    return instance, col, row
end

-- a continent; some show land of another tile map (Azuremyst Isle, Tol Barad), a layer of its own
local function continentlayers(uimap)
    local layers = {}
    for i, v in ipairs(Yatlas_ContinentMaps[uimap]) do
        local dir, col0, row0, col1, row1, x0, y0, x1, y1 = unpack(v)
        -- the part inside the map
        local tw, th = (x1 - x0) / (col1 - col0), (y1 - y0) / (row1 - row0)
        if(x0 < 0) then col0, x0 = col0 - x0 / tw, 0 end
        if(y0 < 0) then row0, y0 = row0 - y0 / th, 0 end
        if(x1 > 1) then col1, x1 = col1 - (x1 - 1) / tw, 1 end
        if(y1 > 1) then row1, y1 = row1 - (y1 - 1) / th, 1 end
        layers[i] = {dir, col0, row0, col1, row1, x0, y0, x1, y1, phase = Yatlas_GetPhaseTiles(dir)}
    end
    return layers
end

-- the layers of a ui map and whether it is a continent, nil when the map is not covered
local function maplayers(uimap)
    if(uimap and Yatlas_ContinentMaps[uimap]) then
        return continentlayers(uimap), true
    end
    if(uimap == nil or not (C_Map and C_Map.GetMapInfo and C_Map.GetWorldPosFromMapPos)) then
        return nil
    end

    local info = C_Map.GetMapInfo(uimap)
    local zone = Enum and Enum.UIMapType and Enum.UIMapType.Zone or 3
    if(info == nil or info.mapType ~= zone) then
        return nil
    end
    -- multi-floor maps (and their single floors) belong to a map group
    if(C_Map.GetMapGroupID and C_Map.GetMapGroupID(uimap)) then
        return nil
    end

    local inst0, col0, row0 = tilepos(uimap, 0, 0)
    local inst1, col1, row1 = tilepos(uimap, 1, 1)
    if(inst0 == nil or inst0 ~= inst1 or not (col1 > col0 and row1 > row0)) then
        return nil
    end

    local dir = Yatlas_MapIDToDirectory(inst0)
    if(dir == nil or Yatlas_mapdb1[dir] == nil) then
        return nil
    end

    -- the present version of a zone with two timelines has tiles of its own: it is either another
    -- ui map (the map shown decides) or the same one (the timeline of the player decides)
    local phase = Yatlas_PhaseMaps[inst0]
    return {{dir, col0, row0, col1, row1, 0, 0, 1, 1,
             phase = phase and phase.tiles or Yatlas_GetPhaseTiles(dir, true)}}, false
end

local function gettexture(i)
    local tex = textures[i]
    if(tex == nil) then
        tex = overlay:CreateTexture(nil, "BACKGROUND")
        -- no seams between neighbouring tiles
        if(tex.SetSnapToPixelGrid) then
            tex:SetSnapToPixelGrid(false)
            tex:SetTexelSnappingBias(0)
        end
        textures[i] = tex
    end
    return tex
end

-- hide the unused tiles and drop their textures, a continent holds more than 100 MB
local function releasefrom(i)
    while(textures[i]) do
        textures[i]:Hide()
        textures[i]:SetTexture(nil)
        i = i + 1
    end
end

-- draws a layer, returns the index of the next free tile texture
local function drawlayer(layer, level, i, width, height)
    local dir, col0, row0, col1, row1, left, top, right, bottom = unpack(layer)
    local tiles, phasetiles = Yatlas_mapdb1[dir], layer.phase
    local tw, th = width * (right - left) / (col1 - col0), height * (bottom - top) / (row1 - row0)

    for col = math.floor(col0), math.ceil(col1) - 1 do
        -- the part of this tile column inside the map: x0..x1 in tile coordinates
        local x0, x1 = math.max(col, col0), math.min(col + 1, col1)
        for row = math.floor(row0), math.ceil(row1) - 1 do
            local y0, y1 = math.max(row, row0), math.min(row + 1, row1)
            local key = format("%.2dx%.2d", col, row)
            local tile = phasetiles and phasetiles[key] or tiles[key]
            -- no tile (open sea): the sea fill or the Blizzard art shows through
            if(tile and x1 > x0 and y1 > y0) then
                local tex = gettexture(i)
                if(type(tile) == "number") then
                    tex:SetTexture(tile, "CLAMP", "CLAMP")
                else
                    tex:SetTexture(YATLAS_MINIMAP_PATH..dir.."\\"..tile[1])
                end
                tex:SetDrawLayer("BACKGROUND", level)
                tex:SetTexCoord(x0 - col, x1 - col, y0 - row, y1 - row)
                tex:ClearAllPoints()
                tex:SetPoint("TOPLEFT", overlay, "TOPLEFT",
                             width * left + (x0 - col0) * tw, -(height * top + (y0 - row0) * th))
                tex:SetSize((x1 - x0) * tw, (y1 - y0) * th)
                tex:Show()
                i = i + 1
            end
        end
    end
    return i
end

local function refresh()
    -- a closed map is drawn when it opens (OnShow)
    if(overlay == nil or not WorldMapFrame:IsShown()) then
        return
    end

    local map = WorldMapFrame
    local canvas = map:GetCanvas()
    local layers, continent
    if(Yatlas_WorldMapTerrainEnabled()) then
        layers, continent = maplayers(map:GetMapID())
    end
    local width, height = canvas:GetWidth(), canvas:GetHeight()

    if(layers == nil or not (width and width > 0 and height and height > 0)) then
        overlay:Hide()
        refreshtowns()
        return
    end

    local manager = map.GetPinFrameLevelsManager and map:GetPinFrameLevelsManager()
    if(manager and manager.GetFrameLevelStart) then
        -- GetFrameLevelRange is mainline only (Retail, Forever), the level has a range of 1 everywhere
        local range = manager.GetFrameLevelRange and manager:GetFrameLevelRange(LEVEL_BELOW) or 1
        local level = manager:GetFrameLevelStart(LEVEL_BELOW) + range
        overlay:SetFrameLevel(level)
    end

    local i = 1
    for level, layer in ipairs(layers) do
        i = drawlayer(layer, level, i, width, height)
    end
    releasefrom(i)

    -- one colour behind all the tiles
    local seaR, seaG, seaB = Yatlas_WorldMapSeaColor(layers[1][1], layers[1][2], layers[1][4])
    if(seaR) then
        overlay.sea:SetColorTexture(seaR, seaG, seaB, 1)
    end
    overlay.sea:SetShown(seaR ~= nil)
    overlay:SetShown(i > 1)

    -- no towns on continents, there are too many
    if(i > 1 and not continent) then
        local dir, col0, row0, col1, row1 = unpack(layers[1])
        refreshtowns(map:GetMapID(), dir, col0, row0, col1, row1, width, height)
    else
        refreshtowns()
    end
end

function Yatlas_WorldMapTerrainRefresh()
    refresh()
end

function Yatlas_SetWorldMapTerrainEnabled(on)
    YatlasOptions.WorldMapTerrain = on and true or false
    Yatlas_WorldMapTerrainRefresh()
    if(Yatlas_WorldMapButtonRefresh) then
        Yatlas_WorldMapButtonRefresh()
    end
end

local function setup()
    if(hooked or WorldMapFrame == nil or WorldMapFrame.GetCanvas == nil) then
        return
    end
    hooked = true

    local canvas = WorldMapFrame:GetCanvas()
    overlay = CreateFrame("Frame", "YatlasWorldMapTerrain", canvas)
    overlay:SetAllPoints(canvas)
    overlay:EnableMouse(false)
    overlay:Hide()
    overlay.sea = overlay:CreateTexture(nil, "BACKGROUND", nil, -8)
    overlay.sea:SetAllPoints(overlay)
    -- also when the world map closes; OnShow (below) draws them again
    overlay:SetScript("OnHide", function() releasefrom(1) end)

    -- OnMapChanged: every map change, also when the map opens. OnCanvasSizeChanged: the canvas is
    -- resized for the new map art and when the map is maximized / minimized.
    hooksecurefunc(WorldMapFrame, "OnMapChanged", refresh)
    if(WorldMapFrame.OnCanvasSizeChanged) then
        hooksecurefunc(WorldMapFrame, "OnCanvasSizeChanged", refresh)
    end
    WorldMapFrame:HookScript("OnShow", refresh)
    -- the towns keep their size when the map is zoomed
    if(WorldMapFrame.OnCanvasScaleChanged) then
        hooksecurefunc(WorldMapFrame, "OnCanvasScaleChanged", function()
            if(Yatlas_WorldMapTownsRescale) then
                Yatlas_WorldMapTownsRescale()
            end
        end)
    end

    createbutton()
end

local eventframe = CreateFrame("Frame")
eventframe:RegisterEvent("ADDON_LOADED")
eventframe:RegisterEvent("PLAYER_LOGIN")
eventframe:SetScript("OnEvent", function(self, event, name)
    -- Blizzard_WorldMap is usually loaded before Yatlas, ADDON_LOADED covers a late load
    if(event == "PLAYER_LOGIN" or name == "Blizzard_WorldMap") then
        setup()
        if(hooked) then
            self:UnregisterAllEvents()
        end
    end
end)

-- ---------------------------------------------------------------------------
-- Towns on the world map (YATLAS_WORLDMAP_TOWNS, every client with the world map terrain)
--
-- The minimap terrain covers the names printed on the hand drawn map art, so the towns Yatlas
-- shows in its own map frame (Yatlas_cities: capitals and towns of AreaPOI.db2, Yatlas_towns2:
-- the hand picked list) are put back on the zone map, only where the terrain is drawn:
--   "icon" (default) the house icon of the Yatlas map frame, the name in a tooltip
--   "label" the town name as text
--   "none"  nothing
-- Towns the world map already shows as an area POI are skipped. The towns use plain frames on
-- the canvas, above the terrain and the map highlight, below the dungeon entrances, flight
-- paths and every other pin. They do not take mouse clicks, so the map can still be dragged.
-- Option: YatlasOptions.WorldMapTowns (nil = "icon").
--
-- The other place names (Yatlas_places: lakes, peaks, ruins ...) can be added in the same style with
-- YatlasOptions.WorldMapPlaces (nil = off), on the clients that have them. Only the names of the shown
-- zone are used, and a name that would touch a town or a bigger area is left out until the map is
-- zoomed in far enough (layouttowns).
-- ---------------------------------------------------------------------------

local TOWN_LEVEL = "PIN_FRAME_LEVEL_DIG_SITE"
local townframe
local townpins = {}
local TOWN_ATLAS, CITY_ATLAS = "poi-town", "poi-majorcity"
local TOWN_ICON, CITY_ICON, PLACE_ICON = 14, 18, 13
local MIN_FONT = 12                    -- smaller text is hard to read
local GAP_LABEL_X, GAP_LABEL_Y = 16, 8 -- free space around a place name / icon
local GAP_ICON = 12
local towncount = 0                    -- pins in use, in order of priority

function Yatlas_WorldMapTownsMode()
    if(not YATLAS_WORLDMAP_TOWNS) then
        return "none"
    end
    local mode = YatlasOptions and YatlasOptions.WorldMapTowns
    if(mode == "label" or mode == "none") then
        return mode
    end
    return "icon"
end

function Yatlas_SetWorldMapTownsMode(mode)
    YatlasOptions.WorldMapTowns = mode
    Yatlas_WorldMapTerrainRefresh()
end

function Yatlas_WorldMapPlacesEnabled()
    return YATLAS_WORLDMAP_TOWNS and next(Yatlas_places) ~= nil
        and YatlasOptions ~= nil and YatlasOptions.WorldMapPlaces == true
end

function Yatlas_SetWorldMapPlacesEnabled(on)
    YatlasOptions.WorldMapPlaces = on and true or false
    Yatlas_WorldMapTerrainRefresh()
end

local function townscale()
    local scale = WorldMapFrame.GetCanvasScale and WorldMapFrame:GetCanvasScale()
    return (scale and scale > 0) and (1 / scale) or 1
end

local function fontobject(name, fallback)
    return rawget(_G, name) or rawget(_G, fallback) or GameFontHighlightSmall
end

local function town_onenter(self)
    if(self.name) then
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:SetText(self.name, 1, 1, 1)
        GameTooltip:Show()
    end
end

local function town_onleave(self)
    if(GameTooltip:IsOwned(self)) then
        GameTooltip:Hide()
    end
end

local function gettownpin(i)
    local pin = townpins[i]
    if(pin == nil) then
        pin = CreateFrame("Frame", nil, townframe)
        pin.Icon = pin:CreateTexture(nil, "ARTWORK")
        pin.Icon:SetAllPoints(pin)
        pin.Label = pin:CreateFontString(nil, "OVERLAY")
        pin.Label:SetPoint("CENTER")
        pin:SetScript("OnEnter", town_onenter)
        pin:SetScript("OnLeave", town_onleave)
        townpins[i] = pin
    end
    return pin
end

local function placetown(pin, scale)
    local width, height = townframe:GetWidth(), townframe:GetHeight()
    pin:SetScale(scale)
    pin:ClearAllPoints()
    pin:SetPoint("CENTER", townframe, "TOPLEFT", width * pin.nx / scale, -height * pin.ny / scale)
end

-- Place all pins. The towns are always shown, a place name only where it has room.
local function layouttowns()
    local scale = townscale()
    local width, height = townframe:GetWidth() / scale, townframe:GetHeight() / scale
    local gapx, gapy = GAP_LABEL_X, GAP_LABEL_Y
    if(Yatlas_WorldMapTownsMode() == "icon") then
        gapx, gapy = GAP_ICON, GAP_ICON
    end

    local shown = {}
    for i = 1, towncount do
        local pin = townpins[i]
        local x, y = width * pin.nx, height * pin.ny
        local free = true
        if(pin.place) then
            for _, other in ipairs(shown) do
                if(math.abs(x - other.x) < (pin.w + other.w) / 2 + gapx and
                        math.abs(y - other.y) < (pin.h + other.h) / 2 + gapy) then
                    free = false
                    break
                end
            end
        end
        if(free) then
            shown[#shown + 1] = pin
            pin.x, pin.y = x, y
            placetown(pin, scale)
        end
        pin:SetShown(free)
    end
end

function Yatlas_WorldMapTownsRescale()
    if(townframe == nil or not townframe:IsShown()) then
        return
    end
    layouttowns()
end

local function isinside(uimap, parent)
    for _ = 1, 10 do
        if(uimap == parent) then
            return true
        end
        local info = uimap and uimap > 0 and C_Map.GetMapInfo(uimap)
        if(not info) then
            return false
        end
        uimap = info.parentMapID
    end
    return false
end

-- function(AreaTable ID of a zone): is it (part of) the shown map? Maps that are not in the data
-- (the other version of a zone, for example) accept every zone.
local function zonefilter(uimap, dir)
    local uimaps = Yatlas_UiMapIds[dir] or {}
    local known = false
    for _, id in pairs(uimaps) do
        known = known or id == uimap
    end
    local cache = {}
    return function(zone)
        local id = zone and uimaps[zone]
        if(not known or not id or zone == 0) then
            return true
        end
        if(cache[id] == nil) then
            cache[id] = isinside(id, uimap) or isinside(uimap, id)
        end
        return cache[id]
    end
end

-- AreaPOI IDs the world map shows on this map
local function shownpois(uimap)
    local list = {}
    if(C_AreaPoiInfo and C_AreaPoiInfo.GetAreaPOIForMap) then
        for _, poi in ipairs(C_AreaPoiInfo.GetAreaPOIForMap(uimap) or {}) do
            list[poi] = true
        end
    end
    return list
end

function refreshtowns(uimap, dir, col0, row0, col1, row1, width, height)
    local mode = Yatlas_WorldMapTownsMode()
    if(uimap == nil or mode == "none") then
        if(townframe) then
            townframe:Hide()
        end
        return
    end

    if(townframe == nil) then
        townframe = CreateFrame("Frame", "YatlasWorldMapTowns", WorldMapFrame:GetCanvas())
        townframe:SetAllPoints(WorldMapFrame:GetCanvas())
        townframe:EnableMouse(false)
    end

    local manager = WorldMapFrame.GetPinFrameLevelsManager and WorldMapFrame:GetPinFrameLevelsManager()
    if(manager and manager.GetFrameLevelStart) then
        townframe:SetFrameLevel(manager:GetFrameLevelStart(TOWN_LEVEL))
    else
        townframe:SetFrameLevel(overlay:GetFrameLevel() + 1)
    end

    local skip = shownpois(uimap)
    local i = 1

    local function add(name, worldy, worldx, capital, place)
        local col, row = Yatlas_Big2Mini_Coord(worldy, worldx)
        local nx, ny = (col - col0) / (col1 - col0), (row - row0) / (row1 - row0)
        if(name == nil or nx < 0 or nx > 1 or ny < 0 or ny > 1) then
            return
        end

        local pin = gettownpin(i)
        i = i + 1
        pin.name, pin.nx, pin.ny, pin.place = name, nx, ny, place

        if(mode == "icon") then
            local atlas = capital and CITY_ATLAS or TOWN_ATLAS
            local size = capital and CITY_ICON or TOWN_ICON
            pin.Label:Hide()
            pin.Icon:Show()
            if(place) then
                size = PLACE_ICON
                pin.Icon:SetTexture(YATLAS_ICON_PATH.."Icon-Place.tga")
                pin.Icon:SetTexCoord(0, 1, 0, 1)
                pin.Icon:SetVertexColor(1, 1, 1, 1)
            elseif(Yatlas_AtlasExists(atlas)) then
                Yatlas_SetAtlas(pin.Icon, atlas)
                size = size * Yatlas_AtlasScale(atlas)
                pin.Icon:SetVertexColor(1, 1, 1, 1)
            else
                pin.Icon:SetTexture(YATLAS_ICON_PATH..(capital and "Icon-Star" or "Icon-Circle"))
                pin.Icon:SetTexCoord(0, 1, 0, 1)
                pin.Icon:SetVertexColor(0.3, 0.8, 1, 1)
            end
            pin.w, pin.h = size, size
            -- tooltip on hover, clicks go through to the map
            pin:EnableMouse(true)
            if(pin.SetMouseClickEnabled) then
                pin:SetMouseClickEnabled(false)
            end
        else
            pin.Icon:Hide()
            local font = capital and fontobject("GameFontNormalOutline", "GameFontNormal")
                         or fontobject("GameFontHighlightSmallOutline", "GameFontHighlightSmall")
            pin.Label:SetFontObject(font)
            -- black outline and shadow on every label: the *Outline font objects are missing on
            -- some clients (GameFontHighlightSmallOutline on Forever), the plain ones have none.
            -- The size comes from the font object: the label keeps the size of an earlier SetFont
            local file, size = font:GetFont()
            if(file and size) then
                pin.Label:SetFont(file, math.max(size, MIN_FONT), "OUTLINE")
            end
            if(place) then
                pin.Label:SetTextColor(0.75, 0.85, 0.75)
            elseif(capital) then
                pin.Label:SetTextColor(1, 0.82, 0)
            else
                pin.Label:SetTextColor(1, 1, 1)
            end
            pin.Label:SetShadowColor(0, 0, 0, 1)
            pin.Label:SetShadowOffset(1, -1)
            pin.Label:SetText(name)
            pin.Label:Show()
            pin.w, pin.h = math.max(pin.Label:GetStringWidth(), 1), math.max(pin.Label:GetStringHeight(), 1)
            pin:EnableMouse(false)
        end
        pin:SetSize(pin.w, pin.h)
    end

    for _, v in ipairs(Yatlas_cities and Yatlas_cities[dir] or {}) do
        -- {name, worldY, worldX, AreaPOI ID, kind (2 = capital), ...}
        if(not skip[v[4]]) then
            add(v[1], v[2], v[3], v[5] == 2)
        end
    end
    for _, v in ipairs(Yatlas_towns2 and Yatlas_towns2[dir] or {}) do
        -- {name, worldY, worldX, AreaTableID, ...}
        add(Yatlas_TownName(v), v[2], v[3], false)
    end
    -- place names last: they give way to the towns, and small areas to big ones
    if(Yatlas_WorldMapPlacesEnabled()) then
        local inzone = zonefilter(uimap, dir)
        for _, v in ipairs(Yatlas_places[dir] or {}) do
            -- {name, worldY, worldX, AreaTableID, AreaTableID of the zone}, biggest area first
            if(inzone(v[5])) then
                add(v[1], v[2], v[3], false, true)
            end
        end
    end
    towncount = i - 1

    while(townpins[i]) do
        townpins[i]:Hide()
        i = i + 1
    end
    layouttowns()
    townframe:Show()
end

-- ---------------------------------------------------------------------------
-- World map button (Krowi_WorldMapButtons-1.4, Libs\Krowi_WorldMapButtons): left-click toggles
-- the minimap terrain, right-click opens the Yatlas options. Built in Lua (no XML template),
-- looks like the Blizzard tracking buttons, with the icon of Yatlas.toc (## IconTexture).
-- Option: YatlasOptions.WorldMapButton (nil = on), "Show the Yatlas button on the world map".
-- ---------------------------------------------------------------------------

local ICON = YATLAS_ICON_PATH.."Yatlas"
local mapbutton

function Yatlas_WorldMapButtonEnabled()
    return YatlasOptions == nil or YatlasOptions.WorldMapButton ~= false
end

local ButtonMixin = {}

-- Krowi_WorldMapButtons calls Refresh after every map change, then lays the row out again
function ButtonMixin:Refresh()
    self:SetShown(Yatlas_WorldMapButtonEnabled())
    local on = Yatlas_WorldMapTerrainEnabled()
    self.Icon:SetDesaturated(not on)
    -- dimmed on maps that keep the Blizzard art
    self.Icon:SetAlpha((on and maplayers(WorldMapFrame:GetMapID())) and 1 or 0.6)
end

function ButtonMixin:OnClick(button)
    if(button == "RightButton") then
        HideUIPanel(WorldMapFrame)
        if(not YatlasOptionsFrame:IsShown()) then
            YatlasOptions_Toggle()
        end
        return
    end
    Yatlas_PlaySound("IG_MAINMENU_OPTION_CHECKBOX_ON")
    Yatlas_SetWorldMapTerrainEnabled(not Yatlas_WorldMapTerrainEnabled())
    if(GameTooltip:IsOwned(self)) then
        self:OnEnter()
    end
end

function ButtonMixin:OnEnter()
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:SetText(YATLAS_TITLE)
    if(Yatlas_WorldMapTerrainEnabled()) then
        GameTooltip:AddLine(YATLAS_OPTIONS_WORLDMAPTERRAIN, 0.1, 1, 0.1)
    else
        GameTooltip:AddLine(YATLAS_OPTIONS_WORLDMAPTERRAIN, 0.5, 0.5, 0.5)
    end
    if(not maplayers(WorldMapFrame:GetMapID())) then
        GameTooltip:AddLine(YATLAS_OPTIONS_WORLDMAPTERRAIN_TIP, 1, 0.82, 0, true)
    end
    GameTooltip:AddLine(YATLAS_WORLDMAPBUTTON_TOOLTIP_LEFT, 1, 1, 1)
    GameTooltip:AddLine(YATLAS_BUTTON_TOOLTIP4, 1, 1, 1)
    GameTooltip:Show()
end

function ButtonMixin:OnLeave()
    GameTooltip:Hide()
end

function ButtonMixin:OnMouseDown()
    self.Icon:SetPoint("TOPLEFT", 8, -8)
    self.IconOverlay:Show()
end

function ButtonMixin:OnMouseUp()
    self.Icon:SetPoint("TOPLEFT", 6, -6)
    self.IconOverlay:Hide()
end

local function layoutbuttons()
    local KButtons = LibStub and LibStub("Krowi_WorldMapButtons-1.4", true)
    if(KButtons and KButtons.SetPoints) then
        KButtons.SetPoints()
    end
end

function createbutton()
    local KButtons = LibStub and LibStub("Krowi_WorldMapButtons-1.4", true)
    if(mapbutton or KButtons == nil or WorldMapFrame.GetCanvasContainer == nil) then
        return
    end

    local b = KButtons:Add(nil, "Button")
    Mixin(b, ButtonMixin)
    mapbutton = b
    b:SetSize(32, 32)
    -- same strata as the Blizzard map buttons; on Classic Era / TBC (no map overlay frames) the
    -- library parents the button to the scroll container with the TOOLTIP strata instead
    if(not KButtons.HasNoOverlay) then
        b:SetFrameStrata("HIGH")
    end

    b.Background = b:CreateTexture(nil, "BACKGROUND")
    b.Background:SetTexture("Interface\\Minimap\\UI-Minimap-Background")
    b.Background:SetSize(25, 25)
    b.Background:SetPoint("TOPLEFT", 2, -4)

    b.Icon = b:CreateTexture(nil, "ARTWORK")
    b.Icon:SetTexture(ICON)
    b.Icon:SetSize(20, 20)
    b.Icon:SetPoint("TOPLEFT", 6, -6)

    b.IconOverlay = b:CreateTexture(nil, "OVERLAY")
    b.IconOverlay:SetAllPoints(b.Icon)
    b.IconOverlay:SetColorTexture(0, 0, 0, 0.5)
    b.IconOverlay:Hide()

    b.Border = b:CreateTexture(nil, "OVERLAY", nil, 1)
    b.Border:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
    b.Border:SetSize(54, 54)
    b.Border:SetPoint("TOPLEFT")

    b:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight", "ADD")
    b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    for _, script in ipairs({"OnClick", "OnEnter", "OnLeave", "OnMouseDown", "OnMouseUp"}) do
        b:SetScript(script, b[script])
    end

    b:Refresh()
    layoutbuttons()
end

-- the button follows both options (shown / hidden, terrain on / off)
function Yatlas_WorldMapButtonRefresh()
    if(mapbutton) then
        mapbutton:Refresh()
        layoutbuttons()
    end
end

function Yatlas_SetWorldMapButtonEnabled(on)
    YatlasOptions.WorldMapButton = on and true or false
    Yatlas_WorldMapButtonRefresh()
end

-- ---------------------------------------------------------------------------
-- World Map Tracking Enhanced: a "Yatlas" entry in the menu of its world map button
-- (https://www.curseforge.com/wow/addons/world-map-tracking-enhanced, v5.0+), like its own
-- GatherMate2 / HandyNotes / PetTracker modules. WMTE builds the menu each time the button is
-- clicked and its module list in the settings the first time they open, so registering after
-- WMTE has loaded is enough. Yatlas.toc lists it as OptionalDeps, so it normally loads first.
-- ---------------------------------------------------------------------------

local wmte_registered = false

local function registerwmte()
    local WMTE = _G.WorldMapTrackingEnhanced
    if(wmte_registered or type(WMTE) ~= "table" or type(WMTE.NewTrackingModule) ~= "function") then
        return
    end
    wmte_registered = true

    local module = WMTE:NewTrackingModule("Yatlas", {title = YATLAS_TITLE, order = 70})

    function module:IsAvailable()
        return true
    end

    function module:BuildMenu(description)
        local check = description:CreateCheckbox(YATLAS_OPTIONS_WORLDMAPTERRAIN, Yatlas_WorldMapTerrainEnabled,
            function()
                Yatlas_SetWorldMapTerrainEnabled(not Yatlas_WorldMapTerrainEnabled())
                return MenuResponse and MenuResponse.Refresh
            end)
        if(check and check.SetTooltip) then
            check:SetTooltip(function(tooltip)
                GameTooltip_SetTitle(tooltip, YATLAS_OPTIONS_WORLDMAPTERRAIN)
                GameTooltip_AddNormalLine(tooltip, YATLAS_OPTIONS_WORLDMAPTERRAIN_TIP)
            end)
        end

        -- towns: names / icons / off
        if(YATLAS_WORLDMAP_TOWNS and description.CreateRadio) then
            if(description.CreateTitle) then
                description:CreateTitle(YATLAS_OPTIONS_WORLDMAPTOWNS)
            end
            for _, v in ipairs({{"icon", YATLAS_OPTIONS_WORLDMAPTOWNS_ICON},
                                {"label", YATLAS_OPTIONS_WORLDMAPTOWNS_LABEL},
                                {"none", YATLAS_OPTIONS_WORLDMAPTOWNS_NONE}}) do
                description:CreateRadio(v[2],
                    function(mode) return Yatlas_WorldMapTownsMode() == mode end,
                    function(mode)
                        Yatlas_SetWorldMapTownsMode(mode)
                        return MenuResponse and MenuResponse.Refresh
                    end, v[1])
            end
            if(next(Yatlas_places) ~= nil) then
                description:CreateCheckbox(YATLAS_OPTIONS_WORLDMAPPLACES, Yatlas_WorldMapPlacesEnabled,
                    function()
                        Yatlas_SetWorldMapPlacesEnabled(not Yatlas_WorldMapPlacesEnabled())
                        return MenuResponse and MenuResponse.Refresh
                    end)
            end
        end
    end

    -- WMTE adds a "Yatlas Config" link for modules with OpenConfig
    function module:OpenConfig()
        if(WMTE.CloseWorldMap) then
            WMTE:CloseWorldMap()
        end
        if(not YatlasOptionsFrame:IsShown()) then
            YatlasOptions_Toggle()
        end
    end
end

registerwmte()
if(not wmte_registered) then
    local wmteframe = CreateFrame("Frame")
    wmteframe:RegisterEvent("ADDON_LOADED")
    wmteframe:SetScript("OnEvent", function(self, event, name)
        if(name == "WorldMapTrackingEnhanced") then
            registerwmte()
            self:UnregisterAllEvents()
        end
    end)
end
