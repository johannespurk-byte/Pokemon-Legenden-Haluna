// Pokemon Legenden Haluna - headless autopilot that hunts the "empty text boxes after Route 1" bug.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot textbug.
// After every step (boot, Route 1 arrival, walking with wild battles, trainer battle, Pokemon
// Center) it opens a field message and checks where the letters end up: in the window's pixel
// buffer, in VRAM, and whether BG palette 15 still has the text colours.
#include "global.h"
#include "main.h"
#include "battle.h"
#include "battle_main.h"
#include "battle_setup.h"
#include "bg.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_message_box.h"
#include "field_screen_effect.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "gpu_regs.h"
#include "overworld.h"
#include "palette.h"
#include "pokemon.h"
#include "script.h"
#include "script_pokemon_util.h"
#include "string_util.h"
#include "text.h"
#include "window.h"
#include "constants/battle.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/map_groups.h"
#include "constants/opponents.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "wild_encounter.h"
#include "gba/isagbprint.h"
#include "../tools/haluna_test/screendump.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

enum { MODE_BOOT, MODE_STEP, MODE_CHECK, MODE_WALK, MODE_TRAINER, MODE_NURSE, MODE_DONE };
enum { STEP_BOOT, STEP_ROUTE1, STEP_WALK, STEP_TRAINER, STEP_CENTER, STEP_NURSE, STEP_END };

static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet;
    u8 mode, step, opened, problems, battles, sawBattle, checks, broken, checkPhase;
    u16 firstBroken;
} sT = {0};

static const u8 sTestText[] = _("TEXTTEST ABCDEFGHIJ\nabcdefghij 0123456789");

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }
static bool32 Locked(void) { return ArePlayerFieldControlsLocked(); }
static bool32 FieldFree(void) { return gMain.callback2 == CB2_Overworld && !Locked() && !InBattle(); }
static struct ObjectEvent *Player(void) { return &gObjectEvents[gPlayerAvatar.objectEventId]; }
static s16 PX(void) { return Player()->currentCoords.x - MAP_OFFSET; }
static s16 PY(void) { return Player()->currentCoords.y - MAP_OFFSET; }

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static const char *StepName(void)
{
    static const char *const names[] = {"boot", "route1", "walk", "trainer", "center", "nurse", "end"};
    return names[sT.step];
}

static const char *Tag(void)
{
    static char tag[32];
    const char *s = StepName();
    u32 n = 0;
    tag[n++] = 'c';
    tag[n++] = '0' + (sT.checks / 10) % 10;
    tag[n++] = '0' + sT.checks % 10;
    tag[n++] = '_';
    while (*s && n < 30)
        tag[n++] = *s++;
    tag[n] = 0;
    return tag;
}

// counts the pixels with colour index 2 (the dark text colour) in 4bpp tile data
static u32 CountDark(const u8 *p, u32 size)
{
    u32 i, n = 0;
    for (i = 0; i < size; i++)
    {
        if ((p[i] & 0xF) == 2) n++;
        if ((p[i] >> 4) == 2) n++;
    }
    return n;
}

