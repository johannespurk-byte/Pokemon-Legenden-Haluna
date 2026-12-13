#include "global.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_interface.h"
#include "battle_main.h"
#include "gpu_regs.h"
#include "haluna_battle_bg.h"
#include "haluna_totem.h"
#include "main.h"
#include "palette.h"
#include "scanline_effect.h"
#include "sprite.h"
#include "trig.h"

// Haluna: battle scenes with depth ("2.5D").
// Every screen line of the battle background is shifted on its own (HBlank DMA): the backdrop
// (sky, sea) turns one way, the ground near the player the other way, around a pivot line. This
// looks like a camera that slowly circles the arena. The Pokemon are moved with the ground line
// they stand on, clouds drift, water sways, surf and lava flow (palette cycling), idle Pokemon breathe.
// While an animation plays the camera goes back to the middle, so all move effects hit.

#define SCENE_LINES      112   // the text box starts here
#define CAMERA_SWING     9     // pixels at the front edge; with drift and wave at most 16, the picture ends there
#define CAMERA_PERIOD    560   // frames for one swing to both sides
#define ENV_MAX          64    // how far the camera is in motion, 0 = centred
#define BREATH_PERIOD    96
#define BREATH_DEPTH     11    // 1/256 of the height
#define GLITTER_FRAMES   10
#define FLOW_FRAMES      18

static EWRAM_DATA const struct HalunaBattleBg *sShown = NULL;
static EWRAM_DATA u16 sFrame = 0;
static EWRAM_DATA s16 sCamera = 0;     // 8.8, pixels at the front edge
static EWRAM_DATA u8 sEnv = 0;

// battle_bg.c, battle_anim.c: the background that was just loaded (NULL: any other picture)
void HalunaBattleScene_SetShown(const struct HalunaBattleBg *bg)
{
    sShown = (bg != NULL && bg->depth != NULL) ? bg : NULL;
    sEnv = 0;
    if (sShown == NULL && gScanlineEffect.isBattleScene)
        ScanlineEffect_Stop();
}

static s32 Round(s32 v)
{
    return (v + 128) >> 8;
}

// background shift of a screen line by the camera
static s32 RowShift(s32 row)
{
    const struct HalunaBattleDepth *depth = sShown->depth;
    return Round(sCamera * (row - depth->pivot) / (SCENE_LINES - depth->pivot));
}

// All Pokemon are in place and nothing is being animated.
static bool32 IsSceneIdle(void)
{
    enum BattlerId battler;

    if (gAnimScriptActive || gDoingBattleAnim || gBattleSpritesDataPtr == NULL)
        return FALSE;
    for (battler = 0; battler < gBattlersCount; battler++)
    {
        const struct BattleHealthboxInfo *info = &gBattleSpritesDataPtr->healthBoxesData[battler];
        const struct Sprite *healthbox = &gSprites[gHealthboxSpriteIds[battler]];
        const struct Sprite *mon = &gSprites[gBattlerSpriteIds[battler]];

        if (gAbsentBattlerFlags & (1u << battler))
            continue;
        if (info->ballAnimActive || info->animFromTableActive || info->specialAnimActive || info->statusAnimActive)
            return FALSE;
        if (!healthbox->inUse || healthbox->invisible || !mon->inUse)   // (a blinking move target is fine)
            return FALSE;
    }
    return TRUE;
}

static void StartScanlines(void)
{
    static const struct ScanlineEffectParams params =
    {
        .dmaDest = &REG_BG3HOFS,
        .dmaControl = SCANLINE_EFFECT_DMACNT_16BIT,
        .initState = 1,
    };

    ScanlineEffect_Clear();
    ScanlineEffect_SetParams(params);
    gScanlineEffect.isBattleScene = TRUE;
}

// Cycles three colours of the palette; their pixels are drawn in rows, so the rows seem to move.
static void CycleColours(const u16 *cycle, u32 step)
{
    u32 i, k;

    for (i = 0; i < 3 * 16; i++)
    {
        u32 index = BG_PLTT_ID(2) + i;
        for (k = 0; k < 3; k++)
        {
            if (sShown->palette[i] == cycle[k] && gPlttBufferFaded[index] == gPlttBufferUnfaded[index])
            {
                gPlttBufferUnfaded[index] = gPlttBufferFaded[index] = cycle[(k + step) % 3];
                break;
            }
        }
    }
}

