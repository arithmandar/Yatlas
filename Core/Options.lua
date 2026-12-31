-- Saved options, migrations and options handlers.

YatlasOptions = {}

YA_FRAME_OPTION_DEFAULTS = {
    ["Locked"] = true,
    ["Map"] = "Kalimdor",
    ["Location"] = {31.0625, 33.250},
    ["Alpha"] = 1,
    ["IconSize"] = 14,
    ["PointCfg"] = {},
    ["Zoom"] = 256,
}

function Yatlas_EnsureFrameOptions(frame)
    if(YatlasOptions.Frames == nil) then
        YatlasOptions.Frames = {}
    end

    local name = frame:GetName()
    if(YatlasOptions.Frames[name] == nil) then
        YatlasOptions.Frames[name] = {}
    end

    for h,v in pairs(YA_FRAME_OPTION_DEFAULTS) do
        if(YatlasOptions.Frames[name][h] ~= nil) then
            -- Keep existing per-frame settings.
        elseif(YatlasOptions[h] ~= nil) then
            YatlasOptions.Frames[name][h] = YatlasOptions[h]
            YatlasOptions[h] = nil
        elseif(type(v) == "table") then
            YatlasOptions.Frames[name][h] = {}
            for x,k in pairs(v) do
                YatlasOptions.Frames[name][h][x] = k
            end
        else
            YatlasOptions.Frames[name][h] = v
        end
    end
end

-- LibDBIcon uses degrees with 0 = right; the old ButtonLocation used 0 = left.
-- Migrate the old button visibility and position into the LibDBIcon database.
function Yatlas_EnsureMinimapOptions()
    local db = YatlasOptions.Minimap
    if(type(db) ~= "table") then
        db = {}
        if(YatlasOptions.ShowButton == false) then
            db.hide = true
        end
        if(type(YatlasOptions.ButtonLocation) == "number") then
            db.minimapPos = (180 - YatlasOptions.ButtonLocation) % 360
        end
        YatlasOptions.Minimap = db
    end
    YatlasOptions.ShowButton = nil
    YatlasOptions.ButtonLocation = nil
    return db
end

-- The controls exist twice (UI\OptionsFrame.lua): in the options window (YatlasOptionsFrame) and in
-- the game's own options (YatlasSettingsPanel). Every host frame is listed here, host.controls has
-- its controls and control.host points back.
YatlasOptionsHosts = {}

-- true while the controls are set from the saved options, so that their scripts save nothing
local syncing = false

-- after a change in one host, update the other ones on screen (nil: update all)
local function syncothers(source)
    if(syncing) then
        return
    end
    for _,host in ipairs(YatlasOptionsHosts) do
        if(host ~= source and host:IsVisible()) then
            YatlasOptionsHandlers.OnShow(host)
        end
    end
end

function YatlasOptionsFrameSelect_Initialize(dropdown)
    local i = 1
    local info
    for h,v in pairs(YatlasOptions.Frames) do
            info = {
                    text = h,
                    func = YatlasOptionsFrameSelect_OnClick,
                    arg1 = dropdown,
                    value = _G[h]
            }
            UIDropDownMenu_AddButton(info)
            if(i == 1 and dropdown.currFrame == nil) then
                dropdown.currFrame = _G[h]
            end
            i = i + 1
    end
end

function YatlasOptionsFrameSelect_OnClick(self, dropdown)
    UIDropDownMenu_SetSelectedID(dropdown, self:GetID())
    dropdown.currFrame = self.value
    YatlasOptionsFrame_Update(dropdown.host)
end

-- show the transparency and icon size of the frame selected in this host (default: the options window)
function YatlasOptionsFrame_Update(host)
    local c = (host or YatlasOptionsFrame).controls
    local frame = c.FrameSelect.currFrame
    if(frame) then
        local opt = YatlasOptions.Frames[frame:GetName()]

        c.AlphaSlider:SetValue(opt.Alpha)
        c.IconSizeSlider:SetValue(opt.IconSize)
        c.AlphaSlider.ValueText:SetText(format("%.2f", c.AlphaSlider:GetValue()))
        c.IconSizeSlider.ValueText:SetText(format("%.0f", c.IconSizeSlider:GetValue()))
    end
