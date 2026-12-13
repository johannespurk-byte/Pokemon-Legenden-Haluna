// Pokemon Legenden Haluna - headless autopilot: Z-Move, island power and Mega Evolution side by side.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot zpower.
// Every action checks what START offers for the move, then uses one of the gimmicks.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_z_move.h"
#include "battle_controllers.h"
#include "move.h"
#include "battle_setup.h"
#include "battle_terastal.h"
#include "item.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "sprite.h"
#include "constants/battle.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/species.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash;
    u8 mode, opened, round, act, cycling, seen, fails, over, waitMenu, dumps;
    u16 lastMove, next;
} sT = {0};

#define M (1 << GIMMICK_MEGA)
#define Z (1 << GIMMICK_Z_MOVE)
#define I (1 << GIMMICK_ISLAND)
struct Act { u8 battler, slot, use, offers; };
struct Round { const char *name; u16 species, item, move1, move2; bool8 dbl; u16 endSpecies; u8 endActive, used; struct Act acts[8]; };
static const struct Round sRounds[] =
{
    {"Z-Move, then island power", SPECIES_LAPRAS, ITEM_WATERIUM_Z, MOVE_SURF, MOVE_ICE_BEAM, FALSE, SPECIES_LAPRAS, GIMMICK_NONE, Z | I,
        {{0, 0, GIMMICK_Z_MOVE, Z | I}, {0, 1, GIMMICK_ISLAND, I}, {0, 0, 0, 0}}},
    {"island power, then Z-Move", SPECIES_LAPRAS, ITEM_WATERIUM_Z, MOVE_SURF, MOVE_ICE_BEAM, FALSE, SPECIES_LAPRAS, GIMMICK_NONE, Z | I,
        {{0, 0, GIMMICK_ISLAND, Z | I}, {0, 1, 0, 0}, {0, 0, GIMMICK_Z_MOVE, Z}, {0, 0, 0, 0}}},
    {"Mega, then island power", SPECIES_GYARADOS, ITEM_GYARADOSITE, MOVE_WATERFALL, MOVE_CRUNCH, FALSE, SPECIES_GYARADOS_MEGA, GIMMICK_MEGA, M | I,
        {{0, 0, GIMMICK_MEGA, M | I}, {0, 1, GIMMICK_ISLAND, I}, {0, 0, 0, 0}}},
    {"island power, then Mega", SPECIES_GYARADOS, ITEM_GYARADOSITE, MOVE_WATERFALL, MOVE_CRUNCH, FALSE, SPECIES_GYARADOS_MEGA, GIMMICK_MEGA, M | I,
        {{0, 0, GIMMICK_ISLAND, M | I}, {0, 1, GIMMICK_MEGA, M}, {0, 0, 0, 0}}},
    {"Mega, Z-Move and island power", SPECIES_RAYQUAZA, ITEM_DRAGONIUM_Z, MOVE_DRAGON_ASCENT, MOVE_DRAGON_CLAW, FALSE, SPECIES_RAYQUAZA_MEGA, GIMMICK_MEGA, M | Z | I,
        {{0, 1, GIMMICK_MEGA, M | Z | I}, {0, 1, GIMMICK_Z_MOVE, Z | I}, {0, 1, GIMMICK_ISLAND, I}, {0, 0, 0, 0}}},
    {"double battle: Z-Move and island power in one turn, then Mega", SPECIES_LAPRAS, ITEM_WATERIUM_Z, MOVE_WATER_PULSE, MOVE_ICE_BEAM, TRUE, SPECIES_LAPRAS, GIMMICK_NONE, M | Z | I,
        {{0, 0, GIMMICK_Z_MOVE, Z | I}, {2, 0, GIMMICK_ISLAND, M | I}, {0, 1, 0, 0}, {0, 0, 0, 0}, {2, 1, GIMMICK_MEGA, M}, {0, 1, 0, 0}}},
};
static const char *const sNames[GIMMICKS_COUNT] = {"none", "Mega", "Burst", "Z", "Dynamax", "Tera", "Island"};

static void Decode(const u8 *s, char *out, u32 max)
{
    u32 n = 0;
    for (; *s != EOS && n + 1 < max; s++)
    {
        u8 c = *s;
        char o = '?';
        if (c == 0) o = ' ';
        else if (c >= 0xBB && c <= 0xD4) o = 'A' + (c - 0xBB);
        else if (c >= 0xD5 && c <= 0xEE) o = 'a' + (c - 0xD5);
        else if (c >= 0xA1 && c <= 0xAA) o = '0' + (c - 0xA1);
        else if (c == 0xAB) o = '!';
        else if (c == 0xAD) o = '.';
        else if (c == 0xB8) o = ',';
        else if (c == 0xFE || c == 0xFA || c == 0xFB) o = ' ';
        else if (c == 0xFC || c == 0xFD) { s++; continue; }
        out[n++] = o;
    }
    out[n] = 0;
}

