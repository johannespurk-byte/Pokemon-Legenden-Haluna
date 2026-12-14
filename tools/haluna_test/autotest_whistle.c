// Pokemon Legenden Haluna - headless autopilot for whistling in the tall grass (src/haluna_whistle.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot whistle:
// R calls a shy Pokemon, it comes closer, sneaking starts the battle (rare species, three perfect IVs, hidden
// ability), running scares it; it takes some steps until the next one.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_main.h"
#include "battle_setup.h"
#include "field_screen_effect.h"
#include "string_util.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "item.h"
#include "overworld.h"
#include "pokemon.h"
#include "pokedex.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "constants/battle.h"
#include "constants/characters.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "constants/event_objects.h"
#include "wild_encounter.h"
#include "wild_encounter_ow.h"
#include "haluna_ambience.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)
#include "item_menu.h"
#include "sprite.h"
#include "palette.h"
#include "constants/event_object_movement.h"

enum { MODE_BOOT, MODE_SETUP, MODE_CALL, MODE_COME, MODE_FIGHT, MODE_SOON, MODE_CALL2, MODE_RUN, MODE_REPEL, MODE_MANY, MODE_TOWN, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastTextHash, lastBattleHash, tries, came, kinds, lastDist;
    u16 seen[16];
    u8 mode, opened, problems, fled, checked, sawText;
} sT = {0};

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }
static bool32 Locked(void) { return ArePlayerFieldControlsLocked(); }
static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }
static bool32 OnMap(u16 map) { return gSaveBlock1Ptr->location.mapGroup == (map >> 8) && gSaveBlock1Ptr->location.mapNum == (map & 0xFF); }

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
        else if (c == 0xAC) o = '?';
        else if (c == 0xAD) o = '.';
        else if (c == 0xAE) o = '-';
        else if (c == 0xB8) o = ',';
        else if (c == 0xFE || c == 0xFA || c == 0xFB) o = ' ';
        else if (c == 0xFC || c == 0xFD) { s++; continue; }
        out[n++] = o;
    }
    out[n] = 0;
}

static u32 Hash(const u8 *s)
{
    u32 h = 5381;
    for (u32 i = 0; i < 400 && s[i] != EOS; i++)
        h = h * 33 + s[i];
    return h;
}

static void LogText(void)
{
    char buf[220];
    const u8 *src = InBattle() ? gDisplayedStringBattle : gStringVar4;
    u32 h = Hash(src);
    if (InBattle() ? h == sT.lastBattleHash : h == sT.lastTextHash)
        return;
    if (InBattle()) sT.lastBattleHash = h; else sT.lastTextHash = h;
    Decode(src, buf, sizeof(buf));
    if (buf[0])
        LOG("    %s \"%s\"", InBattle() ? "battle:" : "text:", buf);
}

static void Expect(bool32 ok, const char *what)
{
    if (ok)
        LOG("  OK: %s", what);
    else
    {
        LOG("  PROBLEM: %s", what);
        sT.problems++;
    }
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}


static struct ObjectEvent *Shy(void)
{
    u32 i;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
    {
        struct ObjectEvent *o = &gObjectEvents[i];
        if (IsOverworldWildEncounter(o, OWE_GENERATED) && (o->movementType == MOVEMENT_TYPE_APPROACH_PLAYER_OWE || o->movementType == MOVEMENT_TYPE_FLEE_PLAYER_OWE) && (o->warpArrowSpriteId & 0x7F) == ROAMER_COUNT + 2)
            return o;
    }
    return NULL;
}

static void Alone(void)   // only the shy one stays, so that no other Pokemon gets in the way
{
    u32 i;
    for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
        if (IsOverworldWildEncounter(&gObjectEvents[i], OWE_GENERATED) && &gObjectEvents[i] != Shy())
            RemoveObjectEvent(&gObjectEvents[i]);
}

static bool32 IsRare(u16 species)
{
    u32 i, j, header = GetCurrentMapWildMonHeaderId();
    const struct WildPokemon *m = gWildMonHeaders[header].encounterTypes[GetTimeOfDayForEncounters(header, WILD_AREA_LAND)].landMonsInfo->wildPokemon;
    for (i = 6; i < 12; i++)
        if (m[i].species == species)
        {
            for (j = 0; j < 6 && m[j].species != species; j++) ;
            return j == 6;
        }
    return FALSE;
}

static void Go(u32 mode) { sT.mode = mode; sT.modeFrames = 0; sT.sawText = FALSE; sT.checked = FALSE; LOG("PHASE %d", mode); }
static void Ready(void) { SetGameStat(GAME_STAT_STEPS, GetGameStat(GAME_STAT_STEPS) + 500); }

static u16 Towards(s32 dx, s32 dy)
{
    if (abs(dx) > abs(dy)) return dx > 0 ? DPAD_RIGHT : DPAD_LEFT;
    return dy > 0 ? DPAD_DOWN : DPAD_UP;
}

