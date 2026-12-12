// Pokemon Legenden Haluna - headless check of the battle scenes with depth (src/haluna_battle_scene.c).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot scene.
// Wild battle on the beach: pictures of one camera swing, then moves (a normal one, one that uses
// the scanlines, ground shaking), the party menu and back, a catch, an evolution and a double battle.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_anim.h"
#include "battle_bg.h"
#include "battle_setup.h"
#include "event_data.h"
#include "field_screen_effect.h"
#include "field_player_avatar.h"
#include "event_object_movement.h"
#include "overworld.h"
#include "pokemon.h"
#include "scanline_effect.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "sprite.h"
#include "evolution_scene.h"
#include "item.h"
#include "item_menu.h"
#include "constants/battle.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/moves.h"
#include "constants/region_map_sections.h"
#include "constants/species.h"
#include "../tools/haluna_test/screendump.h"

#define SHOT_FRAMES  100   // a picture of every scene each ... frames
#define SCENE_FRAMES 640
#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)
enum { BOOT, SCENE, WARP, BATTLE, EVO, DOUBLES };
static EWRAM_DATA struct {
    u32 frame, t, quiet, shots, idle, scene, noScene, animShots, other, maxCycles, menu, turn;
    u8 mode, opened, wasAnim, phase;
    u32 ph, place, placeT;
} sT = {0};

// the other scenes are shown in the running battle
static const struct { const char *tag; u16 mapsec; u8 environment; } sPlaces[] =
{
    {"meadow", MAPSEC_HALUNA_ROUTE_1, BATTLE_ENVIRONMENT_GRASS},
    {"ocean", MAPSEC_HALUNA_ROUTE_1, BATTLE_ENVIRONMENT_WATER},
    {"volcano", MAPSEC_HALUNA_ASCHENTAL, BATTLE_ENVIRONMENT_GRASS},
    {"jungle", MAPSEC_HALUNA_LIANENDORF, BATTLE_ENVIRONMENT_GRASS},
    {"cave", MAPSEC_HALUNA_ROUTE_1, BATTLE_ENVIRONMENT_CAVE},
    {"reef", MAPSEC_HALUNA_ROUTE_1, BATTLE_ENVIRONMENT_UNDERWATER},
    {"peak", MAPSEC_HALUNA_GIPFELLIGA, BATTLE_ENVIRONMENT_GRASS},
    {"", MAPSEC_HALUNA_KORALLENRIFF, BATTLE_ENVIRONMENT_SAND},
};

static const u16 sMoves[] = {MOVE_TACKLE, MOVE_SURF, MOVE_PSYCHIC, MOVE_EARTHQUAKE};

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void Dump(const char *prefix, u32 n)
{
    char tag[16];
    u32 i = 0;
    while (*prefix)
        tag[i++] = *prefix++;
    tag[i++] = '0' + n / 10 % 10;
    tag[i++] = '0' + n % 10;
    tag[i] = 0;
    // the buffer shown in the last frame
    if (gScanlineEffect.isBattleScene)
        ScreenDump_Region(tag, "bg3h", gScanlineEffectRegBuffers[gScanlineEffect.srcBuffer ^ 1], 320);
    ScreenDump(tag);
}

