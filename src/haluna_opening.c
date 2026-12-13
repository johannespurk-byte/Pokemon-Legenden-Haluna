// Pokemon Legenden Haluna: opening ("Vorspann") after the copyright screen.
//
// An anime-style opening that introduces the cast on scrolling stripes, timed to
// mus_haluna_opening (144 BPM, one bar = 100 frames, tools/haluna_music/opening.py):
//   bars  0-1  "On the islands of Haluna ..."     bars  2-3  the player (boy and girl)
//   bars  4-5  the partner Pokemon                  bars  6-7  rival Jonah
//   bars  8-9  the eight island kings and queens    bars 10-11 the totem Pokemon (silhouettes)
//   bars 12-13 Team Ebbe                            bars 14-15 the Gipfelliga
//   bars 16-17 the four guardians                   bar  18    white-out, bar 19 -> title screen
// All background tiles are made at runtime (diagonal stripes and a name banner), the
// characters are the trainer / Pokemon front pics, the text uses the normal game font.
#include "global.h"
#include "bg.h"
#include "decompress.h"
#include "gpu_regs.h"
#include "haluna_intro.h"
#include "m4a.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "palette.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "task.h"
#include "text.h"
#include "title_screen.h"
#include "trainer_pokemon_sprites.h"
#include "trig.h"
#include "window.h"
#include "constants/rgb.h"
#include "constants/songs.h"
#include "constants/species.h"
#include "constants/trainers.h"

#define BAR          100
#define OPENING_END  (19 * BAR)
#define WIN_TEXT     0

#define TILE_STRIPE   1   // tiles 1 and 2
#define TILE_BANNER   3
#define TILE_EDGE_TOP 4
#define TILE_EDGE_BOT 5

#define BANNER_TOP    15   // tile rows 15..18, the text sits in rows 16..17
#define PIC_Y         60
#define PAL_SLOT_PIC  10   // object palettes 10..15 for the pictures

#define TAG_GUARDIANS 0x5180
#define PAL_GUARDIANS 0x5180
#define TAG_EBBE_SIGN 0x5181

enum { SHOT_TEXT, SHOT_TRAINER, SHOT_MON, SHOT_TOTEM, SHOT_GUARDIAN, SHOT_SIGN };

struct Shot
{
    u16 start, end;
    u8 kind;
    u16 id;
    s16 x, y;
    s8 from;          // -1 slides in from the left, 1 from the right, 0 pops up
    const u8 *text;   // banner text shown from `start` (NULL = keep)
};

struct Theme
{
    u16 start;
    u16 stripeA, stripeB, banner, edge;
};

// ------------------------------------------------------------------ data

static const u8 sText_Intro1[]   = _("On the islands of Haluna …");
static const u8 sText_Intro2[]   = _("… a new adventure begins!");
static const u8 sText_Player[]   = _("YOUR ADVENTURE");
static const u8 sText_Partner[]  = _("YOUR PARTNER POKéMON");
static const u8 sText_Rival[]    = _("YOUR RIVAL JONAH");
static const u8 sText_Koralia[]  = _("ISLAND QUEEN KORALIA");
static const u8 sText_Sandro[]   = _("ISLAND KING SANDRO");
static const u8 sText_Helios[]   = _("ISLAND KING HELIOS");
static const u8 sText_Falko[]    = _("ISLAND KING FALKO");
static const u8 sText_Flora[]    = _("ISLAND QUEEN FLORA");
static const u8 sText_Rocco[]    = _("ISLAND KING ROCCO");
static const u8 sText_Selene[]   = _("ISLAND QUEEN SELENE");
static const u8 sText_Perla[]    = _("ISLAND QUEEN PERLA");
static const u8 sText_Totems[]   = _("THE TOTEM POKéMON");
static const u8 sText_Ebbe[]     = _("TEAM EBB");
static const u8 sText_Nox[]      = _("ELITE FOUR NOX");
static const u8 sText_Mara[]     = _("ELITE FOUR MARA");
static const u8 sText_Borea[]    = _("ELITE FOUR BOREA");
static const u8 sText_Draco[]    = _("ELITE FOUR DRACO");
static const u8 sText_Aurelia[]  = _("CHAMPION AURELIA");
static const u8 sText_Guardian[] = _("THE GUARDIANS OF HALUNA");
static const u8 sText_Title[]    = _("POKéMON LEGENDS HALUNA");

