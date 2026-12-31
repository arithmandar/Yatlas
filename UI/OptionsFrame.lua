-- The options window (YatlasOptionsFrame, replaces UI\OptionsFrame.xml) and the same options in the
-- game's own options panel (YatlasSettingsPanel: Options > AddOns > Yatlas).

-- height of the rows only some clients have
local function extraheight()
    -- two more check box rows (terrain, world map button) when the client supports the world map terrain
    local extra = YATLAS_WORLDMAP_TERRAIN and 52 or 0
    -- and the world map towns drop-down
    if(YATLAS_WORLDMAP_TOWNS) then
        extra = extra + 34
        -- and the place names check box
        if(next(Yatlas_places) ~= nil) then
            extra = extra + 28
        end
    end
    return extra
end

-- Create all option controls in the host frame f. prefix starts their global names, dx / dy move
-- them from their place in the options window.
local function createControls(f, prefix, dx, dy)
    local extra = extraheight()
    local c = {}
    f.controls = c

    c.ButtonEnable = Yatlas_CreateCheckBox{
        name = prefix.."ButtonEnable", parent = f, anchor = {"TOPLEFT", nil, nil, 24 + dx, -29 + dy},
        label = "YATLAS_OPTIONS_ENABLEBUTTON",
        onEvent = YatlasOptionsHandlers.ButtonEnableOnEvent,
        onClick = YatlasOptionsHandlers.ButtonEnableOnClick,
    }

    c.ButtonSlider = Yatlas_CreateOptionSlider{
        name = prefix.."ButtonSlider", parent = f, anchor = {"TOPLEFT", nil, nil, 56 + dx, -64 + dy},
        label = "YATLAS_OPTIONS_BUTTONPOS", min = 0, max = 360, step = 1,
        onChange = YatlasOptionsHandlers.ButtonPositionOnChange,
        onEnter = YatlasOptionsHandlers.ButtonPositionTip,
    }

    c.ButtonLargeView = Yatlas_CreateCheckBox{
        name = prefix.."ButtonLargeView", parent = f, anchor = {"TOPLEFT", nil, nil, 24 + dx, -90 + dy},
        label = "YATLAS_OPTIONS_BUTTONLARGEVIEW",
        onEvent = YatlasOptionsHandlers.ButtonLargeViewOnEvent,
        onClick = YatlasOptionsHandlers.ButtonLargeViewOnClick,
    }

    c.TrackOnShow = Yatlas_CreateCheckBox{
        name = prefix.."TrackOnShow", parent = f, anchor = {"TOPLEFT", nil, nil, 24 + dx, -116 + dy},
        label = "YATLAS_OPTIONS_TRACKONSHOW",
        onEvent = YatlasOptionsHandlers.TrackOnShowOnEvent,
        onClick = YatlasOptionsHandlers.TrackOnShowOnClick,
    }

    if(YATLAS_WORLDMAP_TERRAIN) then
        c.WorldMapTerrain = Yatlas_CreateCheckBox{
            name = prefix.."WorldMapTerrain", parent = f, anchor = {"TOPLEFT", nil, nil, 24 + dx, -142 + dy},
            label = "YATLAS_OPTIONS_WORLDMAPTERRAIN",
            onEvent = YatlasOptionsHandlers.WorldMapTerrainOnEvent,
            onClick = YatlasOptionsHandlers.WorldMapTerrainOnClick,
        }
        c.WorldMapButton = Yatlas_CreateCheckBox{
            name = prefix.."WorldMapButton", parent = f, anchor = {"TOPLEFT", nil, nil, 24 + dx, -168 + dy},
            label = "YATLAS_OPTIONS_WORLDMAPBUTTON",
            onEvent = YatlasOptionsHandlers.WorldMapButtonOnEvent,
            onClick = YatlasOptionsHandlers.WorldMapButtonOnClick,
        }
    end

    if(YATLAS_WORLDMAP_TOWNS) then
        local label = Yatlas_CreateText(f, {
            name = prefix.."WorldMapTownsLabel", font = "GameFontHighlight",
            text = "YATLAS_OPTIONS_WORLDMAPTOWNS", anchor = {"TOPLEFT", nil, nil, 30 + dx, -205 + dy},
        })
        c.WorldMapTowns = Yatlas_CreateFrame{
            type = "Button", name = prefix.."WorldMapTowns", parent = f, template = "UIDropDownMenuTemplate",
            anchor = {"LEFT", label, "RIGHT", -8, -2}, events = {"VARIABLES_LOADED"},
            scripts = {
                OnEvent = YatlasOptionsHandlers.WorldMapTownsOnEvent,
            },
        }
        if(next(Yatlas_places) ~= nil) then
            c.WorldMapPlaces = Yatlas_CreateCheckBox{
                name = prefix.."WorldMapPlaces", parent = f, anchor = {"TOPLEFT", nil, nil, 24 + dx, -228 + dy},
                label = "YATLAS_OPTIONS_WORLDMAPPLACES",
                onEvent = YatlasOptionsHandlers.WorldMapPlacesOnEvent,
                onClick = YatlasOptionsHandlers.WorldMapPlacesOnClick,
            }
        end
    end

    local box = Yatlas_CreateOptionBox(prefix.."FrameFrame", f, {"TOPLEFT", nil, nil, 24 + dx, -166 - extra + dy}, 226)
    box:SetWidth(372)

    c.FrameSelect = Yatlas_CreateFrame{
        type = "Button", name = prefix.."FrameSelect", parent = box, template = "UIDropDownMenuTemplate",
        anchor = {"TOPLEFT", nil, nil, 10, -12}, events = {"VARIABLES_LOADED"},
        scripts = {
            OnEvent = YatlasOptionsHandlers.FrameSelectOnEvent,
        },
    }

    local alpha = Yatlas_CreateOptionSlider{
        name = prefix.."AlphaSlider", parent = box, anchor = {"TOPLEFT", nil, nil, 32, -78},
        label = "YATLAS_OPTIONS_ALPHA", min = 0.1, max = 1, step = 0.05,
        onChange = YatlasOptionsHandlers.AlphaOnChange,
    }
    alpha.ValueText = Yatlas_CreateText(alpha, {
        font = "GameFontHighlight", anchor = {"LEFT", alpha, "RIGHT", 12, 0},
    })
    c.AlphaSlider = alpha

    local iconSize = Yatlas_CreateOptionSlider{
        name = prefix.."IconSizeSlider", parent = box, anchor = {"TOPLEFT", nil, nil, 32, -122},
        label = "YATLAS_OPTIONS_ICONSIZE", min = 8, max = 36, step = 1,
        onChange = YatlasOptionsHandlers.IconSizeOnChange,
    }
    iconSize.ValueText = Yatlas_CreateText(iconSize, {
        font = "GameFontHighlight", anchor = {"LEFT", iconSize, "RIGHT", 12, 0},
    })
    c.IconSizeSlider = iconSize

    for _,control in pairs(c) do
        control.host = f
    end
    tinsert(YatlasOptionsHosts, f)
    -- Sync controls when they are shown.
    f:HookScript("OnShow", YatlasOptionsHandlers.OnShow)
