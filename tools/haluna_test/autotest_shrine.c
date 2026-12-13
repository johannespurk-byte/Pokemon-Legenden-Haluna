// Pokemon Legenden Haluna - headless autopilot for the Guardian Shrine.
// run_trial_test.py --pilot shrine: the post-game pilot, but only the four guardians of the shrine
// (call stone, battle), each time with the same guardian in front of the player's party, so the
// screen dumps show its front and its back.
#define PG_SHRINE
#define PG_FIRST 5
#define PG_LAST  8
#define PG_LEAD  (SPECIES_TIKIVOLT + sT.step - PG_FIRST)
#include "../tools/haluna_test/autotest_postgame.c"
