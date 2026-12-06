#ifndef GUARD_HALUNA_VOICE_H
#define GUARD_HALUNA_VOICE_H

// Haluna talk sounds: a short blip every few letters while a field message prints.
// The voice follows the sprite of the person the player talks to, or the person named at the
// start of a page ("JONAH: ...").
enum HalunaVoice
{
    HALUNA_VOICE_MALE,      // 0: default for every person not listed in src/data/haluna_voice_gfx.h
    HALUNA_VOICE_NONE,      // objects, Pokémon, signs
    HALUNA_VOICE_NEUTRAL,   // cutscenes and other text without a talked-to person
    HALUNA_VOICE_FEMALE,
    HALUNA_VOICE_KID,
    HALUNA_VOICE_OLD,
    HALUNA_VOICE_BIG,
    HALUNA_VOICE_COUNT,
};

struct TextPrinter;
void HalunaVoice_OnChar(u16 ch, const struct TextPrinter *printer);
void HalunaVoice_Update(void);
void HalunaVoice_OnMessageStart(void);   // src/menu.c, before a field message prints

#endif // GUARD_HALUNA_VOICE_H
