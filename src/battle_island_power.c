// Pokemon Legenden Haluna: island power gauge.
//
// Every side has a gauge (0..100) that fills during battle: dealing damage fills the attacker's
// side, taking damage fills the target's side. Super effective hits and knock-outs fill it faster, and a
// side that loses a Pokemon gets some consolation. When it is full, one Pokemon of that side can
// unleash its ISLAND POWER once per battle: any damaging move becomes the island power move of
// its type. After the hit every type leaves the blessing of its island behind (a stat boost, a status
// condition, weather or terrain). The user itself pays the price: its defenses fall, it loses a
// quarter of its HP and has to rest for a turn. Both lists are the additionalEffects in moves_info.h. It is a
// gimmick of its own (GIMMICK_ISLAND) beside the Z-Moves: a trainer can use a Z-Move, the island power
// and a Mega Evolution in the same battle, and a Mega can use the island power too. It runs on the engine's
// Z-Move code (power, animation), but needs neither a Z-Crystal nor the Z-Power Ring - the gauge is the requirement.
// The opponent side only gets a gauge in trainer battles and totem battles.
// The gauge is drawn as a small bar next to each side's first healthbox.
#include "global.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_island_power.h"
#include "decompress.h"
#include "dma3.h"
#include "event_data.h"
#include "sprite.h"
#include "constants/battle.h"
#include "constants/flags.h"

#define GAUGE_MAX       100
#define TAG_GAUGE       0x5280
#define GAUGE_STEPS     22          // frames 0..22: the bar is filled pixel by pixel
#define FRAME_READY     23          // and the next three: a shine runs through the full bar
#define READY_FRAMES    4
#define FRAME_USED      27
#define GAUGE_FRAMES    28
#define FRAME_SIZE      (32 * 8 / 2)

static const u32 sGaugeGfx[] = INCGFX_U32("graphics/battle_interface/island_gauge.png", ".4bpp");
static const u16 sGaugePal[] = INCGFX_U16("graphics/battle_interface/island_gauge.png", ".gbapal");

// only one frame per side is in VRAM
static const struct SpriteSheet sGaugeSheet = {sGaugeGfx, FRAME_SIZE * NUM_BATTLE_SIDES, TAG_GAUGE};
static const struct SpritePalette sGaugePalette = {sGaugePal, TAG_GAUGE};

static const struct OamData sOam_Gauge =
{
    .shape = SPRITE_SHAPE(32x8),
    .size = SPRITE_SIZE(32x8),
    .priority = 1,
};

static void SpriteCB_Gauge(struct Sprite *sprite);

static const struct SpriteTemplate sGaugeTemplate =
{
    .tileTag = TAG_GAUGE,
    .paletteTag = TAG_GAUGE,
    .oam = &sOam_Gauge,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Gauge,
};

bool32 IslandPower_SideHasGauge(enum BattleSide side)
{
    if (gBattleTypeFlags & (BATTLE_TYPE_SAFARI | BATTLE_TYPE_CATCH_TUTORIAL | BATTLE_TYPE_LINK | BATTLE_TYPE_RECORDED))
        return FALSE;
    if (side == B_SIDE_PLAYER)
        return TRUE;
    return (gBattleTypeFlags & BATTLE_TYPE_TRAINER) || FlagGet(FLAG_HALUNA_TOTEM_BATTLE);
}

bool32 IslandPower_IsReady(enum BattlerId battler)
{
    enum BattleSide side = GetBattlerSide(battler);
    return IslandPower_SideHasGauge(side)
        && gBattleStruct->halunaIslandGauge[side] >= GAUGE_MAX
        && !HasTrainerUsedGimmick(battler, GIMMICK_ISLAND);
}

bool32 IslandPower_CanUse(enum BattlerId battler)
{
    enum Gimmick active = GetActiveGimmick(battler);
    return !TESTING && IslandPower_IsReady(battler)
        && (active == GIMMICK_NONE || active == GIMMICK_ULTRA_BURST || active == GIMMICK_MEGA);
}

static void AddGauge(enum BattlerId battler, u32 amount)
{
    enum BattleSide side = GetBattlerSide(battler);
    u32 value;
    if (!IslandPower_SideHasGauge(side) || HasTrainerUsedGimmick(battler, GIMMICK_ISLAND))
        return;
    value = gBattleStruct->halunaIslandGauge[side] + amount;
    gBattleStruct->halunaIslandGauge[side] = min(value, GAUGE_MAX);
}

