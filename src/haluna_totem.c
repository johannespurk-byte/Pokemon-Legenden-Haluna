// Pokemon Legenden Haluna: the TOTEM POKeMON of the eight island trials.
//
// setwildbattle builds an ordinary wild Pokemon with its last four level-up moves. HalunaSetUpTotem
// (right behind it, VAR_0x8004 = number of the trial) turns it into a boss: chosen moves, a held item,
// perfect IVs, HP EVs and the highest level of the player's party plus a bonus. The level of
// setwildbattle is the minimum. The aura comes from settotemboost, and while FLAG_HALUNA_TOTEM_BATTLE
// is set the totem fights with the trainer AI (IsWildMonSmart), is drawn larger and glows.
// After the first turn it calls a helper (the battle is a double battle whose second opponent place
// starts empty), at half HP it flies into a rage: no more status problems, better stats, a red aura.
#include "global.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_controllers.h"
#include "battle_interface.h"
#include "battle_scripts.h"
#include "battle_util.h"
#include "event_data.h"
#include "haluna_difficulty.h"
#include "haluna_totem.h"
#include "level_scaling.h"
#include "palette.h"
#include "pokemon.h"
#include "sound.h"
#include "sprite.h"
#include "trig.h"
#include "constants/abilities.h"
#include "constants/battle.h"
#include "constants/battle_script_commands.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/moves.h"
#include "constants/rgb.h"
#include "constants/species.h"

#define NATIVE_ARGS() const struct PACKED { u8 opcode; void (*func)(void); const u8 nextInstr[0]; } *const cmd UNUSED = (const void *)gBattlescriptCurrInstr

struct HalunaTotem
{
    u16 item;
    u8 bonus;          // levels above the player's highest Pokemon
    u16 moves[MAX_MON_MOVES];
    u16 helper;        // one of Haluna's own Pokemon, called after the first turn
};

// the attacks that hit everyone would hit the helper too
static const struct HalunaTotem sTotems[] =
{
    {ITEM_ORAN_BERRY,      0, {MOVE_BUBBLE, MOVE_MEGA_DRAIN, MOVE_FAKE_OUT, MOVE_RAIN_DANCE},            SPECIES_SURFLI},     // Ludicolo
    {ITEM_SITRUS_BERRY,    1, {MOVE_MUD_SHOT, MOVE_PSYBEAM, MOVE_ANCIENT_POWER, MOVE_REFLECT},           SPECIES_SANDOLI},    // Claydol
    {ITEM_SITRUS_BERRY,    1, {MOVE_FLAME_BURST, MOVE_SNARL, MOVE_VENOSHOCK, MOVE_WILL_O_WISP},          SPECIES_SKRAITI},    // Houndoom
    {ITEM_SITRUS_BERRY,    2, {MOVE_DRILL_PECK, MOVE_STEEL_WING, MOVE_BRICK_BREAK, MOVE_ROOST},          SPECIES_DONNERFALK}, // Corviknight
    {ITEM_LEFTOVERS,       2, {MOVE_LEAF_BLADE, MOVE_POISON_JAB, MOVE_KNOCK_OFF, MOVE_SYNTHESIS},        SPECIES_HULALA},     // Victreebel
    {ITEM_WEAKNESS_POLICY, 2, {MOVE_ROCK_SLIDE, MOVE_HIGH_HORSEPOWER, MOVE_HEAVY_SLAM, MOVE_BODY_PRESS}, SPECIES_DUENKRAB},   // Gigalith
    {ITEM_LEFTOVERS,       3, {MOVE_PSYCHIC, MOVE_SHADOW_BALL, MOVE_THUNDERBOLT, MOVE_CALM_MIND},        SPECIES_HONUSTAR},   // Gothitelle
    {ITEM_LIFE_ORB,        3, {MOVE_SCALD, MOVE_ICE_BEAM, MOVE_DRAGON_PULSE, MOVE_RECOVER},              SPECIES_ROCHVOLT},   // Milotic
};

#define HELPER_LEVELS_BELOW  3
#define HELPER_SLOT          1
#define TAG_AURA             0x5281
#define TAG_ISLAND_GAUGE     0x5280   // battle_island_power.c; any loaded sheet will do
#define TOTEM_SCALE          205      // 256 / 1.25
#define AURA_SCALE           228      // the aura is 12% larger still ...
#define AURA_PULSE           10       // ... and breathes

