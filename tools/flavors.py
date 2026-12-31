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
gone_towns: names in the hand picked town list that no longer exist in this client, although AreaTable.db2 still
              has them (no ground with their area ID in the terrain files)
phase_maps: {MapID with the present terrain of a zone: (MapID of the shown map, uiMapIDs of the past version
             [, C_Map.GetMapArtID of that zone in the past])}
            zones with two timelines whose present terrain is a map of its own with the same coordinates;
            its tiles are written to Yatlas_PhaseMaps and drawn over those of the shown map. The map art
            is needed when both timelines use the same uiMapID
continent_skip: {uiMapID of a continent: MapIDs of UiMapAssignment.db2 not to draw on it}
continent_crop: {uiMapID of a continent: {MapID: (first column, first row, last column, last row)}} the tiles of
                a second tile map to draw on it (tile coordinates), when the rest would cover the continent
area_towns: MapIDs whose towns are taken from AreaTable.db2 (Flags_0 0x200000) and placed in the middle of
            their ground in the terrain files; area_skip / area_extra / area_capitals: AreaTable IDs to leave
            out, to add without the flag and to draw as capitals; area_pos: {AreaTable ID: (zone uiMapID, x, y,
            source)} another position for areas much larger than the town. Every other named area of these maps
            becomes a place name (Yatlas_places), also those in area_skip, except the districts of capitals and
            the areas in place_skip (with everything inside them)
zone_entrances: (instance MapID, zone uiMapID, x, y, source) entrances known only as zone map
                coordinates; converted to world coordinates with UiMapAssignment.db2
