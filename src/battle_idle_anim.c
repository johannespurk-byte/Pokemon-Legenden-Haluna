// Pokemon Legenden Haluna - idle animations in battle.
//
// While the player picks an action, a move or a target, the opposing Pokemon do not stand still:
// they breathe (a slow 1 pixel bob) and every two to three seconds one of them plays its
// species' own front animation again (the one from its entrance, with the second sprite
// frame, without the cry). The player's Pokemon already bounces during the selection.
//
// HalunaBattleIdle_Tick() is called every frame from the player controller's input handlers.
// A task in the battle's CB2 applies the breathing and puts the sprites back in place as soon
// as the selection is over, so move animations always start from the normal position.
#include "global.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_gfx_sfx_util.h"
#include "battle_idle_anim.h"
#include "data.h"
#include "main.h"
#include "pokemon.h"
#include "pokemon_animation.h"
#include "random.h"
#include "sprite.h"
#include "task.h"
#include "trig.h"

#define BREATH_PERIOD_SHIFT 2   // sine step per frame: 256 / 4 = a 64 frame breath
#define ANIM_GAP_MIN        130
#define ANIM_GAP_RANDOM     70

static EWRAM_DATA struct {
    bool8 tickedThisFrame;
    u8 breathing;       // bit per battler whose y2 this module set
    u8 nextOpponent;
    u16 frames;
    u16 nextAnimAt;
} sIdle = {0};

static void Task_HalunaBattleIdle(u8 taskId);

static bool32 IsIdleOpponent(enum BattlerId battler)
{
    struct Sprite *sprite;

    if (battler >= gBattlersCount || GetBattlerSide(battler) != B_SIDE_OPPONENT)
        return FALSE;
    if (!IsBattlerSpriteVisible(battler) || gBattleSpritesDataPtr->battlerData[battler].behindSubstitute)
        return FALSE;
    if (gBattleMons[battler].hp == 0)
        return FALSE;
    sprite = &gSprites[gBattlerSpriteIds[battler]];
    return sprite->callback == SpriteCallbackDummy && !sprite->invisible;
}

static enum Species ShownSpecies(enum BattlerId battler)
{
    if (gBattleSpritesDataPtr->battlerData[battler].transformSpecies != SPECIES_NONE)
        return gBattleSpritesDataPtr->battlerData[battler].transformSpecies;
    return GetMonData(GetBattlerMon(battler), MON_DATA_SPECIES);
}

static void PlayIdleAnim(enum BattlerId battler)
{
    struct Sprite *sprite = &gSprites[gBattlerSpriteIds[battler]];
    enum Species species = ShownSpecies(battler);

    sprite->y2 = 0;
    sIdle.breathing &= ~(1u << battler);
    if (HasTwoFramesAnimation(species))
        StartSpriteAnim(sprite, 1);
    LaunchAnimationTaskForFrontSprite(sprite, gSpeciesInfo[species].frontAnimId);
    sprite->callback = SpriteCallbackDummy_2;
}

void HalunaBattleIdle_Tick(void)
{
    if (gHitMarker & HITMARKER_NO_ANIMATIONS)
        return;
    if (FindTaskIdByFunc(Task_HalunaBattleIdle) == TASK_NONE)
    {
        CreateTask(Task_HalunaBattleIdle, 90);
        sIdle.frames = 0;
        sIdle.breathing = 0;
        sIdle.nextAnimAt = 60 + (Random() % ANIM_GAP_RANDOM);
    }
    sIdle.tickedThisFrame = TRUE;
}

static void StopBreathing(void)
{
    enum BattlerId battler;

    for (battler = 0; battler < MAX_BATTLERS_COUNT; battler++)
    {
        if (sIdle.breathing & (1u << battler))
            gSprites[gBattlerSpriteIds[battler]].y2 = 0;
    }
    sIdle.breathing = 0;
}

static void Task_HalunaBattleIdle(u8 taskId)
{
    enum BattlerId battler;
    s32 y;

    if (!sIdle.tickedThisFrame)
    {
        // the selection is over: back to the normal position, then stop
        StopBreathing();
        DestroyTask(taskId);
        return;
    }
    sIdle.tickedThisFrame = FALSE;
    sIdle.frames++;

    // breathing: a slow sine, one pixel up and down, slightly offset per battler
    for (battler = 0; battler < gBattlersCount; battler++)
    {
        if (!IsIdleOpponent(battler))
            continue;
        y = Sin(((sIdle.frames << BREATH_PERIOD_SHIFT) + battler * 80) & 0xFF, 2);
        gSprites[gBattlerSpriteIds[battler]].y2 = (y > 0) ? 1 : ((y < 0) ? -1 : 0);
        sIdle.breathing |= 1u << battler;
    }

    // now and then one opponent plays its front animation again
    if (sIdle.frames >= sIdle.nextAnimAt)
    {
        u32 i;
        for (i = 0; i < MAX_BATTLERS_COUNT; i++)
        {
            battler = (sIdle.nextOpponent + i) % MAX_BATTLERS_COUNT;
            if (IsIdleOpponent(battler))
            {
                PlayIdleAnim(battler);
                sIdle.nextOpponent = battler + 1;
                break;
            }
        }
        sIdle.nextAnimAt = sIdle.frames + ANIM_GAP_MIN + (Random() % ANIM_GAP_RANDOM);
    }
}
