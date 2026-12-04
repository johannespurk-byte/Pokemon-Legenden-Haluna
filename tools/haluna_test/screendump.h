// Pokemon Legenden Haluna - screen dumps for headless tests.
// Writes VRAM, palette RAM, OAM and the shadowed GPU registers to mGBA's debug log as hex
// lines; tools/haluna_test/render_dump.py turns them into PNG screenshots.
// Include this from an autotest pilot only (it is not part of the game).
#ifndef GUARD_HALUNA_SCREENDUMP_H
#define GUARD_HALUNA_SCREENDUMP_H

#include "gpu_regs.h"
#include "gba/isagbprint.h"

static void ScreenDump_Region(const char *tag, const char *name, const void *src, u32 size)
{
    static const char hex[] = "0123456789abcdef";
    char line[2 * 96 + 1];
    const u8 *p = src;
    u32 off, i;
    for (off = 0; off < size; off += 96)
    {
        u32 n = size - off < 96 ? size - off : 96;
        for (i = 0; i < n; i++)
        {
            line[2 * i] = hex[p[off + i] >> 4];
            line[2 * i + 1] = hex[p[off + i] & 15];
        }
        line[2 * n] = 0;
        MgbaPrintf(MGBA_LOG_WARN, "DUMP %s %s %x %s", tag, name, off, line);
    }
}

static inline void ScreenDump(const char *tag)
{
    u16 regs[0x30];
    u32 i;
    for (i = 0; i < 0x30; i++)
        regs[i] = GetGpuReg(i * 2);
    ScreenDump_Region(tag, "io", regs, sizeof(regs));
    ScreenDump_Region(tag, "pal", (const void *)PLTT, PLTT_SIZE);
    ScreenDump_Region(tag, "oam", (const void *)OAM, OAM_SIZE);
    ScreenDump_Region(tag, "vram", (const void *)VRAM, 0x18000);
    MgbaPrintf(MGBA_LOG_WARN, "DUMPEND %s", tag);
}

#endif // GUARD_HALUNA_SCREENDUMP_H
