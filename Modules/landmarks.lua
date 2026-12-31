
-- userdat for our own points: {nil,nil,nil,nil, fallback icon code, atlas}
-- the atlases are the ones the game's own maps; use the fallback codes select
-- the old Yatlas icons when an atlas is not available (see setuppoint)
local landmarkaltdungeon = {nil,nil,nil,nil,-1,"Dungeon"}     -- blue circle
local landmarkaltraid = {nil,nil,nil,nil,-1,"Raid"}           -- green circle
local landmarkalttown = {nil,nil,nil,nil,-4,"poi-town"}
local landmarkaltcity = {nil,nil,nil,nil,5,"poi-majorcity"}
local landmarkaltplace = {nil,nil,nil,nil,-5}                 -- signpost, Images\Icons\Icon-Place.tga
-- capitals with a faction icon of Interface\Minimap\POIIcons (Retail: 46 - 49), drawn like the world map
local landmarkaltpoi = {}
local function cityalt(v)
    if(v[5] ~= 2) then
        return landmarkalttown
    end
    local icon = v[7]
    if(icon and icon >= 46 and icon <= 49 and Yatlas_GetPOITextureCoords) then
        landmarkaltpoi[icon] = landmarkaltpoi[icon] or {nil,nil,nil,nil,icon,nil}
        return landmarkaltpoi[icon]
    end
    return landmarkaltcity
end

local atlasexists = Yatlas_AtlasExists   -- cached, Core\Compat.lua

local set = {name="landmarks"}

-- Categories, each with its own entry in the landmarks submenu. PointCfg["landmarks"] hides all
-- of them, PointCfg["landmarks_<kind>"] one category (true = hidden, like the other sets).
local KINDS = {
    {key = "instances", label = function() return YATLAS_POINTS_LM_INSTANCES end},
    {key = "capitals",  label = function() return YATLAS_POINTS_LM_CAPITALS end},
    {key = "towns",     label = function() return YATLAS_POINTS_LM_TOWNS end},
    -- lakes, peaks, ruins, farms ... : off until switched on (PointCfg false = shown), and only drawn
    -- from PLACE_ZOOM on, there are thousands of them
    {key = "places",    label = function() return YATLAS_POINTS_LM_PLACES end,
                        off = true, available = function() return next(Yatlas_places) ~= nil end},
    {key = "travel",    label = function() return YATLAS_POINTS_LM_TRAVEL end,
                        mainline = true},   -- only the mainline map API has these POIs
    {key = "other",     label = function() return YATLAS_POINTS_LM_OTHER end},
}
local PLACE_ZOOM = 100      -- screen pixels per map tile (533 yards)
local PLACES = "landmarks_places"
local kindopt = {}
for _, k in ipairs(KINDS) do
    kindopt[k.key] = {setsubname = "landmarks_"..k.key}
end

-- area POIs from the map API: boats, zeppelins, portals and the teleport networks are "travel"
local TRAVEL_ATLASES = {"^taxinode_continent", "^teleportationnetwork", "^flightmaster"}
local function apikind(v)
    local atlas = v[6] and string.lower(v[6])
    if(atlas) then
        for _, pat in ipairs(TRAVEL_ATLASES) do
            if(string.find(atlas, pat)) then
                return "travel"
            end
        end
    end
    return "other"
end

function set.getpoints(name, map)
    -- loaded on demand, reset on AREA_POIS_UPDATED and loading screens (Core\MapFrame.lua)
    Yatlas_LoadLandmarks(map)

    -- we got these from map api.  don't use if we see Megellan
    if(type(Yatlas_Landmarks[map]) == "table" and Magellan_Init == nil) then
        for h,v in ipairs(Yatlas_Landmarks[map]) do
            local x,y = Yatlas_Big2Mini_Coord(v[1],v[2])

            YAPoints_AddPoint(nil, "landmarks", v[3], x, y, kindopt[apikind(v)], Yatlas_Landmarks[map][h])
        end
    end

    -- we got these...from OURSELVES!
    if(type(Yatlas_instances[map]) == "table") then
        for h,v in ipairs(Yatlas_instances[map]) do
            local x,y = Yatlas_Big2Mini_Coord(v[2],v[3])

            -- v[5] = Map.db2 InstanceType (1 = dungeon, 2 = raid)
            local alt = (v[5] == 2) and landmarkaltraid or landmarkaltdungeon
            YAPoints_AddPoint(nil, "landmarks", v[1], x, y, kindopt.instances, alt)
        end
    end

    -- world map towns and capitals (AreaPOI.db2) v[5] = 1 town, 2 capital v[7] = POIIcons index
    if(type(Yatlas_cities) == "table" and type(Yatlas_cities[map]) == "table") then
        for h,v in ipairs(Yatlas_cities[map]) do
            local x,y = Yatlas_Big2Mini_Coord(v[2],v[3])

            YAPoints_AddPoint(nil, "landmarks", v[1], x, y,
                              (v[5] == 2) and kindopt.capitals or kindopt.towns, cityalt(v))
        end
    end

    -- other named areas (AreaTable.db2 + terrain files): {name, worldY, worldX, AreaTableID}
    for h,v in ipairs(Yatlas_places[map] or {}) do
        local x,y = Yatlas_Big2Mini_Coord(v[2],v[3])

        YAPoints_AddPoint(nil, "landmarks", v[1], x, y, kindopt.places, landmarkaltplace)
    end

     -- 'other towns' ...we got these...from OURSELVES!
    if(type(Yatlas_towns2[map]) == "table") then
        for h,v in ipairs(Yatlas_towns2[map]) do
            local x,y = Yatlas_Big2Mini_Coord(v[2],v[3])

            local townname = Yatlas_TownName(v)     -- nil: not in this timeline
            if(townname) then
                YAPoints_AddPoint(nil, "landmarks", townname, x, y, kindopt.towns, landmarkalttown)
            end
        end
    end
