// Pokemon Legenden Haluna - headless autopilot that photographs the German menus.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot menus:
// starts a new game, then opens bag (every pocket and an item's action menu), party menu
// (action menu), summary (all pages), trainer card and the PC boxes, one after
// the other, and writes a screen dump of each (tools/haluna_test/render_dump.py).
#include "global.h"
#include "main.h"
#include "dexnav.h"
#include "fieldmap.h"
#include "naming_screen.h"
#include "option_menu.h"
#include "pokedex.h"
#include "event_data.h"
#include "task.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "item.h"
#include "item_menu.h"
#include "overworld.h"
#include "palette.h"
#include "party_menu.h"
#include "pokenav.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "pokemon_summary_screen.h"
#include "region_map.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "trainer_card.h"
#include "constants/items.h"
#include "constants/flags.h"
#include "constants/map_groups.h"
#include "constants/species.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_SCENE, MODE_SCREENS, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet;
    u8 mode, opened, screen, step;
    u32 stepFrames;
} sT = {0};

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void OpenBag(void)      { GoToBagMenu(ITEMMENULOCATION_FIELD, POCKETS_COUNT, CB2_ReturnToFieldWithOpenMenu); }
static void OpenParty(void)    { SetMainCallback2(CB2_PartyMenuFromStartMenu); }
static void OpenSummary(void)  { ShowPokemonSummaryScreen(SUMMARY_MODE_NORMAL, gPlayerParty, 0, CalculatePlayerPartyCount() - 1, CB2_ReturnToFieldWithOpenMenu); }
static void OpenCard(void)     { ShowPlayerTrainerCard(CB2_ReturnToFieldWithOpenMenu); }
static void OpenPC(void)       { ShowPokemonStorageSystemPC(); }
static void OpenDexNav(void)   { CreateTask(Task_OpenDexNavFromStartMenu, 0); }
static void OpenDex(void)      { SetMainCallback2(CB2_OpenPokedex); }
static void OpenNaming(void)   { static EWRAM_DATA u8 sName[16] = {0}; DoNamingScreen(NAMING_SCREEN_PLAYER, sName, 0, 0, 0, CB2_ReturnToFieldWithOpenMenu); }
static void OpenTownMap(void)  { FieldInitRegionMap(CB2_ReturnToFieldWithOpenMenu); }
static void OpenFly(void)      // some towns visited, some not
{
    FlagSet(FLAG_VISITED_HALUNA_MUSCHELBUCHT);
    FlagSet(FLAG_VISITED_HALUNA_PALMENHAIN);
    FlagSet(FLAG_VISITED_HALUNA_STERNHAFEN);
    FlagSet(FLAG_VISITED_HALUNA_GIPFELLIGA);
    SetMainCallback2(CB2_OpenFlyMap);
}
static void OpenNav(void)      { SetMainCallback2(CB2_InitPokeNav); }
static void OpenOptions(void)  { gMain.savedCallback = CB2_ReturnToFieldWithOpenMenu; SetMainCallback2(CB2_InitOptionMenu); }
static void OpenStartMenu(void) { }

// one screen: opener, then {frame, keys, dump tag} steps; the last step's frame ends the screen
struct Step { u16 at; u16 keys; const char *dump; };
struct Screen { const char *name; void (*open)(void); const struct Step *steps; };

