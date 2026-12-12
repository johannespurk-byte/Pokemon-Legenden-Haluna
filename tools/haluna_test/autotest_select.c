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

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna select autotest (German)"); }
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
        static const u16 sItems[] = {ITEM_ISLAND_PAD, ITEM_POKE_VIAL, ITEM_OLD_ROD, ITEM_BICYCLE, ITEM_GOOD_ROD, ITEM_SUPER_ROD, ITEM_EXP_SHARE, ITEM_COIN_CASE, ITEM_TOWN_MAP};
        u32 f = sT.modeFrames, i;
        if (f == 1)
        {
            for (i = 0; i < ARRAY_COUNT(sItems); i++)
                AddBagItem(sItems[i], 1);
            FlagSet(FLAG_BADGE02_GET); FlagSet(FLAG_RECEIVED_HM_SURF);
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 4, 12);
            DoWarp();
        }
        if (f == 300) { HalunaSelect_Clear(); GoToBagMenu(ITEMMENULOCATION_FIELD, POCKET_KEY_ITEMS, CB2_ReturnToFieldWithOpenMenu); }
        // register the first three items of the pocket, take the second away again, register it again
        for (i = 0; i < 5; i++)
        {
            static const u8 sMove[] = {0, DPAD_DOWN, DPAD_DOWN, DPAD_UP, 0};
            u32 t = 400 + i * 100;
            if (f >= t && f < t + 3) keys = sMove[i];
            if (f >= t + 20 && f < t + 23) keys = A_BUTTON;
            if (f >= t + 45 && f < t + 48) keys = DPAD_RIGHT;
            if (f == t + 55 && (i == 0 || i == 3)) ScreenDump(i ? "bag_deselect" : "bag_register");
            if (f >= t + 60 && f < t + 63) keys = A_BUTTON;
            if (f == t + 95) { LogSlots(); ScreenDump("bag_after"); }
        }
        if (f >= 920 && f < 923) keys = B_BUTTON;
        if (f >= 1020 && f < 1023) keys = B_BUTTON;    // start menu
        if (f >= 1080 && f < 1083) keys = DPAD_DOWN;   // the pond
        if (f >= 1100 && f < 1103) keys = SELECT_BUTTON;
        if (f == 1140) { LOG("three items: locked %d", ArePlayerFieldControlsLocked()); ScreenDump("menu_three"); }
        if (f >= 1150 && f < 1153) keys = B_BUTTON;
        if (f == 1200) { LOG("B: locked %d", ArePlayerFieldControlsLocked()); ScreenDump("menu_closed"); }
        // one item: used right away
        if (f == 1210) { HalunaSelect_Clear(); VarSet(VAR_HALUNA_VIAL_CHARGES, 2); HalunaSelect_Register(ITEM_POKE_VIAL); }
        if (f >= 1220 && f < 1223) keys = SELECT_BUTTON;
        if (f == 1235) ScreenDump("one_15");
        if (f == 1255) ScreenDump("one_35");
        if (f == 1290) { ScreenDump("one_70"); LogText(); LOG("one item: charges %d (1)", VarGet(VAR_HALUNA_VIAL_CHARGES)); }
        if (f >= 1300 && f < 1303) keys = A_BUTTON;
        // all eight, the ninth does not fit
        if (f == 1350)
        {
            HalunaSelect_Clear();
            for (i = 0; i < ARRAY_COUNT(sItems); i++)
                LOG("register %d: %d", sItems[i], HalunaSelect_Register(sItems[i]));
            LogSlots();
        }
        if (f >= 1360 && f < 1363) keys = SELECT_BUTTON;
        if (f == 1400) ScreenDump("menu_eight");
        if (f >= 1410 && f < 1413) keys = DPAD_DOWN;
        if (f >= 1430 && f < 1433) keys = A_BUTTON;    // vial
        if (f == 1445) ScreenDump("vial_15");
        if (f == 1465) ScreenDump("vial_35");
        if (f == 1500) { LogText(); LOG("vial from menu: charges %d (0)", VarGet(VAR_HALUNA_VIAL_CHARGES)); ScreenDump("menu_vial"); }
        if (f >= 1510 && f < 1513) keys = A_BUTTON;
        if (f >= 1560 && f < 1563) keys = SELECT_BUTTON;
        if (f == 1590) ScreenDump("menu_cursor_on_vial");
        if (f >= 1600 && f < 1603) keys = DPAD_UP;
        if (f >= 1620 && f < 1623) keys = A_BUTTON;    // pad: its own menu
        if (f == 1670) ScreenDump("menu_pad");
        if (f >= 1680 && f < 1683) keys = B_BUTTON;
        if (f >= 1740 && f < 1743) keys = SELECT_BUTTON;
        if ((f >= 1770 && f < 1773) || (f >= 1785 && f < 1788) || (f >= 1800 && f < 1803)) keys = DPAD_DOWN;   // cursor on the pad: bicycle
        if (f >= 1820 && f < 1823) keys = A_BUTTON;
        if (f == 1880) { LOG("bike: on %d (1), locked %d (0)", TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE | PLAYER_AVATAR_FLAG_ACRO_BIKE) != 0, ArePlayerFieldControlsLocked()); ScreenDump("bike"); }
        if (f >= 1890 && f < 1893) keys = SELECT_BUTTON;
        if (f >= 1920 && f < 1923) keys = A_BUTTON;    // bicycle again: off
        if (f == 1970) LOG("bike: on %d (0)", TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_MACH_BIKE | PLAYER_AVATAR_FLAG_ACRO_BIKE) != 0);
        if (f >= 1980 && f < 1983) keys = SELECT_BUTTON;
        if (f >= 2010 && f < 2013) keys = DPAD_UP;     // old rod at the pond
        if (f >= 2030 && f < 2033) keys = A_BUTTON;
        if (f == 2070) { LOG("rod: fishing task, locked %d", ArePlayerFieldControlsLocked()); ScreenDump("rod"); }
        if (f > 2100 && f < 2700) keys = (f % 30 < 3) ? B_BUTTON : 0;
        // in the bag with SELECT full: register one that is not on it
        if (f == 2800) GoToBagMenu(ITEMMENULOCATION_FIELD, POCKET_KEY_ITEMS, CB2_ReturnToFieldWithOpenMenu);
        if (f >= 2900 && f < 3003 && (f % 15) < 3) keys = DPAD_DOWN;
        if (f == 3010) ScreenDump("bag_full");
        if (f >= 3020 && f < 3023) keys = A_BUTTON;
        if (f >= 3045 && f < 3048) keys = DPAD_RIGHT;
        if (f >= 3060 && f < 3063) keys = A_BUTTON;
        if (f == 3130) { LogText(); LogSlots(); ScreenDump("bag_full_message"); }
        if (f >= 3140 && f < 3143) keys = A_BUTTON;
        if (f == 3200) ScreenDump("bag_full_after");
        // an item that left the bag disappears from SELECT
        if (f >= 3210 && f < 3213) keys = B_BUTTON;
        if (f >= 3320 && f < 3323) keys = B_BUTTON;
        if (f == 3380) { RemoveBagItem(ITEM_OLD_ROD, 1); LOG("without old rod: %d items (7)", HalunaSelect_Update()); LogSlots(); }
        if (f > 3400) { LOG("end: locked %d (0)", ArePlayerFieldControlsLocked()); sT.mode = MODE_DONE; sT.modeFrames = 0; }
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
