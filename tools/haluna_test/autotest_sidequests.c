// Pokemon Legenden Haluna - headless autopilot for the side quests (tools/haluna_quests/sidequests.py).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot sidequests:
// for every quest the pilot warps to the person, talks without having what is wanted (nothing may happen),
// then fulfils the wish (party Pokemon, items, runaway Pokemon, parcel), talks again and checks the reward,
// the flags and that a third talk gives nothing. It starts the scripts of the objects on the map, so a
// person that does not lead to the quest is found, too. At the end it opens the quest log.
#include "global.h"
#include "main.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_screen_effect.h"
#include "fieldmap.h"
#include "haluna_pad.h"
#include "haluna_quests.h"
#include "item.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "string_util.h"
#include "task.h"
#include "constants/characters.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { KIND_SHOW, KIND_BRING, KIND_LOST, KIND_PARCEL };
struct Side
{
    const char *key;
    u8 kind;
    u16 map; u8 x, y;          // the person
    u16 map2; u8 x2, y2;       // runaway Pokemon / receiver
    u16 species, item, count, reward, rewardCount, done, step;
};
#include "../tools/haluna_test/sidequests_table.h"

enum { BOOT, WARP, ARRIVE, TALK, NEXT, PAD, DONE };
enum { STAGE_ASK, STAGE_OTHER, STAGE_THANKS, STAGE_AGAIN, STAGE_COUNT };
static EWRAM_DATA struct {
    u32 frame, t, quiet, hash;
    u16 before;
    u8 mode, quest, stage, opened, problems, shot;
} sT = {0};

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Expect(bool32 ok, const char *key, const char *what)
{
    if (ok)
        return;
    LOG("  PROBLEM %s: %s", key, what);
    sT.problems++;
}

static void LogText(void)
{
    char buf[200];
    u32 n = 0, h = 5381, i;
    for (i = 0; i < 400 && gStringVar4[i] != EOS; i++)
        h = h * 33 + gStringVar4[i];
    if (h == sT.hash)
        return;
    sT.hash = h;
    for (i = 0; gStringVar4[i] != EOS && n + 1 < sizeof(buf); i++)
    {
        u8 c = gStringVar4[i];
        char o = '?';
        if (c == 0 || c == 0xFE || c == 0xFA || c == 0xFB) o = ' ';
        else if (c >= 0xBB && c <= 0xD4) o = 'A' + (c - 0xBB);
        else if (c >= 0xD5 && c <= 0xEE) o = 'a' + (c - 0xD5);
        else if (c >= 0xA1 && c <= 0xAA) o = '0' + (c - 0xA1);
        else if (c == 0xAB) o = '!';
        else if (c == 0xAD) o = '.';
        else if (c == 0xB8) o = ',';
        else if (c == 0xFC || c == 0xFD) { i++; continue; }
        buf[n++] = o;
    }
    buf[n] = 0;
    LOG("    \"%s\"", buf);
}

static const char *Tag(const char *key, u32 stage)
{
    static char tag[32];
    u32 n = 0;
    while (*key && n < 24)
        tag[n++] = *key++;
    tag[n++] = '_';
    tag[n++] = '0' + stage;
    tag[n] = 0;
    return tag;
}

// the script of the object at x, y; a runaway Pokemon has to be visible
static bool32 StartObject(const struct Side *q, u32 x, u32 y)
{
    u32 i, n = gMapHeader.events->objectEventCount;
    for (i = 0; i < n; i++)
    {
        const struct ObjectEventTemplate *t = &gSaveBlock1Ptr->objectEventTemplates[i];
        if (t->x == x && t->y == y)
        {
            u32 id = GetObjectEventIdByLocalIdAndMap(t->localId, gSaveBlock1Ptr->location.mapNum, gSaveBlock1Ptr->location.mapGroup);
            Expect(id < OBJECT_EVENTS_COUNT, q->key, "the object is not there");
            gSpecialVar_LastTalked = t->localId;
            gSelectedObjectEvent = id;
            ScriptContext_SetupScript(t->script);
            return TRUE;
        }
    }
    Expect(FALSE, q->key, "no object at this place");
    return FALSE;
}

static bool32 StageNeeded(const struct Side *q)
{
    return sT.stage != STAGE_OTHER || q->kind == KIND_LOST;
}

static void Place(const struct Side *q, u16 *map, u32 *x, u32 *y)
{
    bool32 other = sT.stage == STAGE_OTHER || (q->kind == KIND_PARCEL && sT.stage >= STAGE_THANKS);
    *map = other ? q->map2 : q->map;
    *x = other ? q->x2 : q->x;
    *y = other ? q->y2 : q->y;
}

static void Prepare(const struct Side *q)
{
    ZeroPlayerPartyMons();
    ScriptGiveMon(SPECIES_MEWTWO, 50, ITEM_NONE);
    if (sT.stage == STAGE_ASK)
    {
        FlagClear(q->done);
        if (q->kind == KIND_BRING && CheckBagHasItem(q->item, 1))
            RemoveBagItem(q->item, CountTotalItemQuantityInBag(q->item));
    }
    if (sT.stage == STAGE_THANKS)
    {
        if (q->kind == KIND_SHOW)
            ScriptGiveMon(q->species, 20, ITEM_NONE);
        if (q->kind == KIND_BRING)
            AddBagItem(q->item, q->count);
    }
    sT.before = CountTotalItemQuantityInBag(q->reward);
}

