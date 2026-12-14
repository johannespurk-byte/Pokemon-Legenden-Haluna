// Pokemon Legenden Haluna: ISLAND ROTOM in the field.
//
// With the ISLAND PAD in the bag, Rotom pops up at the top of the screen with a speech bubble when
// the map holds something an open quest needs (src/haluna_quests.c, targets from
// tools/haluna_quests/quests.py): once after entering the map and once more when the player gets
// close. It names the quest, the direction and the steps. The bubble does not stop the player and
// goes away after a few seconds, or at once when a script, a menu or a battle starts.
#include "global.h"
#include "bg.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "haluna_lang.h"
#include "haluna_quests.h"
#include "item.h"
#include "main.h"
#include "menu.h"
#include "fieldmap.h"
#include "map_name_popup.h"
#include "metatile_behavior.h"
#include "overworld.h"
#include "palette.h"
#include "pokemon_icon.h"
#include "script.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/items.h"
#include "constants/rgb.h"
#include "constants/songs.h"

#define ROTOM_PAL        13      // BG palette of the bubble (saved and restored)
#define ROTOM_BASE_TILE  0x107   // same tiles as the map name popup, which is never up at the same time
#define BUBBLE_FRAMES    200
#define CLOSE_STEPS      4       // "almost there" once the player is this close
#define SIDE_STEPS       10      // side quests only speak up this close

enum { C_CLEAR, C_WHITE, C_INK, C_SHADOW, C_EDGE, C_ACCENT };

static const u16 sBubblePal[16] =
{
    [C_CLEAR] = RGB(0, 0, 0),
    [C_WHITE] = RGB(31, 31, 30),
    [C_INK] = RGB(5, 7, 9),
    [C_SHADOW] = RGB(20, 21, 23),
    [C_EDGE] = RGB(3, 12, 15),
    [C_ACCENT] = RGB(29, 17, 8),
};
static const u8 sBubbleColors[] = {C_WHITE, C_INK, C_SHADOW};

static const struct WindowTemplate sBubbleWindow =
{
    .bg = 0, .tilemapLeft = 4, .tilemapTop = 1, .width = 24, .height = 5,
    .paletteNum = ROTOM_PAL, .baseBlock = ROTOM_BASE_TILE,
};

static const u8 sText_RotomPoint[] = _("Bzzt! {STR_VAR_1}!\n{STR_VAR_3} steps to the {STR_VAR_2}!");
static const u8 sText_RotomHere[] = _("Bzzt! {STR_VAR_1}!\nIt's right here, {STR_VAR_2}!");
static const u8 sText_RotomFollower[] = _("Bzzt! L puts your partner in its\nball. Shy POKéMON notice you less!");
static const u8 sText_RotomWhistle[] = _("Bzzt! R whistles for shy POKéMON!\nDon't run then, hold B to sneak!");
static const u8 *const sDirections[8] =
{
    COMPOUND_STRING("north"), COMPOUND_STRING("north-east"), COMPOUND_STRING("east"), COMPOUND_STRING("south-east"),
    COMPOUND_STRING("south"), COMPOUND_STRING("south-west"), COMPOUND_STRING("west"), COMPOUND_STRING("north-west"),
};

EWRAM_DATA u16 gHalunaRotomShown = 0;
static EWRAM_DATA u16 sLastMap = 0;
static EWRAM_DATA u16 sDelay = 0;
static EWRAM_DATA u16 sTimer = 0;
static EWRAM_DATA bool8 sShownHere = FALSE;     // the entry hint of this map was shown
static EWRAM_DATA bool8 sCloseShown = FALSE;    // the "almost there" hint was shown
static EWRAM_DATA bool8 sVisible = FALSE;
static EWRAM_DATA u8 sWindowId = 0;      // valid while sVisible
static EWRAM_DATA u8 sSpriteId = 0;      // valid while sVisible and sHasSprite
static EWRAM_DATA u16 sSavedPal[16] = {0};
static EWRAM_DATA bool8 sHasSprite = FALSE;

