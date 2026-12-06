#include "global.h"
#include "haluna_ambience.h"
#include "m4a.h"
#include "random.h"
#include "constants/map_groups.h"
#include "constants/songs.h"

// Haluna: quiet ambient sounds on outdoor maps (surf, wind, birds, lava, cave drips), every few
// seconds. Sounds and map table: tools/haluna_music/ambience.py. They play on music player SE3
// with a low priority, so the rain and thunder of the weather go first.
struct HalunaAmbienceMap
{
    u16 map;    // MAP_GROUP << 8 | MAP_NUM
    u16 song;
};

#include "data/haluna_ambience_maps.h"

#define AMBIENCE_VOLUME 150   // of 256

static EWRAM_DATA u16 sTimer = 0;
static EWRAM_DATA u16 sLastMap = 0;
EWRAM_DATA u16 gHalunaAmbiencePlayed = 0;   // read by the test pilot

static u16 GetAmbienceSong(u16 map)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sHalunaAmbienceMaps); i++)
    {
        if (sHalunaAmbienceMaps[i].map == map)
            return sHalunaAmbienceMaps[i].song;
    }
    return 0;
}

// called every overworld frame (src/overworld.c)
void HalunaAmbience_Update(void)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    u16 song;

    if (map != sLastMap)
    {   // a new map: the first sound soon after arriving
        sLastMap = map;
        sTimer = 60 + Random() % 120;
        return;
    }
    if (sTimer > 0)
    {
        sTimer--;
        return;
    }
    sTimer = 240 + Random() % 300;   // 4 to 9 seconds
    song = GetAmbienceSong(map);
    if (song == 0)
        return;
    m4aSongNumStart(song);
    m4aMPlayVolumeControl(&gMPlayInfo_SE3, TRACKS_ALL, AMBIENCE_VOLUME);
    // a little different every time
    m4aMPlayPitchControl(&gMPlayInfo_SE3, TRACKS_ALL, (s32)(Random() % 513) - 256);
    gHalunaAmbiencePlayed++;
}
