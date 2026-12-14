// Pokemon Legenden Haluna - headless autopilot for the side quests (tools/haluna_quests/sidequests.py).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot sidequests:
// for every quest the pilot warps to the person, talks without having what is wanted (nothing may happen),
// then fulfils the wish (party Pokemon, items, runaway Pokemon, parcel), talks again and checks the reward,
// the flags and that a third talk gives nothing. It starts the scripts of the objects on the map, so a
// person that does not lead to the quest is found, too. At the end it opens the quest log.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_main.h"
#include "constants/moves.h"
#include "battle_setup.h"
#include "constants/opponents.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_screen_effect.h"
#include "fieldmap.h"
#include "haluna_pad.h"
#include "haluna_quests.h"
#include "item.h"
#include "money.h"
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
    u16 extra, extraCount, trainer, wild, level, bonus, won, money;   // the battle of the quest
};
#include "../tools/haluna_test/sidequests_table.h"

static void Battle(const struct Side *q);
enum { BOOT, WARP, ARRIVE, TALK, NEXT, PAD, DONE };
enum { STAGE_ASK, STAGE_OTHER, STAGE_THANKS, STAGE_AGAIN, STAGE_COUNT };
static EWRAM_DATA struct {
    u32 frame, t, quiet, hash;
    u16 before;
    u8 mode, quest, stage, opened, problems, shot, fought, best;
    u16 extraBefore;
    u32 money, paidFrames;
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
    {
        u16 i, move = MOVE_THOUSAND_ARROWS, stat = 999;   // hits every type, also flying ones and Levitate
        for (i = 0; i < MAX_MON_MOVES; i++)
            SetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_MOVE1 + i, &move);
        SetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_SPEED, &stat);
    }
    if (sT.stage == STAGE_ASK)
    {
        FlagClear(q->done);
        sT.fought = 0;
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
    if (q->trainer || q->wild)   // two more, so that one critical hit does not lose the battle
    {
        u16 i, j, move = MOVE_THOUSAND_ARROWS;
        ScriptGiveMon(SPECIES_SNORLAX, 50, ITEM_NONE);
        ScriptGiveMon(SPECIES_METAGROSS, 50, ITEM_NONE);
        for (j = 1; j < PARTY_SIZE && GetMonData(&gParties[B_TRAINER_PLAYER][j], MON_DATA_SPECIES); j++)
            for (i = 0; i < MAX_MON_MOVES; i++)
                SetMonData(&gParties[B_TRAINER_PLAYER][j], MON_DATA_MOVE1 + i, &move);
    }
    sT.before = CountTotalItemQuantityInBag(q->reward);
    sT.money = GetMoney(&gSaveBlock1Ptr->money);
    sT.paidFrames = 0;
    sT.extraBefore = CountTotalItemQuantityInBag(q->extra);
}

static void Check(const struct Side *q)
{
    u32 got = CountTotalItemQuantityInBag(q->reward) - sT.before;
    u32 paid = GetMoney(&gSaveBlock1Ptr->money) - sT.money;
    Expect(paid == (sT.stage == STAGE_THANKS ? q->money : 0), q->key, "wrong money");
    if (sT.stage == STAGE_THANKS) LOG("  money: %d", paid);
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
        if (q->extra)
            Expect(CountTotalItemQuantityInBag(q->extra) - sT.extraBefore == q->extraCount, q->key, "wrong extra reward");
        Expect(sT.fought == (q->trainer || q->wild), q->key, "battles");
        if (q->trainer)
            Expect(HasTrainerBeenFought(q->trainer), q->key, "trainer flag");
        Expect(!FlagGet(FLAG_HALUNA_TOTEM_BATTLE), q->key, "totem flag left set");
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

// in the battle: check the enemy's level once, then keep it short
static void Battle(const struct Side *q)
{
    u32 b;
    static EWRAM_DATA bool8 sIn = FALSE;
    if (!gMain.inBattle) { sIn = FALSE; return; }
    if (gBattleMons[1].species == SPECIES_NONE || gBattleMons[1].maxHP == 0)
        return;
    if (!sIn)
    {
        struct Pokemon *foe = &gParties[B_TRAINER_OPPONENT_A][0];
        u32 n = 0, level = GetMonData(foe, MON_DATA_LEVEL);
        sIn = TRUE;
        sT.fought++;
        while (n < PARTY_SIZE && GetMonData(&foe[n], MON_DATA_SPECIES)) n++;
        LOG("  battle: %d enemies, species %d level %d (party 50)", n, GetMonData(foe, MON_DATA_SPECIES), level);
        if (q->wild)
            Expect(GetMonData(foe, MON_DATA_SPECIES) == q->wild && level == max(q->level, 50 + q->bonus), q->key, "wrong wild Pokemon");
    }
    for (b = 0; b < gBattlersCount; b++)
    {
        if (b % 2 == 0)
        {   // sturdy; a fainted one stays fainted, or the battle gets stuck
            if (gBattleMons[b].hp != 0) gBattleMons[b].hp = gBattleMons[b].maxHP;
            gBattleMons[b].pp[0] = 10;
            gBattleMons[b].defense = gBattleMons[b].spDefense = gBattleMons[b].speed = gBattleMons[b].attack = 999;
        }
        else if (gBattleMons[b].hp > 1) gBattleMons[b].hp = 1;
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
                VarSet(VAR_HALUNA_DEX_REWARDS, 12);   // no parcel with its own money in between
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
        Battle(q);
        if (gMain.inBattle) sT.money = GetMoney(&gSaveBlock1Ptr->money);   // without the prize money
        if (!gMain.inBattle && sT.money != GetMoney(&gSaveBlock1Ptr->money) && ++sT.paidFrames == 25) ScreenDump(Tag(q->key, 9));
        if (sT.t == 12000 || sT.t == 12100) ScreenDump(Tag(q->key, sT.t == 12000 ? 6 : 7));   // a long talk: show why
        if (gMain.inBattle && !sT.shot && sT.t % 64 == 0 && gBattleMons[1].maxHP) { sT.shot = 1; ScreenDump(Tag(q->key, 8)); }
        if (sT.t == 70 && sT.stage != STAGE_AGAIN)
            ScreenDump(Tag(q->key, sT.stage));
        if (gMain.inBattle || gMain.callback2 != CB2_Overworld || ScriptContext_IsEnabled() || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.t > 75 && sT.t % 16 < 4 && (sT.paidFrames == 0 || sT.paidFrames > 25)) ? A_BUTTON : 0;
            if (gMain.inBattle && gMain.callback2 != BattleMainCB2 && gBattleMons[1].maxHP && keys)
            {   // party menu: B leaves it, after a fainted Pokemon the next one goes in
                static const u16 sMenu[] = {B_BUTTON, B_BUTTON, DPAD_RIGHT, A_BUTTON, A_BUTTON, DPAD_DOWN, A_BUTTON, A_BUTTON};
                keys = sMenu[(sT.t / 64) % ARRAY_COUNT(sMenu)];
                if (sT.t % 64 >= 16) keys = 0;
            }
            if (sT.t > 25000) { Expect(FALSE, q->key, "the talk does not end"); Exit(1); }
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
