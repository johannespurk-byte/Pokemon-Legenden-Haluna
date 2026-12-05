// Haluna: graphics and learnsets of the Pokémon only found in the Haluna region
// (species data in src/data/pokemon/species_info/haluna_families.h, art from tools/haluna_mons/draw.py).

const u32 gMonFrontPic_Kokolu[] = INCGFX_U32("graphics/pokemon/kokolu/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_Kokolu[] = INCGFX_U16("graphics/pokemon/kokolu/normal.pal", ".gbapal");
const u32 gMonBackPic_Kokolu[] = INCGFX_U32("graphics/pokemon/kokolu/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_Kokolu[] = INCGFX_U16("graphics/pokemon/kokolu/shiny.pal", ".gbapal");
const u8 gMonIcon_Kokolu[] = INCGFX_U8("graphics/pokemon/kokolu/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_Kokolu[] = INCGFX_U8("graphics/pokemon/kokolu/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_Kokolu[] = INCGFX_COMP("graphics/pokemon/kokolu/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_Kokolu[] = INCGFX_U16("graphics/pokemon/kokolu/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_Kokolu[] = INCGFX_U16("graphics/pokemon/kokolu/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_Kokolu[] = {
    overworld_ascending_frames(gObjectEventPic_Kokolu, 4, 4),
};
#endif //OW_POKEMON_OBJECT_EVENTS

const u32 gMonFrontPic_Palmagon[] = INCGFX_U32("graphics/pokemon/palmagon/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_Palmagon[] = INCGFX_U16("graphics/pokemon/palmagon/normal.pal", ".gbapal");
const u32 gMonBackPic_Palmagon[] = INCGFX_U32("graphics/pokemon/palmagon/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_Palmagon[] = INCGFX_U16("graphics/pokemon/palmagon/shiny.pal", ".gbapal");
const u8 gMonIcon_Palmagon[] = INCGFX_U8("graphics/pokemon/palmagon/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_Palmagon[] = INCGFX_U8("graphics/pokemon/palmagon/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_Palmagon[] = INCGFX_COMP("graphics/pokemon/palmagon/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_Palmagon[] = INCGFX_U16("graphics/pokemon/palmagon/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_Palmagon[] = INCGFX_U16("graphics/pokemon/palmagon/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_Palmagon[] = {
    overworld_ascending_frames(gObjectEventPic_Palmagon, 4, 4),
};
#endif //OW_POKEMON_OBJECT_EVENTS

const u32 gMonFrontPic_Funkini[] = INCGFX_U32("graphics/pokemon/funkini/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_Funkini[] = INCGFX_U16("graphics/pokemon/funkini/normal.pal", ".gbapal");
const u32 gMonBackPic_Funkini[] = INCGFX_U32("graphics/pokemon/funkini/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_Funkini[] = INCGFX_U16("graphics/pokemon/funkini/shiny.pal", ".gbapal");
const u8 gMonIcon_Funkini[] = INCGFX_U8("graphics/pokemon/funkini/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_Funkini[] = INCGFX_U8("graphics/pokemon/funkini/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_Funkini[] = INCGFX_COMP("graphics/pokemon/funkini/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_Funkini[] = INCGFX_U16("graphics/pokemon/funkini/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_Funkini[] = INCGFX_U16("graphics/pokemon/funkini/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_Funkini[] = {
    overworld_ascending_frames(gObjectEventPic_Funkini, 4, 4),
};
#endif //OW_POKEMON_OBJECT_EVENTS

const u32 gMonFrontPic_Magmarok[] = INCGFX_U32("graphics/pokemon/magmarok/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_Magmarok[] = INCGFX_U16("graphics/pokemon/magmarok/normal.pal", ".gbapal");
const u32 gMonBackPic_Magmarok[] = INCGFX_U32("graphics/pokemon/magmarok/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_Magmarok[] = INCGFX_U16("graphics/pokemon/magmarok/shiny.pal", ".gbapal");
const u8 gMonIcon_Magmarok[] = INCGFX_U8("graphics/pokemon/magmarok/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_Magmarok[] = INCGFX_U8("graphics/pokemon/magmarok/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_Magmarok[] = INCGFX_COMP("graphics/pokemon/magmarok/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_Magmarok[] = INCGFX_U16("graphics/pokemon/magmarok/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_Magmarok[] = INCGFX_U16("graphics/pokemon/magmarok/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_Magmarok[] = {
    overworld_ascending_frames(gObjectEventPic_Magmarok, 4, 4),
};
#endif //OW_POKEMON_OBJECT_EVENTS

const u32 gMonFrontPic_Muschli[] = INCGFX_U32("graphics/pokemon/muschli/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_Muschli[] = INCGFX_U16("graphics/pokemon/muschli/normal.pal", ".gbapal");
const u32 gMonBackPic_Muschli[] = INCGFX_U32("graphics/pokemon/muschli/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_Muschli[] = INCGFX_U16("graphics/pokemon/muschli/shiny.pal", ".gbapal");
const u8 gMonIcon_Muschli[] = INCGFX_U8("graphics/pokemon/muschli/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_Muschli[] = INCGFX_U8("graphics/pokemon/muschli/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_Muschli[] = INCGFX_COMP("graphics/pokemon/muschli/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_Muschli[] = INCGFX_U16("graphics/pokemon/muschli/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_Muschli[] = INCGFX_U16("graphics/pokemon/muschli/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_Muschli[] = {
    overworld_ascending_frames(gObjectEventPic_Muschli, 4, 4),
};
#endif //OW_POKEMON_OBJECT_EVENTS

const u32 gMonFrontPic_Korallon[] = INCGFX_U32("graphics/pokemon/korallon/anim_front.png", ".4bpp.smol");
const u16 gMonPalette_Korallon[] = INCGFX_U16("graphics/pokemon/korallon/normal.pal", ".gbapal");
const u32 gMonBackPic_Korallon[] = INCGFX_U32("graphics/pokemon/korallon/back.png", ".4bpp.smol");
const u16 gMonShinyPalette_Korallon[] = INCGFX_U16("graphics/pokemon/korallon/shiny.pal", ".gbapal");
const u8 gMonIcon_Korallon[] = INCGFX_U8("graphics/pokemon/korallon/icon.png", ".4bpp");
#if P_FOOTPRINTS
const u8 gMonFootprint_Korallon[] = INCGFX_U8("graphics/pokemon/korallon/footprint.png", ".1bpp");
#endif //P_FOOTPRINTS
#if OW_POKEMON_OBJECT_EVENTS
const u32 gObjectEventPic_Korallon[] = INCGFX_COMP("graphics/pokemon/korallon/overworld.png", ".4bpp", "-mwidth 4 -mheight 4");
#if OW_PKMN_OBJECTS_SHARE_PALETTES == FALSE
const u16 gOverworldPalette_Korallon[] = INCGFX_U16("graphics/pokemon/korallon/overworld_normal.pal", ".gbapal");
const u16 gShinyOverworldPalette_Korallon[] = INCGFX_U16("graphics/pokemon/korallon/overworld_shiny.pal", ".gbapal");
#endif //OW_PKMN_OBJECTS_SHARE_PALETTES
static const struct SpriteFrameImage sPicTable_Korallon[] = {
    overworld_ascending_frames(gObjectEventPic_Korallon, 4, 4),
};
#endif //OW_POKEMON_OBJECT_EVENTS

static const struct LevelUpMove sKokoluLevelUpLearnset[] = {
    LEVEL_UP_MOVE( 1, MOVE_TACKLE),
    LEVEL_UP_MOVE( 1, MOVE_GROWL),
    LEVEL_UP_MOVE( 4, MOVE_LEAFAGE),
    LEVEL_UP_MOVE( 7, MOVE_QUICK_ATTACK),
    LEVEL_UP_MOVE(10, MOVE_BULLET_SEED),
    LEVEL_UP_MOVE(13, MOVE_LEECH_SEED),
    LEVEL_UP_MOVE(16, MOVE_RAZOR_LEAF),
    LEVEL_UP_MOVE(19, MOVE_SEED_BOMB),
    LEVEL_UP_MOVE(23, MOVE_SYNTHESIS),
    LEVEL_UP_MOVE(27, MOVE_LEAF_BLADE),
    LEVEL_UP_MOVE(31, MOVE_WOOD_HAMMER),
    LEVEL_UP_MOVE(35, MOVE_LEAF_STORM),
    LEVEL_UP_END
};

static const struct LevelUpMove sPalmagonLevelUpLearnset[] = {
    LEVEL_UP_MOVE( 0, MOVE_DRAGON_BREATH),
    LEVEL_UP_MOVE( 1, MOVE_TACKLE),
    LEVEL_UP_MOVE( 1, MOVE_GROWL),
    LEVEL_UP_MOVE( 1, MOVE_LEAFAGE),
    LEVEL_UP_MOVE( 1, MOVE_QUICK_ATTACK),
    LEVEL_UP_MOVE(10, MOVE_BULLET_SEED),
    LEVEL_UP_MOVE(13, MOVE_LEECH_SEED),
    LEVEL_UP_MOVE(16, MOVE_RAZOR_LEAF),
    LEVEL_UP_MOVE(19, MOVE_SEED_BOMB),
    LEVEL_UP_MOVE(24, MOVE_SYNTHESIS),
    LEVEL_UP_MOVE(28, MOVE_DRAGON_CLAW),
    LEVEL_UP_MOVE(32, MOVE_LEAF_BLADE),
    LEVEL_UP_MOVE(36, MOVE_DRAGON_DANCE),
    LEVEL_UP_MOVE(40, MOVE_WOOD_HAMMER),
    LEVEL_UP_MOVE(44, MOVE_OUTRAGE),
    LEVEL_UP_MOVE(48, MOVE_LEAF_STORM),
    LEVEL_UP_END
};

static const struct LevelUpMove sFunkiniLevelUpLearnset[] = {
    LEVEL_UP_MOVE( 1, MOVE_SCRATCH),
    LEVEL_UP_MOVE( 1, MOVE_TAIL_WHIP),
    LEVEL_UP_MOVE( 4, MOVE_EMBER),
    LEVEL_UP_MOVE( 7, MOVE_SMOKESCREEN),
    LEVEL_UP_MOVE(10, MOVE_ROCK_THROW),
    LEVEL_UP_MOVE(13, MOVE_FLAME_WHEEL),
    LEVEL_UP_MOVE(16, MOVE_FIRE_FANG),
    LEVEL_UP_MOVE(19, MOVE_INCINERATE),
    LEVEL_UP_MOVE(23, MOVE_ROCK_TOMB),
    LEVEL_UP_MOVE(27, MOVE_LAVA_PLUME),
    LEVEL_UP_MOVE(31, MOVE_FLAMETHROWER),
    LEVEL_UP_MOVE(35, MOVE_HEAT_WAVE),
    LEVEL_UP_END
};

static const struct LevelUpMove sMagmarokLevelUpLearnset[] = {
    LEVEL_UP_MOVE( 0, MOVE_ROCK_TOMB),
    LEVEL_UP_MOVE( 1, MOVE_SCRATCH),
    LEVEL_UP_MOVE( 1, MOVE_TAIL_WHIP),
    LEVEL_UP_MOVE( 1, MOVE_EMBER),
    LEVEL_UP_MOVE( 1, MOVE_SMOKESCREEN),
    LEVEL_UP_MOVE(10, MOVE_ROCK_THROW),
    LEVEL_UP_MOVE(13, MOVE_FLAME_WHEEL),
    LEVEL_UP_MOVE(16, MOVE_FIRE_FANG),
    LEVEL_UP_MOVE(19, MOVE_INCINERATE),
    LEVEL_UP_MOVE(24, MOVE_LAVA_PLUME),
    LEVEL_UP_MOVE(28, MOVE_ANCIENT_POWER),
    LEVEL_UP_MOVE(32, MOVE_IRON_DEFENSE),
    LEVEL_UP_MOVE(36, MOVE_FLAMETHROWER),
    LEVEL_UP_MOVE(40, MOVE_STEALTH_ROCK),
    LEVEL_UP_MOVE(44, MOVE_STONE_EDGE),
    LEVEL_UP_MOVE(50, MOVE_ERUPTION),
    LEVEL_UP_END
};

static const struct LevelUpMove sMuschliLevelUpLearnset[] = {
    LEVEL_UP_MOVE( 1, MOVE_POUND),
    LEVEL_UP_MOVE( 1, MOVE_GROWL),
    LEVEL_UP_MOVE( 4, MOVE_WATER_GUN),
    LEVEL_UP_MOVE( 7, MOVE_WITHDRAW),
    LEVEL_UP_MOVE(10, MOVE_AQUA_JET),
    LEVEL_UP_MOVE(13, MOVE_BABY_DOLL_EYES),
    LEVEL_UP_MOVE(16, MOVE_BUBBLE_BEAM),
    LEVEL_UP_MOVE(19, MOVE_BRINE),
    LEVEL_UP_MOVE(23, MOVE_RAZOR_SHELL),
    LEVEL_UP_MOVE(27, MOVE_AQUA_TAIL),
    LEVEL_UP_MOVE(31, MOVE_SHELL_SMASH),
    LEVEL_UP_MOVE(35, MOVE_HYDRO_PUMP),
    LEVEL_UP_END
};

static const struct LevelUpMove sKorallonLevelUpLearnset[] = {
    LEVEL_UP_MOVE( 0, MOVE_DRAINING_KISS),
    LEVEL_UP_MOVE( 1, MOVE_POUND),
    LEVEL_UP_MOVE( 1, MOVE_GROWL),
    LEVEL_UP_MOVE( 1, MOVE_WATER_GUN),
    LEVEL_UP_MOVE( 1, MOVE_WITHDRAW),
    LEVEL_UP_MOVE(10, MOVE_AQUA_JET),
    LEVEL_UP_MOVE(13, MOVE_BABY_DOLL_EYES),
    LEVEL_UP_MOVE(16, MOVE_BUBBLE_BEAM),
    LEVEL_UP_MOVE(19, MOVE_BRINE),
    LEVEL_UP_MOVE(24, MOVE_AQUA_RING),
    LEVEL_UP_MOVE(28, MOVE_DAZZLING_GLEAM),
    LEVEL_UP_MOVE(32, MOVE_SCALD),
    LEVEL_UP_MOVE(36, MOVE_CALM_MIND),
    LEVEL_UP_MOVE(40, MOVE_HYDRO_PUMP),
    LEVEL_UP_MOVE(44, MOVE_MOONBLAST),
    LEVEL_UP_MOVE(48, MOVE_LIFE_DEW),
    LEVEL_UP_END
};

static const u16 sKokoluEggMoveLearnset[] = {
    MOVE_GRASS_WHISTLE,
    MOVE_DRAGON_PULSE,
    MOVE_ENDEAVOR,
    MOVE_UNAVAILABLE,
};

static const u16 sFunkiniEggMoveLearnset[] = {
    MOVE_ANCIENT_POWER,
    MOVE_FAKE_TEARS,
    MOVE_IRON_DEFENSE,
    MOVE_UNAVAILABLE,
};

static const u16 sMuschliEggMoveLearnset[] = {
    MOVE_MIST,
    MOVE_FAKE_TEARS,
    MOVE_LIFE_DEW,
    MOVE_UNAVAILABLE,
};