void IslandPower_OnDamage(enum BattlerId attacker, enum BattlerId target, u32 hpLost)
{
    u32 maxHP = gBattleMons[target].maxHP;
    u32 bonus = 0;

    if (hpLost == 0 || maxHP == 0)
        return;
    if (gBattleStruct->moveResultFlags[target] & MOVE_RESULT_SUPER_EFFECTIVE)
        bonus += 10;
    if (gBattleMons[target].hp == 0)
        bonus += 10;
    if (!IsBattlerAlly(attacker, target))
        AddGauge(attacker, min(10 + 30 * hpLost / maxHP, 40) + bonus);   // about 3-4 good hits
    AddGauge(target, min(5 + 20 * hpLost / maxHP, 25) + (gBattleMons[target].hp == 0 ? 15 : 0));
}

// ------------------------------------------------------------------ display

#define sSide     data[0]
#define sAnimTime data[1]
#define sShown    data[2]   // what the bar shows; it glides to the real value
#define sFrame    data[3]

static u8 FirstBattlerOfSide(enum BattleSide side)
{
    u32 battler;
    for (battler = 0; battler < gBattlersCount; battler++)
        if (GetBattlerSide(battler) == side)
            return battler;
    return 0;
}

static void SpriteCB_Gauge(struct Sprite *sprite)
{
    enum BattleSide side = sprite->sSide;
    enum BattlerId battler = FirstBattlerOfSide(side);
    struct Sprite *box = &gSprites[gHealthboxSpriteIds[battler]];
    s32 offset = -14;
    u32 frame;

    // two opponents: below the lower healthbox, so the gauge does not cover the second name
    if (side == B_SIDE_OPPONENT && IsDoubleBattle() && IsBattlerAlive(B_BATTLER_3) && !gSprites[gHealthboxSpriteIds[B_BATTLER_3]].invisible)
    {
        box = &gSprites[gHealthboxSpriteIds[B_BATTLER_3]];
        offset = 8;
    }

    // follow the healthbox (it slides in and hides during move animations)
    sprite->invisible = box->invisible;
    if (side == B_SIDE_PLAYER)
    {
        sprite->x = box->x - 10;   // above the box, the space below is taken by the EXP bar
        sprite->y = box->y - 20;
    }
    else
    {
        sprite->x = box->x + offset;
        sprite->y = box->y + 15;
    }
    sprite->x2 = box->x2;
    sprite->y2 = box->y2;

    sprite->sAnimTime++;
    if (sprite->sShown < gBattleStruct->halunaIslandGauge[side])
        sprite->sShown++;

    if (HasTrainerUsedGimmick(battler, GIMMICK_ISLAND))
        frame = FRAME_USED;
    else if (sprite->sShown >= GAUGE_MAX)
        frame = FRAME_READY + (sprite->sAnimTime / 8) % READY_FRAMES;
    else
        frame = sprite->sShown * GAUGE_STEPS / GAUGE_MAX;
    if (sprite->sFrame != frame)
    {
        sprite->sFrame = frame;
        RequestDma3Copy((const u8 *)sGaugeGfx + frame * FRAME_SIZE, (void *)(OBJ_VRAM0 + sprite->oam.tileNum * TILE_SIZE_4BPP), FRAME_SIZE, 0);
    }
}

void IslandPower_CreateGauges(void)
{
    u32 side;
    if (IndexOfSpritePaletteTag(TAG_GAUGE) == 0xFF && LoadSpritePalette(&sGaugePalette) == 0xFF)
        return;   // no free palette
    if (GetSpriteTileStartByTag(TAG_GAUGE) == 0xFFFF)
        LoadSpriteSheet(&sGaugeSheet);
    for (side = 0; side < NUM_BATTLE_SIDES; side++)
    {
        u8 id;
        if (!IslandPower_SideHasGauge(side))
            continue;
        id = CreateSprite(&sGaugeTemplate, 0, 0, 0);
        if (id == MAX_SPRITES)
            continue;
        gSprites[id].sSide = side;
        gSprites[id].sShown = gBattleStruct->halunaIslandGauge[side];
        gSprites[id].sFrame = -1;
        gSprites[id].oam.tileNum += side * 4;
        gSprites[id].invisible = TRUE;
    }
}
