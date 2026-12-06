// Pokemon Legenden Haluna: the ISLAND PAD with ISLAND ROTOM.
//
// A tablet key item with one app per ride Pokemon. The ride Pokemon replace the HMs: they do the
// field moves without anyone in the party knowing the move. A ride gets registered in the pad at a
// story event (Common_EventScript_HalunaRegisterRide) and still needs the matching badge.
// Rotom lives in the pad, explains the apps and gives tips for the next goal.
// Graphics: tools/haluna_ui/island_pad.py
#include "global.h"
#include "bg.h"
#include "event_data.h"
#include "event_object_lock.h"
#include "event_object_movement.h"
#include "event_scripts.h"
#include "field_effect.h"
#include "field_move.h"
#include "field_player_avatar.h"
#include "field_screen_effect.h"
#include "field_weather.h"
#include "fieldmap.h"
#include "gpu_regs.h"
#include "haluna_pad.h"
#include "item.h"
#include "item_menu.h"
#include "item_use.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "overworld.h"
#include "palette.h"
#include "pokemon_icon.h"
#include "random.h"
#include "region_map.h"
#include "rtc.h"
#include "scanline_effect.h"
#include "script.h"
#include "script_menu.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "strings.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/event_objects.h"
#include "constants/items.h"
#include "constants/rgb.h"
#include "constants/songs.h"

extern const u8 EventScript_UseSurf[];
extern const u8 EventScript_RockSmash[];
extern const u8 EventScript_HalunaPadStrength[];

u16 gHalunaRideSpecies;
bool8 gHalunaPadFly;

// ---------------------------------------------------------------- rides
struct HalunaRide
{
    u16 species;
    u8 fieldMove;          // FIELD_MOVES_COUNT: none
    u16 flag;              // registered in the pad (0: comes with the pad)
    const u8 *title;
    const u8 *desc;
    const u8 *locked;
    const u8 *registered;  // Rotom's comment when the ride is registered
};

static const struct HalunaRide sRides[HALUNA_RIDE_COUNT] =
{
    [HALUNA_RIDE_DONPHAN] =
    {
        .species = SPECIES_DONPHAN,
        .fieldMove = FIELD_MOVE_ROCK_SMASH,
        .flag = FLAG_RECEIVED_HM_ROCK_SMASH,
        .title = COMPOUND_STRING("DONPHAN - Rock Smash"),
        .desc = COMPOUND_STRING("Stand in front of a cracked rock\nand DONPHAN rolls right through!"),
        .locked = COMPOUND_STRING("Bzzt! Locked. Win the trial in\nASHVALE to unlock DONPHAN!"),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! DONPHAN rolls through\ncracked rocks for you now!"),
    },
    [HALUNA_RIDE_WAILORD] =
    {
        .species = SPECIES_WAILORD,
        .fieldMove = FIELD_MOVE_SURF,
        .flag = FLAG_RECEIVED_HM_SURF,
        .title = COMPOUND_STRING("WAILORD - Surf"),
        .desc = COMPOUND_STRING("Face the sea and WAILORD carries\nyou across the waves!"),
        .locked = COMPOUND_STRING("Bzzt! Locked. The sailor in\nPALMGROVE knows a big friend..."),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! Walk up to the sea and\nWAILORD will carry you!"),
    },
    [HALUNA_RIDE_SALAMENCE] =
    {
        .species = SPECIES_SALAMENCE,
        .fieldMove = FIELD_MOVE_FLY,
        .flag = FLAG_RECEIVED_HM_FLY,
        .title = COMPOUND_STRING("SALAMENCE - Fly"),
        .desc = COMPOUND_STRING("SALAMENCE flies you to any place\nyou have visited. Tap to fly!"),
        .locked = COMPOUND_STRING("Bzzt! Locked. Win the trial in\nTHERMAL CITY to unlock SALAMENCE!"),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! Open me and tap\nSALAMENCE to fly anywhere!"),
    },
    [HALUNA_RIDE_HARIYAMA] =
    {
        .species = SPECIES_HARIYAMA,
        .fieldMove = FIELD_MOVE_STRENGTH,
        .flag = FLAG_RECEIVED_HM_STRENGTH,
        .title = COMPOUND_STRING("HARIYAMA - Strength"),
        .desc = COMPOUND_STRING("Tap and HARIYAMA helps you push\nheavy boulders around."),
        .locked = COMPOUND_STRING("Bzzt! Locked. HARIYAMA joins after\nthe fourth trial!"),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! HARIYAMA can push heavy\nboulders for you now!"),
    },
    [HALUNA_RIDE_GYARADOS] =
    {
        .species = SPECIES_GYARADOS,
        .fieldMove = FIELD_MOVE_WATERFALL,
        .flag = FLAG_RECEIVED_HM_WATERFALL,
        .title = COMPOUND_STRING("GYARADOS - Waterfall"),
        .desc = COMPOUND_STRING("Surf up to a waterfall and press A.\nGYARADOS climbs right up!"),
        .locked = COMPOUND_STRING("Bzzt! Locked. GYARADOS joins after\nthe eighth trial!"),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! GYARADOS climbs any\nwaterfall for you now!"),
    },
    [HALUNA_RIDE_RELICANTH] =
    {
        .species = SPECIES_RELICANTH,
        .fieldMove = FIELD_MOVE_DIVE,
        .flag = FLAG_RECEIVED_HM_DIVE,
        .title = COMPOUND_STRING("RELICANTH - Dive"),
        .desc = COMPOUND_STRING("Surf over dark, deep water and\npress B to dive with RELICANTH."),
        .locked = COMPOUND_STRING("Bzzt! Locked. RELICANTH joins after\nthe seventh trial!"),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! RELICANTH takes you\ndown into deep water now!"),
    },
    [HALUNA_RIDE_MIGHTYENA] =
    {
        .species = SPECIES_MIGHTYENA,
        .fieldMove = FIELD_MOVES_COUNT,
        .flag = 0,
        .title = COMPOUND_STRING("MIGHTYENA - Sniff"),
        .desc = COMPOUND_STRING("Tap and MIGHTYENA sniffs out items\nhidden close by."),
        .locked = COMPOUND_STRING("Bzzt! Locked."),
        .registered = COMPOUND_STRING("ROTOM: Bzzt! MIGHTYENA sniffs out\nhidden items for you!"),
    },
};

