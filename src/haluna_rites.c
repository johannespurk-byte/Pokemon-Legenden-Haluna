// Pokemon Legenden Haluna: the tasks of the eight island trials.
//
// Before the totem Pokemon appears the player has to master the task of the ritual site: four
// riddles with tiki torches and four others. Places and texts: tools/haluna_map/rites.py, scripts:
// data/scripts/haluna_rites.inc. The state lives in VAR_TEMP_3..8, so leaving the site starts the
// task again; a task that is done stays done (VAR_HALUNA_RITES), also after a lost totem battle.
#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "event_scripts.h"
#include "field_camera.h"
#include "fieldmap.h"
#include "haluna_difficulty.h"
#include "haluna_rites.h"
#include "overworld.h"
#include "random.h"
#include "script.h"
#include "sound.h"
#include "string_util.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/map_event_ids.h"
#include "constants/maps.h"
#include "constants/opponents.h"
#include "constants/songs.h"
#include "constants/species.h"
#include "constants/vars.h"

#include "data/haluna_rites.h"

#define VAR_MASK      VAR_TEMP_3   // burning torches, opened pearls, flowers whose nectar is taken
#define VAR_SEED      VAR_TEMP_4   // where nectar and pearls are
#define VAR_PROGRESS  VAR_TEMP_5   // place in the order, gusts so far, drops found, open pearl + 1, constellation
#define VAR_COUNT     VAR_TEMP_6   // steps left, mistakes
#define VAR_STARS_LO  VAR_TEMP_6
#define VAR_STARS_HI  VAR_TEMP_7
#define VAR_STARTED   VAR_TEMP_8

// results for the scripts (the same numbers in haluna_rites.inc)
enum { RES_NOTHING, RES_BURNING, RES_WRONG, RES_SOLVED, RES_WIND, RES_START,
       RES_STRONG, RES_MEDIUM, RES_WEAK, RES_FOUND, RES_MOVED, RES_OLD,
       RES_OPEN, RES_PAIR, RES_MISS, RES_SHUFFLE };

#define NECTAR_DROPS  3
#define ALL_TORCHES   ((1u << rite->torchCount) - 1)

const struct HalunaRite *HalunaRite_Get(void)
{
    u32 i, map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;

    for (i = 0; i < ARRAY_COUNT(sRites); i++)
        if (sRites[i].map == map)
            return &sRites[i];
    return NULL;
}

u16 HalunaRite_IsSolved(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();

    return rite != NULL && ((VarGet(VAR_HALUNA_RITES) & (1u << (rite - sRites))) || FlagGet(rite->trialFlag));
}

static bool32 CrewBeaten(const struct HalunaRite *rite)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(rite->crew); i++)
        if (!FlagGet(TRAINER_FLAGS_START + rite->crew[i]))
            return FALSE;
    return TRUE;
}

// A little more room on easy, a little less on hard.
static u32 Limit(const struct HalunaRite *rite)
{
    u32 difficulty = HalunaDifficulty_Get();
    s32 change = difficulty == HALUNA_DIFFICULTY_EASY ? 1 : difficulty == HALUNA_DIFFICULTY_HARD ? -1 : 0;

    switch (rite->kind)
    {
    case RITE_TIMER:
        return rite->steps + (change > 0 ? rite->steps / 3 : change * (s32)rite->steps / 12);
    case RITE_SCENT:
        return 8 + change * 2;
    case RITE_PAIRS:
        return 6 + change;
    }
    return 0;
}

void HalunaRite_BufferLimit(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();

    if (rite != NULL)
        ConvertIntToDecimalStringN(gStringVar1, Limit(rite), STR_CONV_MODE_LEFT_ALIGN, 3);
}

// ------------------------------------------------------------------ drawing
static void SetBlock(s32 x, s32 y, u32 metatile, bool32 solid)
{
    MapGridSetMetatileIdAt(x + MAP_OFFSET, y + MAP_OFFSET, metatile | (solid ? MAPGRID_IMPASSABLE : 0));
}