end

function YatlasOptions_Toggle()
    if(YatlasOptionsFrame:IsShown()) then
        YatlasOptionsFrame:Hide()
    else
        YatlasOptionsFrame:Show()
    end
end

YatlasOptionsHandlers = {}

-- Set every control of a host from the saved options. They may have been changed in the other host,
-- on the map frames or in the World Map Tracking Enhanced menu.
function YatlasOptionsHandlers.OnShow(host)
    local old = syncing
    syncing = true
    local c = host.controls
    c.ButtonEnable:SetChecked(YatlasButton_IsShown())
    c.ButtonSlider:SetValue(YatlasButton_GetPosition())
    c.ButtonLargeView:SetChecked(YatlasOptions.MinimapLargeView)
    YatlasOptionsHandlers.TrackOnShowOnEvent(c.TrackOnShow)
    if(YATLAS_WORLDMAP_TERRAIN) then
        c.WorldMapTerrain:SetChecked(YatlasOptions.WorldMapTerrain ~= false)
        c.WorldMapButton:SetChecked(YatlasOptions.WorldMapButton ~= false)
    end
    if(YATLAS_WORLDMAP_TOWNS and Yatlas_WorldMapTownsMode) then
        YatlasOptionsHandlers.WorldMapTownsSync(c.WorldMapTowns)
    end
    if(c.WorldMapPlaces) then
        YatlasOptionsHandlers.WorldMapPlacesOnEvent(c.WorldMapPlaces)
    end
    YatlasOptionsFrame_Update(host)
    syncing = old
end

function YatlasOptionsHandlers.ButtonEnableOnEvent(self)
    self:SetChecked(YatlasButton_IsShown())
end

function YatlasOptionsHandlers.ButtonEnableOnClick(self)
    YatlasButton_SetShown(self:GetChecked() and true or false)
    syncothers(self.host)
end

function YatlasOptionsHandlers.ButtonLargeViewOnEvent(self)
    self:SetChecked(YatlasOptions.MinimapLargeView)
end

function YatlasOptionsHandlers.ButtonLargeViewOnClick(self)
    YatlasOptions.MinimapLargeView = self:GetChecked() and true or false
    syncothers(self.host)
end

function YatlasOptionsHandlers.ButtonPositionTip(self)
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:SetText(format(YATLAS_OPTIONS_BUTTONPOS_TIP, self:GetValue()))
end

function YatlasOptionsHandlers.ButtonPositionOnChange(self)
    if(not syncing and YatlasButton_GetPosition() ~= self:GetValue()) then
        YatlasButton_SetPosition(self:GetValue())
        if(self:IsVisible()) then
            YatlasOptionsHandlers.ButtonPositionTip(self)
        end
        syncothers(self.host)
    end
end

function YatlasOptionsHandlers.TrackOnShowOnEvent(self)
    local aframe = next(YatlasOptions.Frames)
    self:SetChecked(YatlasOptions.Frames[aframe].trackonshow ~= nil)
end

function YatlasOptionsHandlers.TrackOnShowOnClick(self)
    for _,v in pairs(YatlasOptions.Frames) do
        v.trackonshow = self:GetChecked() and "player" or nil
    end
    syncothers(self.host)
end

-- Modules\worldmap.lua (only created when YATLAS_WORLDMAP_TERRAIN)
function YatlasOptionsHandlers.WorldMapTerrainOnEvent(self)
    self:SetChecked(YatlasOptions.WorldMapTerrain ~= false)
end

function YatlasOptionsHandlers.WorldMapTerrainOnClick(self)
    if(Yatlas_SetWorldMapTerrainEnabled) then
        Yatlas_SetWorldMapTerrainEnabled(self:GetChecked())
    end
    syncothers(self.host)
end

function YatlasOptionsHandlers.WorldMapButtonOnEvent(self)
    self:SetChecked(YatlasOptions.WorldMapButton ~= false)
end

