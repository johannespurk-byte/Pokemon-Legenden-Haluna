#include "global.h"
#include "battle.h"
#include "event_data.h"
#include "caps.h"
#include "pokemon.h"
#include "string_util.h"
#include "constants/vars.h"


#define CHAMPION_LEVEL_CAP  70
#define POSTGAME_CAP_STEP    5

// Haluna, after the League: +5 for each island act against Team Ebb (Sturmfels, Mondgrotte, Glasstrand),
// then +5 for each finished story after it (rifts, legends, treasure map), up to level 100
static u32 GetPostgameLevelCap(void)
{
    u32 steps = min(VarGet(VAR_HALUNA_FLOOD), 3);

    if (VarGet(VAR_HALUNA_RIFT) >= 4)
        steps++;
    if (VarGet(VAR_HALUNA_LEGEND) >= 3)
        steps++;
    if (VarGet(VAR_HALUNA_TREASURE) >= 4)
        steps++;

    return min(CHAMPION_LEVEL_CAP + steps * POSTGAME_CAP_STEP, MAX_LEVEL);
}

// For HalunaStory_LevelCapUp: the cap as a number in gStringVar1
void HalunaBufferLevelCap(void)
{
    ConvertIntToDecimalStringN(gStringVar1, GetCurrentLevelCap(), STR_CONV_MODE_LEFT_ALIGN, 3);
}

u32 GetCurrentLevelCap(void)
{
    static const u32 sLevelCapFlagMap[][2] =
    {
        // Haluna-Archipel: a little above the levels of each island. The Island Kings and the League
        // battle at the cap (src/data/level_scaling_rules.h); their seal texts name the next cap
        {FLAG_BADGE01_GET, 16}, // Korallinsel   (Route 1-2, Korallenriff: Lv. 2-12)
        {FLAG_BADGE02_GET, 23}, // Glutinsel     (Route 3, Glutkrater: Lv. 12-21)
        {FLAG_BADGE03_GET, 29}, // Glutinsel/See (Route 4-5: Lv. 18-26)
        {FLAG_BADGE04_GET, 35}, // Nebelwald     (Dschungelruinen, Route 6: Lv. 27-34)
        {FLAG_BADGE05_GET, 41}, // Sichelinsel   (Route 7: Lv. 34-38)
        {FLAG_BADGE06_GET, 47}, // Sichelinsel   (Salzhoehle, Route 8: Lv. 38-44)
        {FLAG_BADGE07_GET, 53}, // Himmelsinsel  (Himmelspfad: Lv. 45-52)
        {FLAG_BADGE08_GET, 59},
        {FLAG_IS_CHAMPION, CHAMPION_LEVEL_CAP}, // Gipfelliga
    };

    u32 i;

    if (B_LEVEL_CAP_TYPE == LEVEL_CAP_FLAG_LIST)
    {
        for (i = 0; i < ARRAY_COUNT(sLevelCapFlagMap); i++)
        {
            if (!FlagGet(sLevelCapFlagMap[i][0]))
                return sLevelCapFlagMap[i][1];
        }
        return GetPostgameLevelCap();
    }
    else if (B_LEVEL_CAP_TYPE == LEVEL_CAP_VARIABLE)
    {
        return VarGet(B_LEVEL_CAP_VARIABLE);
    }

    return MAX_LEVEL;
}

u32 GetSoftLevelCapExpValue(u32 level, u32 expValue)
{
    static const u32 sExpScalingDown[5] = { 4, 8, 16, 32, 64 };
    static const u32 sExpScalingUp[5]   = { 16, 8, 4, 2, 1 };

    u32 levelDifference;
    u32 currentLevelCap = GetCurrentLevelCap();

    if (B_EXP_CAP_TYPE == EXP_CAP_NONE)
        return expValue;

    if (level < currentLevelCap)
    {
        if (B_LEVEL_CAP_EXP_UP)
        {
            levelDifference = currentLevelCap - level;
            if (levelDifference > ARRAY_COUNT(sExpScalingUp) - 1)
                return expValue + (expValue / sExpScalingUp[ARRAY_COUNT(sExpScalingUp) - 1]);
            else
                return expValue + (expValue / sExpScalingUp[levelDifference]);
        }
        else
        {
            return expValue;
        }
    }
    else if (B_EXP_CAP_TYPE == EXP_CAP_HARD)
    {
        return 0;
    }
    else if (B_EXP_CAP_TYPE == EXP_CAP_SOFT)
    {
        levelDifference = level - currentLevelCap;
        if (levelDifference > ARRAY_COUNT(sExpScalingDown) - 1)
            return expValue / sExpScalingDown[ARRAY_COUNT(sExpScalingDown) - 1];
        else
            return expValue / sExpScalingDown[levelDifference];
    }
    else
    {
       return expValue;
    }
}

u32 GetCurrentEVCap(void)
{
    static const u16 sEvCapFlagMap[][2] = {
        // Define EV caps for each milestone
        {FLAG_BADGE01_GET, MAX_TOTAL_EVS *  1 / 17},
        {FLAG_BADGE02_GET, MAX_TOTAL_EVS *  3 / 17},
        {FLAG_BADGE03_GET, MAX_TOTAL_EVS *  5 / 17},
        {FLAG_BADGE04_GET, MAX_TOTAL_EVS *  7 / 17},
        {FLAG_BADGE05_GET, MAX_TOTAL_EVS *  9 / 17},
        {FLAG_BADGE06_GET, MAX_TOTAL_EVS * 11 / 17},
        {FLAG_BADGE07_GET, MAX_TOTAL_EVS * 13 / 17},
        {FLAG_BADGE08_GET, MAX_TOTAL_EVS * 15 / 17},
        {FLAG_IS_CHAMPION, MAX_TOTAL_EVS},
    };

    if (B_EV_CAP_TYPE == EV_CAP_FLAG_LIST)
    {
        for (u32 evCap = 0; evCap < ARRAY_COUNT(sEvCapFlagMap); evCap++)
        {
            if (!FlagGet(sEvCapFlagMap[evCap][0]))
                return sEvCapFlagMap[evCap][1];
        }
    }
    else if (B_EV_CAP_TYPE == EV_CAP_VARIABLE)
    {
        return VarGet(B_EV_CAP_VARIABLE);
    }
    else if (B_EV_CAP_TYPE == EV_CAP_NO_GAIN)
    {
        return 0;
    }

    return MAX_TOTAL_EVS;
}