static void Diagnose(void)
{
    u32 w = GetWindowAttribute(0, WINDOW_WIDTH), h = GetWindowAttribute(0, WINDOW_HEIGHT);
    u32 base = GetWindowAttribute(0, WINDOW_BASE_BLOCK);
    const u8 *buf = (const u8 *)GetWindowAttribute(0, WINDOW_TILE_DATA);
    u32 charBase = GetBgAttribute(0, BG_ATTR_CHARBASEINDEX);
    const u8 *vram = (const u8 *)(VRAM + charBase * 0x4000 + base * TILE_SIZE_4BPP);
    u32 size = w * h * TILE_SIZE_4BPP;
    u32 inBuf = buf ? CountDark(buf, size) : 0;
    u32 inVram = CountDark(vram, size);
    const u16 *pal = (const u16 *)PLTT + BG_PLTT_ID(15);
    bool32 palOk = pal[2] != pal[1] && gPlttBufferUnfaded[BG_PLTT_ID(15) + 2] != gPlttBufferUnfaded[BG_PLTT_ID(15) + 1];
    bool32 ok = inBuf > 50 && inVram > 50 && palOk;

    sT.checks++;
    LOG("CHECK %s: buffer %d dark px, vram %d dark px, pal15 hw %04x %04x %04x unfaded %04x %04x %04x, "
        "win0 %dx%d base %d buf %08x charbase %d, DISPCNT %04x BG0CNT %04x, disableTP %d fonts %08x, map %d.%d at %d,%d party0 %d -> %s",
        StepName(), inBuf, inVram, pal[1], pal[2], pal[3],
        gPlttBufferUnfaded[BG_PLTT_ID(15) + 1], gPlttBufferUnfaded[BG_PLTT_ID(15) + 2], gPlttBufferUnfaded[BG_PLTT_ID(15) + 3],
        w, h, base, (u32)buf, charBase, GetGpuReg(REG_OFFSET_DISPCNT), GetGpuReg(REG_OFFSET_BG0CNT),
        gDisableTextPrinters, (u32)gFonts,
        gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum, PX(), PY(),
        GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_SPECIES), ok ? "TEXT OK" : "TEXT MISSING");
    if (!ok)
    {
        if (!sT.broken)
            sT.firstBroken = sT.checks;
        sT.broken = TRUE;
        sT.problems++;
    }
    if (!ok || sT.checks <= 3 || sT.step >= STEP_CENTER)
        ScreenDump(Tag());
}

static void NextStep(void)
{
    sT.step++;
    sT.mode = MODE_STEP;
    sT.modeFrames = 0;
    sT.quiet = 0;
}

static void StartCheck(void)
{
    sT.mode = MODE_CHECK;
    sT.modeFrames = 0;
    sT.checkPhase = 0;
}

static void StartTrainerBattle(void)
{
    TRAINER_BATTLE_PARAM.opponentA = TRAINER_CALVIN_1;
    TRAINER_BATTLE_PARAM.opponentB = 0xFFFF;
    gBattleEnvironment = BattleSetup_GetEnvironmentId();
    BattleSetup_StartTrainerBattle_Debug();
}

