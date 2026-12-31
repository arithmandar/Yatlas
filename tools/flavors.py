"""Client flavours Yatlas ships data for.

Each flavour gets its own Data/<folder>/mapdb.lua + mapdb2.lua. The files start with a
client check (YATLAS_CLIENT, see Core/Constants.lua) and return right away on other clients.

world: the tile maps Yatlas can show, in drop-down order.
       (MapID, uiMapID used for the name / C_Map calls, English fallback name[, name source])
       name source 'map' = use GetRealZoneText(MapID) instead of the UiMap name.
teleports: tools/data/areatrigger_teleport_<name>.csv (which AreaTrigger enters which instance)
corpse: tools/data/map_corpse_<build>.csv fallback for instances without a trigger
        ('self' = the flavour's own Map.db2 Corpse_0/Corpse_1 columns)
journal: use JournalInstanceEntrance.db2 (mainline) as the primary instance source
renamed_towns: {name in the hand picked town list: (AreaTable ID of its new name in this client,
                uiMapID of its zone, C_Map.GetMapArtID of that zone in the past)}
                the zone has two timelines (Zidormi); Yatlas_TownName picks the name in game
past_towns: {name in the hand picked town list: (uiMapID of its zone, C_Map.GetMapArtID of that zone in the past)}
            towns that no longer exist in the present; only shown while the player is in the past
phase_maps: {MapID with the present terrain of a zone: (MapID of the shown map, uiMapIDs of the past version
             [, C_Map.GetMapArtID of that zone in the past])}
            zones with two timelines whose present terrain is a map of its own with the same coordinates;
            its tiles are written to Yatlas_PhaseMaps and drawn over those of the shown map. The map art
            is needed when both timelines use the same uiMapID
continent_skip: {uiMapID of a continent: MapIDs of UiMapAssignment.db2 not to draw on it}
continent_crop: {uiMapID of a continent: {MapID: (first column, first row, last column, last row)}} the tiles of
                a second tile map to draw on it (tile coordinates), when the rest would cover the continent
zone_entrances: (instance MapID, zone uiMapID, x, y, source) entrances known only as zone map
                coordinates; converted to world coordinates with UiMapAssignment.db2
"""