static bool32 UpdateScene(void)
{
    u16 *lines;
    s32 y, backdrop, top, shift;
    bool32 idle;
    const struct HalunaBattleDepth *depth;

    if (sShown == NULL)
        return FALSE;
    if (!gScanlineEffect.isBattleScene)
    {
        // the intro or a move animation is using the scanlines, or another picture is scrolled in
        if (gScanlineEffect.state != 0 || gBattle_BG3_X > 128)
        {
            sEnv = 0;
            return FALSE;
        }
        StartScanlines();
    }

    depth = sShown->depth;
    idle = IsSceneIdle();
    if (idle && sEnv < ENV_MAX)
        sEnv++;
    else if (!idle)
        sEnv = sEnv > 8 ? sEnv - 8 : 0;
    if (sEnv != 0)
        sFrame++;
    sCamera = gSineTable[(sFrame * 256 / CAMERA_PERIOD) & 0xFF] * CAMERA_SWING * sEnv / ENV_MAX;

    lines = gScanlineEffectRegBuffers[gScanlineEffect.srcBuffer];
    backdrop = RowShift(depth->groundTop);
    top = RowShift(max(depth->topRow, depth->groundTop)) + Round(gSineTable[(sFrame / 8) & 0xFF] * depth->drift);
    for (y = 0; y < SCENE_LINES; y++)
    {
        shift = y < depth->top ? top : y < depth->groundTop ? backdrop : RowShift(y);
        if (y < depth->groundTop && depth->wave != 0)   // strongest at the top, still at the ground
            shift += (gSineTable[(y * 5 + sFrame * 2) & 0xFF] * depth->wave * (depth->groundTop - y) / depth->groundTop + 128) >> 8;
        else if (y >= depth->groundTop && depth->swell != 0)
            shift += Round(gSineTable[(y * 9 + sFrame * 2) & 0xFF] * depth->swell);
        lines[y] = gBattle_BG3_X + shift;
    }
    for (; y < DISPLAY_HEIGHT; y++)
        lines[y] = gBattle_BG3_X;

    if (idle && !gPaletteFade.active)
    {
        if (sFrame % GLITTER_FRAMES == 0)
            CycleColours(depth->glitter, sFrame / GLITTER_FRAMES);
        if (sFrame % FLOW_FRAMES == 0)
            CycleColours(depth->flow, sFrame / FLOW_FRAMES);
    }
    return TRUE;
}

// the line a battler stands on
static u32 FootLine(enum BattlerId battler)
{
    if (IsOnPlayerSide(battler))
        return SCENE_LINES - 1;
    return min(gSprites[gBattlerSpriteIds[battler]].y + 24, 80);
}

// Replaces BuildOamBuffer in battle: the camera and the breathing only exist in the picture, the
// sprites themselves stay where the battle code put them.
void HalunaBattleScene_BuildOamBuffer(void)
{
    s16 x2[MAX_BATTLERS_COUNT][3];
    s16 y2[MAX_BATTLERS_COUNT];
    struct OamMatrix matrix[MAX_BATTLERS_COUNT];
    u8 ids[MAX_BATTLERS_COUNT][3];
    bool8 breathes[MAX_BATTLERS_COUNT];
    enum BattlerId battler;
    u32 i;

    if (!UpdateScene() || sEnv == 0 || gBattleSpritesDataPtr == NULL)
    {
        HalunaTotem_BuildOamBuffer();
        return;
    }

    for (battler = 0; battler < gBattlersCount; battler++)
    {
        struct Sprite *mon = &gSprites[gBattlerSpriteIds[battler]];
        const struct BattleHealthboxInfo *info = &gBattleSpritesDataPtr->healthBoxesData[battler];
        struct OamMatrix *m = &gOamMatrices[mon->oam.matrixNum];
        s32 shift;

        ids[battler][0] = gBattlerSpriteIds[battler];
        ids[battler][1] = info->shadowSpriteIdPrimary;
        ids[battler][2] = info->shadowSpriteIdSecondary;
        breathes[battler] = FALSE;
        if ((gAbsentBattlerFlags & (1u << battler)) || !mon->inUse)
        {
            ids[battler][0] = ids[battler][1] = ids[battler][2] = MAX_SPRITES;
            continue;
        }
        if (IsOnPlayerSide(battler))   // only opponents have shadows
            ids[battler][1] = ids[battler][2] = MAX_SPRITES;

        shift = RowShift(FootLine(battler));
        for (i = 0; i < 3; i++)
        {
            if (ids[battler][i] < MAX_SPRITES)
            {
                x2[battler][i] = gSprites[ids[battler][i]].x2;
                gSprites[ids[battler][i]].x2 -= shift;
            }
        }

        if ((mon->oam.affineMode & ST_OAM_AFFINE_ON_MASK) && mon->callback == SpriteCallbackDummy
         && !info->battlerIsBouncing && m->a == 0x100 && m->b == 0 && m->c == 0 && m->d == 0x100
         && !(gBattleMons[battler].status1 & (STATUS1_FREEZE | STATUS1_FROSTBITE)))
        {
            u32 period = (gBattleMons[battler].status1 & STATUS1_SLEEP) ? BREATH_PERIOD * 2 : BREATH_PERIOD;
            s32 depth = (256 - gSineTable[((sFrame + battler * 37) * 256 / period & 0xFF) + 64]) * BREATH_DEPTH * sEnv / ENV_MAX / 512;

            breathes[battler] = TRUE;
            matrix[battler] = *m;
            y2[battler] = mon->y2;
            m->d = 0x100 + depth;                        // a little lower ...
            mon->y2 += (32 * depth + 128) / (256 + depth);   // ... with the feet on the ground
        }
    }

    HalunaTotem_BuildOamBuffer();

    for (battler = 0; battler < gBattlersCount; battler++)
    {
        for (i = 0; i < 3; i++)
        {
            if (ids[battler][i] < MAX_SPRITES)
                gSprites[ids[battler][i]].x2 = x2[battler][i];
        }
        if (breathes[battler])
        {
            struct Sprite *mon = &gSprites[ids[battler][0]];
            gOamMatrices[mon->oam.matrixNum] = matrix[battler];
            mon->y2 = y2[battler];
        }
    }
}
