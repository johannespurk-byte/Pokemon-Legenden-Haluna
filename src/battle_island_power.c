// Pokemon Legenden Haluna: Inselkraft-Leiste (island power gauge).
//
// Every side has a gauge (0..100) that fills during battle: dealing damage fills the attacker's
// side, taking damage fills the target's side. When it is full, one Pokemon of that side can
// unleash its ISLAND POWER once per battle: any damaging move becomes the island power move of
// its type. This reuses the engine's Z-Move gimmick (trigger button, power, animation), but
// needs neither a Z-Crystal nor the Z-Power Ring - the gauge is the requirement.
// The opponent side only gets a gauge in trainer battles and totem battles.
// The gauge is drawn as a small bar next to each side's first healthbox.
#include "global.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_island_power.h"
#include "decompress.h"
#include "event_data.h"
#include "sprite.h"
#include "constants/battle.h"
#include "constants/flags.h"

#define GAUGE_MAX       100
#define TAG_GAUGE       0x5280
#define GAUGE_FRAMES    11
#define FRAME_READY     9
#define FRAME_USED      10

static const u32 sGaugeGfx[] = INCGFX_U32("graphics/battle_interface/island_gauge.png", ".4bpp");
static const u16 sGaugePal[] = INCGFX_U16("graphics/battle_interface/island_gauge.png", ".gbapal");

static const struct SpriteSheet sGaugeSheet = {sGaugeGfx, 32 * 8 * GAUGE_FRAMES / 2, TAG_GAUGE};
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
        && !HasTrainerUsedGimmick(battler, GIMMICK_Z_MOVE);
}

static void AddGauge(enum BattlerId battler, u32 amount)
{
    enum BattleSide side = GetBattlerSide(battler);
    u32 value;
    if (!IslandPower_SideHasGauge(side) || HasTrainerUsedGimmick(battler, GIMMICK_Z_MOVE))
        return;
    value = gBattleStruct->halunaIslandGauge[side] + amount;
    gBattleStruct->halunaIslandGauge[side] = min(value, GAUGE_MAX);
}

void IslandPower_OnDamage(enum BattlerId attacker, enum BattlerId target, u32 hpLost)
{
    u32 maxHP = gBattleMons[target].maxHP;
    if (hpLost == 0 || maxHP == 0)
        return;
    if (!IsBattlerAlly(attacker, target))
        AddGauge(attacker, min(10 + 30 * hpLost / maxHP, 40));   // about 3-4 good hits
    AddGauge(target, min(5 + 20 * hpLost / maxHP, 25));
}

// ------------------------------------------------------------------ display

#define sSide     data[0]
#define sAnimTime data[1]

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
    u32 frame;

    // follow the healthbox (it slides in and hides during move animations)
    sprite->invisible = box->invisible;
    if (side == B_SIDE_PLAYER)
    {
        sprite->x = box->x - 10;   // above the box, the space below is taken by the EXP bar
        sprite->y = box->y - 20;
    }
    else
    {
        sprite->x = box->x - 14;
        sprite->y = box->y + 15;
    }
    sprite->x2 = box->x2;
    sprite->y2 = box->y2;

    if (HasTrainerUsedGimmick(battler, GIMMICK_Z_MOVE))
        frame = FRAME_USED;
    else if (gBattleStruct->halunaIslandGauge[side] >= GAUGE_MAX)
        frame = ((++sprite->sAnimTime / 12) & 1) ? FRAME_READY : 8;
    else
        frame = gBattleStruct->halunaIslandGauge[side] * 8 / GAUGE_MAX;
    sprite->oam.tileNum = GetSpriteTileStartByTag(TAG_GAUGE) + frame * 4;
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
        gSprites[id].invisible = TRUE;
    }
}
