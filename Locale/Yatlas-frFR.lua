-- frFR localization for Yatlas (UTF-8)
-- Strings not defined here fall back to Yatlas-enUS.lua.

if (GetLocale() == "frFR") then

YATLAS_HELP_TEXT = {
    "Yatlas affiche une carte du monde entier basée sur le terrain de la minicarte.\n\nCliquez sur la carte et faites-la glisser pour vous déplacer ; utilisez la molette de la souris pour zoomer. Les menus du haut permettent de choisir une carte ou une zone, ou d’aller à votre position.\n\nSurvolez un point pour afficher une infobulle. Le menu « Afficher les points » permet de choisir les points affichés."
};

YATLAS_TAB_DATA = "Afficher les données";
YATLAS_TAB_OPTIONS = "Options";
YATLAS_BUTTON_TOOLTIP1 = "Yatlas";
YATLAS_BUTTON_TOOLTIP2 = "- Cliquez pour ouvrir Yatlas";
YATLAS_BUTTON_TOOLTIP3 = "- Faites glisser pour déplacer le bouton de la minicarte";
YATLAS_BUTTON_TOOLTIP4 = "- Clic droit pour ouvrir les options";
YATLAS_PLAYERJUMP = "Aller au joueur";
YATLAS_OPTIONSBUTTON = "Options";
YATLAS_OPTIONS_TITLE = "Options de Yatlas";
YATLAS_OPTIONS_BUTTONPOS = "Position du bouton de la minicarte";
YATLAS_OPTIONS_BUTTONPOS_TIP = "%d degrés";
YATLAS_OPTIONS_ENABLEBUTTON = "Afficher le bouton de la minicarte";
YATLAS_OPTIONS_BUTTONLARGEVIEW = "Clic sur la minicarte : grande vue";
YATLAS_OPTIONS_TRACKONSHOW = "Centrer sur le joueur à l’ouverture";
YATLAS_OPTIONS_WORLDMAPTERRAIN = "Afficher le terrain de la minicarte sur la carte du monde";
YATLAS_OPTIONS_WORLDMAPTERRAIN_TIP = "Cartes de zone uniquement. Les cartes du monde et des continents, les donjons et les cartes à plusieurs niveaux gardent la carte de Blizzard.";
YATLAS_OPTIONS_WORLDMAPBUTTON = "Afficher le bouton Yatlas sur la carte du monde";
YATLAS_WORLDMAPBUTTON_TOOLTIP_LEFT = "- Cliquez pour afficher ou masquer le terrain de la minicarte";
YATLAS_OPTIONS_ALPHA = "Transparence";
YATLAS_OPTIONS_ICONSIZE = "Taille des icônes";
YATLAS_OPTIONS_ENABLECOORD = "Afficher les coordonnées du curseur";
YATLAS_POINTS_SHOWPOINTS_TITLE = "Afficher les points";
YATLAS_POINTS_LANDMARKS = "Lieux importants";
YATLAS_POINTS_LM_INSTANCES = "Instances";
YATLAS_POINTS_LM_CAPITALS = "Capitales";
YATLAS_POINTS_LM_TOWNS = "Villes";
YATLAS_POINTS_LM_TRAVEL = "Transports";
YATLAS_POINTS_LM_OTHER = "Autres";
YATLAS_POINTS_GRAVEYARDS = "Cimetières";
YATLAS_POINTS_TAXINODES = "Points de vol";
YATLAS_POINTS_DELVES = DELVES_LABEL or "Gouffres";
YATLAS_POINTS_RACES = DRAGONRIDING_RACES_MAP_TOGGLE or "Courses de vol dynamique";
YATLAS_POINTS_MAPNOTES = "MapNotes";
YATLAS_POINTS_GATHERER = "Gatherer";
YATLAS_POINTS_GATHERER_TREASURE = "Trésors";
YATLAS_POINTS_GATHERER_ORES = "Minerais";
YATLAS_POINTS_GATHERER_HERBS = "Herbes";
YATLAS_POINTS_CTMAPMOD = "CTMapMod";
YATLAS_UNKNOWN_ZONE = "Inconnu";
YATLAS_BIGDRAGMESSAGE = "Cliquez sur la carte et faites-la glisser pour déplacer la vue.";
BINDING_NAME_YATLAS_TOGGLE = "Afficher/masquer Yatlas";
BINDING_NAME_YATLAS_BIG_TOGGLE = "Afficher/masquer la grande fenêtre Yatlas";

YATLAS_SWITCH_TO_BIG = "Passer en grande vue";
YATLAS_SWITCH_TO_NORMAL = "Passer en vue normale";
YATLAS_TOOLTIP_LOCKED_TITLE = "Fenêtre verrouillée";
YATLAS_TOOLTIP_LOCKED = "Cliquez pour la déverrouiller et pouvoir la déplacer.";
YATLAS_TOOLTIP_UNLOCKED_TITLE = "Fenêtre déverrouillée";
YATLAS_TOOLTIP_UNLOCKED = "Vous pouvez déplacer la fenêtre. Cliquez pour la verrouiller.";
YATLAS_TOOLTIP_SHOWPOINTS = "Choisissez les points affichés sur la carte.";
YATLAS_TOOLTIP_ZOOM_TITLE = "Zoom";
YATLAS_TOOLTIP_ZOOM = "Affiche les commandes de zoom. Vous pouvez aussi zoomer avec la molette de la souris.";
YATLAS_TOOLTIP_PLAYERJUMP = "Cliquez pour centrer la carte sur votre personnage.\nMaj-clic pour continuer à le suivre pendant vos déplacements.";
YATLAS_TOOLTIP_PLAYERJUMP_FOLLOWING = "Suit votre personnage. Cliquez pour arrêter.";
YATLAS_TOOLTIP_OPTIONS = "Transparence, taille des icônes, points affichés et bouton de la minicarte.";
end
