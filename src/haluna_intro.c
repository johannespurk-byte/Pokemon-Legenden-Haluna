// Pokemon Legenden Haluna: animated intro.
//
// The scene follows the bars of mus_intro (96 BPM, 1 bar = 150 frames):
//   bars 0-1  night over the sea, stars twinkle
//   bars 2-3  sunrise, the sky turns from night to dawn
//   bars 4-5  the four guardians appear around Haluna
//   bars 6-8  flight over the sea: the guardians leave, birds and a sail boat pass
//   bar  9    white flash into the title screen
// Graphics come from tools/haluna_ui/title_gfx.py, music from tools/haluna_music/title_intro.py.
#include "global.h"
#include "decompress.h"
#include "gpu_regs.h"
#include "haluna_intro.h"
#include "m4a.h"
#include "main.h"
#include "palette.h"
#include "random.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "task.h"
#include "title_screen.h"
#include "trig.h"
#include "constants/rgb.h"
#include "constants/songs.h"

#define BAR             150
#define INTRO_END       (9 * BAR)
#define SCENE_PAL_COUNT 6

#define TAG_GUARDIANS 0x5100
#define TAG_SUN       0x5101
#define TAG_BIRD      0x5102
#define TAG_BOAT      0x5103
#define PAL_GUARDIANS 0x5100
#define PAL_MISC      0x5101

#define ISLAND_X_TITLE 200

bool8 gHalunaTitleWaitForIntroSong;

static const u32 sTiles_SkyLogo[] = INCGFX_U32("graphics/haluna_title/tiles_sky_logo.png", ".4bpp.smol");
static const u32 sTiles_Island[]  = INCGFX_U32("graphics/haluna_title/tiles_island.png", ".4bpp.smol");
static const u32 sTiles_Layer2[]  = INCGFX_U32("graphics/haluna_title/tiles_layer2.png", ".4bpp.smol");
static const u32 sMap_Sky[]       = INCGFX_U32("graphics/haluna_title/sky.bin", ".smolTM");
static const u32 sMap_Logo[]      = INCGFX_U32("graphics/haluna_title/logo.bin", ".smolTM");
static const u32 sMap_Island[]    = INCGFX_U32("graphics/haluna_title/island.bin", ".smolTM");
static const u32 sMap_Layer2[]    = INCGFX_U32("graphics/haluna_title/layer2.bin", ".smolTM");
static const u16 sPal_Night[]     = INCBIN_U16("graphics/haluna_title/bg_night.gbapal");
static const u16 sPal_Dawn[]      = INCBIN_U16("graphics/haluna_title/bg_dawn.gbapal");
static const u16 sPal_Day[]       = INCBIN_U16("graphics/haluna_title/bg_day.gbapal");

static const u32 sGfx_Guardians[] = INCGFX_U32("graphics/haluna_title/guardians.png", ".4bpp.smol");
static const u32 sGfx_Sun[]       = INCGFX_U32("graphics/haluna_title/sun.png", ".4bpp.smol");
static const u32 sGfx_Birds[]     = INCGFX_U32("graphics/haluna_title/birds.png", ".4bpp.smol");
static const u32 sGfx_Boat[]      = INCGFX_U32("graphics/haluna_title/boat.png", ".4bpp.smol");
static const u16 sPal_Guardians[] = INCGFX_U16("graphics/haluna_title/guardians.png", ".gbapal");
static const u16 sPal_Misc[]      = INCGFX_U16("graphics/haluna_title/sun.png", ".gbapal");

static const struct CompressedSpriteSheet sSheet_Guardians = {sGfx_Guardians, 32 * 32 * 4 / 2, TAG_GUARDIANS};
static const struct CompressedSpriteSheet sSheet_Sun       = {sGfx_Sun, 32 * 32 / 2, TAG_SUN};
static const struct CompressedSpriteSheet sSheet_Birds     = {sGfx_Birds, 16 * 16 * 2 / 2, TAG_BIRD};
static const struct CompressedSpriteSheet sSheet_Boat      = {sGfx_Boat, 32 * 32 / 2, TAG_BOAT};
static const struct SpritePalette sSpritePal_Guardians = {sPal_Guardians, PAL_GUARDIANS};
static const struct SpritePalette sSpritePal_Misc      = {sPal_Misc, PAL_MISC};

static const struct OamData sOam_32x32_Affine =
{
    .affineMode = ST_OAM_AFFINE_NORMAL,
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
    .priority = 1,
};

static const struct OamData sOam_32x32_Back =
{
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
    .priority = 3,
};

