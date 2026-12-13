// Pokemon Legenden Haluna - battle features
//  - island fields: jungle ruins and the primeval forest start with Grassy Terrain, the moon grotto
//    and the guardian shrine with Psychic Terrain; volcanic ash brings harsh sunlight into battle
//  - tropical showers: on sunny island maps a battle sometimes starts with a 5-turn rain shower
//  - smarter opponents: every trainer's AI grows with the player's badges
//  - boss moments: island kings and queens, the Gipfelliga and Team Ebbe's bosses step in when
//    their last Pokemon falls to half HP and the island (or the summit, or the tide) powers it up
#include "global.h"
#include "haluna_difficulty.h"
#include "battle.h"
#include "battle_scripts.h"
#include "battle_setup.h"
#include "data.h"
#include "event_data.h"
#include "field_weather.h"
#include "random.h"
#include "trainer_slide.h"
#include "haluna_battle.h"
#include "haluna_totem.h"
#include "constants/battle.h"
#include "constants/battle_ai.h"
#include "constants/flags.h"
#include "constants/map_types.h"
#include "constants/region_map_sections.h"
#include "constants/trainers.h"
#include "constants/weather.h"

static EWRAM_DATA bool8 sTropicalShower = FALSE;
static EWRAM_DATA bool8 sBossSurgeDone = FALSE;

u32 HalunaBattle_CountBadges(void)
{
    u32 i, n = 0;
    for (i = FLAG_BADGE01_GET; i <= FLAG_BADGE08_GET; i++)
    {
        if (FlagGet(i))
            n++;
    }
    return n;
}

u64 HalunaBattle_AdjustTrainerAiFlags(u64 flags)
{
    u32 badges = HalunaBattle_CountBadges();

    if (flags == 0)
        return 0;
    flags |= AI_FLAG_BASIC_TRAINER;
    switch (HalunaDifficulty_Get())
    {
    case HALUNA_DIFFICULTY_EASY:   // plain trainers on every island, also the kings and the league
        return flags & ~(AI_FLAG_OMNISCIENT | AI_FLAG_SMART_SWITCHING | AI_FLAG_SMART_MON_CHOICES | AI_FLAG_PREDICT_MOVE);
    case HALUNA_DIFFICULTY_HARD:
        badges += 3;
        break;
    default:
        break;
    }
    if (badges >= 2)
        flags |= AI_FLAG_HP_AWARE;
    if (badges >= 3)
        flags |= AI_FLAG_SMART_SWITCHING | AI_FLAG_ASSUME_STAB;
    if (badges >= 5)
        flags |= AI_FLAG_ASSUME_STATUS_MOVES | AI_FLAG_WEIGH_ABILITY_PREDICTION;
    if (badges >= 6 && (flags & AI_FLAG_OMNISCIENT))   // island kings, queens and the league
        flags |= AI_FLAG_PREDICT_MOVE;
    return flags;
}

static bool32 IsOutdoorIslandMap(void)
{
    switch (gMapHeader.mapType)
    {
    case MAP_TYPE_TOWN:
    case MAP_TYPE_CITY:
    case MAP_TYPE_ROUTE:
    case MAP_TYPE_OCEAN_ROUTE:
        return TRUE;
    default:
        return FALSE;
    }
}

void HalunaBattle_InitField(void)
{
    u32 weather = GetCurrentWeather();

    sTropicalShower = FALSE;
    sBossSurgeDone = FALSE;
    HalunaTotem_StartBattle();
    if (gBattleTypeFlags & (BATTLE_TYPE_SAFARI | BATTLE_TYPE_RECORDED | BATTLE_TYPE_LINK | BATTLE_TYPE_FRONTIER))
        return;

    switch (gMapHeader.regionMapSectionId)
    {
    case MAPSEC_HALUNA_DSCHUNGELRUINEN:
    case MAPSEC_HALUNA_URZEITWALD:
        gStartingStatuses.grassyTerrainTemporary = TRUE;
        break;
    case MAPSEC_HALUNA_MONDGROTTE:
    case MAPSEC_HALUNA_WAECHTERSCHREIN:
        gStartingStatuses.psychicTerrainTemporary = TRUE;
        break;
    default:
        break;
    }

    if ((weather == WEATHER_SUNNY || weather == WEATHER_SUNNY_CLOUDS) && IsOutdoorIslandMap() && (Random() % 8) == 0)
        sTropicalShower = TRUE;
}