function YatlasOptionsHandlers.WorldMapButtonOnClick(self)
    if(Yatlas_SetWorldMapButtonEnabled) then
        Yatlas_SetWorldMapButtonEnabled(self:GetChecked())
    end
    syncothers(self.host)
end

-- world map towns: icons (default), names or off (Modules\worldmap.lua, YATLAS_WORLDMAP_TOWNS)
local TOWN_MODES = {
    {"icon",  "YATLAS_OPTIONS_WORLDMAPTOWNS_ICON"},
    {"label", "YATLAS_OPTIONS_WORLDMAPTOWNS_LABEL"},
    {"none",  "YATLAS_OPTIONS_WORLDMAPTOWNS_NONE"},
}

local function townmodetext(mode)
    for _, v in ipairs(TOWN_MODES) do
        if(v[1] == mode) then
            return _G[v[2]]
        end
    end
end

local function townmode_onclick(self)
    if(Yatlas_SetWorldMapTownsMode) then
        Yatlas_SetWorldMapTownsMode(self.value)
    end
    syncothers()
end

function YatlasOptionsHandlers.WorldMapTownsInitialize()
    local current = Yatlas_WorldMapTownsMode and Yatlas_WorldMapTownsMode()
    for _, v in ipairs(TOWN_MODES) do
        UIDropDownMenu_AddButton({
            text = _G[v[2]], value = v[1], func = townmode_onclick, checked = (v[1] == current),
        })
    end
end

function YatlasOptionsHandlers.WorldMapTownsSync(self)
    local mode = Yatlas_WorldMapTownsMode and Yatlas_WorldMapTownsMode() or "icon"
    UIDropDownMenu_SetText(self, townmodetext(mode))
end

function YatlasOptionsHandlers.WorldMapTownsOnEvent(self, event)
    if(event == "VARIABLES_LOADED") then
        UIDropDownMenu_Initialize(self, YatlasOptionsHandlers.WorldMapTownsInitialize)
        UIDropDownMenu_SetWidth(self, 120)
        YatlasOptionsHandlers.WorldMapTownsSync(self)
    end
end

-- place names on the world map (Yatlas_places), off by default; drawn like the towns
function YatlasOptionsHandlers.WorldMapPlacesOnEvent(self)
    self:SetChecked(YatlasOptions.WorldMapPlaces == true)
end

function YatlasOptionsHandlers.WorldMapPlacesOnClick(self)
    if(Yatlas_SetWorldMapPlacesEnabled) then
        Yatlas_SetWorldMapPlacesEnabled(self:GetChecked())
    end
    syncothers(self.host)
end

function YatlasOptionsHandlers.FrameSelectOnEvent(self, event)
    if(event == "VARIABLES_LOADED") then
        UIDropDownMenu_Initialize(self, YatlasOptionsFrameSelect_Initialize)
        UIDropDownMenu_SetSelectedID(self, 1)
        UIDropDownMenu_SetWidth(self, 150)
        YatlasOptionsFrame_Update(self.host)
    end
end

function YatlasOptionsHandlers.AlphaOnChange(self)
    self.ValueText:SetText(format("%.2f", self:GetValue()))
    local frame = self.host.controls.FrameSelect.currFrame
    if(frame) then
        frame:SetAlpha(self:GetValue())
        if(not syncing) then
            YatlasOptions.Frames[frame:GetName()].Alpha = self:GetValue()
            syncothers(self.host)
        end
    end
end

function YatlasOptionsHandlers.IconSizeOnChange(self)
    local frame = self.host.controls.FrameSelect.currFrame
    local v = self:GetValue()
    self.ValueText:SetText(format("%.0f", v))
    if(not syncing and frame and YatlasOptions.Frames[frame:GetName()].IconSize ~= v) then
        YatlasOptions.Frames[frame:GetName()].IconSize = v
        YAPoints_Update(frame)
        syncothers(self.host)
    end
end

function YatlasOptionsHandlers.OkayOnClick()
    Yatlas_PlaySound("GS_TITLE_OPTION_OK")
    YatlasOptionsFrame:Hide()
end
