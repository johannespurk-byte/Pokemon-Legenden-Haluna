// Pokemon Legenden Haluna - headless autopilot for Terastallization and Mega Evolution.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot gimmick:
// battle 1: Pikachu with the TERA ORB (charged flag set) vs. a Magikarp - the Tera trigger must be
// offered, START + A must terastallize, and the orb's charge must be used up.
// battle 2: Gyarados holding a Gyaradosite with the MEGA RING - it must Mega Evolve.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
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

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE, MODE_DONE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, lastHash, nextDump;
    u8 mode, opened, round, toggled, shown, used, ok[2];
    u32 lastCb, usedAt;
} sT = {0};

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

// the gimmick trigger button is shown (and not sliding out) only in the move menu
static bool32 InMoveMenu(void)
{
    u8 id = gBattleStruct->gimmick.triggerSpriteId;
    return id != 0xFF && IsGimmickTriggerSpriteActive() && !gSprites[id].data[1];
}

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
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna Tera / Mega autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 60000) { LOG("TIMEOUT mode=%d round=%d", sT.mode, sT.round); Exit(1); }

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
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][0];
        // back in the overworld after battle 1: wait until the field is free again
        if (gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? B_BUTTON : 0;
            break;
        }
        if (++sT.quiet < 60)
            break;
        FlagSet(FLAG_BADGE08_GET);   // so the level 50 test Pokemon obey
        ZeroPlayerPartyMons();
        FlagSet(FLAG_SYS_POKEMON_GET);
        if (sT.round == 0)
        {
            ScriptGiveMon(SPECIES_PIKACHU, 50, ITEM_NONE);
            SetMoves(mon, MOVE_THUNDERBOLT, MOVE_NONE);
            AddBagItem(ITEM_TERA_ORB, 1);
            FlagSet(FLAG_HALUNA_TERA_ORB_CHARGED);
            LOG("battle 1: Pikachu Lv50 + TERA ORB (charged=%d) vs. Magikarp Lv5", IsTeraOrbCharged());
        }
        else
        {
            RemoveBagItem(ITEM_TERA_ORB, 1);   // only the Mega trigger now
            ScriptGiveMon(SPECIES_GYARADOS, 50, ITEM_GYARADOSITE);
            SetMoves(mon, MOVE_WATERFALL, MOVE_NONE);
            AddBagItem(ITEM_MEGA_RING, 1);
            LOG("battle 2: Gyarados Lv50 @ Gyaradosite + MEGA RING vs. Magikarp Lv5");
        }
        CreateScriptedWildMon(SPECIES_MAGIKARP, 5, ITEM_NONE);
        SetMoves(&gParties[B_TRAINER_OPPONENT_A][0], MOVE_SPLASH, MOVE_NONE);
        BattleSetup_StartScriptedWildBattle();
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.toggled = sT.shown = sT.used = 0;
        break;
    }

    case MODE_BATTLE:
    {
        enum Gimmick want = sT.round == 0 ? GIMMICK_TERA : GIMMICK_MEGA;
        if (!InBattle())
        {
            if (sT.modeFrames > 600)
            {
                LOG("battle %d over: %s", sT.round + 1, sT.ok[sT.round] ? "OK" : "FAIL");
                if (sT.round == 0)
                    LOG("  orb charged after the battle: %d (0 = used up)", IsTeraOrbCharged());
                if (++sT.round == 2)
                {
                    LOG(sT.ok[0] && sT.ok[1] ? "DONE" : "FAIL");
                    Exit(sT.ok[0] && sT.ok[1] ? 0 : 1);
                }
                sT.mode = MODE_SETUP; sT.modeFrames = 0; sT.quiet = 0;
            }
            break;
        }
        LogText(gDisplayedStringBattle);
        if (!sT.used && HasTrainerUsedGimmick(0, want))
        {
            sT.used = TRUE; sT.usedAt = sT.modeFrames;
            LOG("  gimmick %d used at frame %d", want, sT.modeFrames);
        }
        if (sT.used && !sT.ok[sT.round] && sT.modeFrames == sT.usedAt + 200)
        {
            if (sT.round == 0)
            {
                sT.ok[0] = GetActiveGimmick(0) == GIMMICK_TERA;
                LOG("  active gimmick %d, tera type %d", GetActiveGimmick(0), GetBattlerTeraType(0));
                ScreenDump("tera_done");
            }
            else
            {
                sT.ok[1] = gBattleMons[0].species == SPECIES_GYARADOS_MEGA;
                LOG("  battler species %d (Mega Gyarados = %d)", gBattleMons[0].species, SPECIES_GYARADOS_MEGA);
                ScreenDump("mega_done");
            }
        }
        if (InMoveMenu() && !sT.used)
        {
            if (!sT.toggled)
            {
                LOG("  move menu: usable gimmick %d (want %d)", gBattleStruct->gimmick.usableGimmick[0], want);
                sT.toggled = TRUE; sT.quiet = sT.modeFrames;
            }
            if (gBattleStruct->gimmick.usableGimmick[0] != want)
            {
                LOG("FAIL: wrong gimmick offered");
                Exit(1);
            }
            if (!gBattleStruct->gimmick.playerSelect)
            {
                if (sT.modeFrames - sT.quiet == 30)
                    ScreenDump(sT.round == 0 ? "tera_menu" : "mega_menu");
                if (sT.modeFrames - sT.quiet >= 40)
                    keys = (sT.modeFrames % 30 < 4) ? START_BUTTON : 0;
            }
            else
            {
                if (!sT.shown) { sT.shown = TRUE; sT.quiet = sT.modeFrames; }
                if (sT.modeFrames - sT.quiet == 30)
                    ScreenDump(sT.round == 0 ? "tera_toggled" : "mega_toggled");
                if (sT.modeFrames - sT.quiet >= 40)
                    keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
            }
            break;
        }
        keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
        break;
    }
    }
    return keys;
}
