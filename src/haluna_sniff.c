#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_camera.h"
#include "field_player_avatar.h"
#include "fieldmap.h"
#include "item_use.h"
#include "menu.h"
#include "script.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "strings.h"
#include "task.h"
#include "constants/event_bg.h"
#include "item_menu.h"
#include "event_object_lock.h"
#include "constants/songs.h"

// Haluna: Mightyena's sniff from the ISLAND PAD. It marks every hidden item on the screen with an
// arrow on the exact tile, and says how many steps away the nearest one is - also if that one is
// further away on the same map.

#define TAG_SNIFF_MARK   0x5A31
#define MARK_FRAMES      (12 * 60)   // how long the arrows stay
#define VIEW_X           7           // tiles that are visible to both sides of the player
#define VIEW_Y           5

static const u8 sText_SniffNear[] = _("MIGHTYENA smells something!\nSteps: {STR_VAR_1}.{PAUSE_UNTIL_PRESS}");
static const u8 sText_SniffFar[] = _("MIGHTYENA found a trail, far away!\nSteps: {STR_VAR_1}.{PAUSE_UNTIL_PRESS}");
static const u8 sText_SniffFront[] = _("MIGHTYENA is digging right here!\nPress A to pick up the item.{PAUSE_UNTIL_PRESS}");
static const u8 sText_SniffOnTop[] = _("The item is right under you!\nTake a step, turn around, press A.{PAUSE_UNTIL_PRESS}");
static const u8 sText_SniffNothing[] = _("MIGHTYENA sniffs everywhere…\nNothing is hidden here anymore.{PAUSE_UNTIL_PRESS}");
static const u8 sText_SniffLeft[] = _("{STR_VAR_2} to the left");
static const u8 sText_SniffRight[] = _("{STR_VAR_2} to the right");
static const u8 sText_SniffUp[] = _("{STR_VAR_2} up");
static const u8 sText_SniffDown[] = _("{STR_VAR_2} down");
static const u8 sText_SniffComma[] = _(", ");

static const u32 sSniffMark_Gfx[] = INCGFX_U32("graphics/haluna/sniff_mark.png", ".4bpp");
static const u16 sSniffMark_Pal[] = INCGFX_U16("graphics/haluna/sniff_mark.png", ".gbapal");
static const struct SpriteSheet sSheet_SniffMark = {sSniffMark_Gfx, sizeof(sSniffMark_Gfx), TAG_SNIFF_MARK};
static const struct SpritePalette sPalette_SniffMark = {sSniffMark_Pal, TAG_SNIFF_MARK};

static const union AnimCmd sAnim_SniffMark[] =
{
    ANIMCMD_FRAME(0, 10),
    ANIMCMD_FRAME(8, 10),
    ANIMCMD_FRAME(16, 10),
    ANIMCMD_FRAME(8, 10),
    ANIMCMD_JUMP(0),
};
static const union AnimCmd *const sAnims_SniffMark[] = {sAnim_SniffMark};

static const struct OamData sOam_SniffMark =
{
    .shape = SPRITE_SHAPE(16x32),
    .size = SPRITE_SIZE(16x32),
    .priority = 1,
};

static void SpriteCB_SniffMark(struct Sprite *sprite);

static const struct SpriteTemplate sTemplate_SniffMark =
{
    .tileTag = TAG_SNIFF_MARK,
    .paletteTag = TAG_SNIFF_MARK,
    .oam = &sOam_SniffMark,
    .anims = sAnims_SniffMark,
    .callback = SpriteCB_SniffMark,
};

#define sFlag   data[0]
#define sTimer  data[1]

static void RemoveMark(struct Sprite *sprite)
{
    u32 i;

    DestroySprite(sprite);
    for (i = 0; i < MAX_SPRITES; i++)
    {
        if (gSprites[i].inUse && gSprites[i].callback == SpriteCB_SniffMark)
            return;
    }
    FreeSpriteTilesByTag(TAG_SNIFF_MARK);
    FreeSpritePaletteByTag(TAG_SNIFF_MARK);
}

static void SpriteCB_SniffMark(struct Sprite *sprite)
{
    if (FlagGet(sprite->sFlag) || ++sprite->sTimer > MARK_FRAMES)
        RemoveMark(sprite);
    else if (sprite->sTimer > MARK_FRAMES - 90)   // blinks before it goes away
        sprite->invisible = (sprite->sTimer / 8) & 1;
}

static void RemoveAllMarks(void)
{
    u32 i;

    for (i = 0; i < MAX_SPRITES; i++)
    {
        if (gSprites[i].inUse && gSprites[i].callback == SpriteCB_SniffMark)
            RemoveMark(&gSprites[i]);
    }
}

// x, y: map coordinates with MAP_OFFSET, like those of the player
static void AddMark(s16 x, s16 y, u16 flag)
{
    u32 spriteId;

    if (IndexOfSpritePaletteTag(TAG_SNIFF_MARK) == 0xFF && LoadSpritePalette(&sPalette_SniffMark) == 0xFF)
        return;
    if (GetSpriteTileStartByTag(TAG_SNIFF_MARK) == TAG_NONE)
        LoadSpriteSheet(&sSheet_SniffMark);
    SetSpritePosToOffsetMapCoords(&x, &y, 8, 0);
    spriteId = CreateSprite(&sTemplate_SniffMark, x, y, 0);
    if (spriteId == MAX_SPRITES)
        return;
    gSprites[spriteId].coordOffsetEnabled = TRUE;
    gSprites[spriteId].sFlag = flag;
}

#undef sFlag
#undef sTimer