static void Back(void)
{
    SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 14, 20);
    DoWarp();
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    struct ObjectEvent *shy;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna whistle autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 200000 || (sT.mode > MODE_SETUP && sT.modeFrames > 12000)) { LOG("TIMEOUT mode %d", sT.mode); ScreenDump("timeout"); Exit(1); }
    if (sT.mode > MODE_SETUP) LogText();

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (gMain.callback2 == CB2_Overworld && !Locked())
        {
            if (++sT.quiet > 90) { sT.mode = MODE_SETUP; sT.modeFrames = 0; }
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

    case MODE_SETUP:
    {
        u32 f;
        for (f = FLAG_BADGE01_GET; f <= FLAG_BADGE08_GET; f++) FlagSet(f);
        FlagSet(FLAG_SYS_POKEMON_GET);
        for (f = TRAINER_FLAGS_START; f < TRAINER_FLAGS_START + TRAINERS_COUNT; f++) FlagSet(f);   // nobody interrupts
        FlagSet(FLAG_SYS_B_DASH);
        FlagSet(FLAG_HALUNA_RECEIVED_STARTER);
        FlagSet(FLAG_HALUNA_FOLLOWER_HINT);
        FlagSet(FLAG_HALUNA_FOLLOWER_IN_BALL);
        FlagSet(FLAG_RECEIVED_HM_ROCK_SMASH); FlagSet(FLAG_RECEIVED_HM_SURF); FlagSet(FLAG_RECEIVED_HM_FLY); FlagSet(FLAG_RECEIVED_HM_STRENGTH);
        VarSet(VAR_HALUNA_STORY, 2);
        VarSet(VAR_HALUNA_DEX_REWARDS, 12);
        AddBagItem(ITEM_ISLAND_PAD, 1);
        gSaveBlock1Ptr->registeredItem = ITEM_ISLAND_PAD;
        ZeroPlayerPartyMons();
        ScriptGiveMon(SPECIES_MEWTWO, 60, ITEM_NONE);
        Back();
        Go(MODE_CALL);
        break;
    }

    case MODE_CALL:   // R, without stopping the player
        if (sT.modeFrames == 640) ScreenDump("hint");
        if (sT.modeFrames > 500 && sT.modeFrames < 560) keys = DPAD_UP | B_BUTTON;
        if (sT.modeFrames < 800) break;
        if (sT.modeFrames < 804) { keys = R_BUTTON; break; }
        if (sT.modeFrames == 830) { ScreenDump("a_whistle"); Expect(!Locked(), "the player can walk on"); }
        shy = Shy();
        if (shy != NULL)
        {
            LOG("  it came after %d frames: species %d at distance %d,%d", sT.modeFrames - 800, OW_SPECIES(shy), shy->currentCoords.x - MAP_OFFSET - PX(), shy->currentCoords.y - MAP_OFFSET - PY());
            Expect(IsRare(OW_SPECIES(shy)), "a rare species of Route 1");
            Go(MODE_COME);
        }
        break;

    case MODE_COME:   // stand still: it comes closer by itself; then sneak up to it
    {
        s32 dx, dy, d;
        if (InBattle()) { Go(MODE_FIGHT); break; }
        if (Locked()) break;
        Alone();
        shy = Shy();
        if (shy == NULL) { Expect(FALSE, "it stays until the battle"); Go(MODE_SOON); break; }
        dx = shy->currentCoords.x - MAP_OFFSET - PX(); dy = shy->currentCoords.y - MAP_OFFSET - PY(); d = abs(dx) + abs(dy);
        if (d != sT.lastDist) { LOG("    distance %d", d); sT.lastDist = d; }
        if (sT.modeFrames == 30) ScreenDump("c_notice");
        if (sT.modeFrames == 400) { ScreenDump("d_close"); Expect(d <= 3, "it comes closer by itself"); }
        if (sT.modeFrames > 400) keys = B_BUTTON | Towards(dx, dy);
        if (sT.modeFrames > 400 && (sT.modeFrames / 200) % 4 == 3) keys = B_BUTTON | Towards(dy, dx);
        break;
    }

    case MODE_FIGHT:
        if (InBattle())
        {
            struct Pokemon *mon = &gParties[B_TRAINER_OPPONENT_A][0];
            if (!sT.checked && gBattleMons[1].maxHP != 0)
            {
                u32 i, n = 0, sp = GetMonData(mon, MON_DATA_SPECIES);
                sT.checked = TRUE;
                for (i = 0; i < NUM_STATS; i++) n += GetMonData(mon, MON_DATA_HP_IV + i) == 31;
                LOG("  battle: species %d level %d, %d perfect IVs, ability slot %d (hidden ability %d)", sp, GetMonData(mon, MON_DATA_LEVEL), n, GetMonData(mon, MON_DATA_ABILITY_NUM), gSpeciesInfo[sp].abilities[2]);
                Expect(n >= 3, "three perfect IVs");
                Expect(gSpeciesInfo[sp].abilities[2] == 0 || GetMonData(mon, MON_DATA_ABILITY_NUM) == 2, "hidden ability");
                Expect(gBattleMons[1].maxHP == GetMonData(mon, MON_DATA_MAX_HP) && gBattleMons[1].ability == GetMonAbility(mon), "the battle uses them");
            }
            if (sT.modeFrames == 400) ScreenDump("e_battle");
            if (gBattleMons[1].hp > 1) gBattleMons[1].hp = 1;
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            break;
        }
        if (gMain.callback2 == CB2_Overworld && !Locked() && ++sT.quiet > 400) { sT.quiet = 0; Expect(sT.checked, "a battle was played"); Back(); Go(MODE_SOON); }
        break;

    case MODE_SOON:   // too early
        if (sT.modeFrames < 200) break;
        if (sT.modeFrames < 204) keys = R_BUTTON;
        if (sT.modeFrames == 400) { Expect(!Locked() && Shy() == NULL, "too early: they do not listen yet"); Ready(); Go(MODE_CALL2); }
        break;

    case MODE_CALL2:   // whistle while walking
        if (sT.modeFrames < 5) keys = R_BUTTON;
        keys |= B_BUTTON | ((sT.modeFrames / 64) & 1 ? DPAD_LEFT : DPAD_RIGHT);
        if (Shy() != NULL || sT.modeFrames > 600) { Expect(Shy() != NULL, "one comes again after some steps"); Go(MODE_RUN); }
        break;

    case MODE_RUN:
    {
        s32 dx, dy;
        if (InBattle()) { if (!sT.fled) { LOG("  caught up before it fled"); } keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0; if (gBattleMons[1].hp > 1) gBattleMons[1].hp = 1; break; }
        if (gMain.callback2 != CB2_Overworld || Locked()) break;
        shy = Shy();
        if (shy != NULL && shy->movementType == MOVEMENT_TYPE_FLEE_PLAYER_OWE && !sT.fled) { sT.fled = TRUE; sT.modeFrames = 2000; LOG("  it flees"); ScreenDump("g_flee"); }
        if (shy == NULL || sT.modeFrames > 2600)
        {
            Expect(sT.fled, "running scares it");
            DespawnAllOverworldWildEncounters(OWE_GENERATED, 0);
            VarSet(VAR_REPEL_STEP_COUNT, 100); Ready();
            Back(); Go(MODE_REPEL);
            break;
        }
        if (sT.modeFrames < 60) break;
        dx = shy->currentCoords.x - MAP_OFFSET - PX(); dy = shy->currentCoords.y - MAP_OFFSET - PY();
        keys = sT.fled ? 0 : Towards(dx, dy);
        break;
    }

    case MODE_REPEL:
        if (sT.modeFrames < 200) break;
        if (sT.modeFrames < 204) keys = R_BUTTON;
        if (sT.modeFrames == 400) { Expect(Shy() == NULL, "with a repel nobody comes"); VarSet(VAR_REPEL_STEP_COUNT, 0); Go(MODE_MANY); }
        break;

    case MODE_MANY:   // which species come
        if (sT.modeFrames % 20 != 0) break;
        shy = Shy();
        if (shy != NULL)
        {
            u32 i, sp = OW_SPECIES(shy);
            sT.came++;
            if (!IsRare(sp)) { LOG("  species %d", sp); Expect(FALSE, "only rare species"); }
            for (i = 0; i < sT.kinds && sT.seen[i] != sp; i++) ;
            if (i == sT.kinds && i < ARRAY_COUNT(sT.seen)) sT.seen[sT.kinds++] = sp;
            RemoveObjectEvent(shy);
        }
        else if (sT.tries++ < 80) TrySpawnShyOWE();
        if (sT.tries >= 80)
        {
            LOG("  %d of %d came, %d different species", sT.came, sT.tries, sT.kinds);
            Expect(sT.came >= 78 && sT.kinds >= 5, "all rare species can come");
            sT.tries = sT.came = 0;
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR), MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_STRANDLABOR), WARP_ID_NONE, -1, -1);
            DoWarp(); Ready(); Go(MODE_TOWN);
        }
        break;

    case MODE_TOWN:
        if (sT.modeFrames < 300) break;
        if (sT.modeFrames < 304) keys = R_BUTTON;
        if (sT.modeFrames == 330) ScreenDump("k_inside");
        if (sT.modeFrames == 500)
        {
            Expect(!Locked() && Shy() == NULL, "indoors it is only a tune");
            LOG("%s: %d problems", sT.problems ? "FAIL" : "DONE", sT.problems); Exit(sT.problems != 0);
        }
        break;
    }
    return keys;
}
