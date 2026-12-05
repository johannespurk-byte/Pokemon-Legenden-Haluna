#include "global.h"
#include "gpu_regs.h"
#include "main.h"
#include "palette.h"
#include "scanline_effect.h"
#include "sprite.h"
#include "task.h"
#include "trig.h"
#include "haluna_battle_transition.h"
#include "constants/rgb.h"

// Haluna battle transitions, both drawn with the two windows changed on every scanline:
//  - B_TRANSITION_HALUNA_WAVE (wild battles): a breaking wave rolls over the screen from the left,
//    a white foam band (window 1, brightened) runs ahead of the deep blue water (window 0).
//  - B_TRANSITION_HALUNA_HIBISCUS (trainer battles): a turning hibiscus blossom opens from the
//    middle of the screen, red with a white rim, until it fills the screen.
// Window 0 shows no layer, so the backdrop colour (BG palette 0, colour 0) fills it.

#define WIN_BUF      gScanlineEffectRegBuffers
#define DMA_FLAGS    (2 | ((DMA_SRC_INC | DMA_DEST_RELOAD | DMA_REPEAT | DMA_16BIT | DMA_START_HBLANK | DMA_ENABLE) << 16))

#define tState   data[0]
#define tPos     data[1]
#define tPhase   data[2]
#define tAngle   data[3]
#define tTimer   data[4]

static EWRAM_DATA bool8 sCopyBuffer = FALSE;

static void VBlankCB_HalunaWindows(void)
{
    DmaStop(0);
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
    if (sCopyBuffer)
        DmaCopy16(3, WIN_BUF[0], WIN_BUF[1], DISPLAY_HEIGHT * 2 * 2);
    REG_WIN0H = WIN_BUF[1][0];
    REG_WIN1H = WIN_BUF[1][1];
    DmaSet(0, &WIN_BUF[1][2], &REG_WIN0H, DMA_FLAGS);
}

static u16 Span(s32 left, s32 right)
{
    if (left < 0)
        left = 0;
    if (right > DISPLAY_WIDTH)
        right = DISPLAY_WIDTH;
    if (right <= left)
        return 0;
    return (left << 8) | right;
}

static void InitWindows(u16 backdrop, u8 foamBrightness)
{
    s32 i;

    ScanlineEffect_Clear();
    for (i = 0; i < DISPLAY_HEIGHT * 2; i++)
        WIN_BUF[0][i] = WIN_BUF[1][i] = 0;
    // window 0: only the backdrop; window 1: everything, brightened; outside: everything
    SetGpuReg(REG_OFFSET_WININ, WININ_WIN1_ALL);
    SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_ALL & ~WINOUT_WIN01_CLR);
    SetGpuReg(REG_OFFSET_WIN0V, DISPLAY_HEIGHT);
    SetGpuReg(REG_OFFSET_WIN1V, DISPLAY_HEIGHT);
    SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_ALL | BLDCNT_EFFECT_LIGHTEN);
    SetGpuReg(REG_OFFSET_BLDY, foamBrightness);
    SetGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON | DISPCNT_WIN1_ON);
    gPlttBufferFaded[0] = gPlttBufferUnfaded[0] = backdrop;
    sCopyBuffer = FALSE;
    SetVBlankCallback(VBlankCB_HalunaWindows);
}

static void Finish(u8 taskId)
{
    BlendPalettes(PALETTES_ALL, 16, RGB_BLACK);
    DmaStop(0);
    SetVBlankCallback(NULL);
    ClearGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON | DISPCNT_WIN1_ON);
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
    DestroyTask(taskId);
}

// ------------------------------------------------------------------------------- wave
void Task_HalunaWave(u8 taskId)
{
    struct Task *task = &gTasks[taskId];
    s32 y;

    switch (task->tState)
    {
    case 0:
        InitWindows(RGB(2, 8, 20), 14);
        task->tPos = -48;
        task->tState++;
        break;
    case 1:
        sCopyBuffer = FALSE;
        task->tPos += 7;
        task->tPhase += 6;
        for (y = 0; y < DISPLAY_HEIGHT; y++)
        {
            // the crest leans forward at the top, the swell rolls along the edge
            s32 edge = task->tPos + (DISPLAY_HEIGHT - y) / 4 + Sin((y * 5 + task->tPhase) & 0xFF, 7)
                     + Sin((y * 2 - task->tPhase) & 0xFF, 4);
            WIN_BUF[0][y * 2] = Span(0, edge);
            WIN_BUF[0][y * 2 + 1] = Span(edge, edge + 10 + Sin((y * 9 + task->tPhase * 2) & 0xFF, 4));
        }
        sCopyBuffer = TRUE;
        if (task->tPos > DISPLAY_WIDTH + 24)
            task->tState++;
        break;
    case 2:
        Finish(taskId);
        break;
    }
}

// ------------------------------------------------------------------------------- hibiscus
#define PETALS 5

static void SetBlossom(s32 radius, s32 angle, s32 rimWidth)
{
    s16 left[2][DISPLAY_HEIGHT], right[2][DISPLAY_HEIGHT];
    s32 i, k, y;

    for (k = 0; k < 2; k++)
    {
        for (y = 0; y < DISPLAY_HEIGHT; y++)
        {
            left[k][y] = DISPLAY_WIDTH;
            right[k][y] = 0;
        }
    }
    for (k = 0; k < 2; k++)
    {
        s32 lastY = -1000, lastX = 0;
        for (i = 0; i <= 128; i++)
        {
            // a rounded petal outline: r = R * (0.62 + 0.38 * |cos(PETALS/2 * theta)|), theta = 2 * i
            s32 c = Cos((i * PETALS) & 0xFF, 256);
            s32 r = ((radius + (k ? rimWidth : 0)) * (159 + ((97 * (c < 0 ? -c : c)) >> 8))) >> 8;
            s32 a = (i * 2 + angle) & 0xFF;
            s32 x = DISPLAY_WIDTH / 2 + Cos(a, r);
            s32 yy = DISPLAY_HEIGHT / 2 + Sin(a, r);
            s32 from = yy, to = yy;
            if (lastY != -1000)    // cover the rows between this point and the last one
            {
                from = min(yy, lastY);
                to = max(yy, lastY);
            }
            for (y = max(from, 0); y <= min(to, DISPLAY_HEIGHT - 1); y++)
            {
                s32 xv = (y == yy) ? x : lastX;
                if (xv < left[k][y]) left[k][y] = xv;
                if (xv > right[k][y]) right[k][y] = xv;
            }
            lastY = yy;
            lastX = x;
        }
    }
    for (y = 0; y < DISPLAY_HEIGHT; y++)
    {
        WIN_BUF[0][y * 2] = Span(left[0][y], right[0][y]);
        WIN_BUF[0][y * 2 + 1] = Span(left[1][y], right[1][y]);
    }
}

void Task_HalunaHibiscus(u8 taskId)
{
    struct Task *task = &gTasks[taskId];

    switch (task->tState)
    {
    case 0:
        InitWindows(RGB(27, 4, 9), 14);
        task->tPos = 4 * 16;      // radius in 1/16 pixels
        task->tAngle = 0;
        task->tState++;
        break;
    case 1:
        sCopyBuffer = FALSE;
        task->tAngle += 3;
        task->tPos += 3 * 16 + task->tTimer * 2;
        task->tTimer++;
        SetBlossom(task->tPos / 16, task->tAngle, 6);
        sCopyBuffer = TRUE;
        if (task->tPos > 210 * 16)
            task->tState++;
        break;
    case 2:
        Finish(taskId);
        break;
    }
}
