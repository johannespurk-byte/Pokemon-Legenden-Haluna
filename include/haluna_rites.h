#ifndef GUARD_HALUNA_RITES_H
#define GUARD_HALUNA_RITES_H

struct ObjectEvent;

// the tasks of the island trials, see tools/haluna_map/rites.py
enum { RITE_ORDER, RITE_TIMER, RITE_RING, RITE_WIND, RITE_SCENT, RITE_BOULDERS, RITE_STARS, RITE_PAIRS };

struct RiteSpot
{
    s8 x, y;
    u8 variant;              // what is behind a torch: plaza, plain ground, lower or upper rim of the plaza
};

struct HalunaRite
{
    u8 kind, torchCount, spotCount, steps;
    u16 map, trialFlag;
    u16 crew[3];             // the trial trainers have to be beaten first
    u16 cold[4][2];          // metatiles: variant, upper / lower half
    u16 lit[4][2];
    u16 star[3];             // dark, shining, plain ground
    const struct RiteSpot *torches, *spots;
    const u8 *order;
    const u8 *done;          // script
};

const struct HalunaRite *HalunaRite_Get(void);
u16 HalunaRite_IsSolved(void);
const u8 *HalunaRite_OnStep(void);
bool32 HalunaRite_CanPushBoulders(void);
void HalunaRite_BoulderMoved(struct ObjectEvent *boulder);

// also for the autopilot of tools/haluna_test
s32 HalunaRite_Downwind(u32 torch, u32 gust);
u32 HalunaRite_NectarFlower(void);
u32 HalunaRite_PearlSpecies(u32 spot);
u32 HalunaRite_StarPattern(void);
u32 HalunaRite_Stars(void);

#endif // GUARD_HALUNA_RITES_H