bool32 HalunaRide_IsUnlocked(u32 ride)
{
    const struct HalunaRide *r = &sRides[ride];

    if (!CheckBagHasItem(ITEM_ISLAND_PAD, 1))
        return FALSE;
    if (r->flag != 0 && !FlagGet(r->flag))
        return FALSE;
    if (r->fieldMove != FIELD_MOVES_COUNT && !IsFieldMoveUnlocked(r->fieldMove))
        return FALSE;
    return TRUE;
}

bool32 HalunaRide_CanUseFieldMove(enum FieldMove fieldMove)
{
    u32 i;
    for (i = 0; i < HALUNA_RIDE_COUNT; i++)
    {
        if (sRides[i].fieldMove == fieldMove && HalunaRide_IsUnlocked(i))
        {
            gHalunaRideSpecies = sRides[i].species;
            return TRUE;
        }
    }
    return FALSE;
}

void HalunaRide_Register(void)
{
    u32 ride = gSpecialVar_0x8004;
    if (ride >= HALUNA_RIDE_COUNT)
        return;
    if (sRides[ride].flag != 0)
        FlagSet(sRides[ride].flag);
    StringCopy(gStringVar1, GetSpeciesName(sRides[ride].species));
    StringExpandPlaceholders(gStringVar4, sRides[ride].registered);
}

// palettes of the ride sprites in the overworld (surf blob = Wailord, fly bird = Salamence)
#define TAG_RIDE_WAILORD   0x5A10
#define TAG_RIDE_SALAMENCE 0x5A11
static const u16 sPal_RideWailord[] = INCGFX_U16("graphics/haluna_pad/surf_wailord.png", ".gbapal");
static const u16 sPal_RideSalamence[] = INCGFX_U16("graphics/haluna_pad/fly_salamence.png", ".gbapal");

static u8 LoadRidePalette(const u16 *data, u16 tag)
{
    struct SpritePalette pal = {data, tag};
    u8 index = IndexOfSpritePaletteTag(tag);
    if (index != 0xFF)
        return index;
    index = LoadSpritePalette(&pal);
    if (index == 0xFF)
        return 0;
    UpdateSpritePaletteWithWeather(index, FALSE);
    return index;
}

u8 HalunaRide_LoadSurfPalette(void)
{
    return LoadRidePalette(sPal_RideWailord, TAG_RIDE_WAILORD);
}

u8 HalunaRide_LoadFlyPalette(void)
{
    return LoadRidePalette(sPal_RideSalamence, TAG_RIDE_SALAMENCE);
}

// ---------------------------------------------------------------- the pad screen
#define APP_COUNT   8
#define APP_ROTOM   7
#define TAG_CURSOR  0x5A00
#define TAG_LOCK    0x5A01
#define TAG_GRAY    0x5A20   // + icon palette index: greyed out icon palettes

enum
{
    WIN_STATUS,
    WIN_SPEECH,
};

enum
{
    PAD_ACT_NONE,
    PAD_ACT_SURF,
    PAD_ACT_ROCK_SMASH,
    PAD_ACT_STRENGTH,
    PAD_ACT_SNIFF,
    PAD_ACT_FLY,
};

static const u8 sAppCols[4] = {3, 9, 15, 21};
static const u8 sAppRows[2] = {3, 9};

