// Pokemon Legenden Haluna: German texts for the English game.
//
// tools/haluna_lang/lang.py hashes every translated English text (FNV-1a over the encoded
// bytes up to EOS) and writes a table sorted by hash. When the language option is German,
// HalunaLang_Translate() hashes the string it is given and returns the German text if the
// hash is in the table. It is called where texts enter the text engine (AddTextPrinter,
// StringExpandPlaceholders, BattleStringExpandPlaceholders, GetStringWidth), so a text that
// is printed straight from its English source shows up in German.
#include "global.h"
#include "haluna_lang.h"
#include "string_util.h"
#include "constants/characters.h"

struct HalunaLangEntry
{
    u32 hash;
    const u8 *text;
};

#include "data/haluna_lang_de.h"

const u8 *HalunaLang_Translate(const u8 *str)
{
    const u8 *c;
    u32 hash, n;
    s32 lo, hi;

    if (str == NULL || gSaveBlock2Ptr->optionsLanguage != HALUNA_LANG_DE)
        return str;
    hash = 0x811C9DC5;
    for (c = str, n = 0; *c != EOS; c++)
    {
        hash ^= *c;
        hash *= 0x01000193;
        if (++n > 1500)
            return str;
    }
    if (n < 2)
        return str;
    lo = 0;
    hi = ARRAY_COUNT(sLangDe) - 1;
    while (lo <= hi)
    {
        s32 mid = (lo + hi) / 2;
        if (sLangDe[mid].hash == hash)
            return sLangDe[mid].text;
        if (sLangDe[mid].hash < hash)
            lo = mid + 1;
        else
            hi = mid - 1;
    }
    return str;
}

bool32 HalunaLang_IsGerman(void)
{
    return gSaveBlock2Ptr->optionsLanguage == HALUNA_LANG_DE;
}