u32 HalunaRite_StarPattern(void)
{
    return sRiteStars[min(VarGet(VAR_PROGRESS), ARRAY_COUNT(sRiteStars) - 1)];
}

u32 HalunaRite_Stars(void)
{
    return VarGet(VAR_STARS_LO) | (VarGet(VAR_STARS_HI) << 16);
}

static void SetStars(u32 stars)
{
    VarSet(VAR_STARS_LO, stars & 0xFFFF);
    VarSet(VAR_STARS_HI, stars >> 16);
}

// puts the state into the map; the caller redraws the screen
static void DrawRite(const struct HalunaRite *rite)
{
    u32 i, solved = HalunaRite_IsSolved();
    u32 mask = solved ? ALL_TORCHES : rite->kind <= RITE_WIND ? VarGet(VAR_MASK) : 0;

    for (i = 0; i < rite->torchCount; i++)
    {
        const struct RiteSpot *t = &rite->torches[i];
        const u16 *pic = (mask & (1u << i)) ? rite->lit[t->variant] : rite->cold[t->variant];
        SetBlock(t->x, t->y - 1, pic[0], TRUE);
        SetBlock(t->x, t->y, pic[1], TRUE);
    }
    if (rite->kind == RITE_STARS)
    {
        u32 pattern = solved ? sRiteStars[ARRAY_COUNT(sRiteStars) - 1] : HalunaRite_StarPattern();
        u32 stars = solved ? pattern : HalunaRite_Stars();
        for (i = 0; i < 25; i++)
            SetBlock(rite->spots[0].x + i % 5, rite->spots[0].y + i / 5,
                     rite->star[!(pattern & (1u << i)) ? 2 : (stars & (1u << i)) ? 1 : 0], FALSE);
    }
}

static void Redraw(const struct HalunaRite *rite)
{
    DrawRite(rite);
    DrawWholeMapView();
}

// ------------------------------------------------------------------ start and end
static const u8 sBoulderIds[] = {LOCALID_HALUNA_RITE_BOULDER_1, LOCALID_HALUNA_RITE_BOULDER_2, LOCALID_HALUNA_RITE_BOULDER_3};

static void StartRite(const struct HalunaRite *rite)
{
    VarSet(VAR_MASK, 0);
    VarSet(VAR_PROGRESS, 0);
    VarSet(VAR_COUNT, 0);
    VarSet(VAR_STARS_HI, 0);
    VarSet(VAR_SEED, 1 + Random() % 0xFFFE);
    VarSet(VAR_STARTED, TRUE);
    if (rite->kind == RITE_RING)
    {
        // Some torches burn already. Every state can be solved; these are the touches it takes,
        // always three different torches.
        static const u8 sTouches[] = {0x0B, 0x16, 0x0D, 0x1A, 0x15};
        u32 i, mask = ALL_TORCHES, touches = sTouches[Random() % ARRAY_COUNT(sTouches)];
        for (i = 0; i < 5; i++)
            if (touches & (1u << i))
                mask ^= (1u << i) | (1u << ((i + 1) % 5)) | (1u << ((i + 4) % 5));
        VarSet(VAR_MASK, mask);
    }
}

static u16 Solve(const struct HalunaRite *rite)
{
    VarSet(VAR_HALUNA_RITES, VarGet(VAR_HALUNA_RITES) | (1u << (rite - sRites)));
    VarSet(VAR_COUNT, 0);
    Redraw(rite);
    return RES_SOLVED;
}

// ON_TRANSITION, behind setflag FLAG_TEMP_13 (hides the totem Pokemon)
void HalunaRite_OnTransition(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    u32 i;

    if (rite == NULL)
        return;
    StartRite(rite);
    if (!HalunaRite_IsSolved())
        return;
    if (!FlagGet(rite->trialFlag))
        FlagClear(FLAG_TEMP_13);   // the totem Pokemon is waiting
    if (rite->kind == RITE_BOULDERS)
        for (i = 0; i < rite->spotCount; i++)
            SetObjEventTemplateCoords(sBoulderIds[i], rite->spots[i].x, rite->spots[i].y);
}

