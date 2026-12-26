// Pokemon Legenden Haluna - headless autopilot for the dive spots, the waterfalls and the sky ride.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot depths: a list of
// small steps (sSteps) with real key presses: dives on Route 8 and comes up again, climbs the falls of
// Fallhoehe into the Quellgrotte, sails into the Sunken Temple, catches Rayquaza, flies with it from the
// ISLAND PAD and from the SELECT menu, walks through the whirl. Takes a picture of every place.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_main.h"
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
#include "task.h"
#include "constants/battle.h"
#include "constants/event_objects.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum
{
    WARPTO,   // map, x, y
    PRESS,    // keys: once, then wait a = frames
    WALK,     // keys held until the player stands on x, y (or the map changes)
    TALK,     // A until the field is free again and nothing runs (B with keys = B_BUTTON after the first press)
    ATMAP,    // map (x, y if x != 0): PROBLEM if the player is not there
    SURFING,  // a = expected
    PICTURE,
    FLAGON, FLAGGED, SETVAR,
    CATCH,    // battle: throw the ball
    OPENPAD, SELECTMENU,
    STANDING, // a warp tile / door: wait for the map
};
struct Step { u8 op; u16 map; s8 x, y; u16 keys, a; const char *tag; };

#define AT(m, xx, yy) .map = m, .x = xx, .y = yy
static const struct Step sSteps[] =
{
    // dive on Route 8 and come up again
    {WARPTO, AT(MAP_HALUNA_ROUTE_8, 5, 5)}, {SURFING, .a = TRUE}, {PICTURE, .tag = "r8_top"},
    {TALK, .keys = A_BUTTON}, {ATMAP, AT(MAP_HALUNA_UNTERWASSER_ROUTE_8, 5, 5)}, {PICTURE, .tag = "r8_down"},
    {WALK, .x = 5, .y = 10, .keys = DPAD_DOWN}, {TALK, .keys = B_BUTTON, .a = 1}, {ATMAP, AT(MAP_HALUNA_UNTERWASSER_ROUTE_8, 5, 10)},
    {WALK, .x = 5, .y = 6, .keys = DPAD_UP}, {TALK, .keys = B_BUTTON}, {ATMAP, AT(MAP_HALUNA_ROUTE_8, 5, 6)}, {SURFING, .a = TRUE},
    // the tablets glow only once Perla asked
    {WARPTO, AT(MAP_HALUNA_UNTERWASSER_KORALLENRIFF, 28, 4)}, {PICTURE, .tag = "reef"},
    {WARPTO, AT(MAP_HALUNA_UNTERWASSER_ROUTE_9, 10, 10)}, {PICTURE, .tag = "r9_down"},
    // the falls of Fallhoehe, then the door on top
    {WARPTO, AT(MAP_HALUNA_FALLHOEHE, 28, 9)}, {SURFING, .a = TRUE}, {PICTURE, .tag = "falls"},
    {WALK, .x = 28, .y = 8, .keys = DPAD_UP}, {TALK, .keys = A_BUTTON}, {ATMAP, AT(MAP_HALUNA_FALLHOEHE, 28, 4)},
    {WALK, .x = 28, .y = 2, .keys = DPAD_UP}, {WALK, .x = 30, .y = 2, .keys = DPAD_RIGHT}, {SURFING, .a = FALSE},
    {PICTURE, .tag = "ledge"}, {WALK, .x = 31, .y = 2, .keys = DPAD_RIGHT}, {PRESS, .keys = DPAD_UP, .a = 240},
    {ATMAP, AT(MAP_HALUNA_QUELLGROTTE, 0, 0)}, {PICTURE, .tag = "grotto"},
    {WARPTO, AT(MAP_HALUNA_QUELLGROTTE, 15, 17)}, {WALK, .x = 15, .y = 15, .keys = DPAD_UP}, {TALK, .keys = A_BUTTON},
    {ATMAP, AT(MAP_HALUNA_QUELLGROTTE, 15, 11)}, {PICTURE, .tag = "grotto_top"},
    {WARPTO, AT(MAP_HALUNA_URZEITWALD, 23, 37)}, {WALK, .x = 23, .y = 36, .keys = DPAD_UP}, {TALK, .keys = A_BUTTON},
    {ATMAP, AT(MAP_HALUNA_URZEITWALD, 23, 32)}, {PICTURE, .tag = "forest_falls"},
    {WARPTO, AT(MAP_HALUNA_MONDGROTTE, 24, 8)}, {WALK, .x = 24, .y = 7, .keys = DPAD_UP}, {TALK, .keys = A_BUTTON},
    {ATMAP, AT(MAP_HALUNA_MONDGROTTE, 24, 3)}, {PICTURE, .tag = "moon_falls"},
    // the gate: closed, then open
    {SETVAR, .map = VAR_HALUNA_DEPTH, .a = 1},
    {WARPTO, AT(MAP_HALUNA_UNTERWASSER_ROUTE_12, 17, 6)}, {PICTURE, .tag = "gate_shut"}, {PRESS, .keys = DPAD_UP, .a = 40}, {TALK, .keys = A_BUTTON},
    {PRESS, .keys = DPAD_UP, .a = 120}, {ATMAP, AT(MAP_HALUNA_UNTERWASSER_ROUTE_12, 17, 6)},
    {SETVAR, .map = VAR_HALUNA_DEPTH, .a = 2},
    {WARPTO, AT(MAP_HALUNA_UNTERWASSER_ROUTE_12, 17, 6)}, {PICTURE, .tag = "gate_open"},
    {WALK, .x = 17, .y = 5, .keys = DPAD_UP}, {PRESS, .keys = DPAD_UP, .a = 240},
    {ATMAP, AT(MAP_HALUNA_UNTERWASSER_TEMPEL, 0, 0)}, {PICTURE, .tag = "shaft"},
    {WALK, .x = 13, .y = 24, .keys = DPAD_UP}, {TALK, .keys = B_BUTTON}, {ATMAP, AT(MAP_HALUNA_TIEFENTEMPEL, 13, 24)},
    {SURFING, .a = TRUE}, {PICTURE, .tag = "temple_pool"},
    {WARPTO, AT(MAP_HALUNA_TIEFENTEMPEL, 13, 11)}, {PICTURE, .tag = "temple"},
    // Rayquaza is caught: the ride
    {SETVAR, .map = VAR_HALUNA_LEGEND, .a = 2},
    {WARPTO, AT(MAP_HALUNA_HIMMELSPFAD, 16, 2)}, {PICTURE, .tag = "rayquaza"}, {PRESS, .keys = DPAD_UP, .a = 30},
    {CATCH}, {FLAGGED, .map = FLAG_HALUNA_RIDE_RAYQUAZA, .a = TRUE},
    {WARPTO, AT(MAP_HALUNA_HIMMELSPFAD, 16, 3)}, {PICTURE, .tag = "path_after"},
    // Hariyama (Strength) uses the same picture effect as Rayquaza
    {OPENPAD}, {PRESS, .keys = DPAD_RIGHT, .a = 20}, {PRESS, .keys = DPAD_RIGHT, .a = 20}, {PRESS, .keys = DPAD_RIGHT, .a = 20},
    {PICTURE, .tag = "pad_strength"}, {PRESS, .keys = A_BUTTON, .a = 100}, {TALK, .keys = B_BUTTON}, {FLAGGED, .map = FLAG_SYS_USE_STRENGTH, .a = TRUE},
    // (the pad remembers the last app: from Hariyama to the right, down to Rotom, one to the left)
    {OPENPAD}, {PICTURE, .tag = "pad"}, {PRESS, .keys = DPAD_RIGHT, .a = 20}, {PRESS, .keys = DPAD_DOWN, .a = 20}, {PRESS, .keys = DPAD_LEFT, .a = 20},
    {PICTURE, .tag = "pad_ray"},
    {PRESS, .keys = A_BUTTON, .a = 200}, {PICTURE, .tag = "ride"}, {STANDING, .a = 700},
    {ATMAP, AT(MAP_HALUNA_WOLKENINSELN, 23, 39)}, {PICTURE, .tag = "sky_landing"},
    {WARPTO, AT(MAP_HALUNA_WOLKENINSELN, 23, 30)}, {PICTURE, .tag = "sky_bridge"},
    {WARPTO, AT(MAP_HALUNA_WOLKENINSELN, 23, 22)}, {PICTURE, .tag = "sky_middle"},
    {WARPTO, AT(MAP_HALUNA_WOLKENINSELN, 6, 23)}, {PICTURE, .tag = "sky_west"},
    {WARPTO, AT(MAP_HALUNA_WOLKENINSELN, 23, 7)}, {PICTURE, .tag = "sky_aeria"},
    {SETVAR, .map = VAR_HALUNA_SKY, .a = 1},
    {WARPTO, AT(MAP_HALUNA_WOLKENINSELN, 23, 7)}, {WALK, .x = 23, .y = 6, .keys = DPAD_UP}, {PRESS, .keys = DPAD_UP, .a = 360},
    {ATMAP, AT(MAP_HALUNA_HIMMELSTHRON, 13, 26)}, {PICTURE, .tag = "throne_gate"},
    {WARPTO, AT(MAP_HALUNA_HIMMELSTHRON, 13, 9)}, {PICTURE, .tag = "throne"},
    // back down with SELECT; inside a cave and on the water Rayquaza stays away
    {SELECTMENU}, {PICTURE, .tag = "select"}, {STANDING, .a = 700}, {ATMAP, AT(MAP_HALUNA_HIMMELSPFAD, 16, 3)}, {PICTURE, .tag = "down"},
    {WARPTO, AT(MAP_HALUNA_QUELLGROTTE, 15, 24)}, {OPENPAD}, {PRESS, .keys = A_BUTTON, .a = 60}, {PICTURE, .tag = "pad_cave"},
    {PRESS, .keys = B_BUTTON, .a = 200}, {ATMAP, AT(MAP_HALUNA_QUELLGROTTE, 15, 24)},
};

