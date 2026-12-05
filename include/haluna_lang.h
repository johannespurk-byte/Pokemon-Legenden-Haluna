#ifndef GUARD_HALUNA_LANG_H
#define GUARD_HALUNA_LANG_H

// Pokemon Legenden Haluna: game language (gSaveBlock2Ptr->optionsLanguage).
// The sources are English; German texts come from tools/haluna_lang (src/data/haluna_lang_de.h).
#define HALUNA_LANG_EN 0
#define HALUNA_LANG_DE 1

const u8 *HalunaLang_Translate(const u8 *str);
bool32 HalunaLang_IsGerman(void);

// graphics with lettering: X_De is the German version made by tools/haluna_lang/gfx_de.py
#define HALUNA_GFX(x) (HalunaLang_IsGerman() ? x##_De : x)

#endif // GUARD_HALUNA_LANG_H