end

local function createOptionsFrame()
    local f = Yatlas_CreateFrame{
        name = "YatlasOptionsFrame", parent = UIParent, size = {420, 436 + extraheight()}, anchor = {"CENTER"},
        strata = "DIALOG", toplevel = true, movable = true, mouse = true,
        backdrop = YATLAS_BACKDROP_DIALOG, hidden = true,
    }
    UIPanelWindows["YatlasOptionsFrame"] = { area = "center", pushable = 0, whileDead = 1 }

    local header = Yatlas_CreateTexture(f, {
        name = "YatlasOptionsFrameHeader", file = "Interface\\DialogFrame\\UI-DialogBox-Header",
        size = {256, 58}, anchor = {"TOP", nil, nil, 0, 12},
    })
    Yatlas_CreateText(f, {
        font = "GameFontNormal", text = "YATLAS_OPTIONS_TITLE", anchor = {"TOP", header, nil, 0, -14},
    })

    createControls(f, "YatlasOptions", 0, 0)

    Yatlas_CreateButton{
        name = "YatlasOptionsFrameOkay", parent = f, template = "GameMenuButtonTemplate", text = "OKAY",
        anchor = {"BOTTOMRIGHT", nil, nil, -13, 16},
        onClick = YatlasOptionsHandlers.OkayOnClick,
    }
end

-- Register the options in the game's own options panel. The game sets the parent and the size of the
-- frame (about 660 x 600) and shows it when Yatlas is selected in the AddOns list.
local function createSettingsPanel()
    if(not (Settings and Settings.RegisterCanvasLayoutCategory and Settings.RegisterAddOnCategory)) then
        return
    end

    -- hidden, so that OnShow runs the first time the game shows it
    local f = Yatlas_CreateFrame{name = "YatlasSettingsPanel", hidden = true}
    Yatlas_CreateText(f, {
        font = "GameFontNormalLarge", text = "YATLAS_OPTIONS_TITLE", anchor = {"TOPLEFT", nil, nil, 16, -16},
    })
    createControls(f, "YatlasSettings", -8, -20)

    Settings.RegisterAddOnCategory(Settings.RegisterCanvasLayoutCategory(f, YATLAS_TITLE))
end

createOptionsFrame()
createSettingsPanel()