#define CUT(n) (8 * BAR + (n) * 25)
#define TOTEM(n) (10 * BAR + (n) * 25)
#define LEAGUE(n) (14 * BAR + (n) * 25)

static const struct Shot sShots[] =
{
    {0,         BAR,       SHOT_TEXT, 0, 0, 0, 0, sText_Intro1},
    {BAR,       2 * BAR,   SHOT_TEXT, 0, 0, 0, 0, sText_Intro2},

    {2 * BAR,      4 * BAR, SHOT_TRAINER, TRAINER_PIC_BRENDAN, 80, PIC_Y, -1, sText_Player},
    {2 * BAR + 12, 4 * BAR, SHOT_TRAINER, TRAINER_PIC_MAY, 160, PIC_Y, 1, NULL},

    {4 * BAR,      6 * BAR, SHOT_MON, SPECIES_ROWLET, 48, PIC_Y + 4, 0, sText_Partner},
    {4 * BAR + 50, 6 * BAR, SHOT_MON, SPECIES_LITTEN, 120, PIC_Y + 4, 0, NULL},
    {5 * BAR,      6 * BAR, SHOT_MON, SPECIES_POPPLIO, 192, PIC_Y + 4, 0, NULL},

    {6 * BAR,      8 * BAR, SHOT_TRAINER, TRAINER_PIC_RS_BRENDAN, 120, PIC_Y, 1, sText_Rival},

    {CUT(0), CUT(1), SHOT_TRAINER, TRAINER_PIC_LEADER_ROXANNE, 120, PIC_Y, -1, sText_Koralia},
    {CUT(1), CUT(2), SHOT_TRAINER, TRAINER_PIC_LEADER_BRAWLY, 120, PIC_Y, 1, sText_Sandro},
    {CUT(2), CUT(3), SHOT_TRAINER, TRAINER_PIC_LEADER_FLANNERY, 120, PIC_Y, -1, sText_Helios},
    {CUT(3), CUT(4), SHOT_TRAINER, TRAINER_PIC_LEADER_WINONA, 120, PIC_Y, 1, sText_Falko},
    {CUT(4), CUT(5), SHOT_TRAINER, TRAINER_PIC_LEADER_WATTSON, 120, PIC_Y, -1, sText_Flora},
    {CUT(5), CUT(6), SHOT_TRAINER, TRAINER_PIC_LEADER_NORMAN, 120, PIC_Y, 1, sText_Rocco},
    {CUT(6), CUT(7), SHOT_TRAINER, TRAINER_PIC_LEADER_TATE_AND_LIZA, 120, PIC_Y, -1, sText_Selene},
    {CUT(7), CUT(8), SHOT_TRAINER, TRAINER_PIC_LEADER_JUAN, 120, PIC_Y, 1, sText_Perla},

    {TOTEM(0), TOTEM(1), SHOT_TOTEM, SPECIES_LUDICOLO, 120, PIC_Y, 0, sText_Totems},
    {TOTEM(1), TOTEM(2), SHOT_TOTEM, SPECIES_CLAYDOL, 120, PIC_Y, 0, NULL},
    {TOTEM(2), TOTEM(3), SHOT_TOTEM, SPECIES_HOUNDOOM, 120, PIC_Y, 0, NULL},
    {TOTEM(3), TOTEM(4), SHOT_TOTEM, SPECIES_CORVIKNIGHT, 120, PIC_Y, 0, NULL},
    {TOTEM(4), TOTEM(5), SHOT_TOTEM, SPECIES_VICTREEBEL, 120, PIC_Y, 0, NULL},
    {TOTEM(5), TOTEM(6), SHOT_TOTEM, SPECIES_GIGALITH, 120, PIC_Y, 0, NULL},
    {TOTEM(6), TOTEM(7), SHOT_TOTEM, SPECIES_GOTHITELLE, 120, PIC_Y, 0, NULL},
    {TOTEM(7), TOTEM(8), SHOT_TOTEM, SPECIES_MILOTIC, 120, PIC_Y, 0, NULL},

    {12 * BAR,      14 * BAR, SHOT_SIGN, 0, 120, PIC_Y, 0, NULL},
    {12 * BAR,      14 * BAR, SHOT_TRAINER, TRAINER_PIC_AQUA_LEADER_ARCHIE, 120, PIC_Y, 0, sText_Ebbe},
    {12 * BAR + 50, 14 * BAR, SHOT_TRAINER, TRAINER_PIC_AQUA_ADMIN_F, 48, PIC_Y + 6, -1, NULL},
    {12 * BAR + 50, 14 * BAR, SHOT_TRAINER, TRAINER_PIC_AQUA_GRUNT_M, 192, PIC_Y + 6, 1, NULL},

    {LEAGUE(0), LEAGUE(1), SHOT_TRAINER, TRAINER_PIC_ELITE_FOUR_SIDNEY, 120, PIC_Y, -1, sText_Nox},
    {LEAGUE(1), LEAGUE(2), SHOT_TRAINER, TRAINER_PIC_ELITE_FOUR_PHOEBE, 120, PIC_Y, 1, sText_Mara},
    {LEAGUE(2), LEAGUE(3), SHOT_TRAINER, TRAINER_PIC_ELITE_FOUR_GLACIA, 120, PIC_Y, -1, sText_Borea},
    {LEAGUE(3), LEAGUE(4), SHOT_TRAINER, TRAINER_PIC_ELITE_FOUR_DRAKE, 120, PIC_Y, 1, sText_Draco},
    {15 * BAR, 16 * BAR, SHOT_TRAINER, TRAINER_PIC_CHAMPION_WALLACE, 120, PIC_Y, 0, sText_Aurelia},

    {16 * BAR,      18 * BAR, SHOT_GUARDIAN, 0, 56, 44, 0, sText_Guardian},
    {16 * BAR + 25, 18 * BAR, SHOT_GUARDIAN, 1, 184, 44, 0, NULL},
    {16 * BAR + 50, 18 * BAR, SHOT_GUARDIAN, 2, 88, 92, 0, NULL},
    {16 * BAR + 75, 18 * BAR, SHOT_GUARDIAN, 3, 152, 92, 0, NULL},

    {18 * BAR, OPENING_END, SHOT_TEXT, 0, 0, 0, 0, sText_Title},
};

