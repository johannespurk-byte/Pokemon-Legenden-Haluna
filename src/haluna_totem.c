// Pokemon Legenden Haluna: the TOTEM POKeMON of the eight island trials.
//
// setwildbattle builds an ordinary wild Pokemon with its last four level-up moves. HalunaSetUpTotem
// (right behind it, VAR_0x8004 = number of the trial) turns it into a boss: chosen moves, a held item,
// perfect IVs, HP EVs and the highest level of the player's party plus a bonus. The level of
// setwildbattle is the minimum. The aura comes from settotemboost, and while FLAG_HALUNA_TOTEM_BATTLE
// is set the totem fights with the trainer AI (IsWildMonSmart).
#include "global.h"
#include "haluna_difficulty.h"
#include "event_data.h"
#include "level_scaling.h"
#include "pokemon.h"
#include "battle.h"
#include "constants/battle.h"
#include "constants/items.h"
#include "constants/moves.h"

struct HalunaTotem
{
    u16 item;
    u8 bonus;          // levels above the player's highest Pokemon
    u16 moves[MAX_MON_MOVES];
};

static const struct HalunaTotem sTotems[] =
{
    {ITEM_ORAN_BERRY,      0, {MOVE_BUBBLE, MOVE_BUG_BITE, MOVE_BITE, MOVE_AQUA_RING}},                 // Araquanid
    {ITEM_SITRUS_BERRY,    1, {MOVE_BULLDOZE, MOVE_OMINOUS_WIND, MOVE_GIGA_DRAIN, MOVE_SHORE_UP}},      // Palossand
    {ITEM_SITRUS_BERRY,    1, {MOVE_FLAME_BURST, MOVE_VENOSHOCK, MOVE_TOXIC, MOVE_DRAGON_PULSE}},       // Salazzle
    {ITEM_SITRUS_BERRY,    2, {MOVE_DUAL_WINGBEAT, MOVE_CRUSH_CLAW, MOVE_SUPERPOWER, MOVE_ROCK_SLIDE}}, // Braviary
    {ITEM_LEFTOVERS,       2, {MOVE_LEAF_BLADE, MOVE_X_SCISSOR, MOVE_BRICK_BREAK, MOVE_SYNTHESIS}},     // Lurantis
    {ITEM_WEAKNESS_POLICY, 2, {MOVE_ROCK_SLIDE, MOVE_EARTHQUAKE, MOVE_HEAVY_SLAM, MOVE_BODY_PRESS}},    // Stonjourner
    {ITEM_LEFTOVERS,       3, {MOVE_PSYCHIC, MOVE_MOONBLAST, MOVE_THUNDERBOLT, MOVE_CALM_MIND}},        // Gardevoir
    {ITEM_LIFE_ORB,        3, {MOVE_PLAY_ROUGH, MOVE_SHADOW_CLAW, MOVE_DRAIN_PUNCH, MOVE_SWORDS_DANCE}}, // Mimikyu
};

void HalunaSetUpTotem(void)
{
    struct Pokemon *mon = &gParties[B_TRAINER_OPPONENT_A][0];
    u32 trial = gSpecialVar_0x8004 - 1;
    u32 i;
    u16 item;
    u8 iv = MAX_PER_STAT_IVS, hpEv;

    if (trial >= ARRAY_COUNT(sTotems))
        return;
    gSpecialVar_0x8004 = sTotems[trial].bonus;
    HalunaScaleWildBattle();

    // settotemboost has already queued the aura
    for (i = 0; i < ARRAY_COUNT(gQueuedStatBoosts[0].statChanges); i++)
    {
        struct QueuedStatBoost *aura = &gQueuedStatBoosts[B_BATTLER_1];
        if (aura->stats & (1 << i))
            aura->statChanges[i] = HalunaDifficulty_AdjustAura(aura->statChanges[i]);
    }

    for (i = 0; i < NUM_STATS; i++)
        SetMonData(mon, MON_DATA_HP_IV + i, &iv);
    hpEv = 28 * (trial + 1);
    SetMonData(mon, MON_DATA_HP_EV, &hpEv);
    CalculateMonStats(mon);
    item = sTotems[trial].item;
    SetMonData(mon, MON_DATA_HELD_ITEM, &item);
    for (i = 0; i < MAX_MON_MOVES; i++)
        SetMonMoveSlot(mon, sTotems[trial].moves[i], i);
}
