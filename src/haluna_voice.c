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

struct HalunaSpeaker
{
    const u8 *name;
    u8 voice;
};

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
static EWRAM_DATA u8 sSpeaker = 0;   // 1 + voice of the person named on this page, 0 = none
static EWRAM_DATA bool8 sNewMessage = FALSE;
EWRAM_DATA u16 gHalunaVoiceBlips = 0;   // played blips, read by the test pilot
EWRAM_DATA u8 gHalunaVoiceLast = 0;     // voice of the last spoken letter, read by the test pilot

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
    if (sSpeaker != 0)
        return sSpeaker - 1;
    if (gSpecialVar_LastTalked == LOCALID_NONE
     // returns TRUE when there is no such object
     || TryGetObjectEventIdByLocalIdAndMap(gSpecialVar_LastTalked, gSaveBlock1Ptr->location.mapNum,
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

// a new field message: forget the speaker of the last one
void HalunaVoice_OnMessageStart(void)
{
    sSpeaker = 0;
    sNewMessage = TRUE;
}

// "JONAH: ..." at the start of a page: that person's voice (src/data/haluna_voice_gfx.h)
static u32 GetNamedSpeaker(const u8 *s)
{
    u32 i, len;

    for (len = 0; len < 20 && s[len] != CHAR_COLON; len++)
    {
        if (s[len] == EOS || s[len] >= CHAR_PROMPT_SCROLL)
            return HALUNA_VOICE_COUNT;
    }
    if (len == 0 || len == 20 || s[len + 1] != CHAR_SPACE)
        return HALUNA_VOICE_COUNT;
    for (i = 0; i < ARRAY_COUNT(sHalunaSpeakers); i++)
    {
        const u8 *name = sHalunaSpeakers[i].name;
        u32 j;
        for (j = 0; j < len && name[j] == s[j]; j++)
            ;
        if (j == len && name[len] == EOS)
            return sHalunaSpeakers[i].voice;
    }
    return HALUNA_VOICE_COUNT;
}

void HalunaVoice_OnChar(u16 ch, const struct TextPrinter *printer)
{
    enum HalunaVoice id;
    const u8 *cur;

    if (gSaveBlock2Ptr->optionsTalkSoundOff)
        return;
    // only the field message box (window 0 in the overworld); instant text arrives as a whole page
    if (printer->printerTemplate.windowId != 0 || gMain.callback2 != CB2_Overworld)
        return;
    if (!IsSpokenChar(ch))
        return;

    // the first letter of the message or of a new page (after \p): is a speaker named?
    cur = printer->printerTemplate.currentChar - 1;
    if (sNewMessage || cur[-1] == CHAR_PROMPT_CLEAR)
    {
        u32 named = GetNamedSpeaker(cur);
        if (named < HALUNA_VOICE_COUNT)
            sSpeaker = named + 1;
        sNewMessage = FALSE;
    }

    id = GetCurrentVoice();
    if (id == HALUNA_VOICE_NONE)
        return;
    sVoice = id;
    gHalunaVoiceLast = id;
    if (sLetters++ % LETTERS_PER_BLIP != 0)
        return;
    sLastLetterFrame = gMain.vblankCounter1;
    if (sPending < MAX_PENDING_BLIPS)
        sPending++;
}
