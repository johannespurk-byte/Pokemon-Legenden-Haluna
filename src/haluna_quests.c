// Pokemon Legenden Haluna: the quest log of the ISLAND PAD.
//
// The quests come from tools/haluna_quests/quests.py (src/data/haluna_quests.h). A quest is done
// when all its flags are set and its variable has reached the value. Main quests follow the story:
// the log shows the finished ones and the next open one. Side quests appear once unlocked.
#include "global.h"
#include "event_data.h"
#include "field_player_avatar.h"
#include "haluna_quests.h"
#include "pokedex.h"
#include "region_map.h"
#include "script.h"
#include "string_util.h"
#include "constants/characters.h"
#include "constants/region_map_sections.h"

struct HalunaQuestCond
{
    u16 flags[4];
    u16 var;
    u16 value;
};

// a place ISLAND ROTOM points to (src/haluna_rotom.c)
struct HalunaQuestTarget
{
    u16 map;          // MAP_GROUP << 8 | MAP_NUM
    u8 x, y;
    u16 hiddenFlag;   // the person there is hidden while this flag is set
    u16 doneFlag;     // this target is done (one of several, e.g. a guardian)
};

struct HalunaQuest
{
    const u8 *title;
    const u8 *goal;
    u16 mapsec;
    u8 kind;
    struct HalunaQuestCond done;
    struct HalunaQuestCond unlock;
    u8 targetStart;
    u8 targetCount;
    u16 progressVar;
    u16 progressMax;
};

#include "data/haluna_quests.h"
#include "data/haluna_dexgoals.h"

STATIC_ASSERT(ARRAY_COUNT(sHalunaQuests) <= HALUNA_QUESTS_MAX, HalunaQuestsMax);

static bool32 Holds(const struct HalunaQuestCond *c)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(c->flags); i++)
        if (c->flags[i] != 0 && !FlagGet(c->flags[i]))
            return FALSE;
    return c->var == 0 || VarGet(c->var) >= c->value;
}

bool32 HalunaQuest_IsDone(u32 quest)
{
    return Holds(&sHalunaQuests[quest].done);
}

s32 HalunaQuests_CurrentMain(void)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sHalunaQuests); i++)
        if (sHalunaQuests[i].kind == QUEST_MAIN && !HalunaQuest_IsDone(i))
            return i;
    return -1;
}

static bool32 Visible(u32 quest, s32 current)
{
    const struct HalunaQuest *q = &sHalunaQuests[quest];
    if (HalunaQuest_IsDone(quest))
        return TRUE;
    if (q->kind == QUEST_MAIN)
        return (s32)quest == current;
    return Holds(&q->unlock);
}

// open quests first (in table order), finished ones after them
u32 HalunaQuests_List(u32 kind, u8 *out)
{
    s32 current = HalunaQuests_CurrentMain();
    u32 i, n = 0, pass;
    for (pass = 0; pass < 2; pass++)
    {
        for (i = 0; i < ARRAY_COUNT(sHalunaQuests); i++)
        {
            if (sHalunaQuests[i].kind != kind || !Visible(i, current))
                continue;
            if (HalunaQuest_IsDone(i) == (pass == 0))
                continue;
            out[n++] = i;
        }
    }
    return n;
}

u32 HalunaQuests_OpenCount(u32 kind)
{
    u8 list[HALUNA_QUESTS_MAX];
    u32 i, n = HalunaQuests_List(kind, list), open = 0;
    for (i = 0; i < n; i++)
        if (!HalunaQuest_IsDone(list[i]))
            open++;
    return open;
}

bool32 HalunaQuest_IsSide(u32 quest)
{
    return sHalunaQuests[quest].kind == QUEST_SIDE;
}

// the nearest place on the current map that an open quest needs; FALSE if there is none
bool32 HalunaQuests_NearestTarget(s16 px, s16 py, u32 *questOut, s16 *txOut, s16 *tyOut)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    s32 current = HalunaQuests_CurrentMain();
    u32 i, k, best = 0xFFFF;
    bool32 found = FALSE;

    for (i = 0; i < ARRAY_COUNT(sHalunaQuests); i++)
    {
        const struct HalunaQuest *q = &sHalunaQuests[i];
        if (HalunaQuest_IsDone(i) || !Visible(i, current))
            continue;
        for (k = q->targetStart; k < q->targetStart + q->targetCount; k++)
        {
            const struct HalunaQuestTarget *t = &sHalunaQuestTargets[k];
            u32 d;
            if (t->map != map)
                continue;
            if (t->hiddenFlag != 0 && FlagGet(t->hiddenFlag))
                continue;
            if (t->doneFlag != 0 && FlagGet(t->doneFlag))
                continue;
            d = (t->x > px ? t->x - px : px - t->x) + (t->y > py ? t->y - py : py - t->y);
            if (q->kind == QUEST_SIDE)
                d += 4;   // the story goes first when both are close
            if (d < best)
            {
                best = d;
                *questOut = i;
                *txOut = t->x;
                *tyOut = t->y;
                found = TRUE;
            }
        }
    }
    return found;
}

u32 HalunaQuests_Total(void)
{
    return ARRAY_COUNT(sHalunaQuests);
}

const u8 *HalunaQuest_Title(u32 quest)
{
    return sHalunaQuests[quest].title;
}

const u8 *HalunaQuest_Goal(u32 quest)
{
    return sHalunaQuests[quest].goal;
}

void HalunaQuest_Place(u32 quest, u8 *dest)
{
    GetMapName(dest, sHalunaQuests[quest].mapsec, 0);
}

bool32 HalunaQuest_Progress(u32 quest, u8 *dest)
{
    const struct HalunaQuest *q = &sHalunaQuests[quest];
    u32 n;
    if (q->progressVar == 0 || q->progressMax == 0)
        return FALSE;
    n = VarGet(q->progressVar);
    if (n > q->progressMax)
        n = q->progressMax;
    dest = ConvertIntToDecimalStringN(dest, n, STR_CONV_MODE_LEFT_ALIGN, 3);
    *dest++ = CHAR_SLASH;
    ConvertIntToDecimalStringN(dest, q->progressMax, STR_CONV_MODE_LEFT_ALIGN, 3);
    return TRUE;
}

// ---- catch goals: the rewards come by themselves
extern const u8 HalunaDexGoals_EventScript_Parcel[];

static EWRAM_DATA bool8 sDexGoalsChecked = FALSE;
static EWRAM_DATA u16 sDexGoalsMap = 0;

void HalunaDexGoals_Recheck(void)
{
    sDexGoalsChecked = FALSE;
}

// Called while the player can walk around. Counting the Pokedex takes a moment, so it only happens after
// a catch and on every new map (a parcel that did not fit into the Bag comes again there).
bool32 HalunaDexGoals_TryReward(void)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    u32 next = VarGet(VAR_HALUNA_DEX_REWARDS);

    if (map != sDexGoalsMap)
    {
        sDexGoalsMap = map;
        sDexGoalsChecked = FALSE;
    }
    if (sDexGoalsChecked || gPlayerAvatar.tileTransitionState == T_TILE_TRANSITION)
        return FALSE;
    sDexGoalsChecked = TRUE;
    if (next >= ARRAY_COUNT(sHalunaDexGoals) || !FlagGet(FLAG_HALUNA_RECEIVED_STARTER) || FlagGet(FLAG_HALUNA_TREE_CHALLENGE)
     || GetNationalPokedexCount(FLAG_GET_CAUGHT) < sHalunaDexGoals[next])
        return FALSE;
    ScriptContext_SetupScript(HalunaDexGoals_EventScript_Parcel);
    return TRUE;
}