static const u32 sPadTiles[] = INCGFX_U32("graphics/haluna_pad/pad_tiles.png", ".4bpp");
static const u16 sPadMap[] = INCBIN_U16("graphics/haluna_pad/pad.bin");
static const u16 sPadPal[] = INCBIN_U16("graphics/haluna_pad/pad.gbapal");
static const u32 sCursorGfx[] = INCGFX_U32("graphics/haluna_pad/cursor.png", ".4bpp");
static const u16 sCursorPal[] = INCGFX_U16("graphics/haluna_pad/cursor.png", ".gbapal");
static const u32 sLockGfx[] = INCGFX_U32("graphics/haluna_pad/lock.png", ".4bpp");

static const struct SpriteSheet sSheet_Cursor = {sCursorGfx, 64 * 64 / 2, TAG_CURSOR};
static const struct SpriteSheet sSheet_Lock = {sLockGfx, 16 * 16 / 2, TAG_LOCK};
static const struct SpritePalette sSpritePal_Cursor = {sCursorPal, TAG_CURSOR};

static const struct OamData sOam_64x64 = {.shape = SPRITE_SHAPE(64x64), .size = SPRITE_SIZE(64x64), .priority = 0};
static const struct OamData sOam_16x16 = {.shape = SPRITE_SHAPE(16x16), .size = SPRITE_SIZE(16x16), .priority = 0};

static void SpriteCB_Cursor(struct Sprite *sprite);

static const struct SpriteTemplate sTemplate_Cursor =
{
    .tileTag = TAG_CURSOR,
    .paletteTag = TAG_CURSOR,
    .oam = &sOam_64x64,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Cursor,
};

