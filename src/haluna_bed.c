// Pokemon Legenden Haluna: the bed in the island Pokemon Centers.
// Sleeping moves the game clock (the local time offset in the save, the same one the
// wall clock sets) to the next morning or to the night, so day and night Pokemon and the
// day/night tint can be switched without waiting. data/scripts/haluna_bed.inc asks first.
#include "global.h"
#include "event_data.h"
#include "overworld.h"
#include "rtc.h"
#include "constants/rtc.h"

#define WAKE_HOUR   (MORNING_HOUR_BEGIN + 3)    // a little after sunrise
#define NIGHT_HOUR  (NIGHT_HOUR_BEGIN + 1)      // well into the night

// TRUE in the evening and at night: then the bed sleeps until the morning
u16 HalunaBed_IsNight(void)
{
    enum TimeOfDay t = GetTimeOfDay();
    return t == TIME_NIGHT || t == TIME_EVENING;
}

void HalunaBed_Sleep(void)
{
    s32 days;
    bool32 toMorning = HalunaBed_IsNight();

    RtcCalcLocalTime();
    days = gLocalTime.days;
    if (toMorning)
    {
        if (gLocalTime.hours >= 12)        // before midnight: wake up on the next day
            days++;
        RtcCalcLocalTimeOffset(days, WAKE_HOUR, 0, 0);
    }
    else
    {
        RtcCalcLocalTimeOffset(days, NIGHT_HOUR, 0, 0);
    }
    RtcCalcLocalTime();
    UpdateTimeOfDay(TRUE);
}