// a new theme starts a new "card": colours change, the banner slides in again, white flash
static const struct Theme sThemes[] =
{
    {0,        RGB(2, 3, 9),    RGB(3, 5, 12),  RGB(3, 12, 16), RGB(24, 30, 31)},
    {2 * BAR,  RGB(4, 20, 19),  RGB(7, 24, 22), RGB(29, 11, 9), RGB(31, 26, 18)},
    {4 * BAR,  RGB(22, 27, 8),  RGB(26, 30, 12), RGB(4, 14, 22), RGB(26, 31, 31)},
    {6 * BAR,  RGB(29, 15, 4),  RGB(31, 20, 8), RGB(3, 16, 16), RGB(28, 31, 28)},
    {8 * BAR,  RGB(4, 13, 25),  RGB(8, 18, 29), RGB(30, 23, 4), RGB(31, 31, 22)},
    {10 * BAR, RGB(9, 3, 13),   RGB(13, 5, 17), RGB(22, 4, 6), RGB(31, 20, 20)},
    {12 * BAR, RGB(5, 6, 8),    RGB(8, 9, 12),  RGB(5, 21, 20), RGB(22, 31, 30)},
    {14 * BAR, RGB(27, 22, 7),  RGB(30, 26, 12), RGB(4, 6, 16), RGB(28, 28, 31)},
    {16 * BAR, RGB(30, 17, 13), RGB(31, 22, 16), RGB(7, 5, 15), RGB(31, 28, 22)},
};

