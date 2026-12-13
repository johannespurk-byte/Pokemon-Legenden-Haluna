// "evos" pilot: the ten new evolutions (mons7.py): evolution, scene, dex flags, battle pictures.
// Pokemon Legenden Haluna - headless autopilot for several items on SELECT (src/haluna_select.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot select.
#include "global.h"
#include "international_string_util.h"
#include "main.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "fieldmap.h"
#include "overworld.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "field_screen_effect.h"
#include "item.h"
#include "constants/items.h"
#include "constants/vars.h"
#include "string_util.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/species.h"
#include "constants/event_objects.h"
#include "gba/isagbprint.h"
#include "option_menu.h"
#include "text.h"
#include "field_player_avatar.h"
#include "haluna_pad.h"
#include "haluna_select.h"
#include "item_menu.h"
#include "haluna_quests.h"
#include "haluna_lang.h"
#include "strings.h"
#include "field_effect.h"
#include "constants/heal_locations.h"
#include "../tools/haluna_test/screendump.h"
#include "battle_setup.h"
#include "haluna_starters.h"
#include "constants/opponents.h"

#include "pokedex.h"
#include "evolution_scene.h"
#include "palette.h"
#include "random.h"
#include "wild_encounter.h"
#include "constants/pokedex.h"
#include "constants/event_object_movement.h"
#define TEST_X 5
#define TEST_Y 4
#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_SCENE, MODE_MENU, MODE_DEXNAV, MODE_VIAL, MODE_TEMPO, MODE_LEAGUE, MODE_ITEM, MODE_PAD, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash;
    u8 mode, opened, op;
    u32 lastCb;
    s16 x0;
} sT = {0};

static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }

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