u16 HalunaAutotest_Keys(u16 real)
{
    u16 keys = 0;
    (void)real;
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna text bug hunt"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 600000) { LOG("TIMEOUT step %d mode %d", sT.step, sT.mode); Exit(1); }
    {   // watch the font pointer: who wipes it?
        static EWRAM_DATA const void *sLastFonts = NULL;
        if (gFonts != sLastFonts)
        {
            u32 i, len1, len2, len3, len4;
            const u8 *tail = gStringVar1 + 0x00;
            char hex[2 * 0x80 + 1];
            static const char digits[] = "0123456789abcdef";
            for (len1 = 0; len1 < 0x200 && gStringVar1[len1] != EOS; len1++) ;
            for (len2 = 0; len2 < 0x200 && gStringVar2[len2] != EOS; len2++) ;
            for (len3 = 0; len3 < 0x200 && gStringVar3[len3] != EOS; len3++) ;
            for (len4 = 0; len4 < 0x400 && gStringVar4[len4] != EOS; len4++) ;
            for (i = 0; i < 0x80; i++) { hex[2 * i] = digits[tail[i] >> 4]; hex[2 * i + 1] = digits[tail[i] & 15]; }
            hex[0x100] = 0;
            LOG("FONTS %08x -> %08x at frame %d step %s mode %d cb2 %08x; strlen var1 %d var2 %d var3 %d var4 %d; var1: %s",
                (u32)sLastFonts, (u32)gFonts, sT.frame, StepName(), sT.mode, (u32)gMain.callback2, len1, len2, len3, len4, hex);
            sLastFonts = gFonts;
            LOG("FONTS change at nurse frame %d", sT.modeFrames);
        }
    }
    if (sT.mode == MODE_NURSE)
    {   // every message of the nurse scene, with the length of gStringVar1
        static EWRAM_DATA u32 sLastHash = 0;
        u32 h = 5381, i, len1;
        char out[120];
        for (i = 0; i < 400 && gStringVar4[i] != EOS; i++)
            h = h * 33 + gStringVar4[i];
        for (len1 = 0; len1 < 0x200 && gStringVar1[len1] != EOS; len1++) ;
        if (h != sLastHash)
        {
            u32 n = 0;
            const u8 *s;
            sLastHash = h;
            for (s = gStringVar4; *s != EOS && n + 1 < sizeof(out); s++)
            {
                u8 c = *s;
                char o = '?';
                if (c == 0) o = ' ';
                else if (c >= 0xBB && c <= 0xD4) o = 'A' + (c - 0xBB);
                else if (c >= 0xD5 && c <= 0xEE) o = 'a' + (c - 0xD5);
                else if (c >= 0xA1 && c <= 0xAA) o = '0' + (c - 0xA1);
                else if (c == 0xFE || c == 0xFA || c == 0xFB) o = ' ';
                else if (c == 0xFC || c == 0xFD) { s++; continue; }
                out[n++] = o;
            }
            out[n] = 0;
            LOG("  nurse frame %d: var1 len %d fonts %08x text \"%s\"", sT.modeFrames, len1, (u32)gFonts, out);
        }
    }

    switch (sT.mode)
    {
    case MODE_BOOT:
        if (FieldFree())
        {
            if (++sT.quiet > 90) { LOG("new game ready after %d frames", sT.frame); sT.step = STEP_BOOT; StartCheck(); }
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

    // a field message, wait until it is printed, look where the letters are, close it
    case MODE_CHECK:
        if (sT.checkPhase == 0)
        {
            if (!FieldFree()) { sT.modeFrames = 0; keys = (sT.frame % 16 < 4) ? A_BUTTON : 0; break; }
            if (sT.modeFrames < 30) break;
            LockPlayerFieldControls();
            ShowFieldMessage(sTestText);
            sT.checkPhase = 1;
            sT.modeFrames = 0;
        }
        else if (sT.checkPhase == 1)
        {
            if (sT.modeFrames < 240) break;
            Diagnose();
            HideFieldMessageBox();
            sT.checkPhase = 2;
            sT.modeFrames = 0;
        }
        else if (sT.modeFrames > 30)
        {
            UnlockPlayerFieldControls();
            if (sT.step == STEP_WALK && sT.modeFrames < 1000)
            {   // back to walking until the walk is long enough
                sT.mode = MODE_WALK;
                sT.modeFrames = 0;
            }
            else
                NextStep();
        }
        break;

    case MODE_STEP:
        if (!FieldFree() && sT.step != STEP_END) { keys = (sT.frame % 16 < 4) ? A_BUTTON : 0; break; }
        switch (sT.step)
        {
        case STEP_ROUTE1:
            LOG("STEP route1: starter KOKOLU level 30, warp to Route 1");
            FlagSet(FLAG_SYS_POKEMON_GET);
            FlagSet(FLAG_HALUNA_RECEIVED_STARTER);
            VarSet(VAR_HALUNA_STORY, 2);
            ZeroPlayerPartyMons();
            ScriptGiveMon(SPECIES_KOKOLU, 30, ITEM_NONE);
            gSaveBlock2Ptr->optionsBattleStyle = OPTIONS_BATTLE_STYLE_SET;
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 14, 20);
            DoWarp();
            sT.mode = MODE_WALK; sT.modeFrames = 0; sT.quiet = 0;
            break;
        case STEP_WALK:
            sT.mode = MODE_WALK; sT.modeFrames = 0;
            break;
        case STEP_TRAINER:
            LOG("STEP trainer: battle against TRAINER_CALVIN_1");
            StartTrainerBattle();
            sT.mode = MODE_TRAINER; sT.modeFrames = 0; sT.sawBattle = FALSE;
            break;
        case STEP_CENTER:
            LOG("STEP center: warp to the Palmenhain Pokemon Center, in front of the nurse");
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), MAP_NUM(MAP_HALUNA_PALMENHAIN_POKEMON_CENTER_1F), WARP_ID_NONE, 7, 4);
            DoWarp();
            sT.mode = MODE_WALK; sT.modeFrames = 0; sT.quiet = 0;
            break;
        case STEP_NURSE:
            LOG("STEP nurse: talk to the nurse");
            sT.mode = MODE_NURSE; sT.modeFrames = 0;
            break;
        default:
            LOG("FINAL: %d problems, %d checks, first broken check %d", sT.problems, sT.checks, sT.firstBroken);
            sT.mode = MODE_DONE; sT.modeFrames = 0;
            break;
        }
        break;

    // arrival (route 1 / center) and walking with wild battles on Route 1
    case MODE_WALK:
        if (InBattle())
        {
            if (!sT.sawBattle) { sT.sawBattle = TRUE; sT.battles++; LOG("    wild battle %d species %d", sT.battles, GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_SPECIES)); }
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            break;
        }
        sT.sawBattle = FALSE;
        if (gMain.callback2 != CB2_Overworld)
            break;
        if (Locked())
        {
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            break;
        }
        if (sT.step == STEP_ROUTE1 || sT.step == STEP_CENTER)
        {   // just arrived: check right away
            if (++sT.quiet > 60)
                StartCheck();
            break;
        }
        // STEP_WALK: stroll through the grass; a check every 1500 frames
        if (sT.modeFrames % 1500 == 0)
        {
            StartCheck();
            break;
        }
        if (sT.battles >= 4 && sT.modeFrames > 1000)
        {
            LOG("  walked with %d wild battles", sT.battles);
            NextStep();
            break;
        }
        if (sT.modeFrames % 700 == 350 && (PX() < 10 || PX() > 18 || PY() < 16 || PY() > 24))
        {
            SetWarpDestination(MAP_GROUP(MAP_HALUNA_ROUTE_1), MAP_NUM(MAP_HALUNA_ROUTE_1), WARP_ID_NONE, 14, 20);
            DoWarp();
            break;
        }
        switch ((sT.modeFrames / 48) % 4)
        {
        case 0: keys = DPAD_UP; break;
        case 1: keys = DPAD_LEFT; break;
        case 2: keys = DPAD_DOWN; break;
        default: keys = DPAD_RIGHT; break;
        }
        if (sT.frame > 200000)
        {
            LOG("  PROBLEM: walk took too long (%d battles)", sT.battles);
            sT.problems++;
            NextStep();
        }
        break;

    case MODE_TRAINER:
        if (InBattle())
        {
            sT.sawBattle = TRUE;
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            break;
        }
        if (!sT.sawBattle || !FieldFree())
        {
            keys = (sT.modeFrames % 16 < 4) ? A_BUTTON : 0;
            if (sT.modeFrames > 20000) { LOG("  PROBLEM: trainer battle hangs"); sT.problems++; StartCheck(); }
            break;
        }
        if (++sT.quiet > 60)
            StartCheck();
        break;

    // the real nurse script: face up, A, then no keys until the YES/NO box stands
    case MODE_NURSE:
        if (sT.modeFrames < 20)
            keys = DPAD_UP;
        else if (sT.modeFrames == 60)
            keys = A_BUTTON;
        else if (sT.modeFrames > 60 && sT.modeFrames < 900 && sT.modeFrames % 40 == 0 && sT.modeFrames < 700)
            keys = A_BUTTON;   // next pages of the greeting
        else if (sT.modeFrames == 900)
        {
            Diagnose();
            keys = 0;
        }
        else if (sT.modeFrames > 900 && sT.modeFrames < 1400)
            keys = (sT.modeFrames % 30 < 4) ? B_BUTTON : 0;
        else if (sT.modeFrames >= 1400)
            NextStep();
        break;

    case MODE_DONE:
        if (sT.modeFrames > 60)
        {
            LOG("DONE");
            Exit(sT.problems ? 1 : 0);
        }
        break;
    }
    return keys;
}
