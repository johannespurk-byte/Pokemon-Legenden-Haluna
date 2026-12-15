// Pokemon Legenden Haluna - headless autopilot: every Z-Move once, then the island power.
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot zanim.
// Checks that START turns the move into the right Z-Move and that its animation plays, and dumps the
// move menu (full German name), the activation and the animation: render_dump.py makes pictures of them.
#include "global.h"
#include "battle_anim.h"
#include "main.h"
#include "battle.h"
#include "battle_gimmick.h"
#include "battle_z_move.h"
#include "battle_controllers.h"
#include "move.h"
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
#include "constants/abilities.h"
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

enum { MODE_BOOT, MODE_SCENE, MODE_SETUP, MODE_BATTLE };
static EWRAM_DATA struct {
    u32 frame, modeFrames, quiet, next, animStart;
    u8 mode, opened, round, anims, animOn, fails, over, waitMenu, tries, chosen;
} sT = {0};

#define FIRST_ROUND 0   // for a quick look at a single round

struct Round { u16 species, item, move, zmove; };
static const struct Round sRounds[] =
{
    {SPECIES_LAPRAS, ITEM_NORMALIUM_Z, MOVE_BODY_SLAM, MOVE_BREAKNECK_BLITZ},
    {SPECIES_LAPRAS, ITEM_FIGHTINIUM_Z, MOVE_BRICK_BREAK, MOVE_ALL_OUT_PUMMELING},
    {SPECIES_LAPRAS, ITEM_FLYINIUM_Z, MOVE_DRILL_PECK, MOVE_SUPERSONIC_SKYSTRIKE},
    {SPECIES_LAPRAS, ITEM_POISONIUM_Z, MOVE_SLUDGE_BOMB, MOVE_ACID_DOWNPOUR},
    {SPECIES_LAPRAS, ITEM_GROUNDIUM_Z, MOVE_EARTHQUAKE, MOVE_TECTONIC_RAGE},
    {SPECIES_LAPRAS, ITEM_ROCKIUM_Z, MOVE_ROCK_SLIDE, MOVE_CONTINENTAL_CRUSH},
    {SPECIES_LAPRAS, ITEM_BUGINIUM_Z, MOVE_X_SCISSOR, MOVE_SAVAGE_SPIN_OUT},
    {SPECIES_LAPRAS, ITEM_GHOSTIUM_Z, MOVE_SHADOW_BALL, MOVE_NEVER_ENDING_NIGHTMARE},
    {SPECIES_LAPRAS, ITEM_STEELIUM_Z, MOVE_IRON_HEAD, MOVE_CORKSCREW_CRASH},
    {SPECIES_LAPRAS, ITEM_FIRIUM_Z, MOVE_FLAMETHROWER, MOVE_INFERNO_OVERDRIVE},
    {SPECIES_LAPRAS, ITEM_WATERIUM_Z, MOVE_SURF, MOVE_HYDRO_VORTEX},
    {SPECIES_LAPRAS, ITEM_GRASSIUM_Z, MOVE_ENERGY_BALL, MOVE_BLOOM_DOOM},
    {SPECIES_LAPRAS, ITEM_ELECTRIUM_Z, MOVE_THUNDERBOLT, MOVE_GIGAVOLT_HAVOC},
    {SPECIES_LAPRAS, ITEM_PSYCHIUM_Z, MOVE_PSYCHIC, MOVE_SHATTERED_PSYCHE},
    {SPECIES_LAPRAS, ITEM_ICIUM_Z, MOVE_ICE_BEAM, MOVE_SUBZERO_SLAMMER},
    {SPECIES_LAPRAS, ITEM_DRAGONIUM_Z, MOVE_DRAGON_CLAW, MOVE_DEVASTATING_DRAKE},
    {SPECIES_LAPRAS, ITEM_DARKINIUM_Z, MOVE_CRUNCH, MOVE_BLACK_HOLE_ECLIPSE},
    {SPECIES_LAPRAS, ITEM_FAIRIUM_Z, MOVE_MOONBLAST, MOVE_TWINKLE_TACKLE},
    {SPECIES_PIKACHU, ITEM_PIKANIUM_Z, MOVE_VOLT_TACKLE, MOVE_CATASTROPIKA},
    {SPECIES_PIKACHU_ORIGINAL, ITEM_PIKASHUNIUM_Z, MOVE_THUNDERBOLT, MOVE_10000000_VOLT_THUNDERBOLT},
    {SPECIES_RAICHU_ALOLA, ITEM_ALORAICHIUM_Z, MOVE_THUNDERBOLT, MOVE_STOKED_SPARKSURFER},
    {SPECIES_EEVEE, ITEM_EEVIUM_Z, MOVE_LAST_RESORT, MOVE_EXTREME_EVOBOOST},
    {SPECIES_SNORLAX, ITEM_SNORLIUM_Z, MOVE_GIGA_IMPACT, MOVE_PULVERIZING_PANCAKE},
    {SPECIES_MEW, ITEM_MEWNIUM_Z, MOVE_PSYCHIC, MOVE_GENESIS_SUPERNOVA},
    {SPECIES_DECIDUEYE, ITEM_DECIDIUM_Z, MOVE_SPIRIT_SHACKLE, MOVE_SINISTER_ARROW_RAID},
    {SPECIES_INCINEROAR, ITEM_INCINIUM_Z, MOVE_DARKEST_LARIAT, MOVE_MALICIOUS_MOONSAULT},
    {SPECIES_PRIMARINA, ITEM_PRIMARIUM_Z, MOVE_SPARKLING_ARIA, MOVE_OCEANIC_OPERETTA},
    {SPECIES_LYCANROC_MIDDAY, ITEM_LYCANIUM_Z, MOVE_STONE_EDGE, MOVE_SPLINTERED_STORMSHARDS},
    {SPECIES_MIMIKYU_DISGUISED, ITEM_MIMIKIUM_Z, MOVE_PLAY_ROUGH, MOVE_LETS_SNUGGLE_FOREVER},
    {SPECIES_KOMMO_O, ITEM_KOMMONIUM_Z, MOVE_CLANGING_SCALES, MOVE_CLANGOROUS_SOULBLAZE},
    {SPECIES_TIKIVOLT, ITEM_TAPUNIUM_Z, MOVE_NATURES_MADNESS, MOVE_GUARDIAN_OF_ALOLA},
    {SPECIES_SOLGALEO, ITEM_SOLGANIUM_Z, MOVE_SUNSTEEL_STRIKE, MOVE_SEARING_SUNRAZE_SMASH},
    {SPECIES_LUNALA, ITEM_LUNALIUM_Z, MOVE_MOONGEIST_BEAM, MOVE_MENACING_MOONRAZE_MAELSTROM},
    {SPECIES_NECROZMA_DUSK_MANE, ITEM_ULTRANECROZIUM_Z, MOVE_PHOTON_GEYSER, MOVE_LIGHT_THAT_BURNS_THE_SKY},
    {SPECIES_MARSHADOW, ITEM_MARSHADIUM_Z, MOVE_SPECTRAL_THIEF, MOVE_SOUL_STEALING_7_STAR_STRIKE},
    {SPECIES_LAPRAS, ITEM_NONE, MOVE_SURF, MOVE_TITAN_SWELL},
};