static void LogText(void)
{
    char buf[200];
    u32 h = 5381, i;
    for (i = 0; i < 400 && gStringVar4[i] != EOS; i++)
        h = h * 33 + gStringVar4[i];
    if (h == sT.lastHash)
        return;
    sT.lastHash = h;
    Decode(gStringVar4, buf, sizeof(buf));
    if (buf[0])
        LOG("    text: \"%s\"", buf);
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void LogSlots(void)
{
    u16 *m = gSaveBlock1Ptr->moreRegisteredItems;
    LOG("slots: %d | %d %d %d %d %d %d %d", gSaveBlock1Ptr->registeredItem, m[0], m[1], m[2], m[3], m[4], m[5], m[6]);
}

static EWRAM_DATA u8 sN = 0;

static void Check(bool32 ok)
{
    if (!ok) { LOG("  ERROR"); sT.op++; }
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna evolution autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;   // this pilot plays in German (the other pilots in English)
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 60000) { LOG("TIMEOUT mode=%d", sT.mode); Exit(1); }

    if ((u32)gMain.callback2 != sT.lastCb)
    {
        sT.lastCb = (u32)gMain.callback2;
        if (sT.mode != MODE_BOOT)
            LOG("  callback2 -> 0x%08x", sT.lastCb);
    }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
            LOG("new game: bedroom at %d,%d facing %d after %d frames, woke_up=%d", PX(), PY(),
                Player()->facingDirection, sT.frame, FlagGet(FLAG_HALUNA_WOKE_UP));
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

    case MODE_SCENE:
        if (sT.modeFrames == 30) ScreenDump("bedroom_start");
        if (ArePlayerFieldControlsLocked())
        {
            LogText();
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            LOG("scene over: player at %d,%d facing %d, woke_up=%d", PX(), PY(), Player()->facingDirection,
                FlagGet(FLAG_HALUNA_WOKE_UP));
            ScreenDump("bedroom_after");
            ScriptGiveMon(SPECIES_PIKACHU, 5, ITEM_NONE);
            FlagSet(FLAG_SYS_POKEMON_GET);
            sT.mode = MODE_MENU; sT.modeFrames = 0; sT.op = 0;
        }
        break;

    case MODE_MENU:
    {
        static const struct { u16 base, evo; u16 item; u8 level; } sEvo[] = {
            {SPECIES_LAPRAS, SPECIES_LAPRARCHE, 0, 42}, {SPECIES_CHATOT, SPECIES_MAESTRARA, 0, 36},
            {SPECIES_CARNIVINE, SPECIES_VENUSCHLUND, ITEM_LEAF_STONE, 30}, {SPECIES_MARACTUS, SPECIES_KARNEVALERO, ITEM_FIRE_STONE, 30},
            {SPECIES_TURTONATOR, SPECIES_VULKATUNATOR, 0, 45}, {SPECIES_KOMALA, SPECIES_KOALOMPUS, 0, 40},
            {SPECIES_ORANGURU, SPECIES_TIKIUTAN, 0, 42}, {SPECIES_COMFEY, SPECIES_KURELANI, ITEM_SHINY_STONE, 30},
            {SPECIES_ALOMOMOLA, SPECIES_MAMORIFF, 0, 40}, {SPECIES_DHELMISE, SPECIES_MORUDALAS, 0, 44},
        };
        static const u16 sMega[][2] = {
            {SPECIES_KANGASKHAN, SPECIES_KANGASKHAN_MEGA}, {SPECIES_AERODACTYL, SPECIES_AERODACTYL_MEGA}, {SPECIES_AUDINO, SPECIES_AUDINO_MEGA},
            {SPECIES_HAWLUCHA, SPECIES_HAWLUCHA_MEGA}, {SPECIES_DRAMPA, SPECIES_DRAMPA_MEGA}, {SPECIES_FALINKS, SPECIES_FALINKS_MEGA},
        };
        u32 n = sN, f = sT.modeFrames, k;
        bool32 stop = TRUE;
        static const char *const sNames[] = {"laprarche", "maestrara", "venuschlund", "karnevalero", "vulkatunator", "koalompus", "tikiutan", "kurelani", "mamoriff", "morudalas"};
        if (f == 1 && n == 0)
        {
            sT.lastHash = 0;
            u8 *seen = gSaveBlock1Ptr->dexSeen, *caught = gSaveBlock1Ptr->dexCaught;
            u32 before = gSaveBlock1Ptr->trainerHillTimes[0], bad = 0;
            // the dex flags: each of the last slots on its own, nothing behind the arrays changes
            for (k = NATIONAL_DEX_KOKOLU; k <= NATIONAL_DEX_COUNT; k++)
            {
                u32 was = GetSetPokedexFlag(k, FLAG_GET_CAUGHT), next = k < NATIONAL_DEX_COUNT ? GetSetPokedexFlag(k + 1, FLAG_GET_CAUGHT) : 0;
                if (was) continue;
                GetSetPokedexFlag(k, FLAG_SET_CAUGHT);
                if (!GetSetPokedexFlag(k, FLAG_GET_CAUGHT) || GetSetPokedexFlag(k, FLAG_GET_SEEN)
                 || (k < NATIONAL_DEX_COUNT && GetSetPokedexFlag(k + 1, FLAG_GET_CAUGHT) != next))
                    bad++;
                *DexFlagByte(TRUE, (k - 1) / 8) &= ~(1 << ((k - 1) % 8));
            }
            LOG("dex flags: %d slots, %d bad, seen %x caught %x, behind them %s", NATIONAL_DEX_COUNT, bad, seen[0], caught[0],
                before == gSaveBlock1Ptr->trainerHillTimes[0] ? "untouched" : "CHANGED");
            Check(bad == 0 && before == gSaveBlock1Ptr->trainerHillTimes[0]);
            for (k = 0; k < ARRAY_COUNT(sMega); k++)
                Check(GetSpeciesEvolutions(sMega[k][0]) == NULL && IsSpeciesEnabled(sMega[k][1]));
            LOG("Pokemon with a Mega Evolution untouched: %d checked", k);
        }
        if (f == 60)
        {
            enum Species to, early = SPECIES_NONE;
            ZeroPlayerPartyMons();
            if (sEvo[n].item == 0)
            {
                CreateMon(&gParties[B_TRAINER_PLAYER][0], sEvo[n].base, sEvo[n].level - 1, 0x12345678, OTID_STRUCT_PLAYER_ID);
                early = GetEvolutionTargetSpecies(&gParties[B_TRAINER_PLAYER][0], EVO_MODE_NORMAL, ITEM_NONE, NULL, &stop, CHECK_EVO);
            }
            CreateMon(&gParties[B_TRAINER_PLAYER][0], sEvo[n].base, sEvo[n].level, 0x12345678, OTID_STRUCT_PLAYER_ID);
            GiveMonInitialMoveset(&gParties[B_TRAINER_PLAYER][0]);
                CalculateMonStats(&gParties[B_TRAINER_PLAYER][0]);
                { u32 hp = GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_MAX_HP); SetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_HP, &hp); }
            to = GetEvolutionTargetSpecies(&gParties[B_TRAINER_PLAYER][0], sEvo[n].item ? EVO_MODE_ITEM_USE : EVO_MODE_NORMAL, sEvo[n].item, NULL, &stop, CHECK_EVO);
            LOG("%d %s: evolves into %d (%d), one level early %d, haluna dex %d", n, sNames[n], to, sEvo[n].evo, early, SpeciesToHoennPokedexNum(sEvo[n].evo));
            Check(to == sEvo[n].evo && early == SPECIES_NONE && SpeciesToHoennPokedexNum(sEvo[n].evo) == SpeciesToHoennPokedexNum(sEvo[n].base) + 1);
            LockPlayerFieldControls();
            gCB2_AfterEvolution = CB2_ReturnToField;
            BeginEvolutionScene(&gParties[B_TRAINER_PLAYER][0], to, FALSE, 0);
        }
        if (f > 60 && sT.lastHash == 0)
        {   // evolution: confirm the texts, refuse new moves
            if (f > 400 && f % 24 < 2) keys = (f / 24) & 1 ? A_BUTTON : B_BUTTON;
            if (gMain.callback2 == CB2_Overworld && f > 300 && !gPaletteFade.active)
            {
                struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
                LOG("   after the scene: species %d, moves %d %d %d %d, caught %d", GetMonData(mon, MON_DATA_SPECIES), GetMonData(mon, MON_DATA_MOVE1),
                    GetMonData(mon, MON_DATA_MOVE2), GetMonData(mon, MON_DATA_MOVE3), GetMonData(mon, MON_DATA_MOVE4), GetSetPokedexFlag(SpeciesToNationalPokedexNum(sEvo[n].evo), FLAG_GET_CAUGHT));
                Check(GetMonData(mon, MON_DATA_SPECIES) == sEvo[n].evo && GetSetPokedexFlag(SpeciesToNationalPokedexNum(sEvo[n].evo), FLAG_GET_CAUGHT));
                sT.lastHash = f;
            }
        }
        if (sT.lastHash != 0)
        {
            u32 g = f - sT.lastHash;
            if (g == 60)
            {
                CreateMon(&gParties[B_TRAINER_PLAYER][0], sEvo[n].evo, 100, 0x12345678, OTID_STRUCT_PLAYER_ID);
                GiveMonInitialMoveset(&gParties[B_TRAINER_PLAYER][0]);
                CalculateMonStats(&gParties[B_TRAINER_PLAYER][0]);
                { u32 hp = GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_MAX_HP); SetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_HP, &hp); }
                { u16 ball = ITEM_SMOKE_BALL; SetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_HELD_ITEM, &ball); }   // to get away
                CreateWildMon(sEvo[n].evo, 5);
                BattleSetup_StartScriptedWildBattle();
            }
            if (g > 60 && g < 1000 && g % 40 < 2 && gMain.inBattle) keys = B_BUTTON;
            if (g == 1100) ScreenDump(sNames[n]);
            if (g == 1110) keys = DPAD_DOWN;
            if (g == 1120) keys = DPAD_RIGHT;
            if (g == 1130) keys = A_BUTTON;
            if (g > 1200 && g % 30 < 2 && gMain.callback2 != CB2_Overworld) keys = B_BUTTON;
            if (g > 1200 && gMain.callback2 == CB2_Overworld && !gPaletteFade.active)
            {
                UnlockPlayerFieldControls();
                sT.lastHash = 0;
                sT.modeFrames = 1;
                if (++sN == ARRAY_COUNT(sEvo)) { sT.mode = MODE_DONE; sT.modeFrames = 0; }
            }
        }
        if (f > 9000) { LOG("  ERROR: stuck at %s", sNames[n]); sT.op++; sT.mode = MODE_DONE; sT.modeFrames = 0; }
        break;
    }

    case MODE_DONE:
        LOG("DONE: player at %d,%d, %d errors", PX(), PY(), sT.op);
        Exit(sT.op != 0);
        break;
    }
    return keys;
}
