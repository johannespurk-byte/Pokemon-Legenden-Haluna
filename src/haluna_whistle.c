// Pokemon Legenden Haluna: R whistles.
//
// Just a button, like sneaking with B: no menu, no text, the player can walk on. In tall grass a shy
// Pokemon comes out close by: one of the rare species of the place, with its hidden ability and three
// perfect IVs. It sneaks up on the player and runs away when the player runs (TrySpawnShyOWE and
// IsShyOWEScared in wild_encounter_ow.c). Then it takes some steps until the next one listens.
#include "global.h"
#include "data.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "event_scripts.h"
#include "field_player_avatar.h"
#include "follower_helper.h"
#include "haluna_whistle.h"
#include "item.h"
#include "overworld.h"
#include "script.h"
#include "sound.h"
#include "task.h"
#include "wild_encounter_ow.h"
#include "constants/songs.h"

#define STEPS_BETWEEN    50
#define WHISTLE_FRAMES   80    // the length of the tune
#define GIVE_UP_FRAMES   400

static EWRAM_DATA u32 sReadyAt = 0;      // GAME_STAT_STEPS
static EWRAM_DATA u32 sWhistledAt = 0;

#define tTimer data[0]

static bool32 DoTheyListen(void)
{
    u32 steps = GetGameStat(GAME_STAT_STEPS);

    return (steps < sWhistledAt || steps >= sReadyAt)   // (another save file can have fewer steps)
        && REPEL_STEP_COUNT == 0 && !IsShyOWEActive();
}

static void Task_Whistle(u8 taskId)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

    if (++gTasks[taskId].tTimer < WHISTLE_FRAMES)
        return;
    // nobody appears in the middle of a step, a script or a menu
    if (gTasks[taskId].tTimer < GIVE_UP_FRAMES
     && (ArePlayerFieldControlsLocked() || player->currentCoords.x != player->previousCoords.x || player->currentCoords.y != player->previousCoords.y))
        return;
    if (gTasks[taskId].tTimer < GIVE_UP_FRAMES && DoTheyListen() && CanShyOWESpawnHere() && TrySpawnShyOWE())
    {
        sWhistledAt = GetGameStat(GAME_STAT_STEPS);
        sReadyAt = sWhistledAt + STEPS_BETWEEN;
    }
    DestroyTask(taskId);
}

void HalunaWhistle_Start(void)
{
    if (FuncIsActiveTask(Task_Whistle))
        return;
    FlagSet(FLAG_HALUNA_WHISTLE_HINT);   // the player knows it: no hint from Rotom any more
    PlaySE(SE_M_GRASSWHISTLE);
    ObjectEventEmote(&gObjectEvents[gPlayerAvatar.objectEventId], FOLLOWER_EMOTION_MUSIC);
    CreateTask(Task_Whistle, 80);
}