static const struct OamData sOam_32x32 =
{
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
    .priority = 1,
};

static const struct OamData sOam_16x16 =
{
    .shape = SPRITE_SHAPE(16x16),
    .size = SPRITE_SIZE(16x16),
    .priority = 1,
};

static const union AnimCmd sAnim_Guardian0[] = {ANIMCMD_FRAME(0, 1), ANIMCMD_END};
static const union AnimCmd sAnim_Guardian1[] = {ANIMCMD_FRAME(16, 1), ANIMCMD_END};
static const union AnimCmd sAnim_Guardian2[] = {ANIMCMD_FRAME(32, 1), ANIMCMD_END};
static const union AnimCmd sAnim_Guardian3[] = {ANIMCMD_FRAME(48, 1), ANIMCMD_END};
static const union AnimCmd *const sAnims_Guardians[] = {sAnim_Guardian0, sAnim_Guardian1, sAnim_Guardian2, sAnim_Guardian3};

static const union AnimCmd sAnim_BirdFlap[] =
{
    ANIMCMD_FRAME(0, 8),
    ANIMCMD_FRAME(4, 8),
    ANIMCMD_JUMP(0),
};
static const union AnimCmd *const sAnims_Bird[] = {sAnim_BirdFlap};

static const union AffineAnimCmd sAffine_Appear[] =
{
    AFFINEANIMCMD_FRAME(0x10, 0x10, 0, 0),
    AFFINEANIMCMD_FRAME(0x10, 0x10, 0, 15),
    AFFINEANIMCMD_FRAME(0, 0, 0, 1),
    AFFINEANIMCMD_END,
};
static const union AffineAnimCmd *const sAffines_Guardian[] = {sAffine_Appear};

static void SpriteCB_Guardian(struct Sprite *sprite);
static void SpriteCB_Bird(struct Sprite *sprite);
static void SpriteCB_Boat(struct Sprite *sprite);

static const struct SpriteTemplate sTemplate_Guardian =
{
    .tileTag = TAG_GUARDIANS,
    .paletteTag = PAL_GUARDIANS,
    .oam = &sOam_32x32_Affine,
    .anims = sAnims_Guardians,
    .images = NULL,
    .affineAnims = sAffines_Guardian,
    .callback = SpriteCB_Guardian,
};

