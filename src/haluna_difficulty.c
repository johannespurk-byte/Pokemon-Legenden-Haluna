// Pokemon Legenden Haluna: the difficulty option (chosen before the professor's speech, changeable in
// the option menu at any time).
//
//              trainers, totems, quest bosses, legendaries   AI                    else
//   easy       1 to 7 levels lower                           simple                no potions, weaker aura
//   normal     the game as it is
//   hard       1 to 6 levels higher                          3 islands ahead       perfect IVs, stronger aura, +50% prize money
//
// Ordinary wild Pokemon stay the same. The AI part is in haluna_battle.c and battle_ai_main.c.
#include "global.h"
#include "haluna_difficulty.h"
#include "pokemon.h"

enum HalunaDifficulty HalunaDifficulty_Get(void)
{
    if (TESTING || gSaveBlock2Ptr->optionsDifficulty >= HALUNA_DIFFICULTY_COUNT)
        return HALUNA_DIFFICULTY_NORMAL;
    return gSaveBlock2Ptr->optionsDifficulty;
}

static const u8 sRows[HALUNA_DIFFICULTY_COUNT] = {HALUNA_DIFFICULTY_EASY, HALUNA_DIFFICULTY_NORMAL, HALUNA_DIFFICULTY_HARD};

enum HalunaDifficulty HalunaDifficulty_FromRow(u32 row)
{
    return sRows[row];
}

u32 HalunaDifficulty_ToRow(enum HalunaDifficulty difficulty)
{
    u32 row;

    for (row = 0; row < ARRAY_COUNT(sRows); row++)
    {
        if (sRows[row] == difficulty)
            return row;
    }
    return 1;
}

u32 HalunaDifficulty_AdjustLevel(u32 level)
{
    switch (HalunaDifficulty_Get())
    {
    case HALUNA_DIFFICULTY_EASY:
        level -= min(level - 1, 1 + level / 15);
        break;
    case HALUNA_DIFFICULTY_HARD:
        if (level >= 10)   // the first battles with a single starter stay fair
            level += 1 + level / 20;
        break;
    default:
        break;
    }
    return min(level, MAX_LEVEL);
}

void HalunaDifficulty_AdjustTrainerMon(struct Pokemon *mon)
{
    u32 i;
    u8 iv = MAX_PER_STAT_IVS;

    if (HalunaDifficulty_Get() != HALUNA_DIFFICULTY_HARD)
        return;
    for (i = 0; i < NUM_STATS; i++)
        SetMonData(mon, MON_DATA_HP_IV + i, &iv);
    CalculateMonStats(mon);
}

u32 HalunaDifficulty_AdjustMoney(u32 money)
{
    if (HalunaDifficulty_Get() == HALUNA_DIFFICULTY_HARD)
        money += money / 2;
    return money;
}

s32 HalunaDifficulty_AdjustAura(s32 stage)
{
    switch (HalunaDifficulty_Get())
    {
    case HALUNA_DIFFICULTY_EASY:
        return min(stage, 1);
    case HALUNA_DIFFICULTY_HARD:
        return stage + 1;
    default:
        return stage;
    }
}