static EWRAM_DATA struct
{
    u32 frame, t, quiet;
    u16 step;
    u8 opened, ready, problems, sawBattle, pressed;
} sT = {0};

static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s32 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s32 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }
static u16 Map(void) { return gSaveBlock1Ptr->location.mapGroup << 8 | gSaveBlock1Ptr->location.mapNum; }
static bool32 Free(void) { return gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked() && !ScriptContext_IsEnabled(); }

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Problem(const char *what)
{
    LOG("  PROBLEM step %d: %s (map %d.%d at %d,%d)", sT.step, what, Map() >> 8, Map() & 0xFF, PX(), PY());
    sT.problems++;
}

static void Setup(void)
{
    static const u16 sFlags[] = {
        FLAG_SYS_POKEMON_GET, FLAG_SYS_POKEDEX_GET, FLAG_HALUNA_RECEIVED_STARTER, FLAG_SYS_GAME_CLEAR, FLAG_IS_CHAMPION,
        FLAG_BADGE01_GET, FLAG_BADGE02_GET, FLAG_BADGE03_GET, FLAG_BADGE04_GET, FLAG_BADGE05_GET, FLAG_BADGE06_GET,
        FLAG_BADGE07_GET, FLAG_BADGE08_GET, FLAG_RECEIVED_HM_ROCK_SMASH, FLAG_RECEIVED_HM_SURF, FLAG_RECEIVED_HM_FLY,
        FLAG_RECEIVED_HM_STRENGTH, FLAG_RECEIVED_HM_WATERFALL, FLAG_RECEIVED_HM_DIVE,
    };
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sFlags); i++)
        FlagSet(sFlags[i]);
    for (i = 1; i < TRAINERS_COUNT; i++)
        FlagSet(TRAINER_FLAGS_START + i);           // nobody stops the player on the way
    VarSet(VAR_HALUNA_STORY, 4);
    VarSet(VAR_HALUNA_DEX_REWARDS, 12);
    ZeroPlayerPartyMons();
    ScriptGiveMon(SPECIES_MEWTWO, 100, ITEM_NONE);
    AddBagItem(ITEM_ISLAND_PAD, 1);
    for (i = ITEM_POKE_BALL; i <= ITEM_CHERISH_BALL; i++)
        RemoveBagItem(i, CountTotalItemQuantityInBag(i));
    AddBagItem(ITEM_MASTER_BALL, 5);
}