static const struct SpriteTemplate sTemplate_Sun =
{
    .tileTag = TAG_SUN,
    .paletteTag = PAL_MISC,
    .oam = &sOam_32x32_Back,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

static const struct SpriteTemplate sTemplate_Bird =
{
    .tileTag = TAG_BIRD,
    .paletteTag = PAL_MISC,
    .oam = &sOam_16x16,
    .anims = sAnims_Bird,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Bird,
};

static const struct SpriteTemplate sTemplate_Boat =
{
    .tileTag = TAG_BOAT,
    .paletteTag = PAL_MISC,
    .oam = &sOam_32x32,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Boat,
};

// where the guardians appear around the island (screen centre of the sprite)
static const s16 sGuardianPos[4][3] =
{
    // x, y, leave direction x
    {56, 46, -3},
    {186, 40, 3},
    {74, 112, -4},
    {170, 116, 4},
};

// ---------------------------------------------------------------- shared scene

static u16 LerpColor(u16 a, u16 b, u32 t)   // t: 0..256
{
    s32 r0 = a & 0x1F, g0 = (a >> 5) & 0x1F, b0 = (a >> 10) & 0x1F;
    s32 r1 = b & 0x1F, g1 = (b >> 5) & 0x1F, b1 = (b >> 10) & 0x1F;
    r0 += ((r1 - r0) * (s32)t) >> 8;
    g0 += ((g1 - g0) * (s32)t) >> 8;
    b0 += ((b1 - b0) * (s32)t) >> 8;
    return RGB(r0, g0, b0);
}

static void SetSceneColor(u32 index, u16 color)
{
    gPlttBufferUnfaded[index] = color;
    if (!gPaletteFade.active)
        gPlttBufferFaded[index] = color;
}

static void BlendScenePalettes(const u16 *from, const u16 *to, u32 t)
{
    u32 i;
    for (i = 0; i < SCENE_PAL_COUNT * 16; i++)
        SetSceneColor(BG_PLTT_ID(0) + i, LerpColor(from[i], to[i], t));
}

void HalunaScene_LoadBgs(void)
{
    DecompressDataWithHeaderVram(sTiles_SkyLogo, (void *)BG_CHAR_ADDR(0));
    DecompressDataWithHeaderVram(sTiles_Island, (void *)BG_CHAR_ADDR(1));
    DecompressDataWithHeaderVram(sTiles_Layer2, (void *)BG_CHAR_ADDR(2));
    DecompressDataWithHeaderVram(sMap_Sky, (void *)BG_SCREEN_ADDR(24));
    DecompressDataWithHeaderVram(sMap_Island, (void *)BG_SCREEN_ADDR(25));
    DecompressDataWithHeaderVram(sMap_Layer2, (void *)BG_SCREEN_ADDR(27));
    DecompressDataWithHeaderVram(sMap_Logo, (void *)BG_SCREEN_ADDR(28));
    LoadPalette(sPal_Day, BG_PLTT_ID(0), SCENE_PAL_COUNT * PLTT_SIZE_4BPP);

    SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(0) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(28) | BGCNT_16COLOR | BGCNT_TXT256x256);
    SetGpuReg(REG_OFFSET_BG1CNT, BGCNT_PRIORITY(1) | BGCNT_CHARBASE(1) | BGCNT_SCREENBASE(25) | BGCNT_16COLOR | BGCNT_TXT512x256);
    SetGpuReg(REG_OFFSET_BG2CNT, BGCNT_PRIORITY(2) | BGCNT_CHARBASE(2) | BGCNT_SCREENBASE(27) | BGCNT_16COLOR | BGCNT_TXT256x256);
    SetGpuReg(REG_OFFSET_BG3CNT, BGCNT_PRIORITY(3) | BGCNT_CHARBASE(0) | BGCNT_SCREENBASE(24) | BGCNT_16COLOR | BGCNT_TXT256x256);
    SetGpuReg(REG_OFFSET_BG0HOFS, 0);
    SetGpuReg(REG_OFFSET_BG0VOFS, 0);
    SetGpuReg(REG_OFFSET_BG1HOFS, ISLAND_X_TITLE);
    SetGpuReg(REG_OFFSET_BG1VOFS, 0);
    SetGpuReg(REG_OFFSET_BG2HOFS, 0);
    SetGpuReg(REG_OFFSET_BG2VOFS, 0);
    SetGpuReg(REG_OFFSET_BG3HOFS, 0);
    SetGpuReg(REG_OFFSET_BG3VOFS, 0);

    // clouds and front waves share BG2 and scroll at different speeds per scanline
    {
        struct ScanlineEffectParams params;
        ScanlineEffect_Clear();
        params.dmaDest = &REG_BG2HOFS;
        params.dmaControl = SCANLINE_EFFECT_DMACNT_16BIT;
        params.initState = 1;
        params.unused9 = 0;
        HalunaScene_UpdateScroll(0, ISLAND_X_TITLE, 1);
        ScanlineEffect_SetParams(params);
    }
}

void HalunaScene_LoadSprites(void)
{
    LoadCompressedSpriteSheet(&sSheet_Birds);
    LoadCompressedSpriteSheet(&sSheet_Boat);
    LoadSpritePalette(&sSpritePal_Misc);
}

void HalunaScene_UpdateScroll(u16 frame, u16 islandX, u16 waveSpeed)
{
    u32 y;
    u16 cloudX = frame / 4;
    u16 waveX = (frame * waveSpeed) / 2;
    for (y = 0; y < DISPLAY_HEIGHT; y++)
    {
        u16 value = (y < 64) ? cloudX : waveX;
        gScanlineEffectRegBuffers[0][y] = value;
        gScanlineEffectRegBuffers[1][y] = value;
    }
    SetGpuReg(REG_OFFSET_BG1HOFS, islandX);
}

// sea glint (sky palette, colour 15) and twinkling stars (colour 8)
void HalunaScene_AnimatePalettes(u16 frame)
{
    if (gPaletteFade.active)
        return;
    if ((frame & 7) == 0)
    {
        u16 glint = gPlttBufferUnfaded[BG_PLTT_ID(4) + 15];
        u16 shine = gPlttBufferUnfaded[BG_PLTT_ID(4) + 14];
        gPlttBufferFaded[BG_PLTT_ID(4) + 15] = (frame & 8) ? shine : glint;
        gPlttBufferFaded[BG_PLTT_ID(4) + 14] = (frame & 8) ? glint : shine;
    }
    if ((frame & 15) == 0)
    {
        u16 bright = gPlttBufferUnfaded[BG_PLTT_ID(4) + 8];
        u16 dim = gPlttBufferUnfaded[BG_PLTT_ID(4) + 9];
        gPlttBufferFaded[BG_PLTT_ID(4) + 8] = (frame & 16) ? dim : bright;
        gPlttBufferFaded[BG_PLTT_ID(4) + 9] = (frame & 16) ? bright : dim;
    }
}