static const struct SpriteTemplate sTemplate_Lock =
{
    .tileTag = TAG_LOCK,
    .paletteTag = TAG_CURSOR,
    .oam = &sOam_16x16,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

static const struct BgTemplate sBgTemplates[] =
{
    {.bg = 0, .charBaseIndex = 0, .mapBaseIndex = 31, .screenSize = 0, .paletteMode = 0, .priority = 0, .baseTile = 0},
    {.bg = 1, .charBaseIndex = 2, .mapBaseIndex = 30, .screenSize = 0, .paletteMode = 0, .priority = 1, .baseTile = 0},
};

static const struct WindowTemplate sWindowTemplates[] =
{
    [WIN_STATUS] = {.bg = 0, .tilemapLeft = 1, .tilemapTop = 1, .width = 28, .height = 2, .paletteNum = 0, .baseBlock = 1},
    [WIN_SPEECH] = {.bg = 0, .tilemapLeft = 6, .tilemapTop = 15, .width = 22, .height = 4, .paletteNum = 0, .baseBlock = 57},
    DUMMY_WIN_TEMPLATE,
};

static const u8 sColors_Speech[] = {15, 14, 13};
static const u8 sColors_Status[] = {0, 15, 14};

struct IslandPad
{
    u8 state;
    u8 cursor;
    u8 action;
    u8 cursorSpriteId;
    u8 iconSpriteIds[APP_COUNT];
    u8 rotomSpriteId;
    u16 lastMinute;
    u16 bgMap[0x400];
};

static EWRAM_DATA struct IslandPad *sPad = NULL;
static EWRAM_DATA u8 sPadCursorMemory = 0;

static void CB2_IslandPad(void);
static void VBlankCB_IslandPad(void);
static void Task_PadInput(u8 taskId);
static void Task_PadClose(u8 taskId);
static void DrawStatus(void);
static void Say(const u8 *text);
static void SayAppInfo(void);
static void SayProgressTip(void);

static const u8 sText_PadTitle[] = _("ISLAND PAD");
static const u8 sText_Badges[] = _("{STR_VAR_1}/8");
static const u8 sText_RotomName[] = _("ROTOM");
static const u8 sText_RotomApp[] = _("Bzzt! That's me, ISLAND ROTOM!\nTap me for a tip!");
static const u8 sText_AlreadySurfing[] = _("Bzzt! You're already riding\nWAILORD! Enjoy the waves!");
static const u8 sText_FaceWater[] = _("Bzzt! Face the open sea first,\nthen WAILORD can carry you!");
static const u8 sText_FaceRock[] = _("Bzzt! Stand in front of a cracked\nrock, then call DONPHAN!");
static const u8 sText_CantFlyHere[] = _("Bzzt! SALAMENCE can't fly in\nhere. Let's go outside first!");
static const u8 sText_StrengthOn[] = _("Bzzt! HARIYAMA is already helping\nyou push boulders!");
static const u8 sText_NoSniffWater[] = _("Bzzt! MIGHTYENA can't sniff\nanything out on the water!");

static const u8 sText_TipNextTrial[] = _("Bzzt! You have {STR_VAR_2} badges. Your next\ntrial awaits in {STR_VAR_1}!");
static const u8 sText_TipLeague[] = _("Bzzt! All 8 badges! The SUMMIT\nLEAGUE is waiting for you!");
static const u8 sText_TipChampion[] = _("Bzzt! Champion! Let's find every\nPOKéMON on HALUNA together!");

static const u8 *const sChatter[] =
{
    COMPOUND_STRING("Bzzt! You run by default. Hold B\nif you want to walk slowly."),
    COMPOUND_STRING("Bzzt! Rustling grass? Your DEXNAV\nshows what is hiding there!"),
    COMPOUND_STRING("Bzzt! The POKé VIAL refills at\nevery POKéMON CENTER."),
    COMPOUND_STRING("Bzzt! Register me with SELECT in\nthe BAG. Then I'm one tap away!"),
    COMPOUND_STRING("Bzzt! Shiny POKéMON sparkle when\nthey appear. Keep your eyes open!"),
    COMPOUND_STRING("Bzzt! Coconut balls on the ground\nhold items. Grab them all!"),
    COMPOUND_STRING("Bzzt! Ride POKéMON never need a\nmove slot. Teach your team freely!"),
    COMPOUND_STRING("Bzzt! I love this island. The WIFI\non the beach is great!"),
};

static const mapsec_u16_t sTrialTowns[8] =
{
    MAPSEC_HALUNA_PALMENHAIN, MAPSEC_HALUNA_ASCHENTAL, MAPSEC_HALUNA_THERMALSTADT, MAPSEC_HALUNA_FALLHOEHE,
    MAPSEC_HALUNA_LIANENDORF, MAPSEC_HALUNA_DUENENPOSTEN, MAPSEC_HALUNA_STERNHAFEN, MAPSEC_HALUNA_PERLENDORF,
};

static u32 CountBadges(void)
{
    u32 i, n = 0;
    for (i = 0; i < 8; i++)
        if (FlagGet(FLAG_BADGE01_GET + i))
            n++;
    return n;
}

static bool32 AppUnlocked(u32 app)
{
    return app == APP_ROTOM || HalunaRide_IsUnlocked(app);
}

static u16 AppSpecies(u32 app)
{
    return app == APP_ROTOM ? SPECIES_ROTOM : sRides[app].species;
}

static void AppCenter(u32 app, s16 *x, s16 *y)
{
    *x = sAppCols[app % 4] * 8 + 20;
    *y = sAppRows[app / 4] * 8 + 20;
}

void CB2_OpenIslandPad(void)
{
    switch (gMain.state)
    {
    case 0:
        SetVBlankCallback(NULL);
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        ScanlineEffect_Stop();
        ResetTasks();
        ResetSpriteData();
        ResetPaletteFade();
        FreeAllSpritePalettes();
        FreeSpriteTileRanges();
        if (sPad == NULL)
            sPad = AllocZeroed(sizeof(*sPad));
        gMain.state++;
        break;
    case 1:
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
        SetBgTilemapBuffer(1, sPad->bgMap);
        LoadBgTiles(1, sPadTiles, sizeof(sPadTiles), 0);
        CopyToBgTilemapBuffer(1, sPadMap, sizeof(sPadMap), 0);
        CopyBgTilemapBufferToVram(1);
        InitWindows(sWindowTemplates);
        DeactivateAllTextPrinters();
        LoadPalette(sPadPal, BG_PLTT_ID(0), PLTT_SIZE_4BPP);
        FillWindowPixelBuffer(WIN_STATUS, PIXEL_FILL(0));
        FillWindowPixelBuffer(WIN_SPEECH, PIXEL_FILL(15));
        PutWindowTilemap(WIN_STATUS);
        PutWindowTilemap(WIN_SPEECH);
        for (u32 i = 0; i < 4; i++)
        {
            SetGpuReg(REG_OFFSET_BG0HOFS + i * 4, 0);
            SetGpuReg(REG_OFFSET_BG0VOFS + i * 4, 0);
        }
        gMain.state++;
        break;
    case 2:
    {
        u32 i, k;
        LoadSpriteSheet(&sSheet_Cursor);
        LoadSpriteSheet(&sSheet_Lock);
        LoadSpritePalette(&sSpritePal_Cursor);
        LoadMonIconPalettes();
        sPad->cursor = sPadCursorMemory < APP_COUNT ? sPadCursorMemory : 0;
        for (i = 0; i < APP_COUNT; i++)
        {
            s16 x, y;
            u8 id;
            AppCenter(i, &x, &y);
            id = CreateMonIcon(AppSpecies(i), SpriteCB_MonIcon, x, y - 2, 2, 0);
            gSprites[id].oam.priority = 0;
            sPad->iconSpriteIds[i] = id;
            if (!AppUnlocked(i))
            {
                // grey copy of the icon's palette
                u16 tag = TAG_GRAY + gSprites[id].oam.paletteNum;
                u8 slot = IndexOfSpritePaletteTag(tag);
                if (slot == 0xFF)
                {
                    u16 grey[16];
                    struct SpritePalette pal = {grey, tag};
                    const u16 *src = &gPlttBufferUnfaded[OBJ_PLTT_ID(gSprites[id].oam.paletteNum)];
                    for (k = 0; k < 16; k++)
                    {
                        u32 c = src[k];
                        u32 l = ((c & 0x1F) * 3 + ((c >> 5) & 0x1F) * 6 + ((c >> 10) & 0x1F)) / 10;
                        l = l / 2 + 6;
                        grey[k] = RGB(l, l, l);
                    }
                    slot = LoadSpritePalette(&pal);
                }
                if (slot != 0xFF)
                    gSprites[id].oam.paletteNum = slot;
                gSprites[id].callback = SpriteCallbackDummy;   // locked apps don't wiggle
                CreateSprite(&sTemplate_Lock, x + 13, y + 13, 0);
            }
        }
        sPad->rotomSpriteId = CreateMonIcon(SPECIES_ROTOM, SpriteCB_MonIcon, 24, 134, 2, 0);
        gSprites[sPad->rotomSpriteId].oam.priority = 0;
        sPad->cursorSpriteId = CreateSprite(&sTemplate_Cursor, 0, 0, 1);
        gMain.state++;
        break;
    }
    case 3:
        DrawStatus();
        SayProgressTip();
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON | DISPCNT_BG1_ON);
        ShowBg(0);
        ShowBg(1);
        SetVBlankCallback(VBlankCB_IslandPad);
        SetMainCallback2(CB2_IslandPad);
        CreateTask(Task_PadInput, 0);
        gMain.state = 0;
        break;
    }
}