void HalunaRite_OnLoad(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();

    if (rite == NULL)
        return;
    if (!VarGet(VAR_STARTED))      // saved here before there were tasks
        StartRite(rite);
    DrawRite(rite);
}

// goes on with the site's own script: the totem Pokemon appears
void HalunaRite_RunDone(struct ScriptContext *ctx)
{
    const struct HalunaRite *rite = HalunaRite_Get();

    if (rite != NULL)
        ScriptJump(ctx, rite->done);
}

// at the totem pole
void HalunaRite_Reset(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    const struct MapEvents *events = gMapHeader.events;
    u32 i, k;

    if (rite == NULL || HalunaRite_IsSolved())
        return;
    for (i = 0; i < events->objectEventCount && rite->kind == RITE_BOULDERS; i++)
    {
        const struct ObjectEventTemplate *t = &events->objectEvents[i];
        for (k = 0; k < ARRAY_COUNT(sBoulderIds); k++)
        {
            if (t->localId != sBoulderIds[k])
                continue;
            SetObjEventTemplateCoords(t->localId, t->x, t->y);
            TryMoveObjectEventToMapCoords(t->localId, gSaveBlock1Ptr->location.mapNum, gSaveBlock1Ptr->location.mapGroup, t->x, t->y);
        }
    }
    StartRite(rite);
    Redraw(rite);
}

// ------------------------------------------------------------------ torches
static u16 AllOut(const struct HalunaRite *rite)
{
    VarSet(VAR_MASK, 0);
    VarSet(VAR_PROGRESS, 0);
    VarSet(VAR_COUNT, 0);
    Redraw(rite);
    PlaySE(SE_M_SAND_ATTACK);
    return RES_WRONG;
}

// the torch beside torch i in the direction of the gust (0 east, 1 south, 2 west, 3 north), or -1.
// 0-2 is the left column from back to front, 3-5 the right one.
s32 HalunaRite_Downwind(u32 i, u32 gust)
{
    switch (gust)
    {
    case 0: return i < 3 ? (s32)i + 3 : -1;
    case 1: return i % 3 < 2 ? (s32)i + 1 : -1;
    case 2: return i >= 3 ? (s32)i - 3 : -1;
    default: return i % 3 > 0 ? (s32)i - 1 : -1;
    }
}

u16 HalunaRite_Torch(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    u32 i = gSpecialVar_0x8004, mask = VarGet(VAR_MASK), progress = VarGet(VAR_PROGRESS);
    u16 result = RES_NOTHING;
    s32 other;

    if (rite == NULL || i >= rite->torchCount || HalunaRite_IsSolved())
        return RES_BURNING;
    if (rite->kind > RITE_WIND)
        return RES_OLD;          // these torches light up by themselves
    if (rite->kind != RITE_RING && (mask & (1u << i)))
        return RES_BURNING;

    switch (rite->kind)
    {
    case RITE_ORDER:
        if (i != rite->order[progress])
            return AllOut(rite);
        VarSet(VAR_PROGRESS, progress + 1);
        mask |= 1u << i;
        break;
    case RITE_TIMER:
        if (mask == 0)
        {
            VarSet(VAR_COUNT, Limit(rite));
            result = RES_START;
        }
        mask |= 1u << i;
        break;
    case RITE_RING:
        mask ^= (1u << i) | (1u << ((i + 1) % 5)) | (1u << ((i + 4) % 5));
        break;
    case RITE_WIND:
        mask |= 1u << i;
        other = HalunaRite_Downwind(i, progress);
        if (other >= 0)
            mask &= ~(1u << other);
        progress = (progress + 1) % 4;
        VarSet(VAR_PROGRESS, progress);
        gSpecialVar_0x8005 = progress;
        result = RES_WIND;
        break;
    }
    VarSet(VAR_MASK, mask);
    if (mask == ALL_TORCHES)
        return Solve(rite);
    Redraw(rite);
    PlaySE(SE_M_FLAME_WHEEL);
    return result;
}