static void LogText(const u8 *src)
{
    char buf[200];
    u32 h = 5381, i;
    for (i = 0; i < 400 && src[i] != EOS; i++)
        h = h * 33 + src[i];
    if (h == sT.lastHash)
        return;
    sT.lastHash = h;
    Decode(src, buf, sizeof(buf));
    if (buf[0])
        LOG("    text: \"%s\"", buf);
}

static void UNUSED MakeTag(char *out, const char *prefix, u32 n)
{
    while (*prefix)
        *out++ = *prefix++;
    *out++ = '0' + (n / 10) % 10;
    *out++ = '0' + n % 10;
    *out = 0;
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }

static void SetMoves(struct Pokemon *mon, u16 move1, u16 move2)
{
    u16 moves[MAX_MON_MOVES] = {move1, move2, MOVE_NONE, MOVE_NONE};
    u8 pp = 30;
    u32 i;
    for (i = 0; i < MAX_MON_MOVES; i++)
    {
        SetMonData(mon, MON_DATA_MOVE1 + i, &moves[i]);
        SetMonData(mon, MON_DATA_PP1 + i, &pp);
    }
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna Z-Move / island power / Mega autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 150000) { LOG("TIMEOUT mode=%d round=%d", sT.mode, sT.round); Exit(1); }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
            sT.mode = MODE_SCENE; sT.modeFrames = 0; sT.quiet = 0;
            break;
        }
        if (sT.frame < 900)
            keys = (sT.frame % 20 < 4) ? START_BUTTON : 0;
        else if (sT.frame % 240 >= 120 && sT.frame % 240 < 124)
            keys = START_BUTTON;
        else
            keys = (sT.frame % 20 < 4) ? A_BUTTON : 0;
        break;

    case MODE_SCENE:   // wake-up scene
        if (ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            sT.mode = MODE_SETUP; sT.modeFrames = 0;
        }
        break;

    case MODE_SETUP:
    {
        const struct Round *r = &sRounds[sT.round];
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
        if (gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? B_BUTTON : 0;
            break;
        }
        if (++sT.quiet < 60)
            break;
        if (sT.round == ARRAY_COUNT(sRounds))
        {
            LOG("%s: %d problems", sT.fails ? "FAIL" : "DONE", sT.fails);
            Exit(sT.fails != 0);
        }
        FlagSet(FLAG_BADGE08_GET);
        ZeroPlayerPartyMons();
        FlagSet(FLAG_SYS_POKEMON_GET);
        if (sT.round == 0)
        {
            AddBagItem(ITEM_MEGA_RING, 1);
            AddBagItem(ITEM_Z_POWER_RING, 1);
        }
        ScriptGiveMon(r->species, 60, r->item);
        SetMoves(mon, r->move1, r->move2);
        if (r->dbl)
        {
            ScriptGiveMon(SPECIES_GYARADOS, 60, ITEM_GYARADOSITE);
            SetMoves(mon + 1, MOVE_WATERFALL, MOVE_CRUNCH);
            CreateScriptedDoubleWildMon(SPECIES_BLISSEY, 100, ITEM_NONE, SPECIES_BLISSEY, 100, ITEM_NONE);
            SetMoves(&gParties[B_TRAINER_OPPONENT_A][1], MOVE_SPLASH, MOVE_NONE);
            SetMoves(&gParties[B_TRAINER_OPPONENT_A][0], MOVE_SPLASH, MOVE_NONE);
            BattleSetup_StartScriptedDoubleWildBattle();
        }
        else
        {
            CreateScriptedWildMon(SPECIES_BLISSEY, 100, ITEM_NONE);
            SetMoves(&gParties[B_TRAINER_OPPONENT_A][0], MOVE_SPLASH, MOVE_NONE);
            BattleSetup_StartScriptedWildBattle();
        }
        LOG("== round %d: %s", sT.round, r->name);
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.act = sT.cycling = sT.seen = sT.over = 0; sT.lastMove = 0; sT.next = 0;
        break;
    }

    case MODE_BATTLE:
    {
        const struct Round *r = &sRounds[sT.round];
        const struct Act *a = &r->acts[sT.act];
        enum BattlerId b, menu = MAX_BATTLERS_COUNT;
        u32 i;
        if (!InBattle())
        {
            if (sT.modeFrames > 600)
            {
                if (!sT.over) { LOG("PROBLEM: battle ended early"); sT.fails++; }
                sT.round++; sT.mode = MODE_SETUP; sT.modeFrames = 0; sT.quiet = 0;
            }
            else
                keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
            break;
        }
        if (sT.modeFrames > 20000) { LOG("TIMEOUT in battle, act %d", sT.act); ScreenDump("stuck"); Exit(1); }
        LogText(gDisplayedStringBattle);
        if (sT.modeFrames < 300)
            gBattleStruct->halunaIslandGauge[B_SIDE_PLAYER] = 100;
        // foes that survive everything until the checks are done, then fall at once
        for (i = 1; i < gBattlersCount; i += 2)
            gBattleMons[i].defense = gBattleMons[i].spDefense = sT.over ? 10 : 9999;
        if (gCurrentMove != sT.lastMove)
        {
            sT.lastMove = gCurrentMove;
            if (IsZMove(gCurrentMove))
                LOG("  Z/island move %d (island %d), effects %d", gCurrentMove, gCurrentMove >= FIRST_ISLAND_MOVE, GetMoveAdditionalEffectCount(gCurrentMove));
        }
        for (b = 0; b < gBattlersCount; b += 2)
            if (gBattlerControllerFuncs[b] == HandleInputChooseMove && (gBattleControllerExecFlags & (1u << b)))
                menu = b;
        if (menu == MAX_BATTLERS_COUNT) { sT.waitMenu = 0; keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0; break; }
        if (++sT.waitMenu < 20)
            break;
        if (sT.waitMenu > 200) sT.waitMenu = 100;
        if (sT.over) { keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0; break; }
        if (sT.modeFrames < sT.next)
        {
            if (sT.modeFrames < sT.next - 26) keys = 0;
            break;
        }
        if (menu != a->battler) { LOG("PROBLEM: menu of battler %d, wanted %d (act %d)", menu, a->battler, sT.act); sT.fails++; Exit(1); }
        if (!sT.cycling && gMoveSelectionCursor[menu] != a->slot)
        {
            keys = a->slot ? DPAD_RIGHT : DPAD_LEFT;
            sT.next = sT.modeFrames + 30;
            break;
        }
        if (sT.cycling == 0)
        {
            LOG("  battler %d slot %d: button shows %s", menu, a->slot, sNames[gBattleStruct->gimmick.usableGimmick[menu]]);
            sT.seen = 0; sT.cycling = 1; keys = START_BUTTON; sT.next = sT.modeFrames + 45;
            break;
        }
        if (sT.cycling == 1)   // once around
        {
            if (gBattleStruct->gimmick.playerSelect)
            {
                sT.seen |= 1 << gBattleStruct->gimmick.usableGimmick[menu];
                LOG("    START -> %s", sNames[gBattleStruct->gimmick.usableGimmick[menu]]);
                if (sT.round == 4 && sT.act == 0)
                    ScreenDump(sNames[gBattleStruct->gimmick.usableGimmick[menu]]);
                keys = START_BUTTON; sT.next = sT.modeFrames + 45;
                break;
            }
            LOG("    START -> off");
            if (sT.round == 4 && sT.act == 0) ScreenDump("off");
            if (sT.seen != a->offers) { LOG("PROBLEM: offers %x, wanted %x", sT.seen, a->offers); sT.fails++; ScreenDump("offers"); }
            sT.cycling = 2;
        }
        if (sT.act > 0 && r->acts[sT.act].use == 0 && r->acts[sT.act + 1].use == 0 && r->acts[sT.act + 1].offers == 0
         && (r->dbl ? sT.act == 5 : TRUE) && !(sT.round == 1 && sT.act == 1))
        {
            u32 used = 0, hp = 1;
            for (i = 1; i < GIMMICKS_COUNT; i++)
                if (HasTrainerUsedGimmick(0, i)) used |= 1 << i;
            LOG("  end: species %d (want %d), active %s (want %s), used %x (want %x)", gBattleMons[0].species, r->endSpecies,
                sNames[GetActiveGimmick(0)], sNames[r->endActive], used, r->used);
            if (gBattleMons[0].species != r->endSpecies || GetActiveGimmick(0) != r->endActive || used != r->used)
            { LOG("PROBLEM: wrong end state"); sT.fails++; }
            ScreenDump("end");
            for (i = 1; i < gBattlersCount; i += 2)
            {
                gBattleMons[i].hp = 1;
                SetMonData(GetBattlerMon(i), MON_DATA_HP, &hp);
            }
            sT.over = TRUE;
            break;
        }
        if (a->use != 0 && !(gBattleStruct->gimmick.playerSelect && gBattleStruct->gimmick.usableGimmick[menu] == a->use))
        {
            keys = START_BUTTON; sT.next = sT.modeFrames + 45;
            if (++sT.dumps > 60) { LOG("PROBLEM: cannot select"); Exit(1); }
            break;
        }
        LOG("    use %s", sNames[a->use]);
        keys = A_BUTTON; sT.act++; sT.cycling = 0; sT.waitMenu = 0; sT.next = sT.modeFrames + 45;
        break;
    }
    }
    return keys;
}