static void CB2_IslandPad(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    DoScheduledBgTilemapCopiesToVram();
    UpdatePaletteFade();
    RunTextPrinters();
}

static void VBlankCB_IslandPad(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void SpriteCB_Cursor(struct Sprite *sprite)
{
    s16 x, y;
    AppCenter(sPad->cursor, &x, &y);
    sprite->x = x;
    sprite->y = y;
    sprite->data[0]++;
    sprite->y2 = ((sprite->data[0] >> 4) & 1) ? -1 : 0;
}

static void DrawStatus(void)
{
    u8 *s = gStringVar4;
    FillWindowPixelBuffer(WIN_STATUS, PIXEL_FILL(0));
    AddTextPrinterParameterized3(WIN_STATUS, FONT_NORMAL, 4, 0, sColors_Status, TEXT_SKIP_DRAW, sText_PadTitle);

    ConvertIntToDecimalStringN(gStringVar1, CountBadges(), STR_CONV_MODE_LEFT_ALIGN, 1);
    StringExpandPlaceholders(s, sText_Badges);
    AddTextPrinterParameterized3(WIN_STATUS, FONT_NORMAL, 128, 0, sColors_Status, TEXT_SKIP_DRAW, COMPOUND_STRING("Badges"));
    AddTextPrinterParameterized3(WIN_STATUS, FONT_NORMAL, 166, 0, sColors_Status, TEXT_SKIP_DRAW, s);

    RtcCalcLocalTime();
    s = ConvertIntToDecimalStringN(gStringVar1, gLocalTime.hours, STR_CONV_MODE_LEADING_ZEROS, 2);
    *s++ = CHAR_COLON;
    ConvertIntToDecimalStringN(s, gLocalTime.minutes, STR_CONV_MODE_LEADING_ZEROS, 2);
    AddTextPrinterParameterized3(WIN_STATUS, FONT_NORMAL, 192, 0, sColors_Status, TEXT_SKIP_DRAW, gStringVar1);
    sPad->lastMinute = gLocalTime.minutes;
    CopyWindowToVram(WIN_STATUS, COPYWIN_FULL);
}

static void Say(const u8 *text)
{
    FillWindowPixelBuffer(WIN_SPEECH, PIXEL_FILL(15));
    AddTextPrinterParameterized3(WIN_SPEECH, FONT_NARROW, 2, 1, sColors_Speech, TEXT_SKIP_DRAW, text);
    CopyWindowToVram(WIN_SPEECH, COPYWIN_FULL);
}

static void SayAppInfo(void)
{
    u32 app = sPad->cursor;
    if (app == APP_ROTOM)
        Say(sText_RotomApp);
    else if (!AppUnlocked(app))
        Say(sRides[app].locked);
    else
        Say(sRides[app].desc);
}

static void SayProgressTip(void)
{
    u32 badges = CountBadges();
    if (FlagGet(FLAG_SYS_GAME_CLEAR))
    {
        Say(sText_TipChampion);
    }
    else if (badges >= 8)
    {
        Say(sText_TipLeague);
    }
    else
    {
        GetMapName(gStringVar1, sTrialTowns[badges], 0);
        ConvertIntToDecimalStringN(gStringVar2, badges, STR_CONV_MODE_LEFT_ALIGN, 1);
        StringExpandPlaceholders(gStringVar4, sText_TipNextTrial);
        Say(gStringVar4);
    }
}

static bool32 FacingBreakableRock(void)
{
    s16 x, y;
    u8 id;
    GetXYCoordsOneStepInFrontOfPlayer(&x, &y);
    id = GetObjectEventIdByPosition(x, y, gObjectEvents[gPlayerAvatar.objectEventId].currentElevation);
    if (id == OBJECT_EVENTS_COUNT)
        id = GetObjectEventIdByPosition(x, y, 0);
    if (id == OBJECT_EVENTS_COUNT || gObjectEvents[id].graphicsId != OBJ_EVENT_GFX_BREAKABLE_ROCK)
        return FALSE;
    gSpecialVar_LastTalked = gObjectEvents[id].localId;
    return TRUE;
}

static void Close(u8 taskId, u8 action)
{
    sPad->action = action;
    sPadCursorMemory = sPad->cursor;
    PlaySE(SE_PC_OFF);
    BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
    gTasks[taskId].func = Task_PadClose;
}

static void TryUseApp(u8 taskId)
{
    u32 app = sPad->cursor;

    if (app == APP_ROTOM)
    {
        PlaySE(SE_BALL_TRAY_ENTER);
        if (Random() % 2)
            SayProgressTip();
        else
            Say(sChatter[Random() % ARRAY_COUNT(sChatter)]);
        return;
    }
    if (!AppUnlocked(app))
    {
        PlaySE(SE_FAILURE);
        Say(sRides[app].locked);
        return;
    }
    switch (app)
    {
    case HALUNA_RIDE_DONPHAN:
        if (FacingBreakableRock())
            { Close(taskId, PAD_ACT_ROCK_SMASH); return; }
        Say(sText_FaceRock);
        break;
    case HALUNA_RIDE_WAILORD:
        if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING))
            Say(sText_AlreadySurfing);
        else if (IsPlayerFacingSurfableFishableWater())
            { Close(taskId, PAD_ACT_SURF); return; }
        else
            Say(sText_FaceWater);
        break;
    case HALUNA_RIDE_SALAMENCE:
        if (Overworld_MapTypeAllowsTeleportAndFly(gMapHeader.mapType))
            { Close(taskId, PAD_ACT_FLY); return; }
        Say(sText_CantFlyHere);
        break;
    case HALUNA_RIDE_HARIYAMA:
        if (FlagGet(FLAG_SYS_USE_STRENGTH))
            Say(sText_StrengthOn);
        else
            { Close(taskId, PAD_ACT_STRENGTH); return; }
        break;
    case HALUNA_RIDE_MIGHTYENA:
        if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING | PLAYER_AVATAR_FLAG_UNDERWATER))
            Say(sText_NoSniffWater);
        else
            { Close(taskId, PAD_ACT_SNIFF); return; }
        break;
    default:   // Gyarados and Relicanth work by themselves
        Say(sRides[app].desc);
        break;
    }
    PlaySE(SE_SELECT);
}