static const struct BgTemplate sBgTemplates[] =
{
    {.bg = 0, .charBaseIndex = 0, .mapBaseIndex = 31, .screenSize = 0, .paletteMode = 0, .priority = 0, .baseTile = 0},
    {.bg = 1, .charBaseIndex = 2, .mapBaseIndex = 30, .screenSize = 0, .paletteMode = 0, .priority = 1, .baseTile = 0},
    {.bg = 3, .charBaseIndex = 2, .mapBaseIndex = 29, .screenSize = 0, .paletteMode = 0, .priority = 3, .baseTile = 0},
};

static const struct WindowTemplate sWindowTemplates[] =
{
    [WIN_TEXT] = {.bg = 0, .tilemapLeft = 0, .tilemapTop = BANNER_TOP + 1, .width = 30, .height = 2,
                  .paletteNum = 15, .baseBlock = 1},
    DUMMY_WIN_TEMPLATE,
};

static const u8 sTextColors[] = {TEXT_COLOR_TRANSPARENT, 1, 2};

static const u32 sGfx_Guardians[] = INCGFX_U32("graphics/haluna_title/guardians.png", ".4bpp.smol");
static const u16 sPal_Guardians[] = INCGFX_U16("graphics/haluna_title/guardians.png", ".gbapal");
static const struct CompressedSpriteSheet sSheet_Guardians = {sGfx_Guardians, 32 * 32 * 4 / 2, TAG_GUARDIANS};
static const struct SpritePalette sSpritePal_Guardians = {sPal_Guardians, PAL_GUARDIANS};

// the sign of Team Ebbe behind its crew (tools/haluna_ui/ebbe_sign.py)
static const u32 sGfx_EbbeSign[] = INCGFX_U32("graphics/haluna_title/ebbe_sign.png", ".4bpp.smol");
static const u16 sPal_EbbeSign[] = INCGFX_U16("graphics/haluna_title/ebbe_sign.png", ".gbapal");
static const struct CompressedSpriteSheet sSheet_EbbeSign = {sGfx_EbbeSign, 64 * 64 / 2, TAG_EBBE_SIGN};
static const struct SpritePalette sSpritePal_EbbeSign = {sPal_EbbeSign, TAG_EBBE_SIGN};

static const struct OamData sOam_Guardian =
{
    .affineMode = ST_OAM_AFFINE_DOUBLE,
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
    .priority = 1,
};
static const union AnimCmd sAnim_G0[] = {ANIMCMD_FRAME(0, 1), ANIMCMD_END};
static const union AnimCmd sAnim_G1[] = {ANIMCMD_FRAME(16, 1), ANIMCMD_END};
static const union AnimCmd sAnim_G2[] = {ANIMCMD_FRAME(32, 1), ANIMCMD_END};
static const union AnimCmd sAnim_G3[] = {ANIMCMD_FRAME(48, 1), ANIMCMD_END};
static const union AnimCmd *const sAnims_Guardian[] = {sAnim_G0, sAnim_G1, sAnim_G2, sAnim_G3};
static const union AffineAnimCmd sAffine_GrowIn[] =
{
    AFFINEANIMCMD_FRAME(0x20, 0x20, 0, 0),
    AFFINEANIMCMD_FRAME(0x1C, 0x1C, 0, 16),   // to 2x size
    AFFINEANIMCMD_FRAME(0, 0, 0, 1),
    AFFINEANIMCMD_END,
};
static const union AffineAnimCmd *const sAffines_Guardian[] = {sAffine_GrowIn};

