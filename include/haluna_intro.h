#ifndef GUARD_HALUNA_INTRO_H
#define GUARD_HALUNA_INTRO_H

// Pokemon Legenden Haluna: animated intro (src/haluna_intro.c) and the shared
// island scene that the title screen reuses.

void CB2_HalunaIntro(void);
void CB2_HalunaOpening(void);   // src/haluna_opening.c, played after the copyright screen

// Title screen helpers
void HalunaScene_LoadBgs(void);          // tiles, tilemaps, day palettes, BG control registers
void HalunaScene_LoadSprites(void);      // birds and boat sheets / palette
void HalunaScene_UpdateScroll(u16 frame, u16 islandX, u16 waveSpeed);
void HalunaScene_AnimatePalettes(u16 frame);
u8 HalunaScene_CreateBird(s16 x, s16 y, s16 speed);
u8 HalunaScene_CreateBoat(s16 x, s16 y);

// TRUE while the intro's final chord still rings when the title screen starts
extern bool8 gHalunaTitleWaitForIntroSong;

#endif // GUARD_HALUNA_INTRO_H
