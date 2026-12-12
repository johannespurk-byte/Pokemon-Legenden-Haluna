#ifndef GUARD_HALUNA_BATTLE_BG_H
#define GUARD_HALUNA_BATTLE_BG_H

// Haluna battle backgrounds: island scenes drawn by tools/haluna_battle/backgrounds.py.
// Scenes with depth (src/haluna_battle_scene.c): which lines are what.
struct HalunaBattleDepth
{
    u8 top;           // the lines above this move on their own: clouds or a ceiling
    u8 topRow;        // ... with the camera like this ground line (0: like the backdrop)
    u8 drift;         // ... and float this many pixels to both sides
    u8 wave;          // the backdrop sways by this many pixels (under water, hot air)
    u8 swell;         // the ground, too
    u8 groundTop;     // first line of the ground; everything above is the backdrop
    u8 pivot;         // the line the camera turns around
    u16 glitter[3];   // colours that are cycled: sparkles, embers, bubbles
    u16 flow[3];      // ... slower: surf, lava, wind in the grass
};

struct HalunaBattleBg
{
    const u32 *tiles;
    const u32 *tilemap;
    const u16 *palette;
    const u32 *entryTiles;      // the strip that slides through at the start of a battle (BG1)
    const u32 *entryTilemap;
    const struct HalunaBattleDepth *depth;   // NULL: a flat scene
};

// The Haluna scene for a battle environment on the current map, NULL to keep the vanilla one
// (buildings, gyms, the league and other special scenes).
const struct HalunaBattleBg *HalunaBattleBg_Get(u32 environment);

// battle_bg.c: the island strip for the battle intro (also with B_FAST_INTRO_NO_SLIDE)
extern bool8 gHalunaIntroStrip;   // see DrawHalunaBattleEntryStrip
void DrawHalunaBattleEntryStrip(void);

// haluna_battle_scene.c
void HalunaBattleScene_SetShown(const struct HalunaBattleBg *bg);
void HalunaBattleScene_BuildOamBuffer(void);

#endif // GUARD_HALUNA_BATTLE_BG_H