static void SpriteCB_Shot(struct Sprite *sprite);

static const struct SpriteTemplate sTemplate_Guardian =
{
    .tileTag = TAG_GUARDIANS,
    .paletteTag = PAL_GUARDIANS,
    .oam = &sOam_Guardian,
    .anims = sAnims_Guardian,
    .images = NULL,
    .affineAnims = sAffines_Guardian,
    .callback = SpriteCB_Shot,
};

static const struct OamData sOam_EbbeSign =
{
    .affineMode = ST_OAM_AFFINE_DOUBLE,
    .shape = SPRITE_SHAPE(64x64),
    .size = SPRITE_SIZE(64x64),
    .priority = 2,
};
static const struct SpriteTemplate sTemplate_EbbeSign =
{
    .tileTag = TAG_EBBE_SIGN,
    .paletteTag = TAG_EBBE_SIGN,
    .oam = &sOam_EbbeSign,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = sAffines_Guardian,
    .callback = SpriteCallbackDummy,
};

// ------------------------------------------------------------------ state

#define NO_SPRITE 0xFFFF

static EWRAM_DATA struct
{
    u16 frame;
    u8 state;
    u8 theme;
    u8 bannerCols;       // how many columns of the banner are drawn (slides in from the right)
    u8 nextPalSlot;
    const u8 *text;
    u16 spriteIds[ARRAY_COUNT(sShots)];
    u16 silhouette[ARRAY_COUNT(sShots)][16];
    void *tilemaps[3];
} *sOp = NULL;

// sprite data
#define sTargetX data[0]
#define sTimer   data[1]
#define sFrom    data[2]

static void SpriteCB_Shot(struct Sprite *sprite)
{
    sprite->sTimer++;
    if (sprite->sFrom != 0 && sprite->sTimer <= 14)
    {
        // ease-out slide: 14 frames from the screen edge
        s32 left = 14 - sprite->sTimer;
        sprite->x2 = sprite->sFrom * (left * left * 160 / 196);
    }
    else if (sprite->sFrom == 0 && sprite->sTimer <= 10)
    {
        sprite->y2 = -(10 - sprite->sTimer) * (10 - sprite->sTimer) / 4;   // small hop
    }
    else
    {
        sprite->x2 = 0;
        sprite->y2 = Sin((sprite->sTimer * 4) & 0xFF, 2);
    }
}

// ------------------------------------------------------------------ backgrounds

static void SetColor(u32 index, u16 color)
{
    gPlttBufferUnfaded[index] = color;
    gPlttBufferFaded[index] = color;
}

static void LoadOpeningTiles(void)
{
    u32 *tiles = AllocZeroed(6 * TILE_SIZE_4BPP);
    u32 k, x, y;
    for (k = 0; k < 2; k++)   // diagonal stripes, 16 px period over two tiles
    {
        for (y = 0; y < 8; y++)
        {
            u32 row = 0;
            for (x = 0; x < 8; x++)
                row |= (((x + y + 8 * k) & 15) < 8 ? 1 : 2) << (x * 4);
            tiles[(TILE_STRIPE + k) * 8 + y] = row;
        }
    }
    for (y = 0; y < 8; y++)
    {
        tiles[TILE_BANNER * 8 + y] = 0x33333333;
        tiles[TILE_EDGE_TOP * 8 + y] = y < 2 ? 0x44444444 : (y < 3 ? 0x55555555 : 0x33333333);
        tiles[TILE_EDGE_BOT * 8 + y] = y > 5 ? 0x44444444 : (y > 4 ? 0x55555555 : 0x33333333);
    }
    LoadBgTiles(1, tiles, 6 * TILE_SIZE_4BPP, 0);
    Free(tiles);

    for (y = 0; y < 32; y++)
        for (x = 0; x < 32; x++)
            FillBgTilemapBufferRect(3, TILE_STRIPE + ((x + y) & 1), x, y, 1, 1, 0);
    CopyBgTilemapBufferToVram(3);
}

