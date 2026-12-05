#include "global.h"
#include "haluna_voice.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "m4a.h"
#include "main.h"
#include "overworld.h"
#include "random.h"
#include "script.h"
#include "sound.h"
#include "text.h"
#include "constants/event_objects.h"
#include "constants/songs.h"

#include "data/haluna_voice_gfx.h"

struct HalunaVoiceInfo
{
    u16 song;
    s8 semitones;   // pitch shift of the blip (the samples sound at C4)
    u8 interval;    // minimum frames between two blips
};

static const struct HalunaVoiceInfo sVoices[HALUNA_VOICE_COUNT] =
{
    [HALUNA_VOICE_MALE]    = {SE_HALUNA_VOICE_A, -3, 4},
    [HALUNA_VOICE_NEUTRAL] = {SE_HALUNA_VOICE_A,  1, 4},
    [HALUNA_VOICE_FEMALE]  = {SE_HALUNA_VOICE_A,  5, 4},
    [HALUNA_VOICE_KID]     = {SE_HALUNA_VOICE_A,  9, 3},
    [HALUNA_VOICE_OLD]     = {SE_HALUNA_VOICE_B, -4, 6},
    [HALUNA_VOICE_BIG]     = {SE_HALUNA_VOICE_A, -8, 5},
};

#define LETTERS_PER_BLIP 3
#define MAX_PENDING_BLIPS 5   // instant text prints a whole page at once: a short burst, not 20 blips

static EWRAM_DATA u8 sVoice = 0;
static EWRAM_DATA u8 sLetters = 0;
static EWRAM_DATA u8 sPending = 0;
static EWRAM_DATA u8 sWait = 0;
static EWRAM_DATA u32 sLastLetterFrame = 0;
EWRAM_DATA u16 gHalunaVoiceBlips = 0;   // played blips, read by the test pilot

static bool32 IsSpokenChar(u16 ch)
{
    return (ch >= 0x01 && ch <= 0x1F)            // accented letters
        || (ch >= CHAR_0 && ch <= CHAR_9)
        || (ch >= CHAR_A && ch <= CHAR_z)
        || (ch >= CHAR_A_DIAERESIS && ch <= CHAR_u_DIAERESIS);
}

static enum HalunaVoice GetCurrentVoice(void)
{
    u8 objectEventId;
    u16 gfx;

    if (gMsgIsSignPost)
        return HALUNA_VOICE_NONE;
    if (gSpecialVar_LastTalked == LOCALID_NONE
     || !TryGetObjectEventIdByLocalIdAndMap(gSpecialVar_LastTalked, gSaveBlock1Ptr->location.mapNum,
                                            gSaveBlock1Ptr->location.mapGroup, &objectEventId))
        return HALUNA_VOICE_NEUTRAL;

    gfx = gObjectEvents[objectEventId].graphicsId;
    if (gfx & OBJ_EVENT_MON)
        return HALUNA_VOICE_NONE;
    if (gfx >= NUM_OBJ_EVENT_GFX)
        return HALUNA_VOICE_MALE;
    return sHalunaVoiceByGfx[gfx];
}

static void PlayBlip(void)
{
    const struct HalunaVoiceInfo *voice = &sVoices[sVoice];

    PlaySE(voice->song);
    // a little random pitch so it sounds like talking, not beeping
    m4aMPlayPitchControl(&gMPlayInfo_SE1, TRACKS_ALL, voice->semitones * 256 + (s32)(Random() % 385) - 192);
    gHalunaVoiceBlips++;
}

// called every overworld frame: plays the waiting blips at the voice's own pace, whatever the text speed is
void HalunaVoice_Update(void)
{
    if (sPending == 0)
        return;
    if (gMain.vblankCounter1 - sLastLetterFrame > 60)   // old blips from a closed message: drop them
    {
        sPending = 0;
        return;
    }
    if (sWait)
    {
        sWait--;
        return;
    }
    sPending--;
    PlayBlip();
    sWait = sVoices[sVoice].interval - 1;
}

void HalunaVoice_OnChar(u16 ch, const struct TextPrinter *printer)
{
    enum HalunaVoice id;

    if (gSaveBlock2Ptr->optionsTalkSoundOff)
        return;
    // only the field message box (window 0 in the overworld); instant text arrives as a whole page
    if (printer->printerTemplate.windowId != 0 || gMain.callback2 != CB2_Overworld)
        return;
    if (!IsSpokenChar(ch))
        return;

    id = GetCurrentVoice();
    if (id == HALUNA_VOICE_NONE)
        return;
    sVoice = id;
    if (sLetters++ % LETTERS_PER_BLIP != 0)
        return;
    sLastLetterFrame = gMain.vblankCounter1;
    if (sPending < MAX_PENDING_BLIPS)
        sPending++;
}
