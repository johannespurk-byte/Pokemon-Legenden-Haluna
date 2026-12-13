#ifndef GUARD_HALUNA_DIFFICULTY_H
#define GUARD_HALUNA_DIFFICULTY_H

// Pokemon Legenden Haluna - difficulty option (src/haluna_difficulty.c), gSaveBlock2Ptr->optionsDifficulty.
// Normal is 0, so save files from before this option play on normal.
enum HalunaDifficulty
{
    HALUNA_DIFFICULTY_NORMAL,
    HALUNA_DIFFICULTY_EASY,
    HALUNA_DIFFICULTY_HARD,
    HALUNA_DIFFICULTY_COUNT,
};

enum HalunaDifficulty HalunaDifficulty_Get(void);
enum HalunaDifficulty HalunaDifficulty_FromRow(u32 row);   // menus show easy, normal, hard
u32 HalunaDifficulty_ToRow(enum HalunaDifficulty difficulty);
u32 HalunaDifficulty_AdjustLevel(u32 level);
void HalunaDifficulty_AdjustTrainerMon(struct Pokemon *mon);
u32 HalunaDifficulty_AdjustMoney(u32 money);
s32 HalunaDifficulty_AdjustAura(s32 stage);

#endif // GUARD_HALUNA_DIFFICULTY_H