end

-- Changing the timeline is not tied to an event we can rely on: while a map is shown, look once a
-- second whether a town got its other name or (dis)appeared, and rebuild the points if so.
local timetowns        -- towns that depend on the timeline, collected on first use
local wasinpast = {}
local elapsed = 0
function set.OnUpdate(name, frame, ela)
    elapsed = elapsed + (ela or 0)
    if(elapsed < 1) then
        return
    end
    elapsed = 0

    if(timetowns == nil) then
        timetowns = {}
        for _, towns in pairs(Yatlas_towns2) do
            for _, v in ipairs(towns) do
                if(v[5]) then
                    table.insert(timetowns, v)
                end
            end
        end
    end

    for _, v in ipairs(timetowns) do
        local past = Yatlas_TownInPast(v)
        if(past ~= (wasinpast[v] or false)) then
            wasinpast[v] = past
            YAPoints_RequestUpdate()
        end
    end
end

function set.setuppoint(point, env, dat) 
    local text, bg = point.Foreground, point.Icon
    local x1, x2, y1, y2
    local r, g, b
    local bgtextname
    local iconsize = env.iconsize

    local tindex = dat.userdat[5]
    local atlas = dat.userdat[6]

    -- prefer the game's atlas (C_AreaPoiInfo atlasName, or our dungeon / raid / town icons)
    if(not atlasexists(atlas)) then
        atlas = nil
    end

    -- legacy = draw the old Yatlas circle / star (no atlas and no POIIcons API)
    local legacy = false
    if(atlas) then
        tindex = nil
    elseif(tindex == nil) then
        tindex = 4
        legacy = true
    elseif(tindex >= 0 and Yatlas_GetPOITextureCoords == nil) then
        tindex = (tindex == 5) and 5 or 4
        legacy = true
    end

    if(atlas) then
        r,g,b = 1,1,1
    elseif(tindex < 0 or legacy) then
        x1 = 0 y1 = 0
        x2 = 1 y2 = 1

        r = 0.2
        g = 0.6
        b = 1
        bgtextname = YATLAS_ICON_PATH.."Icon-Circle"
        if(tindex == 5) then
            bgtextname = YATLAS_ICON_PATH.."Icon-Star"
            iconsize = iconsize+2
        elseif(tindex == -1) then
            r = 0.9
            g = 0.1
            b = 0.9
            bgtextname = YATLAS_ICON_PATH.."Icon-Cave"
        elseif(tindex == -4) then
            r = 0.3
            g = 0.8
            b = 1
            bgtextname = YATLAS_ICON_PATH.."Icon-Exclaim"
        elseif(tindex == -5) then
            r,g,b = 1,1,1
            bgtextname = YATLAS_ICON_PATH.."Icon-Place.tga"
        end
    else
       x1, x2, y1, y2 = Yatlas_GetPOITextureCoords(tindex)
       r,g,b = 1,1,1
       bgtextname  = "Interface\\Minimap\\POIIcons"
    end

    point:Show()
    point:SetOffset(dat.x, dat.y)
    text:SetText("")

    bg:Show()
    if(atlas) then
        iconsize = iconsize * Yatlas_AtlasScale(atlas)
    end
    bg:SetHeight(iconsize)
    bg:SetWidth(iconsize)
    if(atlas) then
        Yatlas_SetAtlas(bg, atlas)
    else
        bg:SetTexture(bgtextname)
        bg:SetTexCoord(x1, x2, y1, y2)
    end
    bg:SetVertexColor(r, g, b, 1)
end

function set.setuplegend(point, env, dat)
    env.iconsize = 16
    set.setuppoint(point, env, dat)

    point.Text:SetText(dat.name)
    point.Desc:SetText(dat.userdat[4])     -- area POI description from the map API
end

function set.configmenu(name, lm)
    local cfg = YatlasOptions.Frames[lm].PointCfg

    if(UIDROPDOWNMENU_MENU_LEVEL == 1) then
        local info = {}
        info.text = YATLAS_POINTS_LANDMARKS
        info.func = YFOODropDown_do_toggle_normal
        info.checked = cfg and not cfg[name]
        info.value = name
        info.keepShownOnClick = 1
        info.hasArrow = 1
        UIDropDownMenu_AddButton(info)
    elseif(UIDROPDOWNMENU_MENU_LEVEL == 2 and UIDROPDOWNMENU_MENU_VALUE == name) then
        for _, k in ipairs(KINDS) do
            -- Forever runs the mainline UI and map API as well
            if((not k.mainline or (YATLAS_CLIENT and YATLAS_CLIENT.isMainlineUI)) and
                    (not k.available or k.available())) then
                local info = {}
                info.text = k.label()
                info.func = YFOODropDown_do_toggle_normal
                info.value = name.."_"..k.key
                if(k.off) then
                    info.checked = cfg and cfg[info.value] == false
                else
                    info.checked = cfg and not cfg[info.value]
                end
                info.keepShownOnClick = 1
                UIDropDownMenu_AddButton(info, 2)
            end
        end
    end
end

-- hidden when the whole set or the point's category is switched off
function set.showme(v, lm)
    local opt = YatlasOptions.Frames[lm]
    local cfg = opt.PointCfg

    if(v.setsubname == PLACES) then
        return not cfg[v.setname] and cfg[PLACES] == false and (opt.Zoom or 256) >= PLACE_ZOOM
    end
    return not (cfg[v.setname] or cfg[v.setsubname])
end

YAPoints_RegisterSet(set)