static void ApplyTheme(u32 i)
{
    const struct Theme *t = &sThemes[i];
    SetColor(BG_PLTT_ID(0) + 0, RGB_BLACK);
    SetColor(BG_PLTT_ID(0) + 1, t->stripeA);
    SetColor(BG_PLTT_ID(0) + 2, t->stripeB);
    SetColor(BG_PLTT_ID(0) + 3, t->banner);
    SetColor(BG_PLTT_ID(0) + 4, t->edge);
    SetColor(BG_PLTT_ID(0) + 5, RGB(((t->banner & 0x1F) * 3) / 4, (((t->banner >> 5) & 0x1F) * 3) / 4,
                                    (((t->banner >> 10) & 0x1F) * 3) / 4));
}

static void DrawBanner(void)
{
    u32 cols = sOp->bannerCols;
    FillBgTilemapBufferRect(1, 0, 0, BANNER_TOP, 32, 4, 0);
    if (cols > 0)
    {
        u32 left = 30 - cols;
        FillBgTilemapBufferRect(1, TILE_EDGE_TOP, left, BANNER_TOP, cols, 1, 0);
        FillBgTilemapBufferRect(1, TILE_BANNER, left, BANNER_TOP + 1, cols, 2, 0);
        FillBgTilemapBufferRect(1, TILE_EDGE_BOT, left, BANNER_TOP + 3, cols, 1, 0);
    }
    CopyBgTilemapBufferToVram(1);
}

static void PrintBannerText(const u8 *text)
{
    FillWindowPixelBuffer(WIN_TEXT, PIXEL_FILL(0));
    if (text != NULL)
    {
        s32 x = (DISPLAY_WIDTH - GetStringWidth(FONT_NORMAL, text, 0)) / 2;
        AddTextPrinterParameterized3(WIN_TEXT, FONT_NORMAL, x < 0 ? 0 : x, 0, sTextColors, TEXT_SKIP_DRAW, text);
    }
    CopyWindowToVram(WIN_TEXT, COPYWIN_GFX);
}

// ------------------------------------------------------------------ shots

static void StartShot(u32 i)
{
    const struct Shot *s = &sShots[i];
    u16 id = NO_SPRITE;
    u8 slot = PAL_SLOT_PIC + sOp->nextPalSlot;

    switch (s->kind)
    {
    case SHOT_TRAINER:
        id = CreateTrainerPicSprite(s->id, TRUE, s->x, s->y, slot, TAG_NONE);
        sOp->nextPalSlot = (sOp->nextPalSlot + 1) % 6;
        break;
    case SHOT_MON:
    case SHOT_TOTEM:
        id = CreateMonPicSprite(s->id, FALSE, 0, TRUE, s->x, s->y, slot, TAG_NONE);
        sOp->nextPalSlot = (sOp->nextPalSlot + 1) % 6;
        if (s->kind == SHOT_TOTEM && id != NO_SPRITE)
        {
            // keep the real colours and show a dark silhouette first
            u32 c;
            for (c = 0; c < 16; c++)
            {
                sOp->silhouette[i][c] = gPlttBufferUnfaded[OBJ_PLTT_ID(slot) + c];
                if (c != 0)
                    SetColor(OBJ_PLTT_ID(slot) + c, RGB(2, 1, 5));
            }
        }
        break;
    case SHOT_GUARDIAN:
        id = CreateSprite(&sTemplate_Guardian, s->x, s->y, 1);
        if (id == MAX_SPRITES)
            id = NO_SPRITE;
        else
            StartSpriteAnim(&gSprites[id], s->id);
        break;
    case SHOT_SIGN:   // stands still behind the crew
        id = CreateSprite(&sTemplate_EbbeSign, s->x, s->y, 2);
        sOp->spriteIds[i] = (id == MAX_SPRITES) ? NO_SPRITE : id;
        return;
    }

    if (id != NO_SPRITE)
    {
        struct Sprite *sprite = &gSprites[id];
        sprite->callback = SpriteCB_Shot;
        sprite->sTimer = 0;
        sprite->sFrom = s->from;
        sprite->oam.priority = 1;
        if (s->from != 0)
            sprite->x2 = s->from * 160;
    }
    sOp->spriteIds[i] = id;

    if (s->text != NULL)
    {
        sOp->text = s->text;
        if (sOp->bannerCols >= 30)
            PrintBannerText(s->text);
    }
}