static EWRAM_DATA bool8 sHasHelper = FALSE;    // set up by HalunaSetUpTotem, waits with 0 HP
static EWRAM_DATA bool8 sIsTrial = FALSE;      // until the intro text is through
static EWRAM_DATA bool8 sHelperCalled = FALSE;
static EWRAM_DATA bool8 sRaging = FALSE;
static EWRAM_DATA bool8 sAuraOn = FALSE;
static EWRAM_DATA u8 sAuraSpriteId = 0;
static EWRAM_DATA u8 sAuraTimer = 0;

void SetScriptedWildDouble(bool32 isDouble);

static u32 CountUsableMons(void)
{
    u32 i, n = 0;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(mon, MON_DATA_IS_EGG) && GetMonData(mon, MON_DATA_HP) != 0)
            n++;
    }
    return n;
}

void HalunaSetUpTotem(void)
{
    struct Pokemon *mon = &gParties[B_TRAINER_OPPONENT_A][0];
    u32 trial = gSpecialVar_0x8004 - 1;
    u32 i;
    u16 item;
    u8 iv = MAX_PER_STAT_IVS, hpEv;

    sHasHelper = FALSE;
    if (trial >= ARRAY_COUNT(sTotems))
        return;
    sIsTrial = TRUE;
    gSpecialVar_0x8004 = sTotems[trial].bonus;
    HalunaScaleWildBattle();

    // settotemboost has already queued the aura
    for (i = 0; i < ARRAY_COUNT(gQueuedStatBoosts[0].statChanges); i++)
    {
        struct QueuedStatBoost *aura = &gQueuedStatBoosts[B_BATTLER_1];
        if (aura->stats & (1 << i))
            aura->statChanges[i] = HalunaDifficulty_AdjustAura(aura->statChanges[i]);
    }

    for (i = 0; i < NUM_STATS; i++)
        SetMonData(mon, MON_DATA_HP_IV + i, &iv);
    hpEv = 28 * (trial + 1);
    SetMonData(mon, MON_DATA_HP_EV, &hpEv);
    CalculateMonStats(mon);
    item = sTotems[trial].item;
    SetMonData(mon, MON_DATA_HELD_ITEM, &item);
    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(mon, sTotems[trial].moves[i], i);

    // the battle has a second opponent place that is still empty (0 HP), see HalunaTotem_EndTurn.
    // With a single Pokemon left the player meets the totem alone.
    if (CountUsableMons() >= 2)
    {
        struct Pokemon *helper = &gParties[B_TRAINER_OPPONENT_A][HELPER_SLOT];
        u32 level = GetMonData(mon, MON_DATA_LEVEL);
        u16 hp = 0;

        CreateRandomMon(helper, sTotems[trial].helper, level > HELPER_LEVELS_BELOW + 1 ? level - HELPER_LEVELS_BELOW : level);
        SetMonData(helper, MON_DATA_HP, &hp);
        sHasHelper = TRUE;
        SetScriptedWildDouble(TRUE);
    }
}

static bool32 IsTotemBattle(void)
{
    return FlagGet(FLAG_HALUNA_TOTEM_BATTLE) && !(gBattleTypeFlags & BATTLE_TYPE_TRAINER);
}

// a trial (some side quests use the totem rules for their boss, too)
bool32 HalunaTotem_IsTrial(void)
{
    return IsTotemBattle() && sIsTrial;
}

// a new battle: the aura of an earlier one is gone (it lights up after the intro)
void HalunaTotem_ResetAura(void)
{
    sAuraOn = FALSE;
    sRaging = FALSE;
}

void HalunaTotem_StartBattle(void)
{
    if (!IsTotemBattle() || !IsDoubleBattle())
        sHasHelper = FALSE;
    sIsTrial = FALSE;
    sHelperCalled = FALSE;
    sRaging = FALSE;
    sAuraOn = IsTotemBattle();
    sAuraTimer = 0;
}

// ------------------------------------------------------------------ helper and second phase

