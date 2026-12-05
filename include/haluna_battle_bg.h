#ifndef GUARD_HALUNA_BATTLE_BG_H
#define GUARD_HALUNA_BATTLE_BG_H

// Haluna battle backgrounds: island scenes drawn by tools/haluna_battle/backgrounds.py.
struct HalunaBattleBg
{
    const u32 *tiles;
    const u32 *tilemap;
    const u16 *palette;
    const u32 *entryTiles;      // the strip that slides through at the start of a battle (BG1)
    const u32 *entryTilemap;
};

// The Haluna scene for a battle environment on the current map, NULL to keep the vanilla one
// (buildings, gyms, the league and other special scenes).
const struct HalunaBattleBg *HalunaBattleBg_Get(u32 environment);

// battle_bg.c: the island strip for the battle intro (also with B_FAST_INTRO_NO_SLIDE)
extern bool8 gHalunaIntroStrip;
void DrawHalunaBattleEntryStrip(void);

#endif // GUARD_HALUNA_BATTLE_BG_H
