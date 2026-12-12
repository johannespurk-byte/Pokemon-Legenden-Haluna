// Pokemon Legenden Haluna - headless check of the music (tools/haluna_music/island_score.py).
// Only compiled into the test ROM made by tools/haluna_test/run_trial_test.py --pilot music.
// Plays every piece for one loop and a bit and measures the mixed samples: silence, clipping,
// voices in use; pieces without a loop have to end in time, looping pieces have to go on.
#include "global.h"
#include "main.h"
#include "haluna_intro.h"
#include "m4a.h"
#include "gba/m4a_internal.h"
#include "constants/songs.h"

#define LOG(...) MgbaPrintf(MGBA_LOG_WARN, __VA_ARGS__)

struct MusicCheck { u16 song; u16 frames; bool8 loop; };
static const struct MusicCheck sSongs[] = {
#include "../build/music_check.h"
};

static EWRAM_DATA struct
{
    u32 frame, song, t, problems;
    u32 sum, count, peak, clipped, voices, full;
    u32 ended;
    u8 opened, ready;
} sM = {0};

static void Exit(u32 code)
{
    register u32 r0 asm("r0") = code;
    asm volatile("swi 0x3" :: "r" (r0));
}

static void CB2_Idle(void) {}

static bool32 IsPlaying(u32 song)
{
    const struct MusicPlayer *player = &gMPlayTable[gSongTable[song].ms];
    u32 status = player->info->status;
    return player->info->songHeader == gSongTable[song].header && !(status & MUSICPLAYER_STATUS_PAUSE)
        && (status & MUSICPLAYER_STATUS_TRACK);
}

u16 HalunaAutotest_Keys(u16 real)
{
    const struct MusicCheck *c = &sSongs[sM.song];
    u32 i, used = 0;
    (void)real;
    if (!sM.opened)
    {
        MgbaOpen();
        sM.opened = TRUE;
    }
    sM.frame++;
    if (!sM.ready)
    {
        if (sM.frame > 5 && gMain.callback2 == CB2_HalunaOpening)
        {
            m4aMPlayAllStop();
            SetMainCallback2(CB2_Idle);
            sM.ready = TRUE;
        }
        return 0;
    }
    if (sM.t == 0)
        m4aSongNumStart(c->song);
    sM.t++;
    if (sM.t > 5 && !sM.ended && !IsPlaying(c->song))
        sM.ended = sM.t;
    for (i = 0; i < gSoundInfo.maxChans; i++)
        if (gSoundInfo.chans[i].statusFlags & 0xC7)
            used++;
    sM.voices += used;
    if (used == gSoundInfo.maxChans)
        sM.full++;
    if (sM.t % 7 == 0 && !sM.ended)
    {
        for (i = 0; i < PCM_DMA_BUF_SIZE * 2; i++)
        {
            s32 v = gSoundInfo.pcmBuffer[i];
            u32 a = v < 0 ? -v : v;
            sM.sum += a;
            sM.count++;
            if (a > sM.peak)
                sM.peak = a;
            if (a >= 127)
                sM.clipped++;
        }
    }
    if (sM.t >= c->frames + 120)
    {
        u32 mean = sM.count ? sM.sum * 10 / sM.count : 0;
        bool32 bad = (c->loop ? sM.ended != 0 : sM.ended == 0) || mean < 15 || sM.clipped * 500 > sM.count;
        LOG("SONG %d mean10=%d peak=%d clip=%d/%d voices10=%d full%%=%d end=%d want=%d %s", c->song, mean, sM.peak,
            sM.clipped, sM.count, sM.voices * 10 / sM.t, sM.full * 100 / sM.t, sM.ended, c->loop ? 0 : c->frames,
            bad ? "PROBLEM" : "ok");
        if (bad)
            sM.problems++;
        m4aMPlayAllStop();
        sM.sum = sM.count = sM.peak = sM.clipped = sM.voices = sM.full = sM.ended = sM.t = 0;
        if (++sM.song == ARRAY_COUNT(sSongs))
        {
            LOG("DONE problems=%d", sM.problems);
            Exit(sM.problems != 0);
        }
    }
    return 0;
}
