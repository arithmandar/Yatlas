# Load test of the whole addon in a minimal WoW UI mock (tools/uitest/mock.lua), one run per client.
# Loads every file of Yatlas.toc in order, fires the login events, then clicks through the frames.
# Usage: python3 tools/uitest/run.py [ClassicEra|TBC|Mists|Forever|Retail ...]   (needs: pip install lupa)
import sys, os, re
import lupa.lua51 as lua51
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MOCK = os.path.join(HERE, 'mock.lua')
# globals that may be nil: optional third-party addons, Blizzard strings the mock does not define,
# tile textures created on demand and the probes of the point framework
IGNORE = re.compile(r'^(GatherMate|Gatherer_\w+|Magellan_\w+|MapNotes_\w+|myAddOns\w*|MYADDONS_\w+|SetupFullscreenScale|'
                    r'DELVES_LABEL|DRAGONRIDING_RACES_MAP_TOGGLE|WOW_PROJECT_CAMELOT|WorldMapTrackingPinButtonMixin|WorldMapTrackingOptionsButtonMixin|YATLAS_NO_DATA|Yatlas_places|YA_PD_ResetList|'
                    r'Yatlas_MapList|LibStub|GetMinimapShape|AddonCompartmentFrame|nil|\w+MapTexture\d+|\w+Point\d+|BigYatlasFrameLockButton) @')
FLAVORS = [  # (label, WOW_PROJECT_ID, build, toc, extra project constants)
    ('ClassicEra', 2, '1.15.9', 11509),
    ('TBC', 5, '2.5.6', 20506),
    ('Mists', 19, '5.5.4', 50504),
    ('Forever', 18, '1.60.1', 16001),
    ('Retail', 1, '12.1.5', 120105),
]