static void EndShot(u32 i)
{
    u16 id = sOp->spriteIds[i];
    if (id == NO_SPRITE)
        return;
    switch (sShots[i].kind)
    {
    case SHOT_TRAINER:
        FreeAndDestroyTrainerPicSprite(id);
        break;
    case SHOT_MON:
    case SHOT_TOTEM:
        FreeAndDestroyMonPicSprite(id);
        break;
    case SHOT_GUARDIAN:
    case SHOT_SIGN:
        FreeOamMatrix(gSprites[id].oam.matrixNum);
        DestroySprite(&gSprites[id]);
        break;
    }
    sOp->spriteIds[i] = NO_SPRITE;
}

static void RevealTotem(u32 i)
{
    u16 id = sOp->spriteIds[i];
    u32 c, slot;
    if (id == NO_SPRITE)
        return;
    slot = gSprites[id].oam.paletteNum;
    for (c = 1; c < 16; c++)
        SetColor(OBJ_PLTT_ID(slot) + c, sOp->silhouette[i][c]);
}

static void RunTimeline(u16 f)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sShots); i++)   // ends first, so quick cuts can reuse the slots
        if (sShots[i].end == f)
            EndShot(i);
    for (i = 0; i < ARRAY_COUNT(sThemes); i++)
    {
        if (sThemes[i].start == f)
        {
            sOp->theme = i;
            ApplyTheme(i);
            sOp->bannerCols = 0;
            PrintBannerText(NULL);
            if (f != 0)
                BeginNormalPaletteFade(PALETTES_ALL, 0, 10, 0, RGB_WHITE);   // flash
        }
    }
    for (i = 0; i < ARRAY_COUNT(sShots); i++)
    {
        if (sShots[i].start == f)
            StartShot(i);
        if (sShots[i].kind == SHOT_TOTEM && f == sShots[i].end - 10)
            RevealTotem(i);
    }

    // banner slides in, then the text appears
    if (sOp->bannerCols < 30)
    {
        sOp->bannerCols = min(30, sOp->bannerCols + 3);
        DrawBanner();
        if (sOp->bannerCols == 30)
            PrintBannerText(sOp->text);
    }

    if (f == 18 * BAR + 10)
        BeginNormalPaletteFade(PALETTES_ALL, 4, 0, 16, RGB_WHITEALPHA);
}

// ------------------------------------------------------------------ main