// the party menu and back, then the opponent is caught
static u16 Menus(void)
{
    u32 t = sT.ph++;
    sT.phase = 1;
    if (t == 0) { AddBagItem(ITEM_MASTER_BALL, 5); gBagPosition.pocket = POCKET_POKE_BALLS; LOG("menus"); }
    if (t == 0 || t == 30) return B_BUTTON;
    if (t == 60) return DPAD_DOWN;
    if (t == 80) return A_BUTTON;
    if (t == 350) return B_BUTTON;
    if (t == 600) { Dump("r", 0); LOG("back from the party, scene %d", gScanlineEffect.isBattleScene); }
    if (t == 610) return DPAD_UP;
    if (t == 630) return DPAD_RIGHT;
    if (t == 650) return A_BUTTON;
    if (t == 850 || t == 900) return A_BUTTON;
    if (t > 950 && t % 60 == 0 && t < 2000) Dump("r", t / 60);
    if (t > 1200 && t % 40 == 0) return B_BUTTON;
    return 0;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    u32 i;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.t++;
    if (sT.frame > 40000) { LOG("TIMEOUT mode=%d", sT.mode); Exit(1); }
    switch (sT.mode)
    {
    case BOOT:
        if (gMain.callback2 == CB2_Overworld
         && gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F)
         && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_MUSCHELBUCHT_SPIELERHAUS_2F))
        {
            sT.mode = SCENE; sT.t = 0;
            break;
        }
        if (sT.frame < 900)
            keys = (sT.frame % 20 < 4) ? START_BUTTON : 0;
        else if (sT.frame % 240 >= 120 && sT.frame % 240 < 124)
            keys = START_BUTTON;
        else
            keys = (sT.frame % 20 < 4) ? A_BUTTON : 0;
        break;
    case SCENE:
        if (ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.t % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_KORALLENRIFF), MAP_NUM(MAP_HALUNA_KORALLENRIFF), WARP_ID_NONE, 14, 18);
            DoWarp();
            ResetInitialPlayerAvatarState();
            sT.mode = WARP; sT.t = 0;
        }
        break;
    case WARP:
        if (sT.t > 200 && gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        {
            struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
            u8 met = 5, pp = 30;
            ScriptGiveMon(SPECIES_PIKACHU, 30, ITEM_NONE);
            SetMonData(mon, MON_DATA_MET_LEVEL, &met);
            for (i = 0; i < MAX_MON_MOVES; i++)
            {
                SetMonData(mon, MON_DATA_MOVE1 + i, &sMoves[i]);
                SetMonData(mon, MON_DATA_PP1 + i, &pp);
            }
            FlagSet(FLAG_SYS_POKEMON_GET);
            CreateScriptedWildMon(SPECIES_SNORLAX, 40, ITEM_NONE);
            {
                u16 splash = MOVE_SPLASH, none = MOVE_NONE;
                struct Pokemon *foe = &gParties[B_TRAINER_OPPONENT_A][0];
                SetMonData(foe, MON_DATA_MOVE1, &splash);
                for (i = 1; i < MAX_MON_MOVES; i++)
                    SetMonData(foe, MON_DATA_MOVE1 + i, &none);
            }
            BattleSetup_StartScriptedWildBattle();
            sT.mode = BATTLE; sT.t = 0;
        }
        break;
    case BATTLE:
        if (sT.phase) keys = Menus();
        if (gMain.callback2 != BattleMainCB2)
        {
            if (sT.turn && gScanlineEffect.isBattleScene) { LOG("PROBLEM scanlines still on outside the battle"); Exit(1); }
            if (sT.t > 600 && gMain.callback2 == CB2_Overworld)
            {
                if (sT.menu == 0) { sT.menu = sT.t; }
                if (sT.t == sT.menu + 90) Dump("z", 0);
                if (sT.t > sT.menu + 100)
                {
                    LOG("turns %d, frames with depth %d, without %d, animation pictures %d", sT.turn, sT.scene, sT.noScene, sT.animShots);
                    sT.mode = EVO; sT.t = 0; sT.shots = 0;
                }
            }
            break;
        }
        if (gScanlineEffect.isBattleScene) sT.scene++; else sT.noScene++;
        if (sT.t == 60 || sT.t == 150) Dump("i", sT.t / 10);
        if (sT.t < 500) break;
        if (sT.turn >= 8 && sT.idle > 200) sT.phase = 1;
        if (sT.phase) break;
        if (gSprites[gHealthboxSpriteIds[0]].invisible || !gSprites[gHealthboxSpriteIds[0]].inUse) sT.idle = 0; else sT.idle++;
        if (sT.idle > 160 && sT.shots < 24)   // one camera swing while the menu waits
        {
            if (sT.idle % 24 == 0) Dump("c", sT.shots++);
            break;
        }
        if (sT.shots >= 24 && sT.place < ARRAY_COUNT(sPlaces))
        {
            if (sT.placeT++ == 0)
            {
                gMapHeader.regionMapSectionId = sPlaces[sT.place].mapsec;
                gBattleEnvironment = sPlaces[sT.place].environment;
                DrawMainBattleBackground();
            }
            else if (sPlaces[sT.place].tag[0] && sT.placeT > 70 && sT.placeT % SHOT_FRAMES == 0)
            {
                Dump(sPlaces[sT.place].tag, (sT.placeT - 70) / SHOT_FRAMES);
            }
            if (sT.placeT > SCENE_FRAMES || !sPlaces[sT.place].tag[0]) { sT.place++; sT.placeT = 0; }
            break;
        }
        if (gAnimScriptActive)
        {
            if (!sT.wasAnim) { sT.wasAnim = TRUE; sT.other = 0; sT.turn++; LOG("animation %d, move %d, attacker %d, scene %d", sT.turn, gAnimMoveIndex, gBattleAnimAttacker, gScanlineEffect.isBattleScene); }
            if (++sT.other % 14 == 0 && sT.animShots < 60) Dump("m", sT.animShots++);
            break;
        }
        sT.wasAnim = FALSE;
        // attack: always the move in the slot of this round
        if (sT.turn >= 8) break;
        gBattleMons[0].moves[0] = sMoves[min(sT.turn / 2, 3)];
        if (sT.t % 40 < 4)
            keys = A_BUTTON;
        if (gBattleMons[0].hp < 20) gBattleMons[0].hp = gBattleMons[0].maxHP;
        break;
    case EVO:
        if (sT.t == 60) { gCB2_AfterEvolution = CB2_ReturnToField; BeginEvolutionScene(&gParties[B_TRAINER_PLAYER][0], SPECIES_RAICHU, FALSE, 0); }
        if (sT.t > 60 && sT.t < 1400 && sT.t % 110 == 0) Dump("e", sT.shots++);
        if (sT.t > 300 && sT.t % 40 == 0) keys = B_BUTTON;
        if (sT.t > 700 && gMain.callback2 == CB2_Overworld && !ArePlayerFieldControlsLocked())
        {
            LOG("evolution over, species %d, party %d", GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_SPECIES), GetMonData(&gParties[B_TRAINER_PLAYER][1], MON_DATA_SPECIES));
            if (GetMonData(&gParties[B_TRAINER_PLAYER][1], MON_DATA_SPECIES) == SPECIES_NONE) { LOG("PROBLEM nothing caught"); Exit(1); }
            CreateScriptedDoubleWildMon(SPECIES_SNORLAX, 20, ITEM_NONE, SPECIES_PIKACHU, 20, ITEM_NONE);
            BattleSetup_StartScriptedDoubleWildBattle();
            sT.mode = DOUBLES; sT.t = 0; sT.shots = 0;
        }
        break;
    case DOUBLES:
        if (sT.t > 500 && sT.t < 700 && sT.t % 40 == 0) keys = A_BUTTON;
        if (sT.t > 500 && sT.t < 2000 && sT.t % 130 == 0) Dump("d", sT.shots++);
        if (sT.t == 2000) { LOG("doubles: scene %d", gScanlineEffect.isBattleScene); LOG("DONE"); Exit(sT.scene < 500 || !gScanlineEffect.isBattleScene); }
        break;
    }
    return keys;
}
