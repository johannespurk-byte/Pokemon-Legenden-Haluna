// Pokemon Legenden Haluna - headless autopilot for the HALUNA box in the PC.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot boxes.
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
#include "pokemon_storage_system.h"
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

enum { MODE_BOOT, MODE_SCENE, MODE_MENU, MODE_DEXNAV, MODE_VIAL, MODE_TEMPO, MODE_LEAGUE, MODE_ITEM, MODE_PAD, MODE_PLACE, MODE_DONE };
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

static void Put(u32 box, u32 pos, u32 species)
{
    static EWRAM_DATA struct Pokemon mon;
    CreateRandomMonWithIVs(&mon, species, 5, 5);
    SetBoxMonAt(box, pos, &mon.box);
}

static void Old(void)
{
    u32 i;
    ResetPokemonStorageSystem();
    for (i = HALUNA_BOX_HALUNA; i < TOTAL_BOXES_COUNT; i++)   // the names of an old save
        ConvertIntToDecimalStringN(StringCopy(GetBoxNamePtr(i), COMPOUND_STRING("EXTRA ")), i - HALUNA_BOX_HALUNA + 1, STR_CONV_MODE_LEFT_ALIGN, 1);
    StringCopy(GetBoxNamePtr(13), COMPOUND_STRING("MINE"));
    FlagClear(FLAG_HALUNA_BOX_SET_UP);
}

static void Report(const char *what)
{
    u32 b;
    char name[20];
    LOG("== %s", what);
    for (b = 0; b < TOTAL_BOXES_COUNT; b++)
    {
        Decode(GetBoxNamePtr(b), name, sizeof(name));
        LOG("box %d \"%s\": %d", b, name, CountMonsInBox(b));
    }
}

static void Check(u32 all, u32 haluna)
{
    u32 b, p, n = 0, h = 0;
    for (b = 0; b < TOTAL_BOXES_COUNT; b++)
        for (p = 0; p < IN_BOX_COUNT; p++)
        {
            struct BoxPokemon *mon = GetBoxedMonPtr(b, p);
            if (GetBoxMonData(mon, MON_DATA_SPECIES) == SPECIES_NONE) continue;
            n++;
            if (GetBoxMonData(mon, MON_DATA_SANITY_IS_BAD_EGG)) { LOG("FAIL: bad egg %d/%d", b, p); Exit(1); }
            if (b == HALUNA_BOX_HALUNA && HalunaRegionBoxOf(mon) == HALUNA_BOX_HALUNA) h++;
        }
    LOG("check: %d mons (%d), %d in the HALUNA box (%d)", n, all, h, haluna);
    if (n != all || h != haluna) { LOG("FAIL: count"); Exit(1); }
}

static void Expect(u32 box, u32 pos, enum Species species, const char *what)
{
    u32 is = GetBoxMonDataAt(box, pos, MON_DATA_SPECIES);
    LOG("%s %s: box %d place %d is %d (%d)", is == species ? "ok  " : "FAIL", what, box, pos, is, species);
    if (is != species) Exit(1);
}