static u32 Direction(s32 dx, s32 dy)
{
    s32 ax = dx < 0 ? -dx : dx, ay = dy < 0 ? -dy : dy;
    if (ax > 2 * ay)
        return dx > 0 ? 2 : 6;
    if (ay > 2 * ax)
        return dy > 0 ? 4 : 0;
    if (dx > 0)
        return dy > 0 ? 3 : 1;
    return dy > 0 ? 5 : 7;
}

static void DrawBubble(const u8 *text)
{
    u32 w = 24 * 8, h = 5 * 8;
    FillWindowPixelBuffer(sWindowId, PIXEL_FILL(C_CLEAR));
    // body with a dark edge and rounded corners, a little tail towards Rotom on the left
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_EDGE), 6, 0, w - 6, h);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_WHITE), 7, 1, w - 8, h - 2);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_CLEAR), 6, 0, 1, 1);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_CLEAR), w - 1, 0, 1, 1);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_CLEAR), 6, h - 1, 1, 1);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_CLEAR), w - 1, h - 1, 1, 1);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_EDGE), 0, 17, 7, 5);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_WHITE), 2, 18, 6, 3);
    FillWindowPixelRect(sWindowId, PIXEL_FILL(C_ACCENT), w - 5, 3, 2, h - 6);   // Rotom-orange stripe
    AddTextPrinterParameterized3(sWindowId, FONT_NARROW, 11, 4, sBubbleColors, TEXT_SKIP_DRAW, text);
    CopyWindowToVram(sWindowId, COPYWIN_FULL);
}

static void SpriteCB_Rotom(struct Sprite *sprite)
{
    SpriteCB_MonIcon(sprite);
    sprite->data[7]++;
    sprite->y2 = ((sprite->data[7] >> 4) & 1) ? -1 : 0;
}

void HalunaRotom_Hide(void)
{
    if (!sVisible)
        return;
    sVisible = FALSE;
    ClearWindowTilemap(sWindowId);
    CopyBgTilemapBufferToVram(0);
    RemoveWindow(sWindowId);
    if (sHasSprite)
    {
        FreeAndDestroyMonIconSprite(&gSprites[sSpriteId]);
        FreeMonIconPalette(SPECIES_ROTOM);
        sHasSprite = FALSE;
    }
    LoadPalette(sSavedPal, BG_PLTT_ID(ROTOM_PAL), sizeof(sSavedPal));
}

static bool32 ShowBubble(const u8 *text)
{
    sWindowId = AddWindow(&sBubbleWindow);
    if (sWindowId == WINDOW_NONE)
        return FALSE;
    CpuCopy16(&gPlttBufferUnfaded[BG_PLTT_ID(ROTOM_PAL)], sSavedPal, sizeof(sSavedPal));
    LoadPalette(sBubblePal, BG_PLTT_ID(ROTOM_PAL), sizeof(sBubblePal));
    PutWindowTilemap(sWindowId);
    DrawBubble(text);

    LoadMonIconPalette(SPECIES_ROTOM);
    sSpriteId = CreateMonIcon(SPECIES_ROTOM, SpriteCB_Rotom, 18, 28, 0, 0);
    sHasSprite = (sSpriteId != MAX_SPRITES);
    if (sHasSprite)
        gSprites[sSpriteId].oam.priority = 0;
    PlaySE(SE_BALL_TRAY_ENTER);
    sVisible = TRUE;
    sTimer = BUBBLE_FRAMES;
    gHalunaRotomShown++;
    return TRUE;
}

static bool32 Show(u32 quest, s16 tx, s16 ty, bool32 close)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];
    s32 dx = tx - (player->currentCoords.x - MAP_OFFSET), dy = ty - (player->currentCoords.y - MAP_OFFSET);
    s32 steps = (dx < 0 ? -dx : dx) + (dy < 0 ? -dy : dy);

    StringCopy(gStringVar1, HalunaLang_Translate(HalunaQuest_Title(quest)));
    StringCopy(gStringVar2, HalunaLang_Translate(sDirections[Direction(dx, dy)]));
    ConvertIntToDecimalStringN(gStringVar3, steps, STR_CONV_MODE_LEFT_ALIGN, 3);
    StringExpandPlaceholders(gStringVar4, close ? sText_RotomHere : sText_RotomPoint);
    return ShowBubble(gStringVar4);
}

