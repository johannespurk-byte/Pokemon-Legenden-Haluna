#include "global.h"
#include "haluna_battle_bg.h"
#include "constants/battle.h"
#include "constants/region_map_sections.h"
#include "constants/rgb.h"

// Haluna: the battle backgrounds of the islands (tools/haluna_battle/backgrounds.py draws them).

enum HalunaBattleScene
{
    HALUNA_SCENE_MEADOW,
    HALUNA_SCENE_BEACH,
    HALUNA_SCENE_OCEAN,
    HALUNA_SCENE_VOLCANO,
    HALUNA_SCENE_JUNGLE,
    HALUNA_SCENE_CAVE,
    HALUNA_SCENE_REEF,
    HALUNA_SCENE_PEAK,
    HALUNA_SCENE_COUNT,
};

static const u32 sTiles_Meadow[] = INCGFX_U32("graphics/battle_environment/haluna/meadow/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Meadow[] = INCGFX_U32("graphics/battle_environment/haluna/meadow/map.bin", ".smolTM");
static const u16 sPalette_Meadow[] = INCGFX_U16("graphics/battle_environment/haluna/meadow/palette.pal", ".gbapal");
static const u32 sEntryTiles_Meadow[] = INCGFX_U32("graphics/battle_environment/haluna/meadow/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Meadow[] = INCGFX_U32("graphics/battle_environment/haluna/meadow/anim_map.bin", ".smolTM");
static const u32 sTiles_Beach[] = INCGFX_U32("graphics/battle_environment/haluna/beach/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Beach[] = INCGFX_U32("graphics/battle_environment/haluna/beach/map.bin", ".smolTM");
static const u16 sPalette_Beach[] = INCGFX_U16("graphics/battle_environment/haluna/beach/palette.pal", ".gbapal");
static const u32 sEntryTiles_Beach[] = INCGFX_U32("graphics/battle_environment/haluna/beach/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Beach[] = INCGFX_U32("graphics/battle_environment/haluna/beach/anim_map.bin", ".smolTM");
static const u32 sTiles_Ocean[] = INCGFX_U32("graphics/battle_environment/haluna/ocean/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Ocean[] = INCGFX_U32("graphics/battle_environment/haluna/ocean/map.bin", ".smolTM");
static const u16 sPalette_Ocean[] = INCGFX_U16("graphics/battle_environment/haluna/ocean/palette.pal", ".gbapal");
static const u32 sEntryTiles_Ocean[] = INCGFX_U32("graphics/battle_environment/haluna/ocean/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Ocean[] = INCGFX_U32("graphics/battle_environment/haluna/ocean/anim_map.bin", ".smolTM");
static const u32 sTiles_Volcano[] = INCGFX_U32("graphics/battle_environment/haluna/volcano/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Volcano[] = INCGFX_U32("graphics/battle_environment/haluna/volcano/map.bin", ".smolTM");
static const u16 sPalette_Volcano[] = INCGFX_U16("graphics/battle_environment/haluna/volcano/palette.pal", ".gbapal");
static const u32 sEntryTiles_Volcano[] = INCGFX_U32("graphics/battle_environment/haluna/volcano/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Volcano[] = INCGFX_U32("graphics/battle_environment/haluna/volcano/anim_map.bin", ".smolTM");
static const u32 sTiles_Jungle[] = INCGFX_U32("graphics/battle_environment/haluna/jungle/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Jungle[] = INCGFX_U32("graphics/battle_environment/haluna/jungle/map.bin", ".smolTM");
static const u16 sPalette_Jungle[] = INCGFX_U16("graphics/battle_environment/haluna/jungle/palette.pal", ".gbapal");
static const u32 sEntryTiles_Jungle[] = INCGFX_U32("graphics/battle_environment/haluna/jungle/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Jungle[] = INCGFX_U32("graphics/battle_environment/haluna/jungle/anim_map.bin", ".smolTM");
static const u32 sTiles_Cave[] = INCGFX_U32("graphics/battle_environment/haluna/cave/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Cave[] = INCGFX_U32("graphics/battle_environment/haluna/cave/map.bin", ".smolTM");
static const u16 sPalette_Cave[] = INCGFX_U16("graphics/battle_environment/haluna/cave/palette.pal", ".gbapal");
static const u32 sEntryTiles_Cave[] = INCGFX_U32("graphics/battle_environment/haluna/cave/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Cave[] = INCGFX_U32("graphics/battle_environment/haluna/cave/anim_map.bin", ".smolTM");
static const u32 sTiles_Reef[] = INCGFX_U32("graphics/battle_environment/haluna/reef/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Reef[] = INCGFX_U32("graphics/battle_environment/haluna/reef/map.bin", ".smolTM");
static const u16 sPalette_Reef[] = INCGFX_U16("graphics/battle_environment/haluna/reef/palette.pal", ".gbapal");
static const u32 sEntryTiles_Reef[] = INCGFX_U32("graphics/battle_environment/haluna/reef/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Reef[] = INCGFX_U32("graphics/battle_environment/haluna/reef/anim_map.bin", ".smolTM");
static const u32 sTiles_Peak[] = INCGFX_U32("graphics/battle_environment/haluna/peak/tiles.png", ".4bpp.smol");
static const u32 sTilemap_Peak[] = INCGFX_U32("graphics/battle_environment/haluna/peak/map.bin", ".smolTM");
static const u16 sPalette_Peak[] = INCGFX_U16("graphics/battle_environment/haluna/peak/palette.pal", ".gbapal");
static const u32 sEntryTiles_Peak[] = INCGFX_U32("graphics/battle_environment/haluna/peak/anim_tiles.png", ".4bpp.smol");
static const u32 sEntryTilemap_Peak[] = INCGFX_U32("graphics/battle_environment/haluna/peak/anim_map.bin", ".smolTM");

#include "data/haluna_battle_depth.h"

static const struct HalunaBattleBg sScenes[HALUNA_SCENE_COUNT] =
{
    [HALUNA_SCENE_MEADOW] = {sTiles_Meadow, sTilemap_Meadow, sPalette_Meadow, sEntryTiles_Meadow, sEntryTilemap_Meadow, &sDepths[HALUNA_SCENE_MEADOW]},
    [HALUNA_SCENE_BEACH] = {sTiles_Beach, sTilemap_Beach, sPalette_Beach, sEntryTiles_Beach, sEntryTilemap_Beach, &sDepths[HALUNA_SCENE_BEACH]},
    [HALUNA_SCENE_OCEAN] = {sTiles_Ocean, sTilemap_Ocean, sPalette_Ocean, sEntryTiles_Ocean, sEntryTilemap_Ocean, &sDepths[HALUNA_SCENE_OCEAN]},
    [HALUNA_SCENE_VOLCANO] = {sTiles_Volcano, sTilemap_Volcano, sPalette_Volcano, sEntryTiles_Volcano, sEntryTilemap_Volcano, &sDepths[HALUNA_SCENE_VOLCANO]},
    [HALUNA_SCENE_JUNGLE] = {sTiles_Jungle, sTilemap_Jungle, sPalette_Jungle, sEntryTiles_Jungle, sEntryTilemap_Jungle, &sDepths[HALUNA_SCENE_JUNGLE]},
    [HALUNA_SCENE_CAVE] = {sTiles_Cave, sTilemap_Cave, sPalette_Cave, sEntryTiles_Cave, sEntryTilemap_Cave, &sDepths[HALUNA_SCENE_CAVE]},
    [HALUNA_SCENE_REEF] = {sTiles_Reef, sTilemap_Reef, sPalette_Reef, sEntryTiles_Reef, sEntryTilemap_Reef, &sDepths[HALUNA_SCENE_REEF]},
    [HALUNA_SCENE_PEAK] = {sTiles_Peak, sTilemap_Peak, sPalette_Peak, sEntryTiles_Peak, sEntryTilemap_Peak, &sDepths[HALUNA_SCENE_PEAK]},
};

// the land scene of every island area; areas not listed are meadows
static u32 GetLandScene(u32 mapsec)
{
    switch (mapsec)
    {
    case MAPSEC_HALUNA_ASCHENTAL:
    case MAPSEC_HALUNA_THERMALSTADT:
    case MAPSEC_HALUNA_GLUTKRATER:
    case MAPSEC_HALUNA_ROUTE_3:
    case MAPSEC_HALUNA_GLASSTRAND:
        return HALUNA_SCENE_VOLCANO;
    case MAPSEC_HALUNA_LIANENDORF:
    case MAPSEC_HALUNA_DSCHUNGELRUINEN:
    case MAPSEC_HALUNA_ROUTE_5:
    case MAPSEC_HALUNA_URZEITWALD:
        return HALUNA_SCENE_JUNGLE;
    case MAPSEC_HALUNA_GIPFELLIGA:
    case MAPSEC_HALUNA_HIMMELSPFAD:
    case MAPSEC_HALUNA_STURMFELS:
    case MAPSEC_HALUNA_FALLHOEHE:
        return HALUNA_SCENE_PEAK;
    case MAPSEC_HALUNA_MUSCHELBUCHT:
    case MAPSEC_HALUNA_KORALLENRIFF:
    case MAPSEC_HALUNA_PERLENDORF:
    case MAPSEC_HALUNA_STERNENATOLL:
    case MAPSEC_HALUNA_STERNHAFEN:
    case MAPSEC_HALUNA_DUENENPOSTEN:
    case MAPSEC_HALUNA_ROUTE_7:
        return HALUNA_SCENE_BEACH;
    default:
        return HALUNA_SCENE_MEADOW;
    }
}

const struct HalunaBattleBg *HalunaBattleBg_Get(u32 environment)
{
    u32 mapsec = gMapHeader.regionMapSectionId;

    if (mapsec < MAPSEC_HALUNA_MUSCHELBUCHT || mapsec > MAPSEC_HALUNA_WAECHTERSCHREIN)
        return NULL;
    switch (environment)
    {
    case BATTLE_ENVIRONMENT_UNDERWATER:
        return &sScenes[HALUNA_SCENE_REEF];
    case BATTLE_ENVIRONMENT_WATER:
    case BATTLE_ENVIRONMENT_POND:
        return &sScenes[HALUNA_SCENE_OCEAN];
    case BATTLE_ENVIRONMENT_CAVE:
        return &sScenes[GetLandScene(mapsec) == HALUNA_SCENE_JUNGLE ? HALUNA_SCENE_JUNGLE : HALUNA_SCENE_CAVE];
    case BATTLE_ENVIRONMENT_SAND:
        return &sScenes[GetLandScene(mapsec) == HALUNA_SCENE_VOLCANO ? HALUNA_SCENE_VOLCANO : HALUNA_SCENE_BEACH];
    case BATTLE_ENVIRONMENT_MOUNTAIN:
        return &sScenes[GetLandScene(mapsec) == HALUNA_SCENE_VOLCANO ? HALUNA_SCENE_VOLCANO : HALUNA_SCENE_PEAK];
    case BATTLE_ENVIRONMENT_GRASS:
    case BATTLE_ENVIRONMENT_LONG_GRASS:
    case BATTLE_ENVIRONMENT_PLAIN:
        return &sScenes[GetLandScene(mapsec)];
    default:
        return NULL;
    }
}
