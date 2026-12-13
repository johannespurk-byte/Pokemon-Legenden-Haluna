#ifndef GUARD_HALUNA_ARENA_GIFTS_H
#define GUARD_HALUNA_ARENA_GIFTS_H

u16 HalunaArenaGift_Stone(void);
u16 HalunaArenaGift_Egg(void);
enum Species HalunaArenaGift_EggSpecies(void);   // also for the autotest
void HalunaArenaGift_SetHatchLevel(struct Pokemon *mon);

#endif // GUARD_HALUNA_ARENA_GIFTS_H