static void Done(void) { sT.step++; sT.t = 0; sT.quiet = 0; sT.sawBattle = 0; sT.pressed = 0; }

u16 HalunaAutotest_Keys(u16 real)
{
    const struct Step *s = &sSteps[sT.step];
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna depths autotest"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.t++;
    if (!sT.ready)
    {
        if (gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        {
            if (++sT.quiet > 90) { Setup(); sT.ready = TRUE; sT.t = 0; sT.quiet = 0; }
            return 0;
        }
        sT.quiet = 0;
        if (sT.frame < 900) return sT.frame % 20 < 4 ? START_BUTTON : 0;
        if (sT.frame % 240 >= 120 && sT.frame % 240 < 124) return START_BUTTON;
        return sT.frame % 20 < 4 ? A_BUTTON : 0;
    }
    if (sT.step == ARRAY_COUNT(sSteps))
    {
        LOG("FINAL: %d steps, %d problems", sT.step, sT.problems);
        LOG("DONE");
        Exit(sT.problems != 0);
    }
    if (sT.t > 9000) { Problem("step does not end"); ScreenDump("stuck"); Exit(1); }

    switch (s->op)
    {
    case WARPTO:
        if (sT.t == 1)
        {
            if (!Free()) { sT.t = 0; break; }
            LOG("STEP %d warp %d.%d %d,%d", sT.step, s->map >> 8, s->map & 0xFF, s->x, s->y);
            HealPlayerParty();
            SetWarpDestination(s->map >> 8, s->map & 0xFF, WARP_ID_NONE, s->x, s->y);
            DoWarp();
        }
        if (sT.t < 60 || !Free()) { sT.quiet = 0; keys = (sT.t > 600 && sT.t % 16 < 4) ? B_BUTTON : 0; break; }
        if (++sT.quiet < 40) break;
        if (Map() != s->map || PX() != s->x || PY() != s->y) Problem("warp went wrong");
        Done();
        break;
    case PRESS:
        keys = sT.t < 5 ? s->keys : 0;
        if (sT.t < 24 && (s->keys & DPAD_ANY) && gMain.callback2 == CB2_Overworld) keys = s->keys;
        if (sT.t > s->a) Done();
        break;
    case WALK:
        if (gMain.inBattle) { Problem("a battle on the way"); Exit(1); }
        if (PX() == s->x && PY() == s->y) { if (++sT.quiet > 24) Done(); break; }
        keys = s->keys;
        if (sT.t > 400) { Problem("does not get there"); Done(); }
        break;
    case TALK:
        if (!Free()) { sT.pressed = TRUE; sT.quiet = 0; keys = sT.t % 16 < 4 ? A_BUTTON : 0; break; }
        if (!sT.pressed) { keys = sT.t % 30 >= 10 && sT.t % 30 < 14 ? s->keys : 0; if (sT.t > 200) { if (!s->a) Problem("no reaction"); Done(); } break; }
        if (++sT.quiet > 60) { if (s->a) Problem("should not react"); Done(); }
        break;
    case ATMAP:
        if (Map() != s->map || (s->x && (PX() != s->x || PY() != s->y))) { Problem("wrong place"); LOG("  expected %d.%d %d,%d", s->map >> 8, s->map & 0xFF, s->x, s->y); }
        Done();
        break;
    case SURFING:
        if (!!TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING) != s->a) Problem("surfing state");
        Done();
        break;
    case PICTURE:
        if (sT.t == 2) ScreenDump(s->tag);
        if (sT.t > 4) Done();
        break;
    case SETVAR: VarSet(s->map, s->a); Done(); break;
    case FLAGON: FlagSet(s->map); Done(); break;
    case FLAGGED: if (FlagGet(s->map) != s->a) Problem("flag"); Done(); break;
    case CATCH:
        if (gMain.inBattle)
        {
            sT.sawBattle = TRUE; sT.quiet = 0;
            if (gBattleMons[0].hp) gBattleMons[0].hp = gBattleMons[0].maxHP;
            if (sT.t % 90 < 4) keys = R_BUTTON;           // throws the last used ball
            else if (sT.t % 90 > 40 && sT.t % 90 < 44) keys = B_BUTTON;
            if (sT.t == 1500) ScreenDump("catch");
        }
        else if (!Free()) { sT.quiet = 0; keys = sT.t % 16 < 4 ? (sT.sawBattle && gMain.callback2 != CB2_Overworld ? B_BUTTON : A_BUTTON) : 0; if (sT.sawBattle && sT.t % 200 == 0) ScreenDump("caught"); }
        else if (!sT.sawBattle) keys = sT.t % 30 < 4 ? A_BUTTON : 0;
        else if (++sT.quiet > 60) Done();
        break;
    case OPENPAD:
        if (sT.t == 1) { LockPlayerFieldControls(); CreateTask(Task_OpenIslandPadFromField, 8); }
        if (sT.t > 120) Done();
        break;
    case SELECTMENU:
        if (sT.t == 1) { LockPlayerFieldControls(); HalunaRotom_Hide(); HalunaPad_OpenFieldMenu(CreateTask(TaskDummy, 8)); }
        if (sT.t > 30 && sT.t <= 30 + 5 * 20) keys = sT.t % 20 < 3 ? DPAD_DOWN : 0;
        if (sT.t == 140) ScreenDump("menu");
        if (sT.t > 150 && sT.t < 155) keys = A_BUTTON;
        if (sT.t > 240) Done();
        break;
    case STANDING:
        if (sT.t > s->a && Free()) Done();
        break;
    }
    return keys;
}
