#ifndef GUARD_HALUNA_QUESTS_H
#define GUARD_HALUNA_QUESTS_H

// Quest log of the ISLAND PAD (src/haluna_quests.c, table from tools/haluna_quests/quests.py)

enum { QUEST_MAIN, QUEST_SIDE, QUEST_KIND_COUNT };

#define HALUNA_QUESTS_MAX 96

u32 HalunaQuests_List(u32 kind, u8 *out);          // visible quests of a kind (indices), returns the count
bool32 HalunaQuest_IsDone(u32 quest);
const u8 *HalunaQuest_Title(u32 quest);
const u8 *HalunaQuest_Goal(u32 quest);
void HalunaQuest_Place(u32 quest, u8 *dest);         // name of the place
bool32 HalunaQuest_Progress(u32 quest, u8 *dest);    // "n/max", FALSE if the quest has no counter
s32 HalunaQuests_CurrentMain(void);                  // first open main quest, -1 when all are done
u32 HalunaQuests_OpenCount(u32 kind);
u32 HalunaQuests_Total(void);
bool32 HalunaQuests_NearestTarget(s16 px, s16 py, u32 *quest, s16 *tx, s16 *ty);   // current map, open quests

// catch goal rewards that come by themselves (tools/haluna_dexgoals/dexgoals.py)
void HalunaDexGoals_Recheck(void);       // a species was caught
bool32 HalunaDexGoals_TryReward(void);   // starts the script if a reward is due

// ISLAND ROTOM in the field (src/haluna_rotom.c)
void HalunaRotom_Update(void);       // every overworld frame
void HalunaRotom_Hide(void);         // takes the bubble down (a button was pressed)
bool32 HalunaQuest_IsSide(u32 quest);
extern u16 gHalunaRotomShown;        // read by the test pilot

#endif // GUARD_HALUNA_QUESTS_H
