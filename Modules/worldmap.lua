-- Minimap terrain on the Blizzard world map (every client Yatlas has map data for: Classic Era,
-- TBC Anniversary, Mists Classic, WoW Forever and Retail, all use the MapCanvas world map).
--
-- The minimap tiles of the zone shown in WorldMapFrame are drawn over the hand drawn map art,
-- whether the area is explored or not. Only zone maps (Enum.UIMapType.Zone) that are not part of
-- a map group (multi-floor maps), have world coordinates and have minimap tiles in Yatlas_mapdb1
-- are covered. Every other map (world, continents, dungeons, micro and orphan maps) keeps the
-- Blizzard art.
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
local LEVEL_BELOW = "PIN_FRAME_LEVEL_MAP_EXPLORATION"

local overlay           -- the frame on the canvas
local textures = {}     -- tile textures, created on demand
local hooked = false
local createbutton      -- the world map button, below

function Yatlas_WorldMapTerrainEnabled()
    return YatlasOptions == nil or YatlasOptions.WorldMapTerrain ~= false
end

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

-- Yatlas map directory and the tile rectangle {col0, row0, col1, row1} of a ui map,
-- nil when the map is not covered
local function maprect(uimap)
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

    return dir, col0, row0, col1, row1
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

local function hidefrom(i)
    while(textures[i]) do
        textures[i]:Hide()
        i = i + 1
    end
end

local function refresh()
    if(overlay == nil) then
        return
    end

    local map = WorldMapFrame
    local canvas = map:GetCanvas()
    local dir, col0, row0, col1, row1
    if(Yatlas_WorldMapTerrainEnabled()) then
        dir, col0, row0, col1, row1 = maprect(map:GetMapID())
    end
    local width, height = canvas:GetWidth(), canvas:GetHeight()

    if(dir == nil or not (width and width > 0 and height and height > 0)) then
        overlay:Hide()
        return
    end

    local manager = map.GetPinFrameLevelsManager and map:GetPinFrameLevelsManager()
    if(manager and manager.GetFrameLevelStart) then
        -- GetFrameLevelRange is mainline only (Retail, Forever), the level has a range of 1 everywhere
        local range = manager.GetFrameLevelRange and manager:GetFrameLevelRange(LEVEL_BELOW) or 1
        local level = manager:GetFrameLevelStart(LEVEL_BELOW) + range
        overlay:SetFrameLevel(level)
    end

    local tiles = Yatlas_mapdb1[dir]
    local tw, th = width / (col1 - col0), height / (row1 - row0)
    local i = 1

    for col = math.floor(col0), math.ceil(col1) - 1 do
        -- the part of this tile column inside the map: x0..x1 in tile coordinates
        local x0, x1 = math.max(col, col0), math.min(col + 1, col1)
        for row = math.floor(row0), math.ceil(row1) - 1 do
            local y0, y1 = math.max(row, row0), math.min(row + 1, row1)
            local tile = tiles[format("%.2dx%.2d", col, row)]
            if(tile and x1 > x0 and y1 > y0) then
                local tex = gettexture(i)
                if(type(tile) == "number") then
                    tex:SetTexture(tile, "CLAMP", "CLAMP")
                else
                    tex:SetTexture(YATLAS_MINIMAP_PATH..dir.."\\"..tile[1])
                end
                tex:SetTexCoord(x0 - col, x1 - col, y0 - row, y1 - row)
                tex:ClearAllPoints()
                tex:SetPoint("TOPLEFT", overlay, "TOPLEFT", (x0 - col0) * tw, -(y0 - row0) * th)
                tex:SetSize((x1 - x0) * tw, (y1 - y0) * th)
                tex:Show()
                i = i + 1
            end
            -- no tile (open sea): the Blizzard art shows through
        end
    end

    hidefrom(i)
    overlay:SetShown(i > 1)
end

function Yatlas_WorldMapTerrainRefresh()
    if(overlay and WorldMapFrame:IsShown()) then
        refresh()
    end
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

    -- OnMapChanged: every map change, also when the map opens. OnCanvasSizeChanged: the canvas is
    -- resized for the new map art and when the map is maximized / minimized.
    hooksecurefunc(WorldMapFrame, "OnMapChanged", refresh)
    if(WorldMapFrame.OnCanvasSizeChanged) then
        hooksecurefunc(WorldMapFrame, "OnCanvasSizeChanged", refresh)
    end
    WorldMapFrame:HookScript("OnShow", refresh)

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
    self.Icon:SetAlpha((on and maprect(WorldMapFrame:GetMapID())) and 1 or 0.6)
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
    if(not maprect(WorldMapFrame:GetMapID())) then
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