// ------------------------------------------------------------------ flowers
u32 HalunaRite_NectarFlower(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    u32 i = VarGet(VAR_SEED) % rite->spotCount;

    while (VarGet(VAR_MASK) & (1u << i))   // not where a drop was found already
        i = (i + 1) % rite->spotCount;
    return i;
}

u16 HalunaRite_Scent(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    u32 i = gSpecialVar_0x8004, nectar, distance;

    if (rite == NULL || rite->kind != RITE_SCENT || i >= rite->spotCount || HalunaRite_IsSolved()
     || (VarGet(VAR_MASK) & (1u << i)))
        return RES_OLD;

    nectar = HalunaRite_NectarFlower();
    if (i == nectar)
    {
        VarSet(VAR_MASK, VarGet(VAR_MASK) | (1u << i));
        VarSet(VAR_PROGRESS, VarGet(VAR_PROGRESS) + 1);
        VarSet(VAR_COUNT, 0);
        VarSet(VAR_SEED, 1 + Random() % 0xFFFE);
        if (VarGet(VAR_PROGRESS) >= NECTAR_DROPS)
            return Solve(rite);
        ConvertIntToDecimalStringN(gStringVar1, NECTAR_DROPS - VarGet(VAR_PROGRESS), STR_CONV_MODE_LEFT_ALIGN, 1);
        return RES_FOUND;
    }
    VarSet(VAR_COUNT, VarGet(VAR_COUNT) + 1);
    if (VarGet(VAR_COUNT) >= Limit(rite))
    {
        VarSet(VAR_COUNT, 0);
        VarSet(VAR_SEED, 1 + Random() % 0xFFFE);
        return RES_MOVED;
    }
    distance = abs(rite->spots[i].x - rite->spots[nectar].x) + abs(rite->spots[i].y - rite->spots[nectar].y);
    return distance <= 6 ? RES_STRONG : distance <= 13 ? RES_MEDIUM : RES_WEAK;
}

// ------------------------------------------------------------------ pearls
static const u16 sPearlMons[] = {SPECIES_SANDOLI, SPECIES_SURFLI, SPECIES_HULALA, SPECIES_HONUMI, SPECIES_LAVADI,
                                 SPECIES_DUENKRAB, SPECIES_QUALLMI, SPECIES_SIRUPI};

// All places follow from the seed: the eight stones are shuffled, two neighbours in the row are a pair.
u32 HalunaRite_PearlSpecies(u32 spot)
{
    u8 row[8];
    u32 i, seed = VarGet(VAR_SEED), first = seed % ARRAY_COUNT(sPearlMons);

    for (i = 0; i < 8; i++)
        row[i] = i;
    for (i = 7; i > 0; i--)
    {
        u32 k, t;
        seed = seed * 1103515245 + 12345;
        k = (seed >> 16) % (i + 1);
        t = row[i];
        row[i] = row[k];
        row[k] = t;
    }
    return sPearlMons[(first + row[spot] / 2) % ARRAY_COUNT(sPearlMons)];
}

u16 HalunaRite_Pearl(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    u32 i = gSpecialVar_0x8004, open = VarGet(VAR_PROGRESS), mask = VarGet(VAR_MASK);

    if (rite == NULL || rite->kind != RITE_PAIRS || i >= rite->spotCount)
        return RES_OLD;
    gSpecialVar_0x8005 = HalunaRite_PearlSpecies(i);
    if (HalunaRite_IsSolved() || (mask & (1u << i)) || open == i + 1)
        return RES_OLD;
    if (open == 0)
    {
        VarSet(VAR_PROGRESS, i + 1);
        return RES_OPEN;
    }
    VarSet(VAR_PROGRESS, 0);
    if (HalunaRite_PearlSpecies(open - 1) == gSpecialVar_0x8005)
    {
        mask |= (1u << i) | (1u << (open - 1));
        VarSet(VAR_MASK, mask);
        return mask == 0xFF ? Solve(rite) : RES_PAIR;
    }
    VarSet(VAR_COUNT, VarGet(VAR_COUNT) + 1);
    if (VarGet(VAR_COUNT) < Limit(rite))
    {
        ConvertIntToDecimalStringN(gStringVar2, Limit(rite) - VarGet(VAR_COUNT), STR_CONV_MODE_LEFT_ALIGN, 1);
        return RES_MISS;
    }
    StartRite(rite);
    return RES_SHUFFLE;
}

