#ifndef GUARD_HALUNA_SELECT_H
#define GUARD_HALUNA_SELECT_H

#define MAX_REGISTERED_ITEMS (1 + MORE_REGISTERED_ITEMS)

extern const u8 gText_HalunaSelectFull[];

bool32 HalunaSelect_IsRegistered(enum Item itemId);
bool32 HalunaSelect_Register(enum Item itemId);     // FALSE: SELECT is full
void HalunaSelect_Unregister(enum Item itemId);
void HalunaSelect_Clear(void);
void HalunaSelect_SwapBike(void);
u32 HalunaSelect_Update(void);                      // drops items that left the bag, returns how many are registered
void HalunaSelect_UseItem(enum Item itemId);
void HalunaSelect_OpenMenu(void);

#endif // GUARD_HALUNA_SELECT_H