static void Check(const struct Side *q)
{
    u32 got = CountTotalItemQuantityInBag(q->reward) - sT.before;
    switch (sT.stage)
    {
    case STAGE_ASK:
        Expect(got == 0 && !FlagGet(q->done), q->key, "reward without doing anything");
        if (q->kind == KIND_PARCEL)
            Expect(FlagGet(q->step), q->key, "the parcel was not taken");
        break;
    case STAGE_OTHER:
        Expect(FlagGet(q->step), q->key, "the runaway was not found");
        break;
    case STAGE_THANKS:
        Expect(got == q->rewardCount, q->key, "wrong reward");
        Expect(FlagGet(q->done), q->key, "not done");
        if (q->kind == KIND_BRING)
            Expect(CountTotalItemQuantityInBag(q->item) == (q->item == q->reward ? q->rewardCount : 0), q->key, "the items were not handed over");
        break;
    case STAGE_AGAIN:
        Expect(got == 0, q->key, "a second reward");
        LOG("  finished: %s", q->key);
        break;
    }
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0, map;
    u32 x, y;
    const struct Side *q = &sSides[sT.quest];
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna side quest autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.t++;
    if (sT.frame > 2000000) { LOG("TIMEOUT mode %d quest %d", sT.mode, sT.quest); Exit(1); }

    switch (sT.mode)
    {
    case BOOT:
        if (gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        {
            if (++sT.quiet > 90)
            {
                u32 f;
                FlagSet(FLAG_SYS_POKEMON_GET);
                FlagSet(FLAG_SYS_POKEDEX_GET);
                FlagSet(FLAG_HALUNA_RECEIVED_STARTER);
                FlagSet(FLAG_HALUNA_EXP_SHARE);
                for (f = FLAG_VISITED_HALUNA_MUSCHELBUCHT; f <= FLAG_VISITED_HALUNA_STERNENATOLL; f++)
                    FlagSet(f);
                VarSet(VAR_HALUNA_STORY, 2);
                LOG("open side quests at the start: %d of %d quests", HalunaQuests_OpenCount(QUEST_SIDE), HalunaQuests_Total());
                sT.mode = WARP;
                sT.t = 0;
            }
            break;
        }
        sT.quiet = 0;
        if (sT.frame < 900)
            keys = (sT.frame % 20 < 4) ? START_BUTTON : 0;
        else if (sT.frame % 240 >= 120 && sT.frame % 240 < 124)
            keys = START_BUTTON;
        else
            keys = (sT.frame % 20 < 4) ? A_BUTTON : 0;
        break;

    case WARP:
        if (gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked())
            break;
        Place(q, &map, &x, &y);
        Prepare(q);
        SetWarpDestination(map >> 8, map & 0xFF, WARP_ID_NONE, x, y + 1);
        DoWarp();
        sT.mode = ARRIVE; sT.t = 0; sT.quiet = 0;
        break;

    case ARRIVE:
        if (sT.t < 60 || gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.t > 120 && sT.t % 16 < 4) ? B_BUTTON : 0;
            if (sT.t > 1500) { Expect(FALSE, q->key, "locked on arrival"); Exit(1); }
            break;
        }
        if (++sT.quiet < 20)
            break;
        Place(q, &map, &x, &y);
        LOG("  %s stage %d", q->key, sT.stage);
        sT.hash = 0; sT.shot = 0;
        sT.mode = StartObject(q, x, y) ? TALK : NEXT;
        sT.t = 0; sT.quiet = 0;
        break;

    case TALK:
        LogText();
        if (sT.t == 70 && sT.stage != STAGE_AGAIN)
            ScreenDump(Tag(q->key, sT.stage));
        if (ScriptContext_IsEnabled() || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.t > 75 && sT.t % 16 < 4) ? A_BUTTON : 0;
            if (sT.t > 6000) { Expect(FALSE, q->key, "the talk does not end"); Exit(1); }
            break;
        }
        if (++sT.quiet < 10)
            break;
        Check(q);
        sT.mode = NEXT;
        break;

    case NEXT:
        do
            sT.stage++;
        while (sT.stage < STAGE_COUNT && !StageNeeded(q));
        if (sT.stage == STAGE_COUNT)
        {
            sT.stage = 0;
            sT.quest++;
        }
        sT.mode = sT.quest == ARRAY_COUNT(sSides) ? PAD : WARP;
        sT.t = 0;
        break;

    case PAD:
        if (sT.t == 1)
        {
            u32 i;
            LOG("open side quests at the end: %d", HalunaQuests_OpenCount(QUEST_SIDE));
            for (i = 4; i < ARRAY_COUNT(sSides); i++)
                FlagClear(sSides[i].done);   // the log shows open and finished ones
        }
        if (sT.t == 30)
        {
            const u8 *wide = HalunaPad_FindTooWideText();
            Expect(wide == NULL, "quest log", "a text is too wide");
            if (wide != NULL) { StringCopy(gStringVar4, wide); LogText(); }
            LockPlayerFieldControls();
            CreateTask(Task_OpenIslandPadQuests, 8);
        }
        if (sT.t == 260) keys = DPAD_RIGHT;          // the side quests
        if (sT.t > 300 && sT.t < 300 + 60 * 24)
        {
            keys = (sT.t % 60 == 0) ? DPAD_DOWN : 0;
            if (sT.t % 60 == 50 && (sT.t / 60) % 4 == 1) ScreenDump(Tag("zlog", sT.t / 240));
        }
        if (sT.t == 300 + 60 * 24)
            sT.mode = DONE;
        break;

    case DONE:
        LOG("FINAL: %d quests, %d problems", ARRAY_COUNT(sSides), sT.problems);
        LOG("DONE");
        Exit(sT.problems != 0);
        break;
    }
    return keys;
}