// ------------------------------------------------------------------ steps: ash and stars
static const u8 *StepOnStars(const struct HalunaRite *rite)
{
    s32 x = gSaveBlock1Ptr->pos.x - rite->spots[0].x, y = gSaveBlock1Ptr->pos.y - rite->spots[0].y;
    u32 stars = HalunaRite_Stars(), pattern = HalunaRite_StarPattern(), bit = 0;

    if (x >= 0 && x < 5 && y >= 0 && y < 5)
        bit = pattern & (1u << (y * 5 + x));
    if ((bit == 0 && stars == 0) || !CrewBeaten(rite))
        return NULL;
    if (bit == 0 || (stars & bit))
    {
        SetStars(bit);
        PlaySE(SE_FAILURE);
        Redraw(rite);
        return NULL;
    }
    stars |= bit;
    SetStars(stars);
    if (stars == pattern && VarGet(VAR_PROGRESS) + 1 >= ARRAY_COUNT(sRiteStars))
    {
        Solve(rite);
        return rite->done;
    }
    Redraw(rite);
    if (stars == pattern)
        return HalunaRites_EventScript_NextStars;
    PlaySE(SE_SELECT);
    return NULL;
}

// the script after a constellation is complete shows the next one
void HalunaRite_NextStars(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();

    if (rite == NULL)
        return;
    VarSet(VAR_PROGRESS, VarGet(VAR_PROGRESS) + 1);
    SetStars(0);
    Redraw(rite);
}

const u8 *HalunaRite_OnStep(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    u32 steps;

    if (rite == NULL || HalunaRite_IsSolved())
        return NULL;
    if (rite->kind == RITE_STARS)
        return StepOnStars(rite);
    if (rite->kind == RITE_TIMER && (steps = VarGet(VAR_COUNT)) != 0)
    {
        VarSet(VAR_COUNT, --steps);
        if (steps == 0)
        {
            AllOut(rite);
            return HalunaRites_EventScript_AshFell;
        }
        if (steps <= 8)
            PlaySE(SE_BALL_TRAY_ENTER);
    }
    return NULL;
}

// ------------------------------------------------------------------ boulders
bool32 HalunaRite_CanPushBoulders(void)
{
    const struct HalunaRite *rite = HalunaRite_Get();

    return rite != NULL && rite->kind == RITE_BOULDERS && !HalunaRite_IsSolved() && CrewBeaten(rite);
}

void HalunaRite_BoulderMoved(struct ObjectEvent *boulder)
{
    const struct HalunaRite *rite = HalunaRite_Get();
    const struct ObjectEventTemplate *templates = gSaveBlock1Ptr->objectEventTemplates;
    u32 i, k, n = 0;

    if (rite == NULL || rite->kind != RITE_BOULDERS)
        return;
    // the template, too: a boulder that was out of sight comes back where it was pushed to
    SetObjEventTemplateCoords(boulder->localId, boulder->currentCoords.x - MAP_OFFSET, boulder->currentCoords.y - MAP_OFFSET);
    for (i = 0; i < gMapHeader.events->objectEventCount; i++)
    {
        for (k = 0; k < rite->spotCount; k++)
        {
            if (templates[i].graphicsId != OBJ_EVENT_GFX_PUSHABLE_BOULDER
             || templates[i].x != rite->spots[k].x || templates[i].y != rite->spots[k].y)
                continue;
            n++;
            if (templates[i].localId == boulder->localId)
                PlaySE(SE_UNLOCK);
        }
    }
    if (n == rite->spotCount)
    {
        Solve(rite);
        ScriptContext_SetupScript(rite->done);
    }
}