#define tDistX   data[0]
#define tDistY   data[1]
#define tFound   data[2]
#define tTimer   data[3]
#define tBeeps   data[4]

// Looks through the hidden items of one map, whose (0, 0) is at x0, y0 seen from the player.
static void SearchMap(s16 *data, const struct MapEvents *events, s32 x0, s32 y0, bool32 onlyVisible)
{
    u32 i;

    if (events == NULL)
        return;
    for (i = 0; i < events->bgEventCount; i++)
    {
        const struct BgEvent *event = &events->bgEvents[i];
        s32 x = x0 + event->x, y = y0 + event->y;
        bool32 visible = abs(x) <= VIEW_X && abs(y) <= VIEW_Y;
        u32 flag;

        if (event->kind != BG_EVENT_HIDDEN_ITEM || (onlyVisible && !visible))
            continue;
        flag = event->bgUnion.hiddenItem.hiddenItemId + FLAG_HIDDEN_ITEMS_START;
        if (FlagGet(flag))
            continue;
        if (visible)
        {
            s16 playerX, playerY;
            PlayerGetDestCoords(&playerX, &playerY);
            AddMark(playerX + x, playerY + y, flag);
        }
        if (!tFound || abs(x) + abs(y) < abs(tDistX) + abs(tDistY))
        {
            tFound = TRUE;
            tDistX = x;
            tDistY = y;
        }
    }
}

static void SearchAllMaps(s16 *data)
{
    s16 playerX, playerY;
    s32 i, x0, y0;
    const struct MapConnections *connections = gMapHeader.connections;

    PlayerGetDestCoords(&playerX, &playerY);
    x0 = MAP_OFFSET - playerX;
    y0 = MAP_OFFSET - playerY;
    SearchMap(data, gMapHeader.events, x0, y0, FALSE);
    for (i = 0; connections != NULL && i < connections->count; i++)
    {
        const struct MapConnection *connection = &connections->connections[i];
        const struct MapHeader *map;

        if (connection->direction < CONNECTION_SOUTH || connection->direction > CONNECTION_EAST)
            continue;
        map = GetMapHeaderFromConnection(connection);
        switch (connection->direction)
        {
        case CONNECTION_SOUTH:
            SearchMap(data, map->events, x0 + connection->offset, y0 + gMapHeader.mapLayout->height, TRUE);
            break;
        case CONNECTION_NORTH:
            SearchMap(data, map->events, x0 + connection->offset, y0 - map->mapLayout->height, TRUE);
            break;
        case CONNECTION_WEST:
            SearchMap(data, map->events, x0 - map->mapLayout->width, y0 + connection->offset, TRUE);
            break;
        case CONNECTION_EAST:
            SearchMap(data, map->events, x0 + gMapHeader.mapLayout->width, y0 + connection->offset, TRUE);
            break;
        }
    }
}

static void Task_CloseSniffMessage(u8 taskId)
{
    ClearDialogWindowAndFrame(0, TRUE);
    ScriptUnfreezeObjectEvents();
    UnlockPlayerFieldControls();
    DestroyTask(taskId);
}

static u8 *AppendSteps(u8 *end, s32 steps, const u8 *text)
{
    ConvertIntToDecimalStringN(gStringVar2, steps, STR_CONV_MODE_LEFT_ALIGN, 3);
    return StringExpandPlaceholders(end, text);
}

static void Task_SniffResult(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];
    s32 distX = abs(tDistX), distY = abs(tDistY);
    const u8 *text;
    u8 *end = gStringVar1;

    if (tFound && distX + distY != 0 && !ObjectEventCheckHeldMovementStatus(player))
        return;   // still turning

    if (!tFound)
        text = sText_SniffNothing;
    else if (distX + distY == 0)
        text = sText_SniffOnTop;
    else if (distX + distY == 1)
        text = sText_SniffFront;
    else if (distX <= VIEW_X && distY <= VIEW_Y)
        text = sText_SniffNear;
    else
        text = sText_SniffFar;

    if (distX != 0)
        end = AppendSteps(end, distX, tDistX < 0 ? sText_SniffLeft : sText_SniffRight);
    if (distX != 0 && distY != 0)
        end = StringCopy(end, sText_SniffComma);
    if (distY != 0)
        end = AppendSteps(end, distY, tDistY < 0 ? sText_SniffUp : sText_SniffDown);
    StringExpandPlaceholders(gStringVar4, text);
    DisplayItemMessageOnField(taskId, gStringVar4, Task_CloseSniffMessage);
}

static void Task_Sniff(u8 taskId)
{
    s16 *data = gTasks[taskId].data;

    if (tTimer % 24 == 0)
    {
        if (tBeeps++ < 2)
        {
            PlaySE(SE_ITEMFINDER);
        }
        else
        {
            if (tFound && (tDistX != 0 || tDistY != 0))   // look in the direction of the item
            {
                struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

                ObjectEventClearHeldMovementIfFinished(player);
                ObjectEventClearHeldMovement(player);
                UnfreezeObjectEvent(player);
                if (abs(tDistX) > abs(tDistY))
                    PlayerTurnInPlace(tDistX < 0 ? DIR_WEST : DIR_EAST);
                else
                    PlayerTurnInPlace(tDistY < 0 ? DIR_NORTH : DIR_SOUTH);
            }
            gTasks[taskId].func = Task_SniffResult;
            return;
        }
    }
    tTimer++;
}

void HalunaPad_Sniff(u8 taskId)
{
    s16 *data = gTasks[taskId].data;

    tDistX = tDistY = tFound = tTimer = tBeeps = 0;
    RemoveAllMarks();
    SearchAllMaps(data);
    gTasks[taskId].func = Task_Sniff;
}