static void StartRage(void)
{
    enum BattlerId totem = B_BATTLER_1;
    enum Stat stat;
    u32 difficulty = HalunaDifficulty_Get();

    for (stat = STAT_ATK; stat < NUM_BATTLE_STATS; stat++)
    {
        s8 *stage = &gBattleMons[totem].statStages[stat];
        bool32 raise = (stat == STAT_SPEED);

        if (difficulty != HALUNA_DIFFICULTY_EASY && (stat == STAT_ATK || stat == STAT_SPATK))
            raise = TRUE;
        if (difficulty == HALUNA_DIFFICULTY_HARD && (stat == STAT_DEF || stat == STAT_SPDEF))
            raise = TRUE;
        if (*stage < DEFAULT_STAT_STAGE)
            *stage = DEFAULT_STAT_STAGE;
        if (raise && *stage < MAX_STAT_STAGE)
            (*stage)++;
    }
    gBattleMons[totem].status1 = 0;
    gBattleMons[totem].volatiles.confusionTimer = 0;
    BtlController_EmitSetMonData(totem, B_COMM_TO_CONTROLLER, REQUEST_STATUS_BATTLE, 0, sizeof(gBattleMons[totem].status1), &gBattleMons[totem].status1);
    MarkBattlerForControllerExec(totem);
}

// Called at the end of every turn: the script of what the totem does now, or NULL.
const u8 *HalunaTotem_EndTurn(void)
{
    if (!sAuraOn || !IsBattlerAlive(B_BATTLER_1))
        return NULL;
    if (sHasHelper && !sHelperCalled)
    {
        sHelperCalled = TRUE;
        gBattlerAttacker = B_BATTLER_1;
        return BattleScript_HalunaTotemCall;
    }
    if (!sRaging && gBattleMons[B_BATTLER_1].hp <= gBattleMons[B_BATTLER_1].maxHP / 2)
    {
        sRaging = TRUE;
        gBattlerAttacker = B_BATTLER_1;
        StartRage();
        return BattleScript_HalunaTotemRage;
    }
    return NULL;
}

void BS_HalunaTotemWakeHelper(void)
{
    NATIVE_ARGS();
    struct Pokemon *helper = &gParties[B_TRAINER_OPPONENT_A][HELPER_SLOT];
    u16 hp = GetMonData(helper, MON_DATA_MAX_HP);

    SetMonData(helper, MON_DATA_HP, &hp);
    gAbsentBattlerFlags &= ~(1u << B_BATTLER_3);   // switchindataupdate needs a battler that is there
    gBattleScripting.battler = B_BATTLER_3;
    gBattlerPartyIndexes[B_BATTLER_3] = HELPER_SLOT;
    gBattleStruct->monToSwitchIntoId[B_BATTLER_3] = HELPER_SLOT;
    gBattlescriptCurrInstr = cmd->nextInstr;
}

void BS_HalunaTotemShowHelper(void)
{
    NATIVE_ARGS();
    struct Pokemon *helper = GetBattlerMon(B_BATTLER_3);

    if (gBattleControllerExecFlags)
        return;
    gBattleStruct->monToSwitchIntoId[B_BATTLER_3] = PARTY_SIZE;
    GetBattlerPartyState(B_BATTLER_3)->sentOut = TRUE;
    gBattleSpritesDataPtr->battlerData[B_BATTLER_3].invisible = FALSE;
    UpdateHealthboxAttribute(gHealthboxSpriteIds[B_BATTLER_3], helper, HEALTHBOX_ALL);
    PlayCry_Normal(GetMonData(helper, MON_DATA_SPECIES), 25);
    BtlController_EmitLoadMonSprite(B_BATTLER_3, B_COMM_TO_CONTROLLER);
    MarkBattlerForControllerExec(B_BATTLER_3);
    gBattlescriptCurrInstr = cmd->nextInstr;
}

void BS_HalunaTotemWaitHelper(void)
{
    NATIVE_ARGS();

    if (gBattleControllerExecFlags || gSprites[gHealthboxSpriteIds[B_BATTLER_3]].x2 != 0)
        return;
    gBattleScripting.battler = B_BATTLER_3;
    gBattlescriptCurrInstr = cmd->nextInstr;
}

// ------------------------------------------------------------------ size and aura
// Like the camera of haluna_battle_scene.c this only exists in the picture: sprites and matrices are
// changed for BuildOamBuffer and put back, so every move animation works as usual.

static const struct OamData sOam_Aura =
{
    .affineMode = ST_OAM_AFFINE_DOUBLE,
    .shape = SPRITE_SHAPE(64x64),
    .size = SPRITE_SIZE(64x64),
    .priority = 2,
};