"""

# settlements of the old world; Classic Era, Anniversary and Forever have no town flag (they are towns in the later ones)
OLD_WORLD_TOWNS = {
    808,  # North Gate Outpost
    806,  # South Gate Outpost
    314,  # Go'Shek Farm
    925,  # Algaz Station
    99,  # Rebel Camp
    1703,  # The Mor'shan Rampart
    3177,  # Warsong Labor Camp
    2360,  # Silverwing Outpost
    420,  # Silverwind Refuge
    1997,  # Bloodvenom Post
    3319,  # Silverwing Grove
}

FLAVORS = {
    'ClassicEra': dict(
        build='1.15.9.71313', product='wow_classic_era', check='isClassicEra', label='Classic Era',
        world=[
            (0, 1415, 'Eastern Kingdoms'),
            (1, 1414, 'Kalimdor'),
        ],
        teleports='azerothcore', corpse='1.13.0.28211',
        area_towns=(0, 1), area_extra=OLD_WORLD_TOWNS,
        place_skip={152},   # The Bulwark, already a town of the hand picked list
        retired={13, 29, 44, 169, 598},   # test maps and the unused old Scarlet Monastery
        instance_fixes=[
            # Naxxramas floats above the Plaguelands; AreaTrigger 4055 is the attunement check
            # at the entrance (no areatrigger_teleport row because the WotLK version moved)
            (0, 533, -3730.290039, 3133.149902, 'AreaTrigger 4055 (Naxxramas entrance)'),
        ],
    ),
    'TBC': dict(
        build='2.5.6.71321', product='wow_anniversary', check='isTBC', label='Burning Crusade Classic (Anniversary)',
        world=[
            (0, 1415, 'Eastern Kingdoms'),
            (1, 1414, 'Kalimdor'),
            (530, 1945, 'Outland'),     # 987 is an orphan copy outside the world map tree
        ],
        teleports='azerothcore', corpse='7.3.5.26972',
        area_towns=(0, 1, 530),
        area_extra=OLD_WORLD_TOWNS | {
            4085,  # Shattered Sun Staging Area
            3584,  # Blood Watch
            3488,  # Tranquillien
            3844,  # Mok'Nathal Village
            3573,  # Odesyus' Landing
            3576,  # Azure Watch
            3493,  # Sanctum of the Sun
            3462,  # Fairbreeze Village
            3807,  # Reaver's Fall
            3665,  # Falconwing Square
            3812,  # Spinebreaker Post
            3815,  # Expedition Point
            3602,  # Kessel's Crossing
        },
        place_skip={152},   # The Bulwark, already a town of the hand picked list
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
        build='5.5.4.71317', product='wow_classic', check='isMists', label='Mists of Pandaria Classic',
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
        area_towns=(0, 1, 530, 571, 646, 732, 870, 1064),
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
        build='1.60.1.71619', product='wowf', check='isForever', label='World of Warcraft: Forever',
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
        # the new zones; this client has no town flag, so the towns are listed here. Shen'dralas has an inn,
        # but no area of its own for it
        area_towns=(0, 1, 2991),
        # settlements (inn or vendors)
        area_extra=OLD_WORLD_TOWNS | {
            16724,  # Farholde Keep
            16727,  # Powderfuse Port
            16743,  # Rog'mar
            16726,  # Bolder'ok
            16744,  # Southern Watch
            16848,  # Elderwild
            16849,  # Summit of Eternity
            16624,  # Shen'dar Village
            16635,  # Thendal Village
            16636,  # Falaath Village
            16638,  # Valanaar
        },
        # its area is the whole summit; the inn is at (zone uiMapID, x, y, source)
        area_pos={16849: (2482, 69.2, 49.1, 'classicwowforever.com')},
        # Gilneas City and New Avalon are not part of the playable world; The Bulwark is already a town of the
        # hand picked list
        place_skip={16757, 16335, 152},
    ),
    'Mainline': dict(
        build='12.1.7.71586', product='wow', check='isRetail', label='Retail (Midnight)',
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
        area_towns=(0, 1, 530, 571, 646, 732, 870, 1064, 1116, 1220, 1669, 1642, 1643, 1718, 2222, 2374, 2444, 2570,
                    2454, 2548, 2552, 2601, 2706, 2127, 2738, 2694, 2771),
        # flagged as a town, but a city district, a starting area, a landscape or gone in the present
        area_skip={
            6555,  # Northern Elwynn Mountains
            9,  # Northshire Valley
            5398,  # Stormwind City Outskirts
            924,  # Valley of Kings
            5390,  # The Canals
            271,  # Ruins of Southshore
            146,  # Stonewrought Dam
            16084,  # The Royal Exchange
            16083,  # Walk of Elders
            16085,  # Court of Blood
            8411,  # Lion's Rest
            340,  # Ruins of Kargath
            809,  # Gates of Ironforge
            16086,  # Court of the Sun
            5154,  # Mage Quarter
            7486,  # Stormwind Gate
            5150,  # Dwarven District
            5314,  # Stormwind Lake
            5316,  # Olivia's Pond
            9171,  # Stormwind Embassy
            5151,  # Cathedral Square
            5148,  # Trade District
            5346,  # Stormwind City Cemetery
            5397,  # The Wollerton Stead
            5149,  # Old Town
            5030,  # Shallow's End
            5428,  # The Eastern Earthshrine
            6292,  # Stormwind Keep
            16202,  # Witherbark Bluffs
            220,  # Red Cloud Mesa
            188,  # Shadowglen
            363,  # Valley of Trials
            1657,  # Darnassus
            2300,  # Caverns of Time
            5168,  # Valley of Honor
            5170,  # Valley of Strength
            6747,  # Razor Hill Outskirts
            5169,  # Valley of Spirits
            6748,  # Sen'jin Village Outskirts
            5171,  # Valley of Wisdom
            5167,  # The Drag
            5687,  # The Howling Oak
            5332,  # Orgrimmar Embassy
            5781,  # Nordune Ridge
            5429,  # The Western Earthshrine
            6750,  # Razor Hill Watchtower
            3526,  # Ammen Vale
            3431,  # Sunstrider Isle
            3487,  # Silvermoon City (Burning Crusade)
            3896,  # Aldor Rise
            3898,  # Scryer's Tier
            3469,  # Thuron's Livery
            5853,  # Garrosh'ar Point
            7269,  # Spire of Light
            9604,  # Tusk Isle
            9603,  # Isle of Fangs
            8965,  # Xibala
            8729,  # The Sliver
            8962,  # Terrace of the Devoted
            8727,  # Garden of the Loa
            9345,  # The Golden Road
            8732,  # Temple of the Prophet
            9543,  # The Mugambala
            9361,  # Terrace of the Speakers
            8666,  # Grand Bazaar
            9173,  # The Zocalo
            9172,  # Terrace of the Chosen
            9364,  # Conqueror's Path
            9768,  # Vulture's Nest
            9624,  # Verdant Hollow
            9974,  # Mistvine Ledge
            10015,  # Tol Dagor
            9338,  # Waning Glacier
            8717,  # Boralus Harbor
            8716,  # Proudmoore Keep
            8718,  # Tradewinds Market
            9767,  # Shrine of the Storm
            9829,  # Windfall Cavern
            11400,  # The Maw
            11002,  # Old Gate
            12909,  # Cliffs of Respite
            14511,  # Wingrest Bay
            13722,  # Wild Coast
            13921,  # Ancient Bough
            14516,  # Lost Canal
            13754,  # The Carving Winds
            13728,  # Ruby Life Pools
            15132,  # Terrace of the Moon
            14860,  # Amirdrassil
            15017,  # Rootwoven Strand
            14944,  # The Undersea
            15106,  # Bleak Sand
            15025,  # The Faded Shore
            15326,  # Growling Hollow
            15024,  # Torchlight Mine
            14852,  # Stillstone Pond
            14850,  # The Whirring Field
            14851,  # Fungal Fields
            15537,  # Stormtide Dregs
            15538,  # Deadfin Mire
            15539,  # Ghoststone Diggings
            15536,  # Jetsam Drift
            15535,  # Flotsam Shoal
            15944,  # Tempest's Crest
            12245,  # Glitterfall Basin
            9824,  # Mudfisher Cove
            8711,  # Gloom Hollow
            9833,  # Diretusk Hollow
            8866,  # Deadwood Cove
            8919,  # Whistlebloom Oasis
            9961,  # Veiled Grotto
            9623,  # Tidebreak Summit
            8689,  # Zul'jan Ruins
            8913,  # Zo'bal Ruins
            14848,  # The Aegis Wall
            9170,  # Timbered Strand
            9367,  # Brennadam Square (Brennadam is a town of its own)
        },
        # settlements without the flag
        area_extra={
            16203,  # Camp Stonewash
            16586,  # Torntusk Overlook
            16183,  # Amani'Zar Village
            16418,  # Shadebasin Watch
            15995,  # Fairbreeze Village
            16001,  # Tranquillien
            16774,  # Tokka's Landing
            16426,  # Silverglade Refuge
            5950,  # Grookin Hill
            5931,  # The Arboretum
            6077,  # Sri-La Village
            5855,  # Tian Monastery
            5935,  # Pearlfin Village
            5936,  # Pang's Stead
            6000,  # Zhu's Watch
            6007,  # Thunder Cleft
            5968,  # Stoneplow
            6013,  # Dawnchaser Retreat
            6016,  # Sentinel Basecamp
            6146,  # Marista
            6059,  # Binan Village
            6094,  # Eastwind Rest
            6095,  # Westwind Rest
            6128,  # Shado-Pan Fallback
            6383,  # Winter's Blossom
            6166,  # Longying Outpost
            6193,  # Rensai's Watchpost
            6197,  # Shado-Pan Garrison
            6315,  # Klaxxi'vess
            6368,  # Soggy's Gamble
            6334,  # The Sunset Brewgarden
            6080,  # Serpent's Overlook
            6516,  # Paw'don Village
            6923,  # Embaari Village
            6957,  # Exile's Rise
            6869,  # Wor'gol
            6864,  # Bladespire Citadel
            6777,  # Stonefang Outpost
            7033,  # Darkspear's Edge
            7115,  # Zangarra
            7112,  # Frostwolf Overlook
            7098,  # Vol'jin's Pride
            7133,  # Durotan's Grasp
            7132,  # Redemption Rise
            6925,  # Anchorite's Sojourn
            6933,  # Terokkar Refuge
            7197,  # Axefall
            7198,  # Southport
            7059,  # Wor'var
            7063,  # Riverside Post
            7081,  # Telaari Station
            7061,  # Yrel's Watch
            7162,  # Pinchwhistle Gearworks
            6876,  # Bastion Rise
            7111,  # Crow's Crook
            6914,  # Deeproot
            7183,  # Breaker's Crown
            7075,  # Wolf's Stand
            7522,  # Lion's Watch
            7523,  # Vol'mar
            7536,  # Aktar's Post
            7750,  # Sha'naari Refuge
            7116,  # Elodor
            7097,  # Fort Wrynn
            7332,  # Stormshield
            7004,  # Frostwall
            7078,  # Lunarfall
            7180,  # Talon Watch
            7036,  # Veil Terokk
            7481,  # Akeeta's Hovel
            7199,  # Apexis Excavation
            7340,  # Azurewing Repose
            7535,  # Challiane's Terrace
            7599,  # Shackle's Den
            7642,  # Bradensbrook
            7564,  # Forsaken Foothold
            7803,  # Valdisdall
            7699,  # Greywatch
            7850,  # Lorna's Watch
            7726,  # Skyhorn
            7815,  # Obsidian Overlook
            7662,  # Ironhorn Enclave
            8029,  # Starsong Refuge
            7733,  # Nesingwary's Retreat
            7949,  # Stonehoof Watch
            8371,  # Wardens' Redoubt
            8560,  # Vengeance Point
            8554,  # Deliverance Point
            8230,  # Irongrove Retreat
            7840,  # Meredil
            8148,  # Suramar City
            8350,  # Illidari Perch
            8370,  # Watchers' Aerie
            9140,  # Hope's Landing
            9139,  # Light's Purchase
            9138,  # The Veiled Den
            9045,  # Atal'Gral
            9381,  # Southwind Station
            8903,  # Eastpoint Station
            9124,  # Anglepoint Wharf
            10550,  # Utama's Stand
            11394,  # Ekka's Hideaway
            10979,  # Darkhaven
            10982,  # Pridefall Hamlet
            11515,  # Tirna Vaal
            11531,  # Hibernal Hollow
            12858,  # Heart of the Forest
            13231,  # Root-Home
            13161,  # Claw's Edge
            13333,  # Spider's Watch
            12248,  # Keres' Rest
            13305,  # Plague Watch
            11467,  # The Spearhead
            13399,  # Xandria's Vigil
            13437,  # Ve'nari's Refuge
            13632,  # Haven
            13690,  # Faith's Repose
            13658,  # Pilgrim's Grace
            13764,  # Maruukai
            13834,  # Camp Antonidas
            13859,  # Camp Nowhere
            13888,  # Three-Falls Lookout
            13743,  # Timberstep Outpost
            13780,  # Teerakai
            13772,  # Broadhoof Outpost
            14010,  # Shady Sanctuary
            14147,  # Pinewood Post
            14524,  # Uktulut Outpost
            13736,  # Apex Observatory
            13732,  # Dragonscale Basecamp
            13864,  # Gelikyr Post
            13820,  # Eon's Fringe
            13942,  # Rubyscale Outpost
            13934,  # Rhonin's Shield
            14346,  # Uktulut Pier
            14656,  # Morqut Village
            15115,  # Bel'ameth
            13825,  # Azure Archives
            13818,  # Temporal Conflux
            14520,  # Loamm
            14655,  # Obsidian Rest
            14659,  # Dragonscale Camp
            14858,  # Verdant Landing
            14912,  # Wellspring Overlook
            14772,  # Freywold Village
            14837,  # Durgaz Cabin
            14784,  # Rambleshire
            14767,  # Mmarl
            15034,  # Lightspark
            14928,  # Light's Redoubt
            14812,  # Opportunity Point
            15107,  # Lorel's Crossing
            14820,  # Shadowvein Point
            14958,  # Wildcamp Or'lay
            15528,  # Gutterville
            15797,  # Eco-Dome: Rhovan
            15802,  # Shan'dorah
            15807,  # Overlook Zo'Shuul
            15928,  # Har'mara
            15950,  # Locus Point
            15958,  # Masters' Perch
        },
        # cities, drawn as capitals (most of them have no flag either)
        area_capitals={
            15969,  # Silvermoon City
            6142,  # Shrine of Seven Stars
            6554,  # Shrine of Two Moons
            7502,  # Dalaran
            8670,  # Dazar'alor
            8568,  # Boralus
            10565,  # Oribos
            13862,  # Valdrakken
            14771,  # Dornogal
            14753,  # City of Threads
            15347,  # Undermine
        },
        # Darnassus, the old Silvermoon City, Stormwind City Outskirts, Brennadam Square (in the town of Brennadam)
        place_skip={1657, 3487, 5398, 9367},
        # Okril'lon Hold; map art of the Blasted Lands (UiMapXMapArt.db2): 18 = past, 628 = present
        renamed_towns={'Dreadmaul Hold': (7026, 17, 18)},
        gone_towns={
            'Kolkar Village',       # now Magram Territory (Desolace)
            'The Talondeep Path',   # the tunnel is now the open Talondeep Pass (Ashenvale / Stonetalon Mountains)
            'Mirage Raceway', 'Ironstone Camp', 'The Weathered Nook',     # flooded (Thousand Needles)
            'Roguefeather Den',     # collapsed (Thousand Needles)
            'Dalaran',              # now Dalaran Crater (a place name)
        },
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

# MoP Classic has the world after the Cataclysm as well: the same choices as for Retail (areas that do not exist
# in it are ignored)
FLAVORS['Mists'].update(
    area_skip=FLAVORS['Mainline']['area_skip'] | {
        5409,  # The Old Barracks (Stormwind City)
    },
    area_extra=FLAVORS['Mainline']['area_extra'] | {
        4085,  # Shattered Sun Staging Area
    },
    area_capitals=FLAVORS['Mainline']['area_capitals'],
    place_skip={5398},  # Stormwind City Outskirts
    gone_towns=FLAVORS['Mainline']['gone_towns'],
)
