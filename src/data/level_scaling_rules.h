// ============================================================================
// PER-TRAINER LEVEL SCALING CONFIGURATION
// ============================================================================
//
// This file allows you to override the default scaling behavior for specific trainers.
//
// HOW IT WORKS:
// - Default behavior is defined in include/config/level_scaling.h
// - If B_TRAINER_SCALING_DEFAULT_MODE is set to anything other than LEVEL_SCALING_NONE,
//   ALL trainers will use that default configuration
// - Trainers listed here can override the default with custom rules
// - Use LEVEL_SCALING_CONFIG_NONE to explicitly disable scaling for a specific trainer
//
// EXAMPLES:
//
// 1. Override with custom config:
//    [TRAINER_ROXANNE_1] = {
//        .mode = LEVEL_SCALING_TO_LEVEL_CAP,
//        .levelAugmentAdd = 2,         // +2 levels above cap
//        .levelVariationPct = 10,         // Up to 10% level reduction
//        .minLevel = 10,
//        .maxLevel = 50,
//        .manageEvolutions = TRUE,
//        .excludeFainted = FALSE,
//    },
//
// 2. Use a preset macro:
//    [TRAINER_BRAWLY_1] = LEVEL_SCALING_CONFIG_PARTY_AVG,
//
// 3. Explicitly disable scaling (opt-out):
//    [TRAINER_WALLY_VR_1] = LEVEL_SCALING_CONFIG_NONE,
//
// 4. Opt-in to EV scaling and/or moveset filtering for a specific trainer:
//    [TRAINER_STEVEN] = {
//        .mode = LEVEL_SCALING_PARTY_AVG,
//        .scaleEVs = TRUE,        // Scale defined EVs proportionally to scaled level
//        .scaleMoves = TRUE,      // Drop trainer-defined moves illegal for the scaled species/level
//                                 // (filled from the scaled species' level-up learnset)
//        .manageEvolutions = TRUE,
//    },
//
// Available macros: LEVEL_SCALING_CONFIG_NONE, LEVEL_SCALING_CONFIG_LEVEL_CAP,
//                   LEVEL_SCALING_CONFIG_PARTY_AVG, LEVEL_SCALING_CONFIG_PARTY_HIGHEST

#include "constants/opponents.h"

// Pokemon Legenden ALOLA: adapted from Pokemon Tribunal Arma.
// Every trainer not listed here uses the defaults from include/config/level_scaling.h
// (scaled to the player's highest party level). Gym leaders, the Elite Four and the
// champion fight at the current level cap (src/caps.c) instead.
// Add the Haluna-Archipel trainers here once they exist.

// Bosses fight at the level cap that applies while their badge is still missing
#define BOSS_SCALING { .mode = LEVEL_SCALING_TO_LEVEL_CAP }
// The later island kings and queens are above the cap
#define KING_SCALING(n) { .mode = LEVEL_SCALING_TO_LEVEL_CAP, .levelAugmentAdd = n }

// Battle Tree: player's highest level plus a bonus that grows with the tier
#define TREE_SCALING(n) { .mode = LEVEL_SCALING_PARTY_HIGHEST, .levelAugmentAdd = n, .maxLevel = 100, .excludeFainted = TRUE }

// Side quests: later islands get a bonus on the player's highest level
#define SIDE_SCALING(n, min) { .mode = LEVEL_SCALING_PARTY_HIGHEST, .levelAugmentAdd = n, .minLevel = min, .maxLevel = 100, .excludeFainted = TRUE }

const struct LevelScalingConfig gTrainerLevelScalingRules[TRAINERS_COUNT] =
{
    [TRAINER_ROXANNE_1] = BOSS_SCALING,
    [TRAINER_BRAWLY_1] = KING_SCALING(1),
    [TRAINER_WATTSON_1] = KING_SCALING(2),
    [TRAINER_FLANNERY_1] = KING_SCALING(1),
    [TRAINER_NORMAN_1] = KING_SCALING(2),
    [TRAINER_WINONA_1] = KING_SCALING(2),
    [TRAINER_TATE_AND_LIZA_1] = KING_SCALING(3),
    [TRAINER_JUAN_1] = KING_SCALING(3),
    [TRAINER_SIDNEY] = BOSS_SCALING,
    [TRAINER_PHOEBE] = BOSS_SCALING,
    [TRAINER_GLACIA] = BOSS_SCALING,
    [TRAINER_DRAKE] = BOSS_SCALING,
    [TRAINER_WALLACE] = BOSS_SCALING,
    // --- side quests (tools/haluna_quests/sidequests.py): bonus, minimum level ---
    [TRAINER_DEVAN] = SIDE_SCALING(0, 42),
    [TRAINER_MELINA] = SIDE_SCALING(1, 48),
    [TRAINER_RACHEL] = SIDE_SCALING(1, 48),
    [TRAINER_MAKAYLA] = SIDE_SCALING(2, 55),
    [TRAINER_CALLIE] = SIDE_SCALING(2, 60),
    [TRAINER_JULIE] = SIDE_SCALING(2, 76),
    // Post-game bosses of the deep and the sky
    [TRAINER_JUAN_3] = SIDE_SCALING(2, 82),
    [TRAINER_JUAN_4] = SIDE_SCALING(2, 82),
    [TRAINER_WINONA_3] = SIDE_SCALING(2, 82),
    [TRAINER_WINONA_4] = SIDE_SCALING(2, 82),
    // --- Battle Tree (tools/haluna_tree/tree.py) ---
    [TRAINER_ALEXIS] = TREE_SCALING(2),
    [TRAINER_ALICE] = TREE_SCALING(2),
    [TRAINER_ALIX] = TREE_SCALING(2),
    [TRAINER_ALLEN] = TREE_SCALING(2),
    [TRAINER_ALLISON] = TREE_SCALING(2),
    [TRAINER_ALVARO] = TREE_SCALING(2),
    [TRAINER_ALYSSA] = TREE_SCALING(4),
    [TRAINER_ANGELICA] = TREE_SCALING(4),
    [TRAINER_ANGELINA] = TREE_SCALING(4),
    [TRAINER_ANTHONY] = TREE_SCALING(4),
    [TRAINER_ATHENA] = TREE_SCALING(4),
    [TRAINER_ATSUSHI] = TREE_SCALING(4),
    [TRAINER_AURON] = TREE_SCALING(5),
    [TRAINER_AUTUMN] = TREE_SCALING(8),
    // --- end Battle Tree ---
};