u8 HalunaScene_CreateBird(s16 x, s16 y, s16 speed)
{
    u8 spriteId = CreateSprite(&sTemplate_Bird, x, y, 2);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].data[0] = speed;
        gSprites[spriteId].data[1] = Random() & 0xFF;
        gSprites[spriteId].hFlip = (speed > 0);
    }
    return spriteId;
}

u8 HalunaScene_CreateBoat(s16 x, s16 y)
{
    return CreateSprite(&sTemplate_Boat, x, y, 3);
}

static void SpriteCB_Bird(struct Sprite *sprite)
{
    sprite->x += sprite->data[0];
    sprite->data[1] += 6;
    sprite->y2 = Sin(sprite->data[1] & 0xFF, 4);
    if (sprite->x < -16 || sprite->x > DISPLAY_WIDTH + 16)
        DestroySprite(sprite);
}

static void SpriteCB_Boat(struct Sprite *sprite)
{
    if (++sprite->data[0] % 3 == 0)
        sprite->x++;
    sprite->data[1] += 3;
    sprite->y2 = Sin(sprite->data[1] & 0xFF, 1);
    if (sprite->x > DISPLAY_WIDTH + 24)
        sprite->x = -24;
}

#define sBaseY    data[0]
#define sPhase    data[1]
#define sLeaving  data[2]
#define sLeaveDx  data[3]

static void SpriteCB_Guardian(struct Sprite *sprite)
{
    sprite->sPhase += 4;
    sprite->y2 = Sin(sprite->sPhase & 0xFF, 3);
    if (sprite->sLeaving)
    {
        sprite->x += sprite->sLeaveDx;
        sprite->y -= 3;
        if (sprite->y < -32 || sprite->x < -32 || sprite->x > DISPLAY_WIDTH + 32)
            DestroySprite(sprite);
    }
}

// ---------------------------------------------------------------- intro

static void VBlankCB_HalunaScene(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
    ScanlineEffect_InitHBlankDmaTransfer();
}

static void TintSprite(u8 paletteSlot, u16 color, u8 coeff)   // coeff 0..16, 16 = full tint
{
    u32 i;
    u32 base = OBJ_PLTT_ID(paletteSlot);
    if (gPaletteFade.active)
        return;
    for (i = 1; i < 16; i++)
        gPlttBufferFaded[base + i] = LerpColor(gPlttBufferUnfaded[base + i], color, coeff * 16);
}

static u16 IntroIslandX(u16 f)
{
    if (f < 6 * BAR)
        return 40 + f * 80 / (6 * BAR);
    if (f < INTRO_END)
        return 120 + (f - 6 * BAR) * (ISLAND_X_TITLE - 120) / (3 * BAR);
    return ISLAND_X_TITLE;
}

#define tFrame     data[0]
#define tState     data[1]
#define tSunId     data[2]
#define tGuardian0 data[3]   // data[3..6]

static void Task_HalunaIntro(u8 taskId);

static void HalunaIntro_Init(void)
{
    u8 taskId;
    u32 i;

    SetVBlankCallback(NULL);
    SetGpuReg(REG_OFFSET_DISPCNT, 0);
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDALPHA, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
    ScanlineEffect_Stop();
    ResetTasks();
    ResetSpriteData();
    FreeAllSpritePalettes();
    ResetPaletteFade();
    DmaFill16(3, 0, (void *)VRAM, VRAM_SIZE);
    DmaFill32(3, 0, (void *)OAM, OAM_SIZE);

    HalunaScene_LoadBgs();
    LoadCompressedSpriteSheet(&sSheet_Guardians);
    LoadCompressedSpriteSheet(&sSheet_Sun);
    LoadSpritePalette(&sSpritePal_Guardians);
    HalunaScene_LoadSprites();
    BlendScenePalettes(sPal_Night, sPal_Night, 0);
    CpuFill16(RGB_BLACK, gPlttBufferFaded, PLTT_SIZE);
    BeginNormalPaletteFade(PALETTES_ALL, 1, 16, 0, RGB_BLACK);

    taskId = CreateTask(Task_HalunaIntro, 0);
    for (i = 0; i < 4; i++)
        gTasks[taskId].data[3 + i] = MAX_SPRITES;
    gTasks[taskId].tSunId = MAX_SPRITES;

    gHalunaTitleWaitForIntroSong = FALSE;
    EnableInterrupts(INTR_FLAG_VBLANK | INTR_FLAG_HBLANK);
    SetVBlankCallback(VBlankCB_HalunaScene);
    SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_0 | DISPCNT_OBJ_1D_MAP | DISPCNT_OBJ_ON
                                | DISPCNT_BG1_ON | DISPCNT_BG2_ON | DISPCNT_BG3_ON);
    m4aSongNumStart(MUS_INTRO);
}