static void Task_PadInput(u8 taskId)
{
    u32 old = sPad->cursor;

    if (gPaletteFade.active)
        return;

    RtcCalcLocalTime();
    if (gLocalTime.minutes != sPad->lastMinute)
        DrawStatus();

    if (JOY_NEW(B_BUTTON))
    {
        Close(taskId, PAD_ACT_NONE);
        return;
    }
    if (JOY_NEW(A_BUTTON))
    {
        TryUseApp(taskId);
        return;
    }
    if (JOY_NEW(DPAD_LEFT))
        sPad->cursor = (sPad->cursor & 4) | ((sPad->cursor + 3) & 3);
    else if (JOY_NEW(DPAD_RIGHT))
        sPad->cursor = (sPad->cursor & 4) | ((sPad->cursor + 1) & 3);
    else if (JOY_NEW(DPAD_UP) || JOY_NEW(DPAD_DOWN))
        sPad->cursor ^= 4;

    if (sPad->cursor != old)
    {
        PlaySE(SE_SELECT);
        SayAppInfo();
    }
}

static void FieldCB_IslandPadAction(void);

static void Task_PadClose(u8 taskId)
{
    u8 action;

    if (gPaletteFade.active)
        return;

    action = sPad->action;
    FreeAllWindowBuffers();
    FREE_AND_SET_NULL(sPad);
    DestroyTask(taskId);
    gMain.state = 0;
    if (action == PAD_ACT_FLY)
    {
        gHalunaPadFly = TRUE;
        SetMainCallback2(CB2_OpenFlyMap);
        return;
    }
    gSpecialVar_0x8005 = action;
    gFieldCallback = FieldCB_IslandPadAction;
    SetMainCallback2(CB2_ReturnToField);
}

static void Task_IslandPadFieldAction(u8 taskId)
{
    if (!IsWeatherNotFadingIn())
        return;
    switch (gTasks[taskId].data[0])
    {
    case PAD_ACT_SURF:
        DestroyTask(taskId);
        ScriptContext_SetupScript(EventScript_UseSurf);
        break;
    case PAD_ACT_ROCK_SMASH:
        DestroyTask(taskId);
        ScriptContext_SetupScript(EventScript_RockSmash);
        break;
    case PAD_ACT_STRENGTH:
        DestroyTask(taskId);
        gHalunaRideSpecies = SPECIES_HARIYAMA;
        ScriptContext_SetupScript(EventScript_HalunaPadStrength);
        break;
    case PAD_ACT_SNIFF:
        gTasks[taskId].data[0] = 0;
        gTasks[taskId].func = HalunaPad_Sniff;
        break;
    default:
        DestroyTask(taskId);
        UnlockPlayerFieldControls();
        ScriptUnfreezeObjectEvents();
        break;
    }
}