static void Dump(const char *what, u32 n)
{
    char tag[16];
    u32 i = 0;
    tag[i++] = '0' + sT.round / 10;
    tag[i++] = '0' + sT.round % 10;
    tag[i++] = '_';
    while (*what)
        tag[i++] = *what++;
    tag[i++] = '0' + n;
    tag[i] = 0;
    ScreenDump(tag);
}

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static bool32 InBattle(void) { return gMain.callback2 == BattleMainCB2; }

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
    if (!sT.opened) { MgbaOpen(); sT.opened = TRUE; LOG("Haluna Z-Move animation autotest (German)"); }
    gSaveBlock2Ptr->optionsLanguage = 1;
    sT.frame++; sT.modeFrames++;
    if (sT.frame > 400000) { LOG("TIMEOUT mode=%d round=%d", sT.mode, sT.round); Exit(1); }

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
            sT.mode = MODE_SETUP; sT.modeFrames = 0; sT.round = FIRST_ROUND;
        }
        break;

    case MODE_SETUP:
    {
        const struct Round *r = &sRounds[sT.round];
        if (gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked())
        {
            sT.quiet = 0;
            keys = (sT.modeFrames % 24 < 4) ? B_BUTTON : 0;
            break;
        }
        if (++sT.quiet < 60)
            break;
        if (sT.round == ARRAY_COUNT(sRounds))
        {
            LOG("%s: %d problems", sT.fails ? "FAIL" : "DONE", sT.fails);
            Exit(sT.fails != 0);
        }
        FlagSet(FLAG_BADGE08_GET);
        FlagSet(FLAG_SYS_POKEMON_GET);
        ZeroPlayerPartyMons();
        if (!CheckBagHasItem(ITEM_Z_POWER_RING, 1))
            AddBagItem(ITEM_Z_POWER_RING, 1);
        ScriptGiveMon(r->species, 60, r->item);
        SetMoves(&gParties[B_TRAINER_PLAYER][0], r->move, MOVE_SWIFT);
        CreateScriptedWildMon(SPECIES_MEW, 100, ITEM_NONE);   // no immunities
        SetMoves(&gParties[B_TRAINER_OPPONENT_A][0], MOVE_SPLASH, MOVE_NONE);
        BattleSetup_StartScriptedWildBattle();
        sT.mode = MODE_BATTLE; sT.modeFrames = 0; sT.next = 0;
        sT.anims = sT.animOn = sT.over = sT.waitMenu = sT.tries = sT.chosen = 0;
        break;
    }

    case MODE_BATTLE:
    {
        const struct Round *r = &sRounds[sT.round];
        enum Gimmick want = r->zmove >= FIRST_ISLAND_MOVE ? GIMMICK_ISLAND : GIMMICK_Z_MOVE;
        bool32 menu;
        u32 t, hp = 1;
        if (r->species == SPECIES_NECROZMA_DUSK_MANE && gBattleMons[0].species == r->species)
            want = GIMMICK_ULTRA_BURST;   // the first turn
        if (!InBattle())
        {
            if (sT.modeFrames > 600)
            {
                if (!sT.over) { LOG("PROBLEM: round %d: battle ended early", sT.round); sT.fails++; }
                sT.round++; sT.mode = MODE_SETUP; sT.modeFrames = 0; sT.quiet = 0;
            }
            else
                keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0;
            break;
        }
        if (sT.modeFrames > 15000) { LOG("TIMEOUT in battle, round %d", sT.round); Dump("stuck", 0); Exit(1); }
        if (want == GIMMICK_ISLAND && sT.modeFrames < 300)
            gBattleStruct->halunaIslandGauge[B_SIDE_PLAYER] = 100;
        gBattleMons[1].defense = gBattleMons[1].spDefense = sT.over ? 10 : 9999;
        gBattleMons[1].ability = ABILITY_ILLUMINATE;   // not Water Absorb and the like

        // the animations of the Z-Move: 1 = activation, 2 = the move itself
        if (sT.chosen && !sT.over && gCurrentMove == r->zmove)
        {
            if (gAnimScriptActive && !sT.animOn)
            {
                sT.animOn = TRUE; sT.anims++; sT.animStart = sT.modeFrames;
                if (sT.anims == 2 && gAnimMoveIndex != r->zmove) { LOG("PROBLEM: animation of move %d, wanted %d", gAnimMoveIndex, r->zmove); sT.fails++; }
            }
            t = sT.modeFrames - sT.animStart;
            if (sT.animOn && sT.anims == 1 && t == 70) Dump("act", 0);
            if (sT.animOn && sT.anims == 2 && (t == 1 || t == 40 || t == 80 || t == 120 || t == 160)) Dump("move", t / 40);
            if (!gAnimScriptActive && sT.animOn)
            {
                sT.animOn = FALSE;
                LOG("  round %d move %d: animation %d lasted %d frames", sT.round, r->zmove, sT.anims, t);
                if (sT.anims <= 2 && t < 40) { LOG("PROBLEM: too short"); sT.fails++; }
            }
        }

        menu = gBattlerControllerFuncs[0] == HandleInputChooseMove && (gBattleControllerExecFlags & 1);
        if (!menu) { sT.waitMenu = 0; keys = (sT.modeFrames % 30 < 4) ? A_BUTTON : 0; break; }
        if (sT.chosen && !sT.over)
        {
            if (sT.anims < 2) { LOG("PROBLEM: round %d: only %d animations", sT.round, sT.anims); sT.fails++; }
            gBattleMons[1].hp = 1;
            SetMonData(GetBattlerMon(1), MON_DATA_HP, &hp);
            sT.over = TRUE;
        }
        if (sT.waitMenu < 200) sT.waitMenu++;
        if (sT.waitMenu < 20 || sT.modeFrames < sT.next)
            break;
        sT.next = sT.modeFrames + 30;
        if (sT.over)   // Swift ends it
        {
            keys = gMoveSelectionCursor[0] == 1 ? A_BUTTON : DPAD_RIGHT;
            break;
        }
        if (!(gBattleStruct->gimmick.playerSelect && gBattleStruct->gimmick.usableGimmick[0] == want))
        {
            if (++sT.tries > 6) { LOG("PROBLEM: round %d: cannot select", sT.round); Dump("select", 0); Exit(1); }
            keys = START_BUTTON; sT.next += 30;
            break;
        }
        if (want == GIMMICK_ULTRA_BURST)
        {
            LOG("  round %d: Ultra Burst", sT.round);
            keys = A_BUTTON; sT.tries = 0;
            break;
        }
        if (GetUsableZMove(0, r->move) != r->zmove) { LOG("PROBLEM: round %d gives move %d", sT.round, GetUsableZMove(0, r->move)); sT.fails++; }
        Dump("menu", 0);
        keys = A_BUTTON; sT.chosen = TRUE;
        break;
    }
    }
    return keys;
}