// once: the first time the player stands in tall grass with a Pokemon behind them
static bool32 TryFollowerHint(void)
{
    struct ObjectEvent *follower = GetFollowerObject();

    if (FlagGet(FLAG_HALUNA_FOLLOWER_HINT) || follower == NULL || follower->invisible
     || !MetatileBehavior_IsLandWildEncounter(gObjectEvents[gPlayerAvatar.objectEventId].currentMetatileBehavior)
     || !ShowBubble(sText_RotomFollower))
        return FALSE;
    FlagSet(FLAG_HALUNA_FOLLOWER_HINT);
    return TRUE;
}

// once, later: whistling
static bool32 TryWhistleHint(void)
{
    if (FlagGet(FLAG_HALUNA_WHISTLE_HINT)
     || !MetatileBehavior_IsLandWildEncounter(gObjectEvents[gPlayerAvatar.objectEventId].currentMetatileBehavior)
     || !ShowBubble(sText_RotomWhistle))
        return FALSE;
    FlagSet(FLAG_HALUNA_WHISTLE_HINT);
    return TRUE;
}

static bool32 CanShow(void)
{
    return gMain.callback2 == CB2_Overworld
        && !ArePlayerFieldControlsLocked()
        && !ScriptContext_IsEnabled()
        && !gPaletteFade.active
        && !IsMapNamePopupActive()
        && CheckBagHasItem(ITEM_ISLAND_PAD, 1);
}

// called every overworld frame (src/overworld.c)
void HalunaRotom_Update(void)
{
    u16 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;
    struct ObjectEvent *player;
    u32 quest;
    s16 tx, ty;
    s32 steps;

    if (map != sLastMap)
    {   // a new map. Warps lock the controls first (the bubble is gone then); walking over a map
        // connection keeps the windows, so the bubble is taken down here
        if (sVisible)
            HalunaRotom_Hide();
        sLastMap = map;
        sShownHere = FALSE;
        sCloseShown = FALSE;
        sDelay = 90;
        return;
    }
    if (sVisible)
    {
        if (--sTimer == 0 || gMain.callback2 != CB2_Overworld || ArePlayerFieldControlsLocked() || ScriptContext_IsEnabled())
            HalunaRotom_Hide();
        return;
    }
    if (sDelay > 0)
    {
        sDelay--;
        return;
    }
    if ((gMain.vblankCounter1 & 15) != 0 || !CanShow() || TryFollowerHint() || TryWhistleHint() || (sShownHere && sCloseShown))
        return;
    player = &gObjectEvents[gPlayerAvatar.objectEventId];
    if (!HalunaQuests_NearestTarget(player->currentCoords.x - MAP_OFFSET, player->currentCoords.y - MAP_OFFSET, &quest, &tx, &ty))
    {
        sShownHere = sCloseShown = TRUE;   // nothing here
        return;
    }
    steps = tx - (player->currentCoords.x - MAP_OFFSET);
    steps = (steps < 0 ? -steps : steps) + (ty > player->currentCoords.y - MAP_OFFSET ? ty - (player->currentCoords.y - MAP_OFFSET)
                                                                                       : (player->currentCoords.y - MAP_OFFSET) - ty);
    if (HalunaQuest_IsSide(quest) && steps > SIDE_STEPS)
        return;   // ask again when closer
    if (steps <= CLOSE_STEPS)
    {
        if (!sCloseShown && Show(quest, tx, ty, TRUE))
            sShownHere = sCloseShown = TRUE;
    }
    else if (!sShownHere)
    {
        if (Show(quest, tx, ty, FALSE))
            sShownHere = TRUE;
    }
}