FLAVORS = {
    'ClassicEra': dict(
        build='1.15.9.71313', check='isClassicEra', label='Classic Era',
        world=[
            (0, 1415, 'Eastern Kingdoms'),
            (1, 1414, 'Kalimdor'),
        ],
        teleports='azerothcore', corpse='1.13.0.28211',
        retired={13, 29, 44, 169, 598},   # test maps and the unused old Scarlet Monastery
        instance_fixes=[
            # Naxxramas floats above the Plaguelands; AreaTrigger 4055 is the attunement check
            # at the entrance (no areatrigger_teleport row because the WotLK version moved)
            (0, 533, -3730.290039, 3133.149902, 'AreaTrigger 4055 (Naxxramas entrance)'),
        ],
    ),
    'TBC': dict(
        build='2.5.6.71321', check='isTBC', label='Burning Crusade Classic (Anniversary)',
        world=[
            (0, 1415, 'Eastern Kingdoms'),
            (1, 1414, 'Kalimdor'),
            (530, 1945, 'Outland'),     # 987 is an orphan copy outside the world map tree
        ],
        teleports='azerothcore', corpse='7.3.5.26972',
        retired={13, 29, 44, 169, 598},   # test maps and the unused old Scarlet Monastery
        instance_fixes=[
            # Naxxramas floats above the Plaguelands; AreaTrigger 4055 is the attunement check
            # at the entrance (no areatrigger_teleport row because the WotLK version moved)
            (0, 533, -3730.290039, 3133.149902, 'AreaTrigger 4055 (Naxxramas entrance)'),
        ],
        # Quel'Thalas without the empty tiles around it, they cover the Plaguelands
        continent_crop={1415: {530: (42, 2, 47.69, 21)}},
    ),
    'Mists': dict(
        build='5.5.4.71317', check='isMists', label='Mists of Pandaria Classic',
        world=[
            (0, 13, 'Eastern Kingdoms'),
            (1, 12, 'Kalimdor'),
            (530, 1467, 'Outland'),     # 5.5.4: 101 does not exist; 987 is an orphan copy
            (571, 113, 'Northrend'),
            (646, 207, 'Deepholm'),
            (732, 244, 'Tol Barad'),
            (870, 424, 'Pandaria'),
            (1064, 504, 'Isle of Thunder'),
            (974, 407, 'Darkmoon Island'),
        ],
        teleports='mists', corpse='7.3.5.26972',
        # MoP instances that are no longer reachable (old versions replaced in Cataclysm / MoP)
        retired={44, 169, 189, 289, 309, 598, 627, 637, 721, 734, 930, 951, 977, 995, 1032},
        instance_fixes=[
            (0, 1004, 2924.379883, -798.429016, 'approx.: old Scarlet Monastery courtyard (AreaTrigger 45)'),
            (870, 1136, 613.852417, 1230.899292, 'WorldSafeLocs "Garrosh Raid - Exit Target"'),
        ],
        # Quel'Thalas without the empty tiles around it, they cover the Plaguelands; the Isle of
        # Thunder with less of its dark sea
        continent_crop={13: {530: (42, 2, 47.69, 21)}, 424: {1064: (19, 17, 24.33, 21.89)}},
    ),
    'Forever': dict(
        # World of Warcraft: Forever (WOW_PROJECT_CAMELOT = 18): the 1-60 world on the mainline engine
        build='1.60.1.71427', check='isForever', label='World of Warcraft: Forever',
        world=[
            (0, 1415, 'Eastern Kingdoms'),
            (1, 1414, 'Kalimdor'),
            (2991, 2665, 'Zephras Isle'),   # 2665 = the continent entry, 2521 the zone
        ],
        # Forever's own Map.db2 has the entrances (Corpse) of the original instances; the new
        # 1.60 dungeons and raids have no entrance in the client data (no JournalInstanceEntrance,
        # Corpse 0, no AreaTrigger), so they come from zone_entrances
        teleports='azerothcore', corpse='self',
        retired={13, 29, 44, 169, 598},   # test maps and the unused old Scarlet Monastery
        instance_fixes=[
            # Naxxramas floats above the Plaguelands; AreaTrigger 4055 is the attunement check
            (0, 533, -3730.290039, 3133.149902, 'AreaTrigger 4055 (Naxxramas entrance)'),
        ],
        # (instance MapID, zone uiMapID, x, y on the zone map, source)
        zone_entrances=[
            (3065, 1455, 42, 55, 'almostgaming.com'),                    # The Hall of Thanes (Ironforge)
            (2999, 1420, 63.3, 67.5, 'warcraftmaps.com'),                # Ruins of Lordaeron (Tirisfal Glades)
            (2998, 1437, 47.9, 56.5, 'warcraftmaps.com'),                # Excavation Site: Wetlands
            (2959, 1416, 8, 61.2, 'almostgaming.com, sewer entrance'),   # City of Dalaran (Alterac Mountains)
            (2970, 1434, 21.4, 27.9, 'warcraftmaps.com'),                # The Drowned City (Stranglethorn Vale)
            (3039, 2548, 37.5, 37.5, 'warcraftmaps.com'),                # Krol'dok Stronghold (Riverglades)
            (2994, 1445, 75.5, 13.7, 'warcraftmaps.com'),                # Alcaz Prison (Dustwallow Marsh)
            (2974, 1447, 38.7, 33.4, 'warcraftmaps.com'),                # Blackmaw Hold (Azshara)
            (3001, 1449, 48.1, 6.1, 'warcraftmaps.com'),                 # The Shaper's Terrace (Un'Goro Crater)
            (2981, 2482, 89.0, 32.0, 'wowhead.com'),                     # Hyjal Summit raid (Mount Hyjal)
            (3052, 1452, 49.79, 47.16, 'icy-veins.com'),                 # Barrow Deeps raid (Winterspring door)
            (3052, 2482, 68.87, 62.47, 'icy-veins.com'),                 # Barrow Deeps raid (Mount Hyjal door)
        ],
    ),
    'Mainline': dict(
        build='12.1.7.71423', check='isRetail', label='Retail (Midnight)',
        world=[
            (0, 13, 'Eastern Kingdoms'),
            (1, 12, 'Kalimdor'),
            (530, 101, 'Outland'),
            (571, 113, 'Northrend'),
            (646, 207, 'Deepholm'),
            (732, 244, 'Tol Barad'),
            (870, 424, 'Pandaria'),
            (1064, 504, 'Isle of Thunder'),
            (1116, 572, 'Draenor'),
            (1220, 619, 'Broken Isles'),
            (1669, 994, 'Argus'),
            (1642, 875, 'Zandalar'),
            (1643, 876, 'Kul Tiras'),
            (1718, 1355, 'Nazjatar'),
            (2222, 1550, 'The Shadowlands'),
            (2374, 1970, 'Zereth Mortis'),
            (2444, 1978, 'Dragon Isles'),
            (2570, 2118, 'The Forbidden Reach'),
            (2454, 2133, 'Zaralek Cavern'),
            (2548, 2200, 'Emerald Dream'),
            (2552, 2274, 'Khaz Algar (Surface)', 'map'),
            (2601, 2274, 'Khaz Algar'),
            (2706, 2346, 'Undermine'),
            (2127, 2369, 'Siren Isle'),
            (2738, 2371, "K'aresh"),
            (2694, 2413, 'Harandar'),
            (2771, 2405, 'Voidstorm'),
            (974, 407, 'Darkmoon Island'),
        ],
        journal=True, corpse='self',
        # Okril'lon Hold; map art of the Blasted Lands (UiMapXMapArt.db2): 18 = past, 628 = present
        renamed_towns={'Dreadmaul Hold': (7026, 17, 18)},
        # Tirisfal Glades after the Battle for Lordaeron (uiMapID 2070); past = Tirisfal Glades 18, Undercity 90
        # Silithus after the sword (Silithus: The Wound); both timelines are uiMapID 81, map art
        # (UiMapXMapArt.db2) 86 = past, 962 = present
        # Dustwallow Marsh with the ruins of Theramore: uiMapID 70, map art 75 = past, 498 = present
        # Darkshore after the war (8.1 Darkshore Outdoor Final Phase): uiMapID 62, map art 67 = past,
        # 1176 = present. 1918 (Kalimdor Darkshore Phase) still has Lor'danel intact and lacks the south
        # Arathi Highlands after the warfront (Arathi Highlands 2): uiMapID 14, map art 15 = past, 1137 = present
        # Blasted Lands after the Iron Horde (Blasted Lands Phase): uiMapID 17, map art 18 = past, 628 = present
        phase_maps={2532: (0, (18, 90)), 1945: (0, (14,), 15), 1190: (0, (17,), 18),
                    1817: (1, (81,), 86), 1019: (1, (70,), 75), 2131: (1, (62,), 67)},
        past_towns={'Bronzebeard Encampment': (81, 86)},
        # the new Quel'Thalas is part of the Eastern Kingdoms tiles, the old one (530) would cover it
        continent_skip={13: (530,)},
        # Tol Barad and the Isle of Thunder with less of their dark sea
        continent_crop={13: {732: (27.7, 31.2, 32.1, 37.8)}, 424: {1064: (19, 17, 24.33, 21.89)}},
    ),
}