static void VBlankCB_Opening(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void Task_HalunaOpening(u8 taskId);

static void HalunaOpening_Init(void)
{
    u32 i;

    SetVBlankCallback(NULL);
    SetGpuReg(REG_OFFSET_DISPCNT, 0);
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDALPHA, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
    ScanlineEffect_Stop();
    ResetTasks();
    ResetSpriteData();
    ResetAllPicSprites();
    FreeAllSpritePalettes();
    ResetPaletteFade();
    DmaFill16(3, 0, (void *)VRAM, VRAM_SIZE);
    DmaFill32(3, 0, (void *)OAM, OAM_SIZE);
    DmaFill16(3, 0, (void *)PLTT, PLTT_SIZE);

    sOp = AllocZeroed(sizeof(*sOp));
    for (i = 0; i < ARRAY_COUNT(sShots); i++)
        sOp->spriteIds[i] = NO_SPRITE;

    ResetBgsAndClearDma3BusyFlags(0);
    InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
    for (i = 0; i < 3; i++)
    {
        sOp->tilemaps[i] = AllocZeroed(BG_SCREEN_SIZE);
        SetBgTilemapBuffer(sBgTemplates[i].bg, sOp->tilemaps[i]);
    }
    InitWindows(sWindowTemplates);
    DeactivateAllTextPrinters();
    FillWindowPixelBuffer(WIN_TEXT, PIXEL_FILL(0));
    PutWindowTilemap(WIN_TEXT);
    CopyWindowToVram(WIN_TEXT, COPYWIN_FULL);
    LoadOpeningTiles();
    DrawBanner();
    SetColor(BG_PLTT_ID(15) + 1, RGB_WHITE);
    SetColor(BG_PLTT_ID(15) + 2, RGB(3, 3, 7));

    LoadCompressedSpriteSheet(&sSheet_Guardians);
    LoadSpritePalette(&sSpritePal_Guardians);
    LoadCompressedSpriteSheet(&sSheet_EbbeSign);
    LoadSpritePalette(&sSpritePal_EbbeSign);

    ApplyTheme(0);
    BeginNormalPaletteFade(PALETTES_ALL, 1, 16, 0, RGB_BLACK);
    CreateTask(Task_HalunaOpening, 0);

    gHalunaTitleWaitForIntroSong = FALSE;
    EnableInterrupts(INTR_FLAG_VBLANK);
    SetVBlankCallback(VBlankCB_Opening);
    SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_0 | DISPCNT_OBJ_1D_MAP | DISPCNT_OBJ_ON);
    ShowBg(0);
    ShowBg(1);
    ShowBg(3);
    m4aSongNumStart(MUS_HALUNA_OPENING);
}

static void HalunaOpening_Finish(u8 taskId)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sShots); i++)
        EndShot(i);
    ResetSpriteData();
    FreeAllSpritePalettes();
    FreeAllWindowBuffers();
    for (i = 0; i < 3; i++)
    {
        UnsetBgTilemapBuffer(sBgTemplates[i].bg);
        Free(sOp->tilemaps[i]);
    }
    FREE_AND_SET_NULL(sOp);
    DestroyTask(taskId);
    SetMainCallback2(CB2_InitTitleScreen);
}

static void Task_HalunaOpening(u8 taskId)
{
    u16 f = sOp->frame;

    // stripes drift diagonally
    SetGpuReg(REG_OFFSET_BG3HOFS, f);
    SetGpuReg(REG_OFFSET_BG3VOFS, f / 2);

    switch (sOp->state)
    {
    case 0:
        if (f <= OPENING_END)
            RunTimeline(f);
        if (f >= OPENING_END && !gPaletteFade.active)
        {
            gHalunaTitleWaitForIntroSong = TRUE;   // let the final chord ring into the title
            HalunaOpening_Finish(taskId);
            return;
        }
        if (f > 30 && f < 18 * BAR && JOY_NEW(A_BUTTON | B_BUTTON | START_BUTTON | SELECT_BUTTON))
        {
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_WHITEALPHA);
            m4aMPlayFadeOut(&gMPlayInfo_BGM, 4);
            sOp->state = 1;
        }
        break;
    case 1:   // skipped
        if (!gPaletteFade.active)
        {
            HalunaOpening_Finish(taskId);
            return;
        }
        break;
    }
    sOp->frame++;
}

void CB2_HalunaOpening(void)
{
    if (gMain.state == 0)
    {
        HalunaOpening_Init();
        gMain.state = 1;
        return;
    }
    RunTasks();
    RunTextPrinters();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}