static void FieldCB_IslandPadAction(void)
{
    u8 taskId;
    LockPlayerFieldControls();
    FadeInFromBlack();
    taskId = CreateTask(Task_IslandPadFieldAction, 8);
    gTasks[taskId].data[0] = gSpecialVar_0x8005;
}

// For the autotest: the first Rotom text with a line wider than the speech bubble (NULL: all fit)
static bool32 TooWide(const u8 *text)
{
    u8 line[64];
    u32 n = 0;
    for (;; text++)
    {
        if (*text == CHAR_NEWLINE || *text == EOS || n == sizeof(line) - 1)
        {
            line[n] = EOS;
            if (GetStringWidth(FONT_NARROW, line, 0) > 172)
                return TRUE;
            if (*text == EOS)
                return FALSE;
            n = 0;
        }
        else
        {
            line[n++] = *text;
        }
    }
}

const u8 *HalunaPad_FindTooWideText(void)
{
    static const u8 *const sFixed[] = {
        sText_RotomApp, sText_AlreadySurfing, sText_FaceWater, sText_FaceRock, sText_CantFlyHere,
        sText_StrengthOn, sText_NoSniffWater, sText_TipLeague, sText_TipChampion,
    };
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sFixed); i++)
        if (TooWide(sFixed[i]))
            return sFixed[i];
    for (i = 0; i < ARRAY_COUNT(sChatter); i++)
        if (TooWide(sChatter[i]))
            return sChatter[i];
    for (i = 0; i < HALUNA_RIDE_COUNT; i++)
    {
        if (TooWide(sRides[i].desc))
            return sRides[i].desc;
        if (TooWide(sRides[i].locked))
            return sRides[i].locked;
    }
    for (i = 0; i < ARRAY_COUNT(sTrialTowns); i++)
    {
        GetMapName(gStringVar1, sTrialTowns[i], 0);
        StringCopy(gStringVar2, COMPOUND_STRING("7"));
        StringExpandPlaceholders(gStringVar4, sText_TipNextTrial);
        if (TooWide(gStringVar4))
            return gStringVar4;
    }
    return NULL;
}

// ---------------------------------------------------------------- SELECT menu
// With the pad registered, SELECT opens a small menu in the field: the ride actions that are unlocked,
// "Open ISLAND PAD" for the full pad and "Cancel". Gyarados and Relicanth work by themselves.
#define PADMENU_OPEN     HALUNA_RIDE_COUNT
#define PADMENU_CANCEL   (HALUNA_RIDE_COUNT + 1)
#define PADMENU_MAX      (HALUNA_RIDE_COUNT + 2)
#define tMenuWindow      data[15]

static const u8 sText_PadMenuOpen[] = _("Open ISLAND PAD");
static EWRAM_DATA u8 sPadMenuItems[PADMENU_MAX] = {0};
static EWRAM_DATA u8 sPadMenuCount = 0;
static EWRAM_DATA u8 sPadMenuLast = 0;

static bool32 RideInMenu(u32 ride)
{
    return ride != HALUNA_RIDE_GYARADOS && ride != HALUNA_RIDE_RELICANTH && HalunaRide_IsUnlocked(ride);
}

static const u8 *PadMenuText(u32 item)
{
    if (item == PADMENU_OPEN)
        return sText_PadMenuOpen;
    if (item == PADMENU_CANCEL)
        return gText_Cancel;
    return sRides[item].title;
}

static void Task_PadMenuInput(u8 taskId);

void HalunaPad_OpenFieldMenu(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    u32 i, w, width = 0, cursor = 0;
    u8 windowId;

    sPadMenuCount = 0;
    for (i = 0; i < HALUNA_RIDE_COUNT; i++)
    {
        if (!RideInMenu(i))
            continue;
        if (i == sPadMenuLast)
            cursor = sPadMenuCount;
        sPadMenuItems[sPadMenuCount++] = i;
    }
    sPadMenuItems[sPadMenuCount++] = PADMENU_OPEN;
    sPadMenuItems[sPadMenuCount++] = PADMENU_CANCEL;
    for (i = 0; i < sPadMenuCount; i++)
    {
        w = GetStringWidth(FONT_NORMAL, PadMenuText(sPadMenuItems[i]), 0);
        if (w > width)
            width = w;
    }
    width = (width + 8 + 7) / 8;
    if (width > 27)
        width = 27;

    LoadMessageBoxAndBorderGfx();
    windowId = CreateWindowFromRect(28 - width, 0, width, sPadMenuCount * 2);
    SetStandardWindowBorderStyle(windowId, FALSE);
    for (i = 0; i < sPadMenuCount; i++)
        AddTextPrinterParameterized(windowId, FONT_NORMAL, PadMenuText(sPadMenuItems[i]), 8, i * 16 + 1, TEXT_SKIP_DRAW, NULL);
    InitMenuInUpperLeftCornerNormal(windowId, sPadMenuCount, cursor);
    CopyWindowToVram(windowId, COPYWIN_FULL);
    PlaySE(SE_PC_LOGIN);
    tMenuWindow = windowId;
    gTasks[taskId].func = Task_PadMenuInput;
}