static void HalunaIntro_Finish(u8 taskId)
{
    ScanlineEffect_Stop();
    ResetSpriteData();
    FreeAllSpritePalettes();
    DestroyTask(taskId);
    SetMainCallback2(CB2_InitTitleScreen);
}

static void HalunaIntro_Events(u8 taskId, u16 f)
{
    s16 *data = gTasks[taskId].data;
    u32 i;

    // sky: night -> dawn -> day
    if (f < 2 * BAR)
        BlendScenePalettes(sPal_Night, sPal_Night, 0);
    else if (f < 4 * BAR)
        BlendScenePalettes(sPal_Night, sPal_Dawn, (f - 2 * BAR) * 256 / (2 * BAR));
    else if (f <= 5 * BAR)
        BlendScenePalettes(sPal_Dawn, sPal_Day, (f - 4 * BAR) * 256 / BAR);

    // the sun rises behind clouds and island
    if (f == 2 * BAR)
        tSunId = CreateSprite(&sTemplate_Sun, 150, 84, 10);
    if (tSunId != MAX_SPRITES && f >= 2 * BAR && f <= 5 * BAR)
    {
        u32 t = f - 2 * BAR;
        gSprites[tSunId].y = 84 - t * 60 / (3 * BAR);
        TintSprite(gSprites[tSunId].oam.paletteNum, RGB(31, 27, 18), 16 - min(16, t / 12));
    }

    // the four guardians, one per beat at bar 4
    for (i = 0; i < 4; i++)
    {
        if (f == 4 * BAR + i * 38)
        {
            u8 id = CreateSprite(&sTemplate_Guardian, sGuardianPos[i][0], sGuardianPos[i][1], 1);
            if (id != MAX_SPRITES)
            {
                StartSpriteAnim(&gSprites[id], i);
                gSprites[id].sPhase = i * 64;
                gSprites[id].sLeaveDx = sGuardianPos[i][2];
                data[3 + i] = id;
            }
        }
        if (f == 6 * BAR + i * 6 && data[3 + i] != MAX_SPRITES)
            gSprites[data[3 + i]].sLeaving = TRUE;
    }

    // flight over the sea
    if (f == 6 * BAR)
        HalunaScene_CreateBoat(-24, 120);
    if (f == 6 * BAR + 30)
        HalunaScene_CreateBird(DISPLAY_WIDTH + 8, 58, -2);
    if (f == 6 * BAR + 46)
        HalunaScene_CreateBird(DISPLAY_WIDTH + 8, 70, -2);
    if (f == 7 * BAR + 20)
        HalunaScene_CreateBird(DISPLAY_WIDTH + 8, 50, -3);
    if (f == 7 * BAR + 60)
        HalunaScene_CreateBird(-8, 76, 2);
}

static void Task_HalunaIntro(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    u16 f = tFrame;

    HalunaScene_UpdateScroll(f, IntroIslandX(f), f < 6 * BAR ? 1 : 3);
    HalunaScene_AnimatePalettes(f);

    switch (tState)
    {
    case 0:
        HalunaIntro_Events(taskId, f);
        if (f >= INTRO_END)
        {
            gHalunaTitleWaitForIntroSong = TRUE;
            BeginNormalPaletteFade(PALETTES_ALL, 1, 0, 16, RGB_WHITEALPHA);
            tState = 2;
        }
        else if (JOY_NEW(A_BUTTON | B_BUTTON | START_BUTTON | SELECT_BUTTON) && !gPaletteFade.active)
        {
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_WHITEALPHA);
            tState = 1;
        }
        break;
    case 1:   // skipped
    case 2:   // played to the end
        if (!gPaletteFade.active)
            HalunaIntro_Finish(taskId);
        break;
    }
    tFrame++;
}

void CB2_HalunaIntro(void)
{
    if (gMain.state == 0)
    {
        HalunaIntro_Init();
        gMain.state = 1;
        return;
    }
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}