static const struct Step sBag[] = {
    {150, 0, "bag_items"}, {160, DPAD_RIGHT, NULL}, {220, 0, "bag_medicine"}, {230, DPAD_RIGHT, NULL},
    {290, 0, "bag_balls"}, {300, DPAD_RIGHT, NULL}, {360, 0, "bag_tms"}, {370, DPAD_RIGHT, NULL},
    {430, 0, "bag_berries"}, {440, DPAD_RIGHT, NULL}, {500, 0, "bag_key"}, {510, DPAD_RIGHT, NULL},
    {570, 0, "bag_pocket7"}, {580, DPAD_RIGHT, NULL}, {640, 0, "bag_pocket8"},
    {650, A_BUTTON, NULL}, {710, 0, "bag_item_menu"}, {720, B_BUTTON, NULL}, {760, B_BUTTON, NULL}, {900, 0, NULL},
};
static const struct Step sBagToss[] = {   // the bag opens on the last pocket: go back to ITEMS
    {100, DPAD_LEFT, NULL}, {130, DPAD_LEFT, NULL}, {160, DPAD_LEFT, NULL}, {190, DPAD_LEFT, NULL},
    {220, DPAD_LEFT, NULL}, {250, DPAD_LEFT, NULL}, {280, DPAD_LEFT, NULL}, {330, 0, "bag_items2"},
    {340, A_BUTTON, NULL}, {390, DPAD_DOWN, NULL}, {420, 0, "bag_toss_menu"}, {430, A_BUTTON, NULL},
    {490, 0, "bag_toss_howmany"}, {500, A_BUTTON, NULL}, {560, 0, "bag_toss_confirm"}, {570, A_BUTTON, NULL},
    {640, 0, "bag_tossed"}, {650, A_BUTTON, NULL}, {700, B_BUTTON, NULL}, {760, B_BUTTON, NULL}, {900, 0, NULL},
};
static const struct Step sParty[] = {
    {150, 0, "party"}, {160, A_BUTTON, NULL}, {220, 0, "party_action"}, {230, B_BUTTON, NULL},
    {270, B_BUTTON, NULL}, {420, 0, NULL},
};
static const struct Step sSummary[] = {
    {150, 0, "summary_info"}, {160, DPAD_RIGHT, NULL}, {220, 0, "summary_skills"}, {230, DPAD_RIGHT, NULL},
    {290, 0, "summary_moves"}, {300, A_BUTTON, NULL}, {360, 0, "summary_move_detail"}, {370, B_BUTTON, NULL},
    {420, B_BUTTON, NULL}, {560, 0, NULL},
};
static const struct Step sCard[] = {
    {150, 0, "trainer_card"}, {160, A_BUTTON, NULL}, {260, 0, "trainer_card_back"}, {270, B_BUTTON, NULL},
    {370, B_BUTTON, NULL}, {520, 0, NULL},
};
static const struct Step sPC[] = {
    {60, 0, "pc_menu"}, {70, A_BUTTON, NULL}, {250, 0, "pc_box"}, {260, DPAD_UP, NULL}, {300, A_BUTTON, NULL},
    {360, 0, "pc_box_menu"}, {370, B_BUTTON, NULL}, {420, B_BUTTON, NULL}, {470, 0, "pc_exit"}, {480, A_BUTTON, NULL},
    {640, B_BUTTON, NULL}, {700, B_BUTTON, NULL}, {820, 0, NULL},
};
static const struct Step sPCDeposit[] = {
    {60, DPAD_DOWN, NULL}, {80, A_BUTTON, NULL}, {260, 0, "pc_deposit"}, {270, A_BUTTON, NULL},
    {330, 0, "pc_deposit_menu"}, {340, A_BUTTON, NULL}, {400, 0, "pc_deposited"}, {460, B_BUTTON, NULL},
    {520, B_BUTTON, NULL}, {580, A_BUTTON, NULL}, {720, B_BUTTON, NULL}, {780, B_BUTTON, NULL}, {900, 0, NULL},
};
static const struct Step sDexNav[] = {
    {150, 0, "dexnav"}, {160, A_BUTTON, NULL}, {220, 0, "dexnav_select"}, {230, B_BUTTON, NULL}, {400, 0, NULL},
};
static const struct Step sStart[] = {
    {10, START_BUTTON, NULL}, {80, 0, "start_menu"}, {90, B_BUTTON, NULL}, {200, 0, NULL},
};
static const struct Step sDex[] = {   // list, Kokolu (no. 1, Haluna's own): info, area, cry, size, then start menu and search
    {200, 0, "dex_list"}, {340, A_BUTTON, NULL},
    {480, 0, "dex_page1"}, {520, A_BUTTON, NULL}, {700, 0, "dex_area"},
    {710, B_BUTTON, NULL}, {860, DPAD_RIGHT, NULL}, {890, A_BUTTON, NULL}, {1040, 0, "dex_cry"},
    {1050, B_BUTTON, NULL}, {1200, DPAD_RIGHT, NULL}, {1230, A_BUTTON, NULL}, {1380, 0, "dex_size"},
    {1390, B_BUTTON, NULL}, {1540, B_BUTTON, NULL},
    {1680, 0, "dex_back"}, {1690, START_BUTTON, NULL}, {1770, 0, "dex_start"}, {1780, B_BUTTON, NULL},
    {1850, SELECT_BUTTON, NULL}, {1970, 0, "dex_search"}, {1980, A_BUTTON, NULL}, {2020, DPAD_DOWN, NULL},
    {2040, DPAD_DOWN, NULL}, {2060, DPAD_DOWN, NULL}, {2110, 0, "dex_search_mode"},
    {2120, A_BUTTON, NULL}, {2170, 0, "dex_search_list"}, {2180, B_BUTTON, NULL}, {2220, B_BUTTON, NULL},
    {2260, B_BUTTON, NULL}, {2400, B_BUTTON, NULL}, {2550, B_BUTTON, NULL}, {2700, 0, NULL},
};
static const struct Step sNaming[] = {
    {150, 0, "naming"}, {160, SELECT_BUTTON, NULL}, {220, 0, "naming_lower"}, {230, START_BUTTON, NULL},
    {260, A_BUTTON, NULL}, {420, 0, NULL},
};
static const struct Step sTownMap[] = {
    {150, 0, "town_map"}, {160, B_BUTTON, NULL}, {320, 0, NULL},
};
static const struct Step sFly[] = {
    {150, 0, "fly_map"}, {160, B_BUTTON, NULL}, {320, B_BUTTON, NULL}, {480, B_BUTTON, NULL}, {640, 0, NULL},
};
static const struct Step sNav[] = {
    {200, 0, "nav_menu"}, {210, A_BUTTON, NULL}, {400, 0, "nav_map"}, {410, A_BUTTON, NULL}, {520, 0, "nav_map_other"},
    {530, B_BUTTON, NULL}, {700, B_BUTTON, NULL}, {900, 0, NULL},
};
static const struct Step sOptions[] = {
    {120, 0, "options"}, {130, DPAD_UP, NULL}, {150, DPAD_UP, NULL}, {170, DPAD_UP, NULL}, {180, DPAD_RIGHT, NULL}, {190, DPAD_UP, NULL}, {200, 0, "options_difficulty"},
    {210, DPAD_RIGHT, NULL}, {240, 0, "options_hard"}, {250, DPAD_RIGHT, NULL}, {280, 0, "options_easy"},
    {290, DPAD_LEFT, NULL}, {310, B_BUTTON, NULL}, {480, 0, "options_again"},
};
static const struct Screen sScreens[] = {
    {"bag", OpenBag, sBag}, {"bag toss", OpenBag, sBagToss}, {"party", OpenParty, sParty}, {"summary", OpenSummary, sSummary},
    {"trainer card", OpenCard, sCard}, {"pc", OpenPC, sPC}, {"pc deposit", OpenPC, sPCDeposit},
    {"dexnav", OpenDexNav, sDexNav},
    {"start menu", OpenStartMenu, sStart}, {"pokedex", OpenDex, sDex}, {"naming", OpenNaming, sNaming},
    {"town map", OpenTownMap, sTownMap}, {"fly map", OpenFly, sFly}, {"pokenav", OpenNav, sNav}, {"options", OpenOptions, sOptions},
};

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna menus autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 40000) { LOG("TIMEOUT mode=%d screen=%d", sT.mode, sT.screen); Exit(1); }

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

    case MODE_SCENE:
        if (ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? A_BUTTON : 0;
        }
        else if (++sT.quiet > 90)
        {
            static const u16 items[] = {ITEM_POTION, ITEM_SUPER_POTION, ITEM_FULL_HEAL, ITEM_POKE_BALL, ITEM_GREAT_BALL,
                                        ITEM_ORAN_BERRY, ITEM_SITRUS_BERRY, ITEM_TM_ICE_BEAM, ITEM_TM_THUNDERBOLT,
                                        ITEM_LEFTOVERS, ITEM_CHOICE_SCARF, ITEM_RARE_CANDY, ITEM_ESCAPE_ROPE,
                                        ITEM_MEGA_RING, ITEM_Z_POWER_RING, ITEM_WATERIUM_Z, ITEM_FIRE_TERA_SHARD,
                                        ITEM_BICYCLE, ITEM_OLD_ROD};
            u32 i;
            for (i = 0; i < ARRAY_COUNT(items); i++)
                AddBagItem(items[i], 3);
            for (i = SPECIES_KOKOLU; i <= SPECIES_KORALLON; i++)   // Haluna's own Pokémon head the dex
            {
                GetSetPokedexFlag(SpeciesToNationalPokedexNum(i), FLAG_SET_SEEN);
                GetSetPokedexFlag(SpeciesToNationalPokedexNum(i), FLAG_SET_CAUGHT);
            }
            ScriptGiveMon(SPECIES_PIKACHU, 12, ITEM_ORAN_BERRY);
            ScriptGiveMon(SPECIES_BULBASAUR, 9, ITEM_NONE);
            FlagSet(FLAG_SYS_POKEMON_GET);
            {   // full party, then the rest goes to the PC: each into the box of its region
                static const u16 fill[] = {SPECIES_RATTATA, SPECIES_PIDGEY, SPECIES_ZIGZAGOON, SPECIES_WINGULL};
                static const u16 pc[] = {SPECIES_ROWLET, SPECIES_MUDKIP, SPECIES_VULPIX_ALOLA, SPECIES_SPRIGATITO,
                                         SPECIES_GROWLITHE_HISUI, SPECIES_WOOPER_PALDEA, SPECIES_CHARMANDER, SPECIES_MUSCHLI};
                for (i = 0; i < ARRAY_COUNT(fill); i++)
                    ScriptGiveMon(fill[i], 5, ITEM_NONE);
                for (i = 0; i < ARRAY_COUNT(pc); i++)
                {
                    ScriptGiveMon(pc[i], 5, ITEM_NONE);
                    LOG("PC species %d -> box %d slot %d", pc[i], gSpecialVar_MonBoxId, gSpecialVar_MonBoxPos);
                }
                for (i = 0; i < IN_BOX_COUNT; i++)   // Kanto box full: the last one goes to EXTRA 1
                    ScriptGiveMon(SPECIES_CATERPIE, 3, ITEM_NONE);
                LOG("PC overflow -> box %d slot %d", gSpecialVar_MonBoxId, gSpecialVar_MonBoxPos);
            }
            LOG("scene over, party %d", CalculatePlayerPartyCount());
            sT.mode = MODE_SCREENS; sT.modeFrames = 0; sT.screen = 0; sT.step = 0xFF;
        }
        break;

    case MODE_SCREENS:
    {
        const struct Screen *s;
        if (sT.screen >= ARRAY_COUNT(sScreens)) { sT.mode = MODE_DONE; break; }
        s = &sScreens[sT.screen];
        if (sT.step == 0xFF)   // wait until back in the field, then open the next screen
        {
            if (gMain.callback2 == CB2_Overworld && !gPaletteFade.active && sT.modeFrames > 60
             && !ArePlayerFieldControlsLocked())
            {
                LOG("open %s", s->name);
                s->open();
                sT.step = 0; sT.stepFrames = 0;
            }
            else if (sT.modeFrames > 30 && sT.modeFrames % 40 < 4 && ArePlayerFieldControlsLocked())
            {
                keys = B_BUTTON;   // close a start menu left open by the last screen
            }
            break;
        }
        sT.stepFrames++;
        if (sT.stepFrames >= s->steps[sT.step].at && sT.stepFrames < s->steps[sT.step].at + 4u)
        {
            keys = s->steps[sT.step].keys;
            if (sT.stepFrames == s->steps[sT.step].at && s->steps[sT.step].dump)
            {
                LOG("  dump %s (callback2 0x%08x)", s->steps[sT.step].dump, (u32)gMain.callback2);
                ScreenDump(s->steps[sT.step].dump);
            }
        }
        else if (sT.stepFrames >= s->steps[sT.step].at + 4u)
        {
            if (s->steps[sT.step].keys == 0 && s->steps[sT.step].dump == NULL)
            {
                sT.screen++; sT.step = 0xFF; sT.modeFrames = 0;
            }
            else
            {
                sT.step++;
            }
        }
        break;
    }

    case MODE_DONE:
        {
            u32 b, n = 0;
            for (b = 0; b < IN_BOX_COUNT; b++)
                if (GetBoxMonDataAt(HALUNA_BOX_EXTRA, b, MON_DATA_SPECIES) != SPECIES_NONE)
                    n++;
            LOG("EXTRA 1 holds %d (Raupy + deposited Pikachu = 2)", n);
        }
        LOG("DONE");
        Exit(0);
        break;
    }
    return keys;
}