static void Task_PadMenuEnd(u8 taskId)
{
    DestroyTask(taskId);
    ScriptUnfreezeObjectEvents();
    UnlockPlayerFieldControls();
}

// Rotom's answer in the field message box, closed with A or B
static void Task_PadMenuWaitMessage(u8 taskId)
{
    if (JOY_NEW(A_BUTTON | B_BUTTON))
    {
        ClearDialogWindowAndFrame(0, TRUE);
        Task_PadMenuEnd(taskId);
    }
}

static void PadMenuSay(u8 taskId, const u8 *text)
{
    PlaySE(SE_SELECT);
    DisplayItemMessageOnField(taskId, text, Task_PadMenuWaitMessage);
}

static void PadMenuScript(u8 taskId, const u8 *script)
{
    DestroyTask(taskId);
    ScriptContext_SetupScript(script);
}

static void Task_PadMenuOpenFlyMap(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CleanupOverworldWindowsAndTilemaps();
        gHalunaPadFly = HALUNA_PAD_FLY_FIELD;
        SetMainCallback2(CB2_OpenFlyMap);
        DestroyTask(taskId);
    }
}

static void PadMenuDo(u8 taskId, u32 item)
{
    u32 i;

    if (item < HALUNA_RIDE_COUNT)
        sPadMenuLast = item;
    switch (item)
    {
    case PADMENU_CANCEL:
        Task_PadMenuEnd(taskId);
        return;
    case PADMENU_OPEN:
        PlaySE(SE_PC_LOGIN);
        FadeScreen(FADE_TO_BLACK, 0);
        gTasks[taskId].func = Task_OpenIslandPadFromField;
        return;
    case HALUNA_RIDE_DONPHAN:
        if (FacingBreakableRock())
            PadMenuScript(taskId, EventScript_RockSmash);
        else
            PadMenuSay(taskId, sText_FaceRock);
        return;
    case HALUNA_RIDE_WAILORD:
        if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING))
            PadMenuSay(taskId, sText_AlreadySurfing);
        else if (IsPlayerFacingSurfableFishableWater())
            PadMenuScript(taskId, EventScript_UseSurf);
        else
            PadMenuSay(taskId, sText_FaceWater);
        return;
    case HALUNA_RIDE_SALAMENCE:
        if (Overworld_MapTypeAllowsTeleportAndFly(gMapHeader.mapType))
        {
            PlaySE(SE_PC_LOGIN);
            FadeScreen(FADE_TO_BLACK, 0);
            gTasks[taskId].func = Task_PadMenuOpenFlyMap;
        }
        else
        {
            PadMenuSay(taskId, sText_CantFlyHere);
        }
        return;
    case HALUNA_RIDE_HARIYAMA:
        if (FlagGet(FLAG_SYS_USE_STRENGTH))
        {
            PadMenuSay(taskId, sText_StrengthOn);
        }
        else
        {
            gHalunaRideSpecies = SPECIES_HARIYAMA;
            PadMenuScript(taskId, EventScript_HalunaPadStrength);
        }
        return;
    case HALUNA_RIDE_MIGHTYENA:
        if (TestPlayerAvatarFlags(PLAYER_AVATAR_FLAG_SURFING | PLAYER_AVATAR_FLAG_UNDERWATER))
        {
            PadMenuSay(taskId, sText_NoSniffWater);
        }
        else
        {
            for (i = 0; i < NUM_TASK_DATA; i++)
                gTasks[taskId].data[i] = 0;
            gTasks[taskId].func = HalunaPad_Sniff;
        }
        return;
    }
    Task_PadMenuEnd(taskId);
}

static void Task_PadMenuInput(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    s8 input = Menu_ProcessInputNoWrap();

    if (input == MENU_NOTHING_CHOSEN)
        return;
    ClearStdWindowAndFrameToTransparent(tMenuWindow, TRUE);
    RemoveWindow(tMenuWindow);
    PadMenuDo(taskId, input == MENU_B_PRESSED ? PADMENU_CANCEL : sPadMenuItems[input]);
}

// fly map cancelled after it was opened from the SELECT menu: back to the field
void HalunaPad_ReturnToFieldFromFly(void)
{
    gSpecialVar_0x8005 = PAD_ACT_NONE;
    gFieldCallback = FieldCB_IslandPadAction;
    SetMainCallback2(CB2_ReturnToField);
}

// "Open ISLAND PAD" in the SELECT menu
void Task_OpenIslandPadFromField(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CleanupOverworldWindowsAndTilemaps();
        gMain.state = 0;
        SetMainCallback2(CB2_OpenIslandPad);
        DestroyTask(taskId);
    }
}