static u16 PlaceKeys(void)
{
    static const struct { u16 at, keys; } sKeys[] = {
        {200, DPAD_DOWN}, {220, A_BUTTON},                      // PC menu: deposit
        {500, A_BUTTON}, {560, A_BUTTON},                       // first party Pokemon: store
        {820, B_BUTTON}, {900, B_BUTTON},                       // leave the box
        {1200, DPAD_UP}, {1220, A_BUTTON},                      // PC menu: move Pokemon
        {1500, A_BUTTON}, {1560, A_BUTTON},                     // first box Pokemon: take it
        {1700, DPAD_DOWN}, {1760, A_BUTTON}, {1820, A_BUTTON},  // put it down one row below
        {2040, DPAD_UP}, {2100, SELECT_BUTTON},                 // back up, quick mode
        {2460, DPAD_DOWN}, {2540, A_BUTTON},                    // put the group down one row below
        {2860, DPAD_UP}, {2900, DPAD_UP}, {2960, DPAD_RIGHT},   // box title, next box: HISUI
    };
    u32 i, f = sT.modeFrames;

    if (f == 1)
    {
        ResetPokemonStorageSystem();
        FlagSet(FLAG_HALUNA_BOX_SET_UP);
        FlagSet(FLAG_HALUNA_HISUI_BOX_SET_UP);
        Put(HALUNA_BOX_SINNOH, 0, SPECIES_GROWLITHE_HISUI);
        Put(HALUNA_BOX_HALUNA, 2, SPECIES_PALMAGON); Put(HALUNA_BOX_HALUNA, 9, SPECIES_FUNKINI);
        Put(HALUNA_BOX_HALUNA, 20, SPECIES_BULBASAUR); Put(HALUNA_BOX_EXTRA, 7, SPECIES_MUSCHLI);
        gPokemonStoragePtr->currentBox = HALUNA_BOX_HALUNA;
        CreateRandomMonWithIVs(&gParties[B_TRAINER_PLAYER][0], SPECIES_KOKOLU, 5, 5);
        CreateRandomMonWithIVs(&gParties[B_TRAINER_PLAYER][1], SPECIES_PIKACHU, 5, 5);
        CreateRandomMonWithIVs(&gParties[B_TRAINER_PLAYER][2], SPECIES_LITTEN, 5, 5);
        CalculatePlayerPartyCount();
    }
    if (f == 60) { LockPlayerFieldControls(); ShowPokemonStorageSystemPC(); }
    if (f == 450)
    {
        ScreenDump("sort_open");
        Expect(HALUNA_BOX_HALUNA, 0, SPECIES_PALMAGON, "opening the PC sorts");
        Expect(HALUNA_BOX_HISUI, 0, SPECIES_GROWLITHE_HISUI, "Hisui form moves from SINNOH to HISUI");
        Expect(HALUNA_BOX_KANTO, 0, SPECIES_BULBASAUR, "a stranger moves to its own box");
        Expect(HALUNA_BOX_EXTRA, 7, SPECIES_MUSCHLI, "EXTRA boxes stay as they are");
    }
    if (f == 790)
    {
        ScreenDump("sort_deposited");
        Expect(HALUNA_BOX_HALUNA, 0, SPECIES_KOKOLU, "deposit sorts at once");
        Expect(HALUNA_BOX_HALUNA, 1, SPECIES_PALMAGON, "deposit: the next one moves up");
        Expect(HALUNA_BOX_HALUNA, 2, SPECIES_FUNKINI, "deposit: the last one");
    }
    if (f == 1690) { ScreenDump("sort_holding"); Expect(HALUNA_BOX_HALUNA, 0, SPECIES_NONE, "the first one is in the hand"); }
    if (f == 2000)
    {
        ScreenDump("sort_placed");
        Expect(HALUNA_BOX_HALUNA, 0, SPECIES_KOKOLU, "put down by hand: sorted at once");
        Expect(HALUNA_BOX_HALUNA, 1, SPECIES_PALMAGON, "put down by hand: second");
        Expect(HALUNA_BOX_HALUNA, 6, SPECIES_NONE, "put down by hand: nothing left there");
    }
    if (f == 2420) { ScreenDump("sort_group"); Expect(HALUNA_BOX_HALUNA, 1, SPECIES_NONE, "two are in the hand"); }
    if (f == 2800)
    {
        ScreenDump("sort_group_placed");
        Expect(HALUNA_BOX_HALUNA, 0, SPECIES_KOKOLU, "group put down: sorted at once");
        Expect(HALUNA_BOX_HALUNA, 1, SPECIES_PALMAGON, "group put down: second");
        Expect(HALUNA_BOX_HALUNA, 2, SPECIES_FUNKINI, "group put down: third");
        Expect(HALUNA_BOX_HALUNA, 6, SPECIES_NONE, "group put down: nothing left there");
    }
    if (f == 3150) { ScreenDump("hisui_box"); sT.mode = MODE_DONE; sT.modeFrames = 0; }
    if (f >= 2200 && f < 2400)   // quick mode: hold A and mark the first two
        return A_BUTTON | ((f >= 2260 && f < 2263) ? DPAD_RIGHT : 0);
    for (i = 0; i < ARRAY_COUNT(sKeys); i++)
    {
        if (f >= sKeys[i].at && f < sKeys[i].at + 3)
            return sKeys[i].keys;
    }
    return 0;
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna boxes autotest (German)"); }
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
        u32 f = sT.modeFrames;
        if (f == 1)   // an old save: the HALUNA box is EXTRA 1 with other Pokemon, Haluna's live in ALOLA and elsewhere
        {
            Old();
            Put(HALUNA_BOX_HALUNA, 0, SPECIES_PIKACHU); Put(HALUNA_BOX_HALUNA, 5, SPECIES_MEWTWO); Put(HALUNA_BOX_HALUNA, 29, SPECIES_MAGMAROK);
            Put(HALUNA_BOX_ALOLA, 0, SPECIES_LITTEN); Put(HALUNA_BOX_ALOLA, 1, SPECIES_FUNKINI); Put(HALUNA_BOX_ALOLA, 7, SPECIES_KOKOLU);
            Put(HALUNA_BOX_EXTRA + 1, 3, SPECIES_PALMAGON); Put(HALUNA_BOX_KANTO, 0, SPECIES_BULBASAUR);
            HalunaBoxes_SortOldSave();
            Report("old save, 8 mons, 4 Haluna");
            Check(8, 4);
            if (GetBoxMonDataAt(HALUNA_BOX_HALUNA, 0, MON_DATA_SPECIES) != SPECIES_KOKOLU || GetBoxMonDataAt(HALUNA_BOX_HALUNA, 4, MON_DATA_SPECIES) != SPECIES_NONE)
                { LOG("FAIL: order"); Exit(1); }
            HalunaBoxes_SortOldSave();   // second time: nothing happens
            Check(8, 4);
            {
                struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][1];
                CreateRandomMonWithIVs(mon, SPECIES_KOKOLU, 5, 5);
                CopyMonToPC(mon);
                LOG("caught Kokolu -> box %d slot %d (9, 4)", gSpecialVar_MonBoxId, gSpecialVar_MonBoxPos);
                if (gSpecialVar_MonBoxId != HALUNA_BOX_HALUNA) { LOG("FAIL: wrong box"); Exit(1); }
                ZeroMonData(mon);
            }
            Check(9, 5);
            // a save with the HALUNA box but without the HISUI box
            Old();
            FlagSet(FLAG_HALUNA_BOX_SET_UP);
            FlagClear(FLAG_HALUNA_HISUI_BOX_SET_UP);
            StringCopy(GetBoxNamePtr(HALUNA_BOX_HALUNA), COMPOUND_STRING("HALUNA"));
            for (f = HALUNA_BOX_HISUI; f < TOTAL_BOXES_COUNT - 1; f++)
                ConvertIntToDecimalStringN(StringCopy(GetBoxNamePtr(f), COMPOUND_STRING("EXTRA ")), f - HALUNA_BOX_HISUI + 1, STR_CONV_MODE_LEFT_ALIGN, 1);
            Put(HALUNA_BOX_SINNOH, 0, SPECIES_TURTWIG); Put(HALUNA_BOX_SINNOH, 1, SPECIES_WYRDEER); Put(HALUNA_BOX_SINNOH, 2, SPECIES_GROWLITHE_HISUI);
            Put(HALUNA_BOX_HISUI, 4, SPECIES_PIKACHU); Put(HALUNA_BOX_HISUI, 17, SPECIES_ZORUA_HISUI); Put(HALUNA_BOX_HISUI + 1, 3, SPECIES_EEVEE);
            HalunaBoxes_SortOldSave();
            Report("save without the HISUI box");
            Check(6, 0);
            Expect(HALUNA_BOX_HISUI, 0, SPECIES_GROWLITHE_HISUI, "HISUI box");
            Expect(HALUNA_BOX_HISUI, 1, SPECIES_ZORUA_HISUI, "HISUI box");
            Expect(HALUNA_BOX_HISUI, 2, SPECIES_WYRDEER, "HISUI box");
            Expect(HALUNA_BOX_SINNOH, 0, SPECIES_TURTWIG, "Sinnoh stays");
            Expect(HALUNA_BOX_HISUI + 1, 3, SPECIES_EEVEE, "EXTRA box untouched");
            Expect(HALUNA_BOX_HISUI + 2, 4, SPECIES_PIKACHU, "old EXTRA 1 moved as a whole");
            HalunaBoxes_SortOldSave();
            Expect(HALUNA_BOX_HISUI + 2, 4, SPECIES_PIKACHU, "only once");
        }
        if (f > 2)   // every place taken, 40 Haluna Pokemon outside: 30 fit in, nobody gets lost
        {
            u32 b, p;
            Old();
            for (b = 0; b < TOTAL_BOXES_COUNT; b++)
                for (p = 0; p < IN_BOX_COUNT; p++)
                    Put(b, p, (b == HALUNA_BOX_ALOLA || (b == HALUNA_BOX_EXTRA && p < 10)) ? SPECIES_FUNKINI : SPECIES_PIKACHU);
            HalunaBoxes_SortOldSave();
            Report("full boxes");
            Check(TOTAL_BOXES_COUNT * IN_BOX_COUNT, 30);
            Old();
            sT.mode = MODE_PLACE; sT.modeFrames = 0;
        }
        break;
    }

    case MODE_PLACE:   // straight in the PC: put one down by deposit and one by hand
        keys = PlaceKeys();
        break;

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