u32 HalunaBattle_GetOverworldWeather(void)
{
    u32 weather = GetCurrentWeather();

    if (sTropicalShower)
        return WEATHER_RAIN;
    if (weather == WEATHER_VOLCANIC_ASH)
        return WEATHER_DROUGHT;
    return weather;
}

bool32 HalunaBattle_IsTropicalShower(void)
{
    return sTropicalShower;
}

// ---------------------------------------------------------------------------------- boss moments
static const u8 sText_BossIsland[] = _("You're good, but this island fights with us! Feel its power!");
static const u8 sText_BossLeague[] = _("This is the summit of Haluna! Now I'm giving it everything!");
static const u8 sText_BossEbbe[] = _("The tide is turning, kid! Team Ebbe never goes down quietly!");

#define BOSS_SLIDES(text) { [TRAINER_SLIDE_SELF_LAST_HALF_HP] = text, [TRAINER_SLIDE_SELF_LAST_LOW_HP] = text }
static const u8 *const sBossSlidesIsland[TRAINER_SLIDE_COUNT] = BOSS_SLIDES(sText_BossIsland);
static const u8 *const sBossSlidesLeague[TRAINER_SLIDE_COUNT] = BOSS_SLIDES(sText_BossLeague);
static const u8 *const sBossSlidesEbbe[TRAINER_SLIDE_COUNT] = BOSS_SLIDES(sText_BossEbbe);

const u8 *const *HalunaBattle_GetBossSlides(u32 trainerId)
{
    if (trainerId == TRAINER_NONE || trainerId >= TRAINERS_COUNT)
        return NULL;
    switch (GetTrainerClassFromId(trainerId))
    {
    case TRAINER_CLASS_LEADER:
    case TRAINER_CLASS_ISLAND_QUEEN:
        return sBossSlidesIsland;
    case TRAINER_CLASS_ELITE_FOUR:
    case TRAINER_CLASS_CHAMPION:
        return sBossSlidesLeague;
    case TRAINER_CLASS_AQUA_ADMIN:
    case TRAINER_CLASS_AQUA_LEADER:
        return sBossSlidesEbbe;
    default:
        return NULL;
    }
}

// called when an end-of-turn trainer slide plays for the first opponent
bool32 HalunaBattle_TryBossSurge(u32 battler)
{
    u32 trainerId = TRAINER_BATTLE_PARAM.opponentA;
    u32 stat;
    const u8 *const *slides = HalunaBattle_GetBossSlides(trainerId);

    if (sBossSurgeDone || slides == NULL || gBattleStruct->trainerSlideMsg != slides[TRAINER_SLIDE_SELF_LAST_HALF_HP])
        return FALSE;
    sBossSurgeDone = TRUE;
    MarkTrainerSlideAsPlayed(battler, TRAINER_SLIDE_SELF_LAST_HALF_HP);
    MarkTrainerSlideAsPlayed(battler, TRAINER_SLIDE_SELF_LAST_LOW_HP);
    for (stat = STAT_ATK; stat < NUM_BATTLE_STATS; stat++)
    {
        bool32 raise = (stat == STAT_ATK || stat == STAT_SPATK || stat == STAT_SPEED);
        if (slides == sBossSlidesLeague && (stat == STAT_DEF || stat == STAT_SPDEF))
            raise = TRUE;
        if (raise && gBattleMons[battler].statStages[stat] < MAX_STAT_STAGE)
            gBattleMons[battler].statStages[stat]++;
    }
    gBattlerAttacker = battler;
    return TRUE;
}
