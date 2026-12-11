// Pokemon Legenden Haluna - headless autopilot for the start of a new game.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot start:
// checks that a new game starts in bed in the bedroom and the wake-up scene plays, then opens
// the party menu from the start menu, picks PC-BOX, closes the boxes again and checks that
// the game is back in the party menu. Callbacks are logged as addresses; the runner names them.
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
#include "haluna_quests.h"
#include "haluna_lang.h"
#include "strings.h"
#include "field_effect.h"
#include "constants/heal_locations.h"
#include "../tools/haluna_test/screendump.h"
#include "battle_setup.h"
#include "haluna_starters.h"
#include "constants/opponents.h"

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

// timed button script for the menus: {frame offset, keys, log tag}
struct Op { u16 at; u16 keys; const char *tag; };
static const struct Op sOps[] = {
    {  0, START_BUTTON, "open start menu"},
    { 40, A_BUTTON,     "start menu: first entry (POKEMON)"},
    {160, A_BUTTON,     "party: select first mon"},
    {200, DPAD_DOWN,    NULL},
    {215, DPAD_DOWN,    NULL},
    {230, A_BUTTON,     "action menu: third entry (PC-BOX)"},
    {500, 0,            "in the boxes?"},
    {510, B_BUTTON,     "box: B"},
    {580, B_BUTTON,     "box: B (exit prompt)"},
    {800, 0,            "back in the party menu?"},
    {810, B_BUTTON,     "party: B"},
    {900, B_BUTTON,     "start menu: B"},
    {1000, 0,           "back in the field?"},
};

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna start autotest (German)"); }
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
            {   // the rival's starter follows the player's starter region
                u16 sp, mv;
                VarSet(VAR_HALUNA_STARTER_REGION, HALUNA_STARTER_REGION_KANTO);
                CreateNPCTrainerPartyFromTrainer(gEnemyParty, GetTrainerStructFromId(TRAINER_BRENDAN_ROUTE_119_TORCHIC));
                HalunaStarters_AdaptRivalParty(gEnemyParty);
                sp = GetMonData(&gEnemyParty[3], MON_DATA_SPECIES);
                mv = GetMonData(&gEnemyParty[3], MON_DATA_MOVE1);
                LOG("rival starter with Kanto: species %d (Charmeleon %d), first move %d, level %d", sp, SPECIES_CHARMELEON, mv, GetMonData(&gEnemyParty[3], MON_DATA_LEVEL));
                if (sp != SPECIES_CHARMELEON) { LOG("FAIL: rival starter not swapped"); Exit(1); }
                // the region's own Pokémon: Torracat becomes Magmarok (Funkini's evolution)
                ZeroEnemyPartyMons();
                VarSet(VAR_HALUNA_STARTER_REGION, HALUNA_STARTER_REGION_HALUNA);
                CreateNPCTrainerPartyFromTrainer(gEnemyParty, GetTrainerStructFromId(TRAINER_BRENDAN_ROUTE_119_TORCHIC));
                HalunaStarters_AdaptRivalParty(gEnemyParty);
                sp = GetMonData(&gEnemyParty[3], MON_DATA_SPECIES);
                LOG("rival starter with Haluna: species %d (Magmarok %d), first move %d", sp, SPECIES_MAGMAROK, GetMonData(&gEnemyParty[3], MON_DATA_MOVE1));
                if (sp != SPECIES_MAGMAROK) { LOG("FAIL: rival starter not swapped to Haluna line"); Exit(1); }
                VarSet(VAR_HALUNA_STARTER_REGION, 0);
                ZeroEnemyPartyMons();
            }
            ScriptGiveMon(SPECIES_PIKACHU, 5, ITEM_NONE);
            FlagSet(FLAG_SYS_POKEMON_GET);
            sT.mode = MODE_MENU; sT.modeFrames = 0; sT.op = 0;
        }
        break;

    case MODE_MENU:
        if (sT.op >= ARRAY_COUNT(sOps))
        {
            FlagSet(FLAG_HALUNA_DEXNAV_GET);
            FlagSet(FLAG_HALUNA_DEXNAV_DETECTOR);
            sT.mode = MODE_DEXNAV; sT.modeFrames = 0;
            break;
        }
        if (sT.modeFrames >= sOps[sT.op].at && sT.modeFrames < sOps[sT.op].at + 4u)
        {
            keys = sOps[sT.op].keys;
            if (sT.modeFrames == sOps[sT.op].at && sOps[sT.op].tag)
                LOG("[%d] %s  (callback2 0x%08x)", sOps[sT.op].at, sOps[sT.op].tag, (u32)gMain.callback2);
        }
        else if (sT.modeFrames >= sOps[sT.op].at + 4u)
        {
            sT.op++;
        }
        break;

    case MODE_DEXNAV:   // warp to Route 1 (wild Pokemon there), then open the DexNav from the start menu
    {
        u32 f = sT.modeFrames;
        if (f == 1)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 14, 20);
            DoWarp();
        }
        if (f < 300) break;
        f -= 300;
        if (f == 0) LOG("on route 1: map %d.%d at %d,%d", gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, PX(), PY());
        if (f == 30) ScreenDump("startmenu_dexnav");
        if (f < 4) keys = START_BUTTON;
        else if (f >= 40 && f < 44) keys = A_BUTTON;
        else if (f == 260) { LOG("dexnav open? callback2 0x%08x", (u32)gMain.callback2); ScreenDump("dexnav"); }
        else if (f >= 280 && f < 284) keys = B_BUTTON;
        else if (f >= 330 && f < 334) keys = B_BUTTON;   // close the start menu again
        else if (f == 500) { LOG("after dexnav: callback2 0x%08x", (u32)gMain.callback2); ScreenDump("after_dexnav"); }
        else if (f > 510) { sT.mode = MODE_VIAL; sT.modeFrames = 0; }
        break;
    }

    case MODE_VIAL:   // Poke-Phiole on SELECT: heal with 1 charge, then try with 0 charges
    {
        u32 f = sT.modeFrames;
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
        if (f == 1)
        {
            u16 hp = 1;
            AddBagItem(ITEM_POKE_VIAL, 1);
            gSaveBlock1Ptr->registeredItem = ITEM_POKE_VIAL;
            VarSet(VAR_HALUNA_VIAL_CHARGES, 1);
            SetMonData(mon, MON_DATA_HP, &hp);
            LOG("vial: hp %d/%d charges %d", GetMonData(mon, MON_DATA_HP), GetMonData(mon, MON_DATA_MAX_HP), VarGet(VAR_HALUNA_VIAL_CHARGES));
        }
        if ((f >= 10 && f < 14) || (f >= 50 && f < 54)) keys = B_BUTTON;   // close the open start menu
        if (f == 100) LOG("menu closed? locked=%d", ArePlayerFieldControlsLocked());
        if (f >= 110 && f < 114) keys = SELECT_BUTTON;
        if (f == 190) { LogText(); ScreenDump("vial_used"); }
        if (f >= 200 && f < 204) keys = A_BUTTON;
        if (f == 260)
            LOG("vial: hp %d/%d charges %d", GetMonData(mon, MON_DATA_HP), GetMonData(mon, MON_DATA_MAX_HP), VarGet(VAR_HALUNA_VIAL_CHARGES));
        if (f >= 270 && f < 274) keys = SELECT_BUTTON;
        if (f == 350) { LogText(); ScreenDump("vial_empty"); }
        if (f >= 360 && f < 364) keys = A_BUTTON;
        if (f == 420)
        {
            HealPlayerParty();   // like a Pokemon Center
            LOG("after center heal: charges %d", VarGet(VAR_HALUNA_VIAL_CHARGES));
            sT.mode = MODE_TEMPO; sT.modeFrames = 0;
        }
        break;
    }

    case MODE_TEMPO:   // auto-run (no B = run, B = walk), text speed option, options menu
    {
        u32 f = sT.modeFrames;
        if (f == 1)
        {
            LOG("text speed option %d (3 = instant), instant=%d", gSaveBlock2Ptr->optionsTextSpeed, IsPlayerTextSpeedInstant());
            FlagSet(FLAG_SYS_B_DASH);   // running shoes (from the professor)
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 4, 9);   // open row
            DoWarp();
        }
        if (f < 300) break;
        f -= 300;
        if (f == 0) sT.x0 = PX();
        if (f < 32) keys = DPAD_RIGHT | B_BUTTON;
        if (f == 60) { LOG("tempo: 32 frames right holding B (walk): %d tiles (from x %d)", PX() - sT.x0, sT.x0); sT.x0 = PX(); }
        if (f >= 70 && f < 102) keys = DPAD_RIGHT;
        if (f == 130) LOG("tempo: 32 frames right without B (auto-run): %d tiles", PX() - sT.x0);
        if (f == 140) { gMain.savedCallback = CB2_ReturnToFieldContinueScriptPlayMapMusic; SetMainCallback2(CB2_InitOptionMenu); }
        if (f == 250) ScreenDump("options");
        if (f > 260) { sT.mode = MODE_LEAGUE; sT.modeFrames = 0; }
        break;
    }

    case MODE_LEAGUE:   // top of the Himmelspfad, walk up across the map edge into the Gipfelliga
    {
        u32 f = sT.modeFrames;
        if (f == 1)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_HIMMELSPFAD), MAP_NUM(MAP_HALUNA_HIMMELSPFAD), WARP_ID_NONE, 17, 2);
            DoWarp();
        }
        if (f < 300) break;
        f -= 300;
        if (f == 0)
        {
            LOG("league: at map %d.%d %d,%d elevation %d", gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, PX(), PY(), Player()->currentElevation);
            ScreenDump("league_before");   // the Gipfelliga strip seen from the Himmelspfad
        }
        if (f > 0 && f < 80) keys = DPAD_UP;
        if (f == 120)
        {
            bool32 in = gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HALUNA_GIPFELLIGA)
                     && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HALUNA_GIPFELLIGA);
            LOG("league: after walking up: %s at %d,%d elevation %d", in ? "IN THE GIPFELLIGA" : "still outside", PX(), PY(), Player()->currentElevation);
            ScreenDump("league");
        }
        if (f > 130) { sT.mode = MODE_ITEM; sT.modeFrames = 0; }
        break;
    }

    case MODE_ITEM:   // the coconut item ball on Route 1 (3,12): stand right of it, face it, press A
    {
        u32 f = sT.modeFrames;
        if (f == 1)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 4, 12);
            DoWarp();
        }
        if (f < 300) break;
        f -= 300;
        if (f == 0) { LOG("item: at %d,%d, TM in bag %d, flag %d", PX(), PY(), CheckBagHasItem(ITEM_TM_REST, 1), FlagGet(FLAG_ITEM_ROUTE_104_PP_UP)); ScreenDump("item_ball"); }
        if (f == 1)
        {
            u32 i;
            for (i = 0; i < OBJECT_EVENTS_COUNT; i++)
                if (gObjectEvents[i].active)
                    LOG("  obj %d local %d gfx %d at %d,%d sprite %d invis %d/%d spr(%d,%d) pal %d", i, gObjectEvents[i].localId,
                        gObjectEvents[i].graphicsId, gObjectEvents[i].currentCoords.x - MAP_OFFSET, gObjectEvents[i].currentCoords.y - MAP_OFFSET,
                        gObjectEvents[i].spriteId, gObjectEvents[i].invisible, gSprites[gObjectEvents[i].spriteId].invisible,
                        gSprites[gObjectEvents[i].spriteId].x, gSprites[gObjectEvents[i].spriteId].y, gSprites[gObjectEvents[i].spriteId].oam.paletteNum);
            LOG("  OBJ_EVENT_GFX_HALUNA_ITEM = %d", OBJ_EVENT_GFX_HALUNA_ITEM);
        }
        if (f >= 10 && f < 13) keys = DPAD_LEFT;      // turn to the ball
        if (f >= 40 && f < 44) keys = A_BUTTON;
        if (f == 100) LogText();
        if (f >= 110 && f < 114) keys = A_BUTTON;
        if (f >= 170 && f < 174) keys = A_BUTTON;
        if (f >= 230 && f < 234) keys = A_BUTTON;
        if (f == 300)
            LOG("item: picked up? TM in bag %d, flag %d", CheckBagHasItem(ITEM_TM_REST, 1), FlagGet(FLAG_ITEM_ROUTE_104_PP_UP));
        if (f > 310) { sT.mode = MODE_PAD; sT.modeFrames = 0; }
        break;
    }

    case MODE_PAD:   // ISLAND PAD on SELECT: Wailord surfs from Route 1 (4,12) into the pond, Salamence flies
    {
        u32 f = sT.modeFrames;
        if (f == 1)
        {
            AddBagItem(ITEM_ISLAND_PAD, 1);
            gSaveBlock1Ptr->registeredItem = ITEM_ISLAND_PAD;
            FlagSet(FLAG_BADGE01_GET); FlagSet(FLAG_BADGE02_GET); FlagSet(FLAG_BADGE03_GET);
            FlagSet(FLAG_RECEIVED_HM_SURF); FlagSet(FLAG_RECEIVED_HM_FLY);
            {
                const u8 *wide = HalunaPad_FindTooWideText();
                char buf[200];
                if (wide) { Decode(wide, buf, sizeof(buf)); LOG("pad: TEXT TOO WIDE: \"%s\"", buf); }
                else LOG("pad: all Rotom texts fit the bubble");
            }
            LOG("pad: wailord %d salamence %d donphan %d gyarados %d mightyena %d", HalunaRide_IsUnlocked(HALUNA_RIDE_WAILORD),
                HalunaRide_IsUnlocked(HALUNA_RIDE_SALAMENCE), HalunaRide_IsUnlocked(HALUNA_RIDE_DONPHAN),
                HalunaRide_IsUnlocked(HALUNA_RIDE_GYARADOS), HalunaRide_IsUnlocked(HALUNA_RIDE_MIGHTYENA));
        }
        if (f >= 4 && f < 8) keys = A_BUTTON;         // close the item message
        if (f < 80) break;
        f -= 80;
        // SELECT menu: Wailord, Salamence, Mightyena, Quest log, Open ISLAND PAD, Cancel. First open the full pad,
        // then its quest log (START): main quests, one down, side quests, back to the apps.
        if (f < 520)
        {
            if (f >= 10 && f < 13) keys = DPAD_DOWN;      // face the pond
            if (f >= 40 && f < 44) keys = SELECT_BUTTON;
            if (f == 70) ScreenDump("pad_menu");
            if ((f >= 80 && f < 83) || (f >= 90 && f < 93) || (f >= 100 && f < 103) || (f >= 110 && f < 113)) keys = DPAD_DOWN;
            if (f == 120) ScreenDump("pad_menu_open");
            if (f >= 130 && f < 133) keys = A_BUTTON;     // Open ISLAND PAD
            if (f == 250) { LOG("pad: full pad? cb2 0x%08x", (u32)gMain.callback2); ScreenDump("pad_open"); }
            if (f >= 260 && f < 263) keys = START_BUTTON; // quest log
            if (f == 300) { LOG("quests: main %d open, side %d open", HalunaQuests_OpenCount(QUEST_MAIN), HalunaQuests_OpenCount(QUEST_SIDE)); ScreenDump("pad_quests"); }
            if (f >= 310 && f < 313) keys = DPAD_DOWN;
            if (f == 340) ScreenDump("pad_quests_down");
            if (f >= 350 && f < 353) keys = DPAD_RIGHT;   // side quests
            if (f == 380) ScreenDump("pad_quests_side");
            if (f >= 390 && f < 393) keys = B_BUTTON;     // back to the apps
            if (f == 420) ScreenDump("pad_after_quests");
            if (f >= 430 && f < 433) keys = B_BUTTON;     // close the pad
            if (f == 510) LOG("pad: back in the field? cb2 0x%08x locked %d", (u32)gMain.callback2, ArePlayerFieldControlsLocked());
            break;
        }
        f -= 520;
        if (f >= 10 && f < 13) keys = DPAD_DOWN;      // face the pond
        if (f >= 40 && f < 44) keys = SELECT_BUTTON;
        if (f == 130) ScreenDump("pad_menu_2");
        if (f >= 240 && f < 243) keys = A_BUTTON;     // Wailord (first entry)
        if (f == 360) { LogText(); ScreenDump("surf_prompt"); }
        if (f >= 370 && f < 373) keys = A_BUTTON;     // next page
        if (f >= 400 && f < 403) keys = A_BUTTON;     // yes
        if (f == 430) { LogText(); ScreenDump("surf_cutin"); }
        if (f >= 440 && f < 443) keys = A_BUTTON;
        if (f == 640)
        {
            struct Sprite *ps = &gSprites[Player()->spriteId];
            struct Sprite *bs = &gSprites[Player()->fieldEffectSpriteId];
            LOG("pad: surfing %d at %d,%d", TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING), PX(), PY());
            LOG("pad: player gfx %d invis %d/%d spr(%d,%d)+%d pal %d sub %d prio %d", Player()->graphicsId, Player()->invisible, ps->invisible,
                ps->x, ps->y, ps->y2, ps->oam.paletteNum, ps->subpriority, ps->oam.priority);
            LOG("pad: wailord sprite %d invis %d spr(%d,%d)+%d pal %d sub %d prio %d", Player()->fieldEffectSpriteId, bs->invisible,
                bs->x, bs->y, bs->y2, bs->oam.paletteNum, bs->subpriority, bs->oam.priority);
            ScreenDump("surfing");
        }
        if (f >= 650 && f < 653) keys = DPAD_DOWN;
        if (f == 700) ScreenDump("surfing_south");
        if (f >= 720 && f < 724) keys = SELECT_BUTTON;
        if (f >= 745 && f < 748) keys = A_BUTTON;     // Wailord again: Rotom says we're already surfing
        if (f == 770) { LogText(); ScreenDump("pad_menu_msg"); }
        if (f >= 780 && f < 783) keys = A_BUTTON;     // close the message
        if (f >= 800 && f < 804) keys = SELECT_BUTTON;
        if (f >= 820 && f < 823) keys = DPAD_DOWN;    // cursor remembers Wailord -> Salamence
        if (f >= 840 && f < 843) keys = A_BUTTON;
        if (f == 1000) { LOG("pad: fly map? cb2 0x%08x", (u32)gMain.callback2); ScreenDump("flymap"); }
        if (f >= 1010 && f < 1013) keys = B_BUTTON;     // cancel: back to the field
        if (f == 1120) { LOG("pad: after fly map B: cb2 0x%08x", (u32)gMain.callback2); ScreenDump("field_again"); }
        if (f == 1250)
        {
            LOG("pad: back in the field? cb2 0x%08x locked %d", (u32)gMain.callback2, ArePlayerFieldControlsLocked());
            gHalunaPadFly = TRUE;                         // as if a town was picked on the fly map
            SetWarpDestinationToHealLocation(HEAL_LOCATION_HALUNA_MUSCHELBUCHT);
            ReturnToFieldFromFlyMapSelect();
        }
        if (f == 1300) ScreenDump("fly_1");
        if (f == 1340) ScreenDump("fly_2");
        if (f == 1380) ScreenDump("fly_3");
        if (f == 1420) ScreenDump("fly_4");
        if (f == 1460) ScreenDump("fly_5");
        if (f == 1900) { LOG("pad: after fly at map %d.%d %d,%d", gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, PX(), PY()); ScreenDump("after_fly"); }
        if (f == 1920)
        {
            FlagSet(FLAG_RECEIVED_HM_ROCK_SMASH);
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 5, 23);   // above the rock at 5,24
            DoWarp();
        }
        if (f >= 2220 && f < 2223) keys = DPAD_DOWN;
        if (f >= 2250 && f < 2254) keys = SELECT_BUTTON;
        if (f >= 2350 && f < 2353) keys = DPAD_UP;      // Donphan is the first entry now
        if (f >= 2370 && f < 2373) keys = DPAD_UP;
        if (f == 2400) ScreenDump("pad_donphan");
        if (f >= 2410 && f < 2413) keys = A_BUTTON;
        if (f == 2530) { LogText(); ScreenDump("smash_prompt"); }
        if (f >= 2540 && f < 2543) keys = A_BUTTON;    // yes
        if (f == 2600) { LogText(); }
        if (f >= 2610 && f < 2613) keys = A_BUTTON;
        if (f == 2660) ScreenDump("smash_cutin");
        if (f == 2900) { LOG("pad: rock smashed %d (FLAG_TEMP_11)", FlagGet(FLAG_TEMP_11)); ScreenDump("smash_after"); }
        // island huts: look at Perlendorf and Muschelbucht, then walk into the player's hut
        if (f == 2920)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_PERLENDORF), MAP_NUM(MAP_HALUNA_PERLENDORF), WARP_ID_NONE, 8, 17);
            DoWarp();
        }
        if (f == 3150) ScreenDump("huts_perlendorf");
        if (f == 3160)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_MUSCHELBUCHT), MAP_NUM(MAP_HALUNA_MUSCHELBUCHT), WARP_ID_NONE, 5, 8);
            DoWarp();
        }
        if (f == 3390) ScreenDump("huts_muschelbucht");
        if (f >= 3400 && f < 3410) keys = DPAD_UP;
        if (f == 3700)
        {
            LOG("huts: after the door at map %d.%d %d,%d", gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, PX(), PY());
            ScreenDump("huts_inside");
        }
        if (f >= 3710 && f < 3730) keys = DPAD_DOWN;
        if (f == 4050)
        {
            LOG("huts: back out at map %d.%d %d,%d", gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, PX(), PY());
            ScreenDump("huts_out");
        }
        // island Pokemon Center (cafe + barista) and Mart (island stall)
        if (f == 4070)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), MAP_NUM(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), WARP_ID_NONE, 6, 7);
            DoWarp();
        }
        if (f == 4300) ScreenDump("center");
        if (f == 4310)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), MAP_NUM(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), WARP_ID_NONE, 1, 7);
            DoWarp();
        }
        if (f >= 4540 && f < 4542) keys = DPAD_UP;
        if (f >= 4560 && f < 4563) keys = A_BUTTON;
        if (f == 4680) { LogText(); ScreenDump("cafe_talk"); }
        if (f >= 4690 && f < 4693) keys = A_BUTTON;
        if (f == 4800) ScreenDump("cafe_menu");
        if ((f >= 4810 && f < 4813) || (f >= 4850 && f < 4853) || (f >= 4890 && f < 4893)) keys = B_BUTTON;
        if (f == 4940)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_MART), MAP_NUM(MAP_HALUNA_PALMENHAIN_MART), WARP_ID_NONE, 8, 4);
            DoWarp();
        }
        if (f == 5170) ScreenDump("mart");
        if (f >= 5180 && f < 5182) keys = DPAD_UP;
        if (f >= 5200 && f < 5203) keys = A_BUTTON;
        if (f == 5320) { LogText(); ScreenDump("stall_talk"); }
        if (f >= 5330 && f < 5333) keys = A_BUTTON;
        if (f == 5440) ScreenDump("stall_menu");
        if ((f >= 5450 && f < 5453) || (f >= 5490 && f < 5493) || (f >= 5530 && f < 5533)) keys = B_BUTTON;
        // shared texts in German: the nurse
        if (f == 5620)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), MAP_NUM(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), WARP_ID_NONE, 7, 4);
            DoWarp();
        }
        if (f >= 5830 && f < 5832) keys = DPAD_UP;      // face the nurse across the counter
        if (f >= 5850 && f < 5853) keys = A_BUTTON;
        if (f == 5940) { LogText(); ScreenDump("nurse_1"); }
        if ((f >= 5950 && f < 5953) || (f >= 6010 && f < 6013)) keys = A_BUTTON;
        if (f == 6000) { LogText(); ScreenDump("nurse_2"); }
        if (f == 6080) { LogText(); ScreenDump("nurse_3"); }
        if (f >= 6090 && f < 6093) keys = A_BUTTON;   // yes, heal
        if (f > 6100 && f < 6400 && f % 40 == 0) keys = B_BUTTON;
        if (f == 6200) { LogText(); ScreenDump("nurse_4"); }
        // ISLAND ROTOM in the field: the reef holds the next main quest
        if (f == 6410)
        {
            LOG("rotom: shown %d before the reef", gHalunaRotomShown);
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_KORALLENRIFF), MAP_NUM(MAP_HALUNA_KORALLENRIFF), WARP_ID_NONE, 16, 6);
            DoWarp();
        }
        if (f == 6800) { LOG("rotom: shown %d on the reef (far)", gHalunaRotomShown); ScreenDump("rotom_far"); }
        if (f == 7050) { LOG("rotom: shown %d, bubble gone?", gHalunaRotomShown); ScreenDump("rotom_gone"); }
        if (f == 7060)
        {   // three steps north of the reef boss (same map: the entry hint was given already)
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_KORALLENRIFF), MAP_NUM(MAP_HALUNA_KORALLENRIFF), WARP_ID_NONE, 20, 12);
            DoWarp();
        }
        if (f == 7400) { LOG("rotom: shown %d at %d,%d (close)", gHalunaRotomShown, PX(), PY()); ScreenDump("rotom_close"); }
        if (f >= 7420 && f < 7423) keys = B_BUTTON;     // a button takes the bubble down
        if (f == 7440) { LOG("rotom: after B, shown %d", gHalunaRotomShown); ScreenDump("rotom_b"); }
        // island people: builder townsfolk and island details (Sternhafen, Gipfelliga)
        if (f == 7510)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_STERNHAFEN), MAP_NUM(MAP_HALUNA_STERNHAFEN), WARP_ID_NONE, 12, 10);
            DoWarp();
        }
        if (f == 7800) ScreenDump("people_sternhafen");
        if (f == 7810)
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_GIPFELLIGA), MAP_NUM(MAP_HALUNA_GIPFELLIGA), WARP_ID_NONE, 16, 16);
            DoWarp();
        }
        if (f == 8100) ScreenDump("people_gipfelliga");
        if (f > 8110) { sT.mode = MODE_DONE; sT.modeFrames = 0; }
        break;
    }

    case MODE_DONE:
    {
        // German translations as the game looks them up (bag descriptions, move learning, summary)
        static const u16 probeItems[] = {ITEM_LEFTOVERS, ITEM_GYARADOSITE, ITEM_WATERIUM_Z, ITEM_FIRE_TERA_SHARD,
                                         ITEM_CHOICE_SCARF, ITEM_EXP_CANDY_M, ITEM_TM_ICE_BEAM, ITEM_MEGA_RING};
        char buf[200];
        u32 i;
        for (i = 0; i < ARRAY_COUNT(probeItems); i++)
        {
            Decode(HalunaLang_Translate(GetItemDescription(probeItems[i])), buf, sizeof(buf));
            LOG("  item %d: \"%s\"", probeItems[i], buf);
        }
        Decode(HalunaLang_Translate(gText_PkmnNeedsToReplaceMove), buf, sizeof(buf));
        LOG("  learn: \"%s\"", buf);
        Decode(HalunaLang_Translate(gText_XNatureMetAtYZ), buf, sizeof(buf));
        LOG("  memo: \"%s\"", buf);
        {
            // Pokedex entries: PokeAPI text, hand-translated Mega form, shared form text
            static const u16 probeAbility[] = {ABILITY_OBLIVIOUS, ABILITY_ILLUMINATE, ABILITY_SNOW_CLOAK, ABILITY_INTIMIDATE};
            for (i = 0; i < ARRAY_COUNT(probeAbility); i++)
            {
                Decode(HalunaLang_Translate(gAbilitiesInfo[probeAbility[i]].description), buf, sizeof(buf));
                LOG("  ability %d: \"%s\"", probeAbility[i], buf);
            }
        }
        {
            static const u16 probeDex[] = {SPECIES_BULBASAUR, SPECIES_CHARIZARD_MEGA_X, SPECIES_RAICHU_ALOLA, SPECIES_PICHU};
            for (i = 0; i < ARRAY_COUNT(probeDex); i++)
            {
                Decode(GetSpeciesPokedexDescription(probeDex[i]), buf, sizeof(buf));
                LOG("  dex %d: \"%s\"", probeDex[i], buf);
                {
                    u8 cat[48];
                    CopyMonCategoryText(probeDex[i], cat);
                    Decode(cat, buf, sizeof(buf));
                    LOG("  category %d: \"%s\"", probeDex[i], buf);
                }
            }
        }
    }
        LOG("DONE: player at %d,%d, party count %d", PX(), PY(), CalculatePlayerPartyCount());
        Exit(0);
        break;
    }
    return keys;
}
