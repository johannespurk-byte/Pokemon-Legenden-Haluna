// Written by tools/haluna_battle/backgrounds.py, do not edit.

static const struct HalunaBattleDepth sDepths[HALUNA_SCENE_COUNT] =
{
    [HALUNA_SCENE_MEADOW] =
    {
        .top = 24,
        .topRow = 0,
        .drift = 9,
        .wave = 0,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(21, 28, 31), RGB(12, 23, 29), RGB(8, 20, 27)},
        .flow = {RGB(20, 28, 16), RGB(10, 20, 10), RGB(8, 18, 9)},
    },
    [HALUNA_SCENE_BEACH] =
    {
        .top = 24,
        .topRow = 0,
        .drift = 9,
        .wave = 0,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(21, 28, 31), RGB(12, 23, 29), RGB(8, 20, 27)},
        .flow = {RGB(30, 31, 31), RGB(24, 30, 31), RGB(16, 26, 30)},
    },
    [HALUNA_SCENE_OCEAN] =
    {
        .top = 24,
        .topRow = 0,
        .drift = 9,
        .wave = 0,
        .swell = 1,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(21, 28, 31), RGB(13, 24, 29), RGB(6, 17, 25)},
        .flow = {RGB(30, 31, 31), RGB(24, 30, 31), RGB(16, 27, 31)},
    },
    [HALUNA_SCENE_VOLCANO] =
    {
        .top = 16,
        .topRow = 0,
        .drift = 8,
        .wave = 1,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(31, 26, 14), RGB(29, 17, 9), RGB(23, 10, 9)},
        .flow = {RGB(31, 28, 11), RGB(31, 18, 5), RGB(28, 10, 4)},
    },
    [HALUNA_SCENE_JUNGLE] =
    {
        .top = 20,
        .topRow = 104,
        .drift = 0,
        .wave = 0,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(30, 31, 18), RGB(20, 24, 12), RGB(8, 13, 8)},
        .flow = {RGB(15, 22, 10), RGB(11, 18, 8), RGB(9, 15, 7)},
    },
    [HALUNA_SCENE_CAVE] =
    {
        .top = 24,
        .topRow = 104,
        .drift = 0,
        .wave = 0,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(27, 31, 31), RGB(17, 29, 30), RGB(12, 24, 27)},
        .flow = {RGB(31, 27, 30), RGB(30, 21, 28), RGB(26, 16, 25)},
    },
    [HALUNA_SCENE_REEF] =
    {
        .top = 0,
        .topRow = 0,
        .drift = 0,
        .wave = 3,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(29, 31, 31), RGB(20, 28, 31), RGB(14, 26, 31)},
        .flow = {RGB(31, 30, 25), RGB(29, 27, 21), RGB(26, 24, 17)},
    },
    [HALUNA_SCENE_PEAK] =
    {
        .top = 24,
        .topRow = 0,
        .drift = 9,
        .wave = 0,
        .swell = 0,
        .groundTop = 52,
        .pivot = 78,
        .glitter = {RGB(31, 31, 30), RGB(26, 29, 31), RGB(20, 25, 30)},
        .flow = {RGB(29, 30, 31), RGB(27, 29, 30), RGB(25, 27, 30)},
    },
};