static const struct SpriteTemplate sAuraTemplate =
{
    .tileTag = TAG_ISLAND_GAUGE,   // shows the tiles of the totem, see below
    .paletteTag = TAG_AURA,
    .oam = &sOam_Aura,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

static struct Sprite *GetAuraSprite(void)
{
    struct Sprite *aura = &gSprites[sAuraSpriteId];
    static const u16 sBlack[16] = {0};
    static const struct SpritePalette sPalette = {sBlack, TAG_AURA};

    if (aura->inUse && aura->template == &sAuraTemplate)
        return aura;
    if (GetSpriteTileStartByTag(TAG_ISLAND_GAUGE) == 0xFFFF)
        return NULL;
    if (IndexOfSpritePaletteTag(TAG_AURA) == 0xFF && LoadSpritePalette(&sPalette) == 0xFF)
        return NULL;
    sAuraSpriteId = CreateSprite(&sAuraTemplate, 0, 0, 0);
    if (sAuraSpriteId == MAX_SPRITES)
    {
        sAuraSpriteId = 0;
        return NULL;
    }
    gSprites[sAuraSpriteId].invisible = TRUE;
    return &gSprites[sAuraSpriteId];
}

static void UpdateAuraColour(void)
{
    u32 i, offset = OBJ_PLTT_ID(IndexOfSpritePaletteTag(TAG_AURA));
    u32 glow = (gSineTable[(sAuraTimer * (sRaging ? 6 : 3)) & 0xFF] + 256) * 12 / 512;   // 0..12
    u16 colour = sRaging ? RGB(31, 3 + glow, 2) : RGB(31, 19 + glow, 4 + glow);

    if (gPaletteFade.active)
        return;
    for (i = 1; i < 16; i++)
        gPlttBufferUnfaded[offset + i] = gPlttBufferFaded[offset + i] = colour;
}

static void ScaleMatrix(struct OamMatrix *m, s32 scale)
{
    m->a = m->a * scale / 256;
    m->b = m->b * scale / 256;
    m->c = m->c * scale / 256;
    m->d = m->d * scale / 256;
}

void HalunaTotem_BuildOamBuffer(void)
{
    struct Sprite *mon = &gSprites[gBattlerSpriteIds[B_BATTLER_1]];
    struct Sprite *aura = NULL;
    struct OamMatrix *m, matrix;
    u32 affineMode;
    s16 y2;
    s8 cornerX, cornerY;

    if (!IsTotemBattle() || !mon->inUse || !(mon->oam.affineMode & ST_OAM_AFFINE_ON_MASK)
     || mon->oam.shape != SPRITE_SHAPE(64x64) || mon->oam.size != SPRITE_SIZE(64x64))
    {
        BuildOamBuffer();
        return;
    }

    m = &gOamMatrices[mon->oam.matrixNum];
    matrix = *m;
    y2 = mon->y2;
    affineMode = mon->oam.affineMode;
    cornerX = mon->centerToCornerVecX;
    cornerY = mon->centerToCornerVecY;

    ScaleMatrix(m, TOTEM_SCALE);
    mon->y2 -= IsDoubleBattle() ? 2 : 7;   // the feet stay on the ground; in a double battle there is no room above
    mon->oam.affineMode = ST_OAM_AFFINE_DOUBLE;
    mon->centerToCornerVecX = mon->centerToCornerVecY = -64;

    if (sAuraOn)
        aura = GetAuraSprite();
    if (aura != NULL)
    {
        sAuraTimer++;
        aura->invisible = mon->invisible || gBattleMons[B_BATTLER_1].hp == 0 || mon->x2 < -60;
        aura->x = mon->x;
        aura->y = mon->y;
        aura->x2 = mon->x2;
        aura->y2 = mon->y2;
        aura->oam.tileNum = mon->oam.tileNum;
        aura->oam.priority = mon->oam.priority;
        aura->subpriority = min(mon->subpriority + 1, 255);
        aura->centerToCornerVecX = aura->centerToCornerVecY = -64;
        gOamMatrices[aura->oam.matrixNum] = *m;
        ScaleMatrix(&gOamMatrices[aura->oam.matrixNum], AURA_SCALE + gSineTable[(sAuraTimer * (sRaging ? 6 : 3)) & 0xFF] * AURA_PULSE / 256);
        UpdateAuraColour();
    }

    BuildOamBuffer();

    *m = matrix;
    mon->y2 = y2;
    mon->oam.affineMode = affineMode;
    mon->centerToCornerVecX = cornerX;
    mon->centerToCornerVecY = cornerY;
}
