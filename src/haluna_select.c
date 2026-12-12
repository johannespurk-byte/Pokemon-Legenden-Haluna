// Pokemon Legenden Haluna: several items on SELECT.
//
// Up to MAX_REGISTERED_ITEMS key items can be registered in the bag. With one item SELECT uses it
// right away, as before; with more SELECT opens a small menu in the field to pick one.
// The first item stays in registeredItem, the others follow in moreRegisteredItems, without gaps.
// Saves from before have zeros there, so their one item just stays registered.
#include "global.h"
#include "haluna_select.h"
#include "item.h"
#include "item_menu.h"
#include "menu.h"
#include "script.h"
#include "script_menu.h"
#include "event_object_lock.h"
#include "sound.h"
#include "strings.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/items.h"
#include "constants/songs.h"

#define tUsingRegisteredKeyItem  data[3]   // see item_use.c
#define tMenuWindow              data[15]

const u8 gText_HalunaSelectFull[] = _("SELECT is full. Deselect another\nitem first.");

static EWRAM_DATA u16 sLastItem = ITEM_NONE;   // the cursor starts on the item used last

static u16 *Slot(u32 i)
{
    return i == 0 ? &gSaveBlock1Ptr->registeredItem : &gSaveBlock1Ptr->moreRegisteredItems[i - 1];
}

static void Compact(void)
{
    u32 i, n = 0;

    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        u16 itemId = *Slot(i);
        if (itemId != ITEM_NONE)
        {
            *Slot(i) = ITEM_NONE;
            *Slot(n++) = itemId;
        }
    }
}

bool32 HalunaSelect_IsRegistered(enum Item itemId)
{
    u32 i;

    if (itemId == ITEM_NONE)
        return FALSE;
    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        if (*Slot(i) == itemId)
            return TRUE;
    }
    return FALSE;
}

u32 HalunaSelect_Update(void)
{
    u32 i, n = 0;

    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        u16 itemId = *Slot(i);
        if (itemId == ITEM_NONE)
            continue;
        if (itemId >= ITEMS_COUNT || !CheckBagHasItem(itemId, 1) || GetItemFieldFunc(itemId) == NULL)
            *Slot(i) = ITEM_NONE;
        else
            n++;
    }
    Compact();
    return n;
}

bool32 HalunaSelect_Register(enum Item itemId)
{
    u32 n;

    if (HalunaSelect_IsRegistered(itemId))
        return TRUE;
    n = HalunaSelect_Update();
    if (n >= MAX_REGISTERED_ITEMS)
        return FALSE;
    *Slot(n) = itemId;
    return TRUE;
}

void HalunaSelect_Unregister(enum Item itemId)
{
    u32 i;

    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        if (*Slot(i) == itemId)
            *Slot(i) = ITEM_NONE;
    }
    Compact();
}

void HalunaSelect_Clear(void)
{
    u32 i;

    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
        *Slot(i) = ITEM_NONE;
}

void HalunaSelect_SwapBike(void)
{
    u32 i;

    for (i = 0; i < MAX_REGISTERED_ITEMS; i++)
    {
        if (*Slot(i) == ITEM_MACH_BIKE)
            *Slot(i) = ITEM_ACRO_BIKE;
        else if (*Slot(i) == ITEM_ACRO_BIKE)
            *Slot(i) = ITEM_MACH_BIKE;
    }
}

// The player has to be locked already
void HalunaSelect_UseItem(enum Item itemId)
{
    u8 taskId;

    gSpecialVar_ItemId = itemId;
    taskId = CreateTask(GetItemFieldFunc(itemId), 8);
    gTasks[taskId].tUsingRegisteredKeyItem = TRUE;
}

static void Task_SelectMenuInput(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    u32 count = HalunaSelect_Update();
    s8 input = Menu_ProcessInput();

    if (input == MENU_NOTHING_CHOSEN)
        return;
    ClearStdWindowAndFrameToTransparent(tMenuWindow, TRUE);
    RemoveWindow(tMenuWindow);
    DestroyTask(taskId);
    if (input == MENU_B_PRESSED || input >= count)
    {
        ScriptUnfreezeObjectEvents();
        UnlockPlayerFieldControls();
    }
    else
    {
        sLastItem = *Slot(input);
        HalunaSelect_UseItem(sLastItem);
    }
}

void HalunaSelect_OpenMenu(void)
{
    u32 i, w, width = GetStringWidth(FONT_NORMAL, gText_Cancel, 0), cursor = 0;
    u32 count = HalunaSelect_Update();
    u8 windowId, taskId;

    for (i = 0; i < count; i++)
    {
        w = GetStringWidth(FONT_NORMAL, GetItemName(*Slot(i)), 0);
        if (w > width)
            width = w;
        if (*Slot(i) == sLastItem)
            cursor = i;
    }
    width = (width + 8 + 7) / 8;

    LoadMessageBoxAndBorderGfx();
    windowId = CreateWindowFromRect(28 - width, 0, width, (count + 1) * 2);
    SetStandardWindowBorderStyle(windowId, FALSE);
    for (i = 0; i <= count; i++)
        AddTextPrinterParameterized(windowId, FONT_NORMAL, i == count ? gText_Cancel : GetItemName(*Slot(i)), 8, i * 16 + 1, TEXT_SKIP_DRAW, NULL);
    InitMenuInUpperLeftCornerNormal(windowId, count + 1, cursor);
    CopyWindowToVram(windowId, COPYWIN_FULL);
    PlaySE(SE_SELECT);
    taskId = CreateTask(Task_SelectMenuInput, 8);
    gTasks[taskId].tMenuWindow = windowId;
}