def toc_files(root):
    out = []
    for line in open(os.path.join(root, 'Yatlas.toc'), encoding='utf-8-sig'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        out += expand(root, line.replace('\\', '/'))
    return out

def expand(root, rel):
    if rel.endswith('.lua'):
        return [rel]
    if rel.endswith('.xml'):
        d = os.path.dirname(rel)
        src = open(os.path.join(root, rel), encoding='utf-8-sig').read()
        res = []
        for m in re.finditer(r'<(Script|Include)\s+file="([^"]+)"', src):
            p = (d + '/' + m.group(2).replace('\\', '/')) if d else m.group(2).replace('\\', '/')
            res += expand(root, p)
        if re.search(r'<(Frame|Button|Texture|FontString|Slider|CheckButton)\b', src):
            res.append('XMLFRAMES:' + rel)
        return res
    return []

def run(label, pid, build, toc, actions=True):
    L = lua51.LuaRuntime(unpack_returned_tuples=True)
    L.execute(open(MOCK, encoding='utf-8').read())
    L.execute(f'''
        WOW_PROJECT_MAINLINE = 1; WOW_PROJECT_CLASSIC = 2; WOW_PROJECT_BURNING_CRUSADE_CLASSIC = 5;
        WOW_PROJECT_WRATH_CLASSIC = 11; WOW_PROJECT_CATACLYSM_CLASSIC = 14; WOW_PROJECT_MISTS_CLASSIC = 19;
        WOW_PROJECT_ID = {pid}; MOCK.build = "{build}"; MOCK.toc = {toc};
        {'WOW_PROJECT_CAMELOT = 18;' if pid == 18 else ''}
        MOCK.playerMap = 1429;
    ''')
    if pid != 1:
        # Classic clients do not have these mainline-only APIs
        L.execute('C_AreaPoiInfo.GetDelvesForMap = nil; C_AreaPoiInfo.GetDragonridingRacesForMap = nil;')
    # world map canvas (every client) for Modules/worldmap.lua: zone 1429 spans world x -8400..-10200 (top..bottom),
    # y 1000..-1700 (left..right) = tiles 30.1..35.2 x 47.75..51.1 (6 x 5 tiles, cropped); dungeon 1430 and the
    # multi-floor map 1431 are not covered
    L.execute('''
        local canvas = MOCK.new("Frame", nil, WorldMapFrame); canvas._w, canvas._h = 1002, 668;
        WorldMapFrame._mapID = 1429;
        function WorldMapFrame:GetCanvas() return canvas; end
        local container = MOCK.new("Frame", nil, WorldMapFrame);
        function WorldMapFrame:GetCanvasContainer() return container; end
        WorldMapFrame.overlayFrames = {};
        WorldMapFrame.ScrollContainer = container;   -- Classic Era / TBC: Krowi_WorldMapButtons parent
        if WOW_PROJECT_ID == 18 then
            WorldMapTrackingPinButtonMixin = {};   -- Krowi_WorldMapButtons tells Forever from Classic Era by it
        end
        function WorldMapFrame:GetMapID() return self._mapID; end
        function WorldMapFrame:SetMapID(id) self._mapID = id; self:OnMapChanged(); end
        function WorldMapFrame:OnMapChanged() end
        function WorldMapFrame:OnCanvasSizeChanged() end
        local levels = {PIN_FRAME_LEVEL_MAP_EXPLORATION = {startLevel = 2002, range = 1}};
        local manager = {GetFrameLevelStart = function(s, t) return (levels[t] or {startLevel = 2000}).startLevel; end,
                         GetFrameLevelRange = function(s, t) return (levels[t] or {range = 1}).range; end};
        function WorldMapFrame:GetPinFrameLevelsManager() return manager; end
        if WOW_PROJECT_ID ~= 1 and WOW_PROJECT_ID ~= 18 then
            manager.GetFrameLevelRange = nil;   -- not in the Classic MapCanvas
        end
        local getinfo, getgroup = C_Map.GetMapInfo, C_Map.GetMapGroupID;
        C_Map.GetMapInfo = function(id) local i = getinfo(id); if id == 1430 then i.mapType = 4 end; return i; end
        C_Map.GetMapGroupID = function(id) if id == 1431 then return 77 end; return getgroup(id); end
        -- World Map Tracking Enhanced 5.x: NewTrackingModule and the Blizzard Menu API description
        WorldMapTrackingEnhanced = {modules = {}, closed = 0};
        function WorldMapTrackingEnhanced:NewTrackingModule(name, info)
            local m = {name = name, title = info.title, order = info.order}; self.modules[name] = m; return m;
        end
        function WorldMapTrackingEnhanced:CloseWorldMap() self.closed = self.closed + 1; end
        MenuResponse = {Refresh = 2};
        C_Map.GetWorldPosFromMapPos = function(m, pos)
            return 0, CreateVector2D(-8400 - 1800 * pos.y, 1000 - 2700 * pos.x);
        end
    ''')
    L.execute('MOCK.trackGlobals()')
    loader = L.eval('''function(src, name)
        local f, e = loadstring(src, "@"..name)
        if not f then return "SYNTAX "..e end
        local ok, err = pcall(f, "Yatlas", {})
        if not ok then return "RUNTIME "..tostring(err) end
    end''')
    problems = []
    for rel in toc_files(ROOT):
        if rel.startswith('XMLFRAMES:'):
            problems.append('XML still defines frames: ' + rel[10:])
            continue
        if '/Yatlas-' in rel and not rel.endswith(('enUS.lua', 'zhTW.lua')):
            continue
        src = open(os.path.join(ROOT, rel), encoding='utf-8-sig').read()
        r = loader(src, rel)
        if r:
            problems.append(f'{rel}: {r}')
    steps = []
    if actions:
        steps = [
            ('ADDON_LOADED', 'YatlasOptions = {ShowButton = false, ButtonLocation = 90}; MOCK.fire("ADDON_LOADED", "Yatlas"); '
                             'assert(YatlasOptions.Minimap.hide == true and YatlasOptions.Minimap.minimapPos == 90, "old button settings not migrated"); '
                             'assert(YatlasOptions.ShowButton == nil and YatlasOptions.ButtonLocation == nil, "old button settings kept"); '
                             'YatlasButton_SetShown(true)'),
            ('VARIABLES_LOADED', 'MOCK.fire("VARIABLES_LOADED")'),
            ('default minimap action', 'assert(not YatlasOptionsButtonLargeView:GetChecked(), "large view should be off by default")'),
            ('PLAYER_LOGIN', 'MOCK.fire("PLAYER_LOGIN")'),
            ('PLAYER_ENTERING_WORLD', 'MOCK.fire("PLAYER_ENTERING_WORLD", true, false)'),
            ('timers', 'local t = MOCK.timers or {}; MOCK.timers = {}; for _,fn in ipairs(t) do fn() end'),
            ('tick', 'MOCK.tick(3)'),
            ('YatlasFrame:Toggle', 'YatlasFrame:Toggle()'),
            ('tick shown', 'MOCK.tick(5)'),
            ('zoom +', 'YatlasFrameZoomFramePlusButton:_run("OnClick")'),
            ('zoom -', 'YatlasFrameZoomFrameMinusButton:_run("OnClick")'),
            ('wheel', 'YatlasFrameViewFrame:_run("OnMouseWheel", -1); YatlasFrameViewFrame:_run("OnMouseWheel", -1)'),
            ('lock', 'YatlasFrameLockButton:_run("OnClick"); YatlasFrameLockButton:_run("OnClick")'),
            ('lock enter', 'YatlasFrameLockButton:_run("OnEnter"); YatlasFrameLockButton:_run("OnLeave")'),
            ('drag map', 'YatlasFrameViewFrame:_run("OnDragStart"); MOCK.tick(2); YatlasFrameViewFrame:_run("OnDragStop")'),
            ('drag frame', 'YatlasFrame:_run("OnDragStart"); YatlasFrame:_run("OnDragStop")'),
            ('YFOO click', 'YFOO:_run("OnClick")'),
            ('YFOO dropdown L1', 'if YFOODropDown._init then UIDROPDOWNMENU_MENU_LEVEL=1; YFOODropDown._init(YFOODropDown, 1) end'),
            ('dropdown init', 'YatlasFrameDropDown._init(YatlasFrameDropDown, 1)'),
            ('dropdown2 open', 'if YatlasFrameDropDown2._init then YatlasFrameDropDown2._init(YatlasFrameDropDown2, 1) end'),
            ('player jump', 'YatlasFramePlayerJumpButton:_run("OnClick")'),
            ('player jump shift', 'MOCK.shift=true; YatlasFramePlayerJumpButton:_run("OnClick"); MOCK.shift=false'),
            ('player jump enter', 'YatlasFramePlayerJumpButton:_run("OnEnter")'),
            ('options button', 'YatlasFrameOptionsButton:_run("OnClick")'),
            ('options sliders', 'YatlasOptionsAlphaSlider:SetValue(0.5); YatlasOptionsIconSizeSlider:SetValue(20); '
                                'assert(YatlasOptionsAlphaSlider.ValueText:GetText() == "0.50" and YatlasOptionsIconSizeSlider.ValueText:GetText() == "20", "slider values not shown"); '
                                'YatlasOptionsButtonSlider:SetValue(90); YatlasOptionsButtonSlider:_run("OnEnter")'),
            ('options slider frame selection', 'local first = YatlasOptionsFrameSelect.currFrame; '
                                               'local second = first == YatlasFrame and BigYatlasFrame or YatlasFrame; '
                                               'YatlasOptionsFrameSelect.currFrame = second; YatlasOptionsFrame_Update(); '
                                               'assert(YatlasOptionsAlphaSlider.ValueText:GetText() == string.format("%.2f", YatlasOptions.Frames[second:GetName()].Alpha), "alpha value not updated"); '
                                               'assert(YatlasOptionsIconSizeSlider.ValueText:GetText() == string.format("%.0f", YatlasOptions.Frames[second:GetName()].IconSize), "icon value not updated"); '
                                               'YatlasOptionsFrameSelect.currFrame = first; YatlasOptionsFrame_Update(); '
                                               'assert(YatlasOptionsAlphaSlider.ValueText:GetText() == "0.50" and YatlasOptionsIconSizeSlider.ValueText:GetText() == "20", "slider values not restored")'),
            ('options checks', 'YatlasOptionsButtonEnable:SetChecked(false); YatlasOptionsButtonEnable:_run("OnClick"); YatlasOptionsButtonEnable:SetChecked(true); YatlasOptionsButtonEnable:_run("OnClick"); YatlasOptionsTrackOnShow:SetChecked(true); YatlasOptionsTrackOnShow:_run("OnClick")'),
            ('options okay', 'YatlasOptionsFrameOkay:_run("OnClick")'),
            ('switch to big', 'YatlasFrameSwitchButton:_run("OnClick")'),
            ('tick big', 'MOCK.tick(5)'),
            ('big zoom', 'BigYatlasFrameZoomButton:_run("OnClick"); BigYatlasFrameZoomFramePlusButton:_run("OnClick")'),
            ('big switch back', 'BigYatlasFrameSwitchButton:_run("OnClick")'),
            ('close', 'YatlasFrame:Hide()'),
            ('minimap view option', 'local b = LibDBIcon10_Yatlas; '
                                    'b:_run("OnClick", "LeftButton"); assert(YatlasFrame:IsShown() and not BigYatlasFrame:IsShown(), "default click did not open normal view"); '
                                    'b:_run("OnClick", "LeftButton"); assert(not YatlasFrame:IsShown(), "normal view did not toggle closed"); '
                                    'YatlasOptionsButtonLargeView:SetChecked(true); YatlasOptionsButtonLargeView:_run("OnClick"); '
                                    'assert(YatlasOptions.MinimapLargeView == true, "large view choice not saved"); '
                                    'b:_run("OnClick", "LeftButton"); assert(BigYatlasFrame:IsShown() and not YatlasFrame:IsShown(), "click did not open large view"); '
                                    'b:_run("OnClick", "LeftButton"); assert(not BigYatlasFrame:IsShown(), "large view did not toggle closed"); '
                                    'b:_run("OnClick", "RightButton"); assert(YatlasOptionsFrame:IsShown() and YatlasOptionsButtonLargeView:GetChecked(), "right click did not show saved choice"); '
                                    'b:_run("OnClick", "RightButton"); assert(not YatlasOptionsFrame:IsShown(), "right click did not close options"); '
                                    'YatlasOptionsButtonLargeView:SetChecked(false); YatlasOptionsButtonLargeView:_run("OnClick"); '
                                    'assert(YatlasOptions.MinimapLargeView == false, "normal view choice not saved"); '
                                    'b:_run("OnClick", "LeftButton"); assert(YatlasFrame:IsShown() and not BigYatlasFrame:IsShown(), "click did not return to normal view"); '
                                    'b:_run("OnClick", "LeftButton")'),
            ('minimap button', 'local b = LibDBIcon10_Yatlas; assert(b, "LibDBIcon button not registered"); '
                               'b:_run("OnEnter"); b:_run("OnLeave"); b:_run("OnMouseDown"); b:_run("OnMouseUp"); '
                               'b:_run("OnClick", "LeftButton"); b:_run("OnClick", "RightButton"); b:_run("OnClick", "RightButton"); '
                               'b:_run("OnDragStart"); MOCK.tick(1); b:_run("OnDragStop"); '
                               'YatlasOptionsButtonSlider:SetValue(45); assert(YatlasOptions.Minimap.minimapPos == 45, "slider did not move the button"); '
                               'YatlasButton_SetShown(false); assert(YatlasOptions.Minimap.hide, "hide not saved"); YatlasButton_SetShown(true)'),
            # the same options in the game's own options panel, in sync with the options window
            ('settings panel', '''
                local p, w = YatlasSettingsPanel, YatlasOptionsFrame
                assert(MOCK.settings.Yatlas and MOCK.settings.Yatlas.frame == p, "not registered in the game options")
                assert(not p:IsShown(), "shown before the game shows it")
                local n = 0
                for k, control in pairs(w.controls) do
                    n = n + 1
                    assert(p.controls[k] and p.controls[k] ~= control and p.controls[k].host == p, "control missing: "..k)
                end
                assert(n == (next(Yatlas_places) and 11 or 10), "controls: "..n)
                local P, W, o = p.controls, w.controls, YatlasOptions
                local function click(c, on) c:SetChecked(on); c:_run("OnClick") end
                w:Hide()
                -- changed in the window only: the panel shows it when it opens
                w:Show(); click(W.ButtonLargeView, true); click(W.TrackOnShow, false); W.ButtonSlider:SetValue(120); w:Hide()
                MOCK.openSettings("Yatlas")
                assert(P.ButtonLargeView:GetChecked() and not P.TrackOnShow:GetChecked() and P.ButtonSlider:GetValue() == 120, "panel not synced on show")
                -- changed in the panel: saved, and shown in the window when it opens
                click(P.ButtonLargeView, false); click(P.TrackOnShow, true); click(P.ButtonEnable, false); P.ButtonSlider:SetValue(200)
                assert(o.MinimapLargeView == false and o.Minimap.hide == true and o.Minimap.minimapPos == 200, "panel changes not saved")
                assert(o.Frames.YatlasFrame.trackonshow == "player", "track on show not saved")
                w:Show()
                assert(not W.ButtonLargeView:GetChecked() and not W.ButtonEnable:GetChecked() and W.TrackOnShow:GetChecked()
                    and W.ButtonSlider:GetValue() == 200, "window not synced on show")
                -- both open: changes go both ways at once
                click(P.ButtonEnable, true); assert(W.ButtonEnable:GetChecked(), "window not synced live")
                click(W.WorldMapTerrain, false); assert(not P.WorldMapTerrain:GetChecked() and o.WorldMapTerrain == false, "panel not synced live")
                click(P.WorldMapTerrain, true); click(P.WorldMapButton, false)
                assert(W.WorldMapTerrain:GetChecked() and not W.WorldMapButton:GetChecked() and o.WorldMapButton == false, "world map options")
                click(P.WorldMapButton, true)
                P.WorldMapTowns._init(P.WorldMapTowns, 1); assert(MOCK.lastdd.value == "none"); MOCK.lastdd.func(MOCK.lastdd)
                assert(o.WorldMapTowns == "none" and P.WorldMapTowns._ddtext == YATLAS_OPTIONS_WORLDMAPTOWNS_NONE
                    and W.WorldMapTowns._ddtext == YATLAS_OPTIONS_WORLDMAPTOWNS_NONE, "towns choice")
                Yatlas_SetWorldMapTownsMode("icon")
                -- the frame selection is separate per host; transparency and icon size follow the same frame
                local function select(c, frame)
                    local add = UIDropDownMenu_AddButton
                    UIDropDownMenu_AddButton = function(info)
                        if info.value == frame then info.GetID = function() return 1 end; info.func(info, info.arg1) end
                    end
                    c.FrameSelect._init(c.FrameSelect, 1); UIDropDownMenu_AddButton = add
                    assert(c.FrameSelect.currFrame == frame, "frame not selected")
                end
                select(P, YatlasFrame); select(W, YatlasFrame)
                P.AlphaSlider:SetValue(0.7); P.IconSizeSlider:SetValue(24)
                assert(W.AlphaSlider:GetValue() == 0.7 and W.IconSizeSlider:GetValue() == 24 and W.IconSizeSlider.ValueText:GetText() == "24", "sliders not synced")
                local big = o.Frames.BigYatlasFrame.IconSize
                select(P, BigYatlasFrame); assert(W.FrameSelect.currFrame == YatlasFrame, "selection leaked to the window")
                P.IconSizeSlider:SetValue(30)
                assert(o.Frames.BigYatlasFrame.IconSize == 30 and o.Frames.YatlasFrame.IconSize == 24 and W.IconSizeSlider:GetValue() == 24, "wrong frame changed")
                P.IconSizeSlider:SetValue(big)
                w:Hide(); MOCK.closeSettings("Yatlas"); assert(not p:IsVisible())
            '''),
            ('zone change', 'MOCK.fire("ZONE_CHANGED_NEW_AREA"); MOCK.tick(2)'),
            # minimap tiles on the Blizzard world map (every client), zone map cropped to the map edges
            ('world map terrain', 'if YATLAS_WORLDMAP_TERRAIN then '
                                  'local o = YatlasWorldMapTerrain; assert(o, "no world map overlay"); '
                                  'WorldMapFrame:Show(); WorldMapFrame:SetMapID(1429); '
                                  'assert(o:IsShown() and o._level == 2003, "overlay hidden or wrong level"); '
                                  'local n, w, h = 0, 0, 0; for _,r in ipairs(o._children) do if r ~= o.sea and r._shown then n = n + 1; w = w + r._w; h = h + r._h end end; '
                                  'assert(n == 30 and math.abs(w - 1002 * 5) < 0.01 and math.abs(h - 668 * 6) < 0.01, "tiles "..n.." width "..w.." height "..h); '
                                  'WorldMapFrame:SetMapID(1430); assert(not o:IsShown(), "dungeon map covered"); '
                                  'WorldMapFrame:SetMapID(1431); assert(not o:IsShown(), "multi-floor map covered"); '
                                  'WorldMapFrame:SetMapID(1429); YatlasOptionsWorldMapTerrain:SetChecked(false); YatlasOptionsWorldMapTerrain:_run("OnClick"); '
                                  'assert(not o:IsShown() and YatlasOptions.WorldMapTerrain == false, "option did not turn it off"); '
                                  'YatlasOptionsWorldMapTerrain:SetChecked(true); YatlasOptionsWorldMapTerrain:_run("OnClick"); assert(o:IsShown(), "option did not turn it on"); '
                                  'local m = WorldMapTrackingEnhanced.modules.Yatlas; assert(m and m:IsAvailable() and m.title == YATLAS_TITLE, "no WMTE module"); '
                                  'local d = {}; function d:CreateCheckbox(text, get, set) self.text, self.get, self.set = text, get, set; '
                                  '  return {SetTooltip = function(b, fn) d.tip = fn end} end; m:BuildMenu(d, 1429); '
                                  'assert(d.text == YATLAS_OPTIONS_WORLDMAPTERRAIN and d.get() == true and d.tip, "WMTE checkbox"); '
                                  'assert(d.set() == MenuResponse.Refresh and d.get() == false and not o:IsShown(), "WMTE menu did not turn it off"); '
                                  'YatlasOptionsFrame:Hide(); m:OpenConfig(); assert(YatlasOptionsFrame:IsShown() and WorldMapTrackingEnhanced.closed == 1, "WMTE config link"); '
                                  'assert(not YatlasOptionsWorldMapTerrain:GetChecked(), "options dialog not synced"); YatlasOptionsFrame:Hide(); '
                                  'WorldMapFrame:Show(); d.set(); assert(d.get() == true and o:IsShown(), "WMTE menu did not turn it on"); '
                                  # world map button (Krowi_WorldMapButtons): left-click toggles, right-click opens the options
                                  'local K = LibStub("Krowi_WorldMapButtons-1.4"); local b = K.Buttons and K.Buttons[1]; '
                                  'assert(b and b.Refresh and b:IsShown() and b.Icon._texture == YATLAS_ICON_PATH.."Yatlas", "no world map button"); '
                                  'assert(b:GetFrameStrata() == (K.HasNoOverlay and "TOOLTIP" or "HIGH") and (K.HasNoOverlay == (WOW_PROJECT_ID == 2 or WOW_PROJECT_ID == 5)), "button strata "..b:GetFrameStrata()); '
                                  'b:_run("OnEnter"); b:_run("OnClick", "LeftButton"); assert(not Yatlas_WorldMapTerrainEnabled() and not o:IsShown() and b.Icon._desat, "button did not turn it off"); '
                                  'b:_run("OnClick", "LeftButton"); assert(Yatlas_WorldMapTerrainEnabled() and o:IsShown() and not b.Icon._desat, "button did not turn it on"); '
                                  'b:_run("OnLeave"); b:_run("OnMouseDown"); b:_run("OnMouseUp"); '
                                  'WorldMapFrame:SetMapID(1430); b:Refresh(); assert(b.Icon._alpha < 1, "button not dimmed on uncovered map"); b:_run("OnEnter"); b:_run("OnLeave"); '
                                  'WorldMapFrame:SetMapID(1429); b:Refresh(); assert(b.Icon._alpha == 1, "button dimmed on zone map"); '
                                  'YatlasOptionsWorldMapButton:SetChecked(false); YatlasOptionsWorldMapButton:_run("OnClick"); '
                                  'assert(not b:IsShown() and YatlasOptions.WorldMapButton == false, "option did not hide the button"); '
                                  'YatlasOptionsWorldMapButton:SetChecked(true); YatlasOptionsWorldMapButton:_run("OnClick"); assert(b:IsShown(), "option did not show the button"); '
                                  'YatlasOptionsFrame:Hide(); WorldMapFrame:Show(); b:_run("OnClick", "RightButton"); '
                                  'assert(YatlasOptionsFrame:IsShown() and not WorldMapFrame:IsShown() and YatlasOptionsWorldMapButton:GetChecked(), "right click did not open the options"); '
                                  'YatlasOptionsFrame:Hide(); '
                                  'WorldMapFrame:Hide() '
                                  'else assert(YatlasWorldMapTerrain == nil and YatlasOptionsWorldMapTerrain == nil, "world map terrain outside Forever") end'),
            # open sea: a missing tile inside the map is filled with the deep water colour (Forever), or left to the Blizzard art
            ('world map sea fill', 'if YATLAS_WORLDMAP_TERRAIN then '
                                   'local _, wp = C_Map.GetWorldPosFromMapPos(1429, CreateVector2D(0.5, 0.5)); local wx, wy = wp:GetXY(); '
                                   'local col, row = Yatlas_Big2Mini_Coord(wy, wx); local dir = Yatlas_MapIDToDirectory(0); '
                                   'local key = format("%.2dx%.2d", math.floor(col), math.floor(row)); local saved = Yatlas_mapdb1[dir][key]; '
                                   'assert(saved, "no tile at "..key); Yatlas_mapdb1[dir][key] = nil; '
                                   'local o = YatlasWorldMapTerrain; WorldMapFrame:Show(); WorldMapFrame:SetMapID(1429); '
                                   'local n = 0; for _,r in ipairs(o._children) do if r ~= o.sea and r._shown then n = n + 1 end end; '
                                   'assert(n == 29 and o.sea:IsShown() == (Yatlas_WorldMapSeaColor(dir) ~= nil) and (o.sea._color or not o.sea:IsShown()), "sea fill "..n); '
                                   'Yatlas_mapdb1[dir][key] = saved; WorldMapFrame:SetMapID(1415); WorldMapFrame:SetMapID(1429); '
                                   'n = 0; for _,r in ipairs(o._children) do if r ~= o.sea and r._shown then n = n + 1 end end; '
                                   'assert(n == 30, "tiles back "..n); WorldMapFrame:Hide() end'),
            # the title bar buttons do not depend on the size of the close button, it differs per client
            ('title bar buttons', '''
                for _, frame in ipairs{"YatlasFrame", "BigYatlasFrame"} do
                    for _, b in ipairs{"CloseButton", "LockButton", "SwitchButton"} do
                        local p, rel = _G[frame..b]:GetPoint(1)
                        assert(p == "CENTER" and (rel == _G[frame] or rel == BigYatlasPositioningGuide), frame..b)
                    end
                end
            '''),
            # continents: every tile inside the canvas, no towns, button not dimmed, textures released on close
            ('world map continents', '''
                local o, count = YatlasWorldMapTerrain, 0
                local b = LibStub("Krowi_WorldMapButtons-1.4").Buttons[1]
                WorldMapFrame:Show()
                for uimap, layers in pairs(Yatlas_ContinentMaps) do
                    count = count + 1
                    WorldMapFrame:SetMapID(uimap); b:Refresh()
                    assert(o:IsShown() and b.Icon._alpha == 1, "continent not covered "..uimap)
                    assert(not (YatlasWorldMapTowns and YatlasWorldMapTowns:IsShown()), "towns on continent "..uimap)
                    assert(o.sea:IsShown() == (Yatlas_WorldMapSeaColor(layers[1][1], layers[1][2], layers[1][4]) ~= nil), "sea "..uimap)
                    if layers[1][1] == "Expansion01" then assert(o.sea:IsShown(), "no void around Outland") end
                    local n = 0
                    for _, r in ipairs(o._children) do
                        if r ~= o.sea and r._shown then
                            n = n + 1
                            local p = r._points[1]; local x, y = p[4], -p[5]
                            assert(r._texture and x > -0.01 and y > -0.01 and x + r._w < 1002.01 and y + r._h < 668.01,
                                   "tile outside "..uimap.." "..x.." "..y)
                        end
                    end
                    assert(n >= 300, "tiles "..uimap.." "..n)
                end
                assert(count >= 2, "no continents")
                assert(Yatlas_WorldMapSeaColor("Expansion01", 41, 50) == nil, "void around Quel'Thalas")
                WorldMapFrame:Hide(); o:_run("OnHide")   -- the mock does not hide children
                for _, r in ipairs(o._children) do assert(r == o.sea or r._texture == nil, "texture kept") end
                WorldMapFrame:SetMapID(1414)
                for _, r in ipairs(o._children) do assert(r == o.sea or r._texture == nil, "closed map drawn") end
                WorldMapFrame:SetMapID(1429); WorldMapFrame:Show(); assert(o:IsShown(), "zone after continent")
                WorldMapFrame:Hide()'''),
            # towns on the world map zone maps (trial on Forever): names (default), icons or off
            ('world map towns', 'if YATLAS_WORLDMAP_TOWNS then '
                                'local _, wp = C_Map.GetWorldPosFromMapPos(1429, CreateVector2D(0.5, 0.5)); local wx, wy = wp:GetXY(); '
                                'local dir = Yatlas_MapIDToDirectory(0); Yatlas_towns2[dir] = Yatlas_towns2[dir] or {}; '
                                'table.insert(Yatlas_towns2[dir], {"TestTown", wy, wx, 0}); '
                                'WorldMapFrame:Show(); WorldMapFrame:SetMapID(1429); local t = YatlasWorldMapTowns; '
                                'local function find() for _,c in ipairs(t and t._children or {}) do if c._shown and c.name == "TestTown" then return c end end end; '
                                'assert(Yatlas_WorldMapTownsMode() == "icon" and t and t:IsShown(), "towns hidden"); local p = find(); '
                                'assert(p and p.Icon._shown and not p.Label._shown, "no town icon"); p:_run("OnEnter"); p:_run("OnLeave"); '
                                'Yatlas_SetWorldMapTownsMode("label"); p = find(); '
                                'assert(p and p.Label._text == "TestTown" and p.Label._shown and not p.Icon._shown and p.Label._fontflags == "OUTLINE", "no town label"); '
                                'Yatlas_SetWorldMapTownsMode("none"); assert(not t:IsShown(), "towns not hidden"); '
                                'Yatlas_SetWorldMapTownsMode(nil); YatlasOptions.WorldMapTerrain = false; Yatlas_WorldMapTerrainRefresh(); '
                                'assert(not t:IsShown(), "towns without terrain"); YatlasOptions.WorldMapTerrain = nil; Yatlas_WorldMapTerrainRefresh(); assert(t:IsShown(), "towns back"); '
                                'YatlasOptionsFrame:Show(); assert(YatlasOptionsWorldMapTowns._ddtext == YATLAS_OPTIONS_WORLDMAPTOWNS_ICON, "drop-down text"); YatlasOptionsFrame:Hide(); '
                                'table.remove(Yatlas_towns2[dir]); WorldMapFrame:Hide() '
                                'else assert(YatlasWorldMapTowns == nil and YatlasOptionsWorldMapTowns == nil, "world map towns outside Forever") end'),
            # other place names (Retail and Forever): off by default, on the Yatlas map only when zoomed in
            ('place names', '''
                local has = next(Yatlas_places) ~= nil
                assert(has == (WOW_PROJECT_ID == 1 or WOW_PROJECT_ID == 18), "place name data")
                assert((YatlasOptionsWorldMapPlaces ~= nil) == has, "place names check box")
                local f = YatlasFrame; f:Show(); YatlasFramePlayerJumpButton_Seek(f, "player")
                local opt, entry = YatlasOptions.Frames.YatlasFrame
                local function shown()
                    YAPoints_Update(f)
                    local n = 0
                    for _, p in ipairs(f.pointframes) do
                        if p:IsShown() and p.dat and p.dat.setsubname == "landmarks_places" then
                            n = n + 1
                            assert(p.Icon._texture == YATLAS_ICON_PATH.."Icon-Place.tga", "place icon")
                        end
                    end
                    return n
                end
                local function menu()
                    entry = nil; shown()
                    local add = UIDropDownMenu_AddButton
                    UIDropDownMenu_AddButton = function(info) if info.value == "landmarks_places" then entry = info end end
                    UIDROPDOWNMENU_MENU_LEVEL, UIDROPDOWNMENU_MENU_VALUE = 2, "landmarks"
                    YFOODropDown_Initialize()
                    UIDROPDOWNMENU_MENU_LEVEL, UIDROPDOWNMENU_MENU_VALUE = 1, nil
                    UIDropDownMenu_AddButton = add
                    return entry
                end
                local function checked() menu(); return entry.checked(entry) end
                -- names under the icons
                local function labels()
                    shown()
                    local n = 0
                    for _, p in ipairs(f.pointframes) do
                        if p:IsShown() and p.Label and p.Label._shown then
                            n = n + 1
                            assert(p.Label._text == p.dat.name and p.Label._fontsize >= 12, "label text")
                        end
                    end
                    return n
                end
                assert(shown() == 0, "places on by default")
                assert(labels() == 0, "names by default")
                local before = MOCK.refreshed; f:AdjustLocation(0, 0, true)
                assert(MOCK.refreshed == before, "moving the map redraws the open menu")
                assert((menu() ~= nil) == has, "menu entry")
                if has then
                    assert(not checked(), "checked by default")
                    entry.func({value = entry.value}, nil, nil, true)
                    assert(checked() and shown() > 0, "places not shown")
                    assert(labels() > 0, "no names on the Yatlas map")
                    -- a smaller area at the same spot gets an icon, but no name
                    local first, dup
                    for _, p in ipairs(f.pointframes) do
                        if p:IsShown() and p.Label and p.Label._shown and p.dat.rank then first = p.dat end
                    end
                    assert(first, "no place with a name")
                    local all = Yatlas_places[opt.Map]
                    local row = all[first.rank]
                    table.insert(all, {"TestDup", row[2], row[3], 0, 0}); YAPoints_ForceUpdate(f); shown()
                    for _, p in ipairs(f.pointframes) do
                        if p:IsShown() and p.dat and p.dat.name == "TestDup" then dup = p end
                    end
                    assert(dup and not (dup.Label and dup.Label._shown), "names overlap")
                    table.remove(all); YAPoints_ForceUpdate(f)
                    local zoom = opt.Zoom; opt.Zoom = 64; assert(shown() == 0 and labels() == 0, "places when zoomed out"); opt.Zoom = zoom
                    opt.PointCfg.landmarks = true; assert(shown() == 0, "places without landmarks"); opt.PointCfg.landmarks = nil
                    entry.func({value = entry.value}, nil, nil, false)
                    assert(not checked() and shown() == 0 and labels() == 0, "places not hidden")
                    -- world map
                    local _, wp = C_Map.GetWorldPosFromMapPos(1429, CreateVector2D(0.5, 0.5)); local wx, wy = wp:GetXY()
                    local list = Yatlas_places[Yatlas_MapIDToDirectory(0)]
                    local cities, towns = Yatlas_cities, Yatlas_towns2
                    Yatlas_cities, Yatlas_towns2 = {}, {}
                    -- a place, a smaller one at the same spot and one of another zone (Westfall)
                    table.insert(list, 1, {"TestPlace", wy, wx, 0, 0})
                    table.insert(list, 2, {"TestSmall", wy, wx, 0, 0})
                    table.insert(list, 3, {"TestFar", wy + 600, wx, 0, 40})
                    WorldMapFrame:Show(); WorldMapFrame:SetMapID(1429)
                    local function find(name)
                        for _, c in ipairs(YatlasWorldMapTowns._children) do if c._shown and c.name == (name or "TestPlace") then return c end end
                    end
                    assert(not find(), "places on the world map by default")
                    local box = YatlasOptionsWorldMapPlaces
                    box:SetChecked(true); box:_run("OnClick")
                    assert(YatlasOptions.WorldMapPlaces == true and find() and find().Icon._shown
                        and find().Icon._texture == YATLAS_ICON_PATH.."Icon-Place.tga", "no place icon on the world map")
                    Yatlas_SetWorldMapTownsMode("label"); assert(find().Label._text == "TestPlace" and not find().Icon._shown, "no place label")
                    assert(not find("TestSmall"), "place names overlap")
                    local known = false
                    for _, id in pairs(Yatlas_UiMapIds[Yatlas_MapIDToDirectory(0)]) do known = known or id == 1429 end
                    assert(known == (WOW_PROJECT_ID == 18) and (not known or not find("TestFar")), "place of another zone")
                    for i = 1, 40 do Yatlas_WorldMapTerrainRefresh(); Yatlas_WorldMapTownsRescale() end
                    assert(find().Label._fontsize == 12, "label size changed: "..tostring(find().Label._fontsize))
                    -- a town at the same spot goes first
                    Yatlas_towns2 = {[Yatlas_MapIDToDirectory(0)] = {{"TestTown", wy, wx, 0}}}
                    Yatlas_WorldMapTerrainRefresh(); assert(find("TestTown") and not find(), "place over a town")
                    Yatlas_towns2 = {}; Yatlas_WorldMapTerrainRefresh(); assert(find(), "place not back")
                    Yatlas_SetWorldMapTownsMode("none"); assert(not YatlasWorldMapTowns:IsShown(), "places without towns")
                    Yatlas_SetWorldMapTownsMode(nil)
                    box:SetChecked(false); box:_run("OnClick"); assert(not find(), "places not hidden on the world map")
                    for i = 1, 3 do table.remove(list, 1) end
                    Yatlas_cities, Yatlas_towns2 = cities, towns; WorldMapFrame:Hide()
                end
                f:Hide()
            '''),
            # Retail: the present Tirisfal Glades (uiMapID 2070) is map 2532, with the coordinates of map 0
            ('phase map', '''
                if next(Yatlas_PhaseMaps) then
                    local present, past = Yatlas_PhaseMaps[2532].tiles, Yatlas_mapdb1.Azeroth
                    local oldpos, oldmap, oldworld = UnitPosition, C_Map.GetBestMapForUnit, C_Map.GetWorldPosFromMapPos
                    local mapid, uimap = 2532, 2070
                    UnitPosition = function() return 1600, 250, 0, mapid end
                    C_Map.GetBestMapForUnit = function() return uimap end
                    C_Map.GetWorldPosFromMapPos = function(m, p)
                        local x, y = p:GetXY()
                        return m == 2070 and 2532 or 0, CreateVector2D(3837.5 - y * 3012.5, 3033.33 - x * 4518.75)
                    end
                    assert(Yatlas_GetUnitLocation("player") == "Azeroth", "player not found in the present")
                    local f = YatlasFrame; f:Show(); YatlasFramePlayerJumpButton_Seek(f, "player")
                    local col, row = Yatlas_Big2Mini_Coord(250, 1600)
                    local key = format("%.2dx%.2d", math.floor(col), math.floor(row))
                    assert(present[key] and past[key] and present[key] ~= past[key], "no tiles at "..key)
                    local function shows(id)
                        for _, c in ipairs(f.texturelayout) do for _, t in ipairs(c) do
                            if t:IsShown() and t._texture == id then return true end end end
                    end
                    assert(shows(present[key]) and not shows(past[key]), "present terrain not drawn")
                    mapid, uimap = 0, 18; MOCK.tick(10)
                    assert(shows(past[key]) and not shows(present[key]), "past terrain not drawn")
                    mapid, uimap = 0, 1429; MOCK.tick(10)
                    assert(shows(present[key]), "present is not the default outside the zone")
                    f:Hide()
                    local function onmap(id)
                        for _, r in ipairs(YatlasWorldMapTerrain._children) do if r._shown and r._texture == id then return true end end
                    end
                    WorldMapFrame:Show(); WorldMapFrame:SetMapID(2070)
                    assert(YatlasWorldMapTerrain:IsShown() and onmap(present[key]) and not onmap(past[key]), "world map: present")
                    WorldMapFrame:SetMapID(18); assert(onmap(past[key]) and not onmap(present[key]), "world map: past")
                    UnitPosition, C_Map.GetBestMapForUnit, C_Map.GetWorldPosFromMapPos = oldpos, oldmap, oldworld
                    WorldMapFrame:SetMapID(1429); WorldMapFrame:Hide()
                end
            '''),
            # Retail: both timelines of Silithus are uiMapID 81, only the map art differs
            ('phase art', '''
                if Yatlas_PhaseMaps[1817] then
                    local present, past = Yatlas_PhaseMaps[1817].tiles, Yatlas_mapdb1.Kalimdor
                    local oldpos, oldmap, oldworld, oldart = UnitPosition, C_Map.GetBestMapForUnit, C_Map.GetWorldPosFromMapPos, C_Map.GetMapArtID
                    local uimap, art = 81, 962
                    UnitPosition = function() return -7200, 900, 0, 1 end
                    C_Map.GetBestMapForUnit = function() return uimap end
                    C_Map.GetMapArtID = function() return art end
                    C_Map.GetWorldPosFromMapPos = function(m, p)
                        local x, y = p:GetXY()
                        return 1, CreateVector2D(-5872.92 - y * 2706.25, 2983.33 - x * 4058.33)
                    end
                    local town
                    for _, v in ipairs(Yatlas_towns2.Kalimdor) do if v[4] == 3427 then town = v end end
                    local col, row = Yatlas_Big2Mini_Coord(900, -7200)
                    local key = format("%.2dx%.2d", math.floor(col), math.floor(row))
                    assert(present[key] and past[key] and present[key] ~= past[key], "no tiles at "..key)
                    local f, names, oldadd = YatlasFrame, {}, YAPoints_AddPoint
                    YAPoints_AddPoint = function(a, set, name, ...) names[name or "?"] = true; return oldadd(a, set, name, ...) end
                    local function step(what, now)
                        names = {}; MOCK.tick(25)
                        local t = MOCK.timers or {}; MOCK.timers = {}; for _, fn in ipairs(t) do fn() end
                        local good, bad = present[key], past[key]
                        if not now then good, bad = bad, good end
                        local seen = {}
                        for _, c in ipairs(f.texturelayout) do for _, x in ipairs(c) do if x:IsShown() and x._texture then seen[x._texture] = true end end end
                        assert(seen[good] and not seen[bad], what..": wrong terrain")
                        assert((Yatlas_TownName(town) == nil) == now, what..": town")
                        assert(next(names), what..": points not rebuilt")
                        assert((names[town[1]] == nil) == now, what..": town on the Yatlas map")
                        WorldMapFrame:Show(); WorldMapFrame:SetMapID(1429); WorldMapFrame:SetMapID(81)
                        local map, pin = {}, false
                        for _, r in ipairs(YatlasWorldMapTerrain._children) do if r._shown and r._texture then map[r._texture] = true end end
                        for _, c in ipairs(YatlasWorldMapTowns._children) do if c._shown and c.name == town[1] then pin = true end end
                        assert(map[good] and not map[bad], what..": world map terrain")
                        assert(pin ~= now, what..": town on the world map")
                        WorldMapFrame:Hide()
                    end
                    f:Show(); YatlasFramePlayerJumpButton_Seek(f, "player"); YAPoints_RequestUpdate()
                    step("present", true)
                    art = 86; step("past", false)
                    art = 962; step("present again", true)
                    art = 86; step("past again", false)
                    uimap = 1429; step("outside the zone", true)
                    YAPoints_AddPoint = oldadd; f:Hide()
                    UnitPosition, C_Map.GetBestMapForUnit, C_Map.GetWorldPosFromMapPos, C_Map.GetMapArtID = oldpos, oldmap, oldworld, oldart
                    WorldMapFrame:SetMapID(1429); WorldMapFrame:Hide()
                end
            '''),
            # Retail: the zones whose timelines share one uiMapID; every zone of a continent has a timeline of its own
            ('phase zones', '''
                -- uiMapID, MapID of the present, map art of the past / present, tile, world X, world Y,
                -- continent (Directory, MapID) and another zone of it that has to stay in the present
                for _, z in ipairs(Yatlas_PhaseMaps[1019] and {
                        {70, 1019, 75, 498, "40x38", -3680, -4388, "Kalimdor", 1, 1817, "30x45"},
                        {62, 2131, 67, 1176, "32x18", 7300, -260, "Kalimdor", 1, 1817, "30x45"},
                        {14, 1945, 15, 1137, "35x34", -1333, -1867, "Azeroth", 0, 2532, "31x27"},
                        {17, 1190, 18, 628, "38x54", -12000, -3466, "Azeroth", 0, 1945, "35x34"}} or {}) do
                    local zone, phaseid, pastart, nowart, key, wx, wy, dir, inst, otherid, otherkey = unpack(z)
                    local ruins, other, old = Yatlas_PhaseMaps[phaseid].tiles, Yatlas_PhaseMaps[otherid].tiles, Yatlas_mapdb1[dir]
                    local oldpos, oldmap, oldworld, oldart = UnitPosition, C_Map.GetBestMapForUnit, C_Map.GetWorldPosFromMapPos, C_Map.GetMapArtID
                    local art = {[zone] = nowart, [81] = 86}     -- 86: outside Silithus its art says nothing
                    UnitPosition = function() return wx, wy, 0, inst end
                    C_Map.GetBestMapForUnit = function() return zone end
                    C_Map.GetMapArtID = function(id) return art[id] end
                    C_Map.GetWorldPosFromMapPos = function(m, p)
                        local x, y = p:GetXY()
                        return inst, CreateVector2D(wx + 1250 - y * 2500, wy + 1750 - x * 3500)
                    end
                    local f = YatlasFrame; f:Show(); YatlasFramePlayerJumpButton_Seek(f, "player")
                    local function step(what, now)
                        MOCK.tick(10)
                        local good, bad = ruins[key], old[key]
                        if not now then good, bad = bad, good end
                        local t = Yatlas_GetPhaseTiles(dir)
                        assert(t == Yatlas_GetPhaseTiles(dir), what..": another table for the same timeline")
                        assert(other[otherkey] and t[otherkey] == other[otherkey], what..": another zone lost its present")
                        assert(t[key] == (now and good or nil), what..": wrong tiles")
                        local seen, map = {}, {}
                        for _, c in ipairs(f.texturelayout) do for _, x in ipairs(c) do if x:IsShown() and x._texture then seen[x._texture] = true end end end
                        assert(seen[good] and not seen[bad], what..": wrong terrain")
                        WorldMapFrame:Show(); WorldMapFrame:SetMapID(1429); WorldMapFrame:SetMapID(zone)
                        for _, r in ipairs(YatlasWorldMapTerrain._children) do if r._shown and r._texture then map[r._texture] = true end end
                        assert(map[good] and not map[bad], what..": world map terrain")
                        WorldMapFrame:Hide()
                    end
                    step(zone.." present", true); art[zone] = pastart; step(zone.." past", false); art[zone] = nowart; step(zone.." present again", true)
                    f:Hide()
                    UnitPosition, C_Map.GetBestMapForUnit, C_Map.GetWorldPosFromMapPos, C_Map.GetMapArtID = oldpos, oldmap, oldworld, oldart
                    WorldMapFrame:SetMapID(1429); WorldMapFrame:Hide()
                end
            '''),
            # event driven point rebuilds are coalesced into one timer, hidden frames only get marked
            ('timers flushed', 'local t = MOCK.timers or {}; MOCK.timers = {}; for _,fn in ipairs(t) do fn() end'),
            ('coalesce', 'YatlasFrame:Show(); MOCK.fire("AREA_POIS_UPDATED"); MOCK.fire("AREA_POIS_UPDATED"); '
                         'MOCK.fire("PLAYER_ENTERING_WORLD", false, false); '
                         'assert(#MOCK.timers == 1, "expected 1 coalesced update, got "..#MOCK.timers); local t = MOCK.timers or {}; MOCK.timers = {}; for _,fn in ipairs(t) do fn() end; '
                         'assert(not YatlasFrame.yap_dirty, "shown frame left dirty")'),
            ('hidden dirty', 'YatlasFrame:Hide(); BigYatlasFrame:Hide(); MOCK.fire("AREA_POIS_UPDATED"); local t = MOCK.timers or {}; MOCK.timers = {}; for _,fn in ipairs(t) do fn() end; '
                             'assert(YatlasFrame.yap_dirty and BigYatlasFrame.yap_dirty, "hidden frames not marked dirty")'),
            ('rebuild on show', 'YatlasFrame:Show(); assert(not YatlasFrame.yap_dirty, "OnShow did not rebuild"); '
                                'MOCK.tick(2); YatlasFrame:Hide()'),
            # hover tooltip: icons stay inside their slot and the line is as tall as the icon
            ('tooltip layout', 'YatlasFrame:Show(); MOCK.tick(2); local p; '
                               'for _,v in ipairs(YatlasFrame.pointframes) do if v:IsShown() and v.dat then p = v; break end end; '
                               'assert(p, "no point shown"); YAPoints_UpdateTooltip(YatlasFrame, YatlasTooltip, p, "add"); '
                               'local l = YatlasTooltip.lines[1]; assert(l and l:IsShown(), "no tooltip line"); '
                               'assert(l.Icon:GetWidth() <= YATLAS_LEGEND_SLOT and l:GetHeight() >= l.Icon:GetHeight(), "icon outside its line"); '
                               'l.Icon:SetWidth(25.6); l.Icon:SetHeight(25.6); YatlasTooltip:LayoutLine(l); '
                               'assert(l.Icon:GetWidth() == YATLAS_LEGEND_SLOT and l:GetHeight() == YATLAS_LEGEND_SLOT, "large icon not fitted"); '
                               'YAPoints_UpdateTooltip(YatlasFrame, YatlasTooltip, p, "remove"); YatlasFrame:Hide()'),
            # a reused tooltip line must not keep the crop of the icon it showed before (POIIcons capital)
            ('tooltip reuse', 'YatlasFrame:Show(); MOCK.tick(2); local p; '
                              'for _,v in ipairs(YatlasFrame.pointframes) do if v:IsShown() and v.dat then p = v; break end end; '
                              'YAPoints_UpdateTooltip(YatlasFrame, YatlasTooltip, p, "add"); YAPoints_UpdateTooltip(YatlasFrame, YatlasTooltip, p, "remove"); '
                              'local l = YatlasTooltip.lines[1]; l.Icon:SetTexCoord(0.5, 0.625, 0, 0.125); '
                              'YAPoints_UpdateTooltip(YatlasFrame, YatlasTooltip, p, "add"); '
                              'local c = l.Icon._texcoord or {}; '
                              'assert(l.Icon._atlas == nil or (c[1] == 0 and c[2] == 1 and c[3] == 0 and c[4] == 1), '
                              '       "atlas drawn with old crop "..table.concat(c, ",")); '
                              'YAPoints_UpdateTooltip(YatlasFrame, YatlasTooltip, p, "remove"); YatlasFrame:Hide()'),
            # map tiles: a full size grid on the clipped canvas; panning inside a tile only moves the canvas
            ('tile grid', 'local f = YatlasFrame; f:Show(); MOCK.tick(2); f:StepZoom(-1); f:StepZoom(-1); f:StepZoom(-1); '
                          'local vf = YatlasFrameViewFrame; assert(vf._clips, "view does not clip"); local z = f:GetZoom(); '
                          'assert(f.tilecols == math.ceil(vf:GetWidth()/z)+1 and f.tilerows == math.ceil(vf:GetHeight()/z)+1, "grid size"); '
                          'for hx = 1,f.tilecols do for hy = 1,f.tilerows do local t = f.texturelayout[hx][hy]; '
                          '  assert(t:GetWidth() == z and t:GetHeight() == z, "tile not full size"); local c = t._texcoord; '
                          '  assert(c[1] == 0 and c[2] == 1 and c[3] == 0 and c[4] == 1, "tile cropped"); '
                          '  local _, rel, _, px, py = t:GetPoint(1); assert(rel == vf.Canvas and px == z*(hx-1) and py == -z*(hy-1), "tile anchor") end end; '
                          'local n = f.tilecols*f.tilerows + 1; while _G["YatlasFrameMapTexture"..n] do assert(not _G["YatlasFrameMapTexture"..n]:IsShown(), "stray tile "..n); n = n + 1 end; '
                          'local calls = 0; local old = YAPoints_Update; YAPoints_Update = function(...) calls = calls + 1; return old(...) end; '
                          'local x, y = f:GetLocation(); local bx, by = math.floor(x), math.floor(y); '
                          'f:SetLocation(bx + 0.25, by + 0.5); calls = 0; f:SetLocation(bx + 0.75, by + 0.125); '
                          'local _, rel, _, cx, cy = vf.Canvas:GetPoint(1); '
                          'assert(rel == vf and math.abs(cx + 0.75*z) < 1e-6 and math.abs(cy - 0.125*z) < 1e-6, "canvas offset "..cx..","..cy); '
                          'assert(calls == 0, "points rebuilt inside one tile"); f:SetLocation(bx + 1.5, by + 0.5); '
                          'YAPoints_Update = old; assert(calls == 1, "points not rebuilt on a new tile: "..calls); f:Hide()'),
            ('drag state', 'assert(rawget(_G, "YATLAS_LASTDRAGX") == nil and rawget(_G, "YA_elapsed") == nil, "drag globals leaked"); '
                           'assert(rawget(_G, "point") == nil, "global point leaked")'),
            ('bindings', 'YatlasFrame:Toggle(); BigYatlasFrame:Toggle(); BigYatlasFrame:Toggle(); YatlasFrame:Toggle()'),
            ('slash', 'for k,fn in pairs(SlashCmdList) do if k:find("YATLAS") then fn("") end end'),
        ]
        for name, code in steps:
            r = L.eval(f'function() local ok, e = pcall(function() {code} end) if not ok then return tostring(e) end end')()
            if r:
                problems.append(f'step {name}: {r}')
    g = L.globals()
    errors = list(g.MOCK.errors.values())
    missing = dict(g.MOCK.missing.items())
    unknown = dict((g.MOCK.unknownMethods or L.table()).items())
    templates = list((g.MOCK.unknownTemplates or L.table()).keys())
    chat = list(g.MOCK.chat.values())
    return problems, errors, missing, unknown, templates, chat, L

if __name__ == '__main__':
    want = sys.argv[1:] or [f[0] for f in FLAVORS]
    failed = 0
    for f in FLAVORS:
        if f[0] not in want:
            continue
        problems, errors, missing, unknown, templates, chat, L = run(*f)
        print(f'===== {f[0]}')
        nils = [k for k in sorted(missing) if '/Data/' not in k and '<python>' not in k and not IGNORE.match(k)]
        for p in problems: print('  PROBLEM', p)
        for e in errors: print('  SCRIPT ERROR', e)
        for k in nils: print('  nil global', k, missing[k])
        if templates: print('  templates the mock does not know:', templates)
        if chat: print('  chat:', chat[:5])
        n = len(problems) + len(errors) + len(nils)
        print('  OK' if n == 0 else f'  {n} issue(s)')
        failed += n
    sys.exit(1 if failed else 0)
