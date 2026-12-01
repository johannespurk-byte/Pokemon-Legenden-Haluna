#!/usr/bin/env python3
"""
Turns the Ever Grande league rooms into the Haluna Gipfelliga.

The room chain (Hall5 -> Top Vier -> Champ -> Ruhmeshalle) and its scripts are kept,
but this script
  - points the first hall back to the Gipfelliga hall,
  - shows the rooms as Gipfelliga on the region map and swaps the overworld sprites,
  - replaces the speeches with German Haluna texts,
  - shortens the champion scene (no rival, no professor) and
  - makes the game continue in Muschelbucht after the Hall of Fame.
Trainer parties live in tools/haluna_gyms/trainers.py.

Run from the repository root:  python3 tools/haluna_gyms/league.py   (re-running is safe)
"""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAPS = os.path.join(ROOT, "data", "maps")

ROOMS = ["Hall1", "Hall2", "Hall3", "Hall4", "Hall5", "SidneysRoom", "PhoebesRoom", "GlaciasRoom",
         "DrakesRoom", "ChampionsRoom", "HallOfFame"]
SPRITES = {   # the Hoenn slots now hold the Haluna characters (tools/haluna_characters/sprites.py)
    "OBJ_EVENT_GFX_MAN_5": "OBJ_EVENT_GFX_SIDNEY",
    "OBJ_EVENT_GFX_HEX_MANIAC": "OBJ_EVENT_GFX_PHOEBE",
    "OBJ_EVENT_GFX_EXPERT_F": "OBJ_EVENT_GFX_GLACIA",
    "OBJ_EVENT_GFX_EXPERT_M": "OBJ_EVENT_GFX_DRAKE",
    "OBJ_EVENT_GFX_WOMAN_5": "OBJ_EVENT_GFX_WALLACE",
}


def s(*lines, para=()):
    """Lines -> .string directives. Indices in `para` start a new text box (\\p)."""
    out = []
    for i, line in enumerate(lines):
        if i == len(lines) - 1:
            end = "$"
        elif i + 1 in para:
            end = "\\p"
        else:
            nxt = i + 1
            first_of_box = (i == 0) or (i in para)
            end = "\\n" if first_of_box else "\\l"
        out.append(f'\t.string "{line}{end}"')
    return "\n".join(out) + "\n"


TEXTS = {
    "EverGrandeCity_SidneysRoom": {
        "IntroSpeech": s("Willkommen auf dem Gipfel!", "Ich bin NOX von den TOP VIER.",
                         "Hier oben ist die Nacht am dunkelsten.", "Und meine Pokémon lieben die",
                         "Dunkelheit!", "Zeig mir, ob du im Schatten", "bestehen kannst!", para=(2, 5)),
        "Defeat": s("Na sowas, das Licht hat gewonnen!", "Aber es hat Spaß gemacht."),
        "PostBattleSpeech": s("Du hast das Zeug dazu, ganz nach", "oben zu kommen.",
                              "Geh weiter in den nächsten Raum!", para=(2,)),
    },
    "EverGrandeCity_PhoebesRoom": {
        "IntroSpeech": s("Hallo… Ich bin MARA von den", "TOP VIER.",
                         "In den Dschungelruinen habe ich", "mit den Geistern gesprochen.",
                         "Sie haben mir ihre Kraft geliehen.", "Spürst du sie schon?", para=(2, 5)),
        "Defeat": s("Die Geister sind verstummt…", "Du hast gewonnen."),
        "PostBattleSpeech": s("Die Geister flüstern deinen Namen.", "Geh weiter, sie begleiten dich!"),
    },
    "EverGrandeCity_GlaciasRoom": {
        "IntroSpeech": s("Ich bin BOREA von den TOP VIER.",
                         "Ich komme aus der Kristallkammer", "der Salzhöhle.",
                         "Dort ist es kälter als irgendwo", "sonst im Archipel.",
                         "Wird dein Feuer in meinem Eis", "erlöschen?", para=(1, 5)),
        "Defeat": s("Mein Eis ist geschmolzen…", "Deine Leidenschaft ist heiß!"),
        "PostBattleSpeech": s("Nur noch einer der TOP VIER.", "Bleib so heiß, wie du bist!"),
    },
    "EverGrandeCity_DrakesRoom": {
        "IntroSpeech": s("Ich bin DRACO, der Stärkste der", "TOP VIER.",
                         "Drachen-Pokémon sind stolz und", "wild. Nur wer ihnen Respekt",
                         "zeigt, kann sie führen.", "Hast du, was ein Trainer braucht?",
                         para=(2, 5)),
        "Defeat": s("Großartig! Du hast es dir", "verdient."),
        "PostBattleSpeech": s("Geh weiter. Hinter dieser Tür", "wartet der CHAMP von Haluna."),
    },
    "EverGrandeCity_ChampionsRoom": {
        "IntroSpeech": s("Willkommen, {PLAYER}.", "Ich bin AURELIA, der CHAMP des",
                         "Haluna-Archipels.",
                         "Ich habe gesehen, wie du jede Insel", "bereist hast. Von Muschelbucht",
                         "bis zum Gipfel.",
                         "Jetzt zeig mir, was du und deine", "Pokémon gelernt habt!", para=(1, 3, 6)),
        "Defeat": s("Ich… habe verloren.", "Du bist ein wahrer Champion!"),
        "PostBattleSpeech": s("Unglaublich. Du hast die",
                              "Gipfelliga bezwungen!", "Ab heute bist du der neue CHAMP",
                              "des Haluna-Archipels!", para=(2,)),
        "WallaceComeWithMe": s("{PLAYER}, komm mit mir.", "Wir halten deinen Sieg für immer fest."),
        "WallaceWaitOutside": s("Folge mir in die Ruhmeshalle!"),
    },
    "EverGrandeCity_HallOfFame": {
        "HereWeHonorLeagueChampions": s("AURELIA: Dies ist die Ruhmeshalle.",
                                        "Hier werden die Pokémon geehrt,", "die die Gipfelliga bezwungen haben.",
                                        para=(1,)),
        "LetsRecordYouAndYourPartnersNames": s("AURELIA: Lass uns deinen Namen und",
                                               "die deiner Partner festhalten!"),
    },
}

CHAMPION_DEFEATED = """EverGrandeCity_ChampionsRoom_EventScript_Defeated::
	playse SE_DOOR
	setmetatile 6, 1, METATILE_EliteFour_OpenDoorChampion_Frame, FALSE
	setmetatile 6, 2, METATILE_EliteFour_OpenDoorChampion_Opening, FALSE
	special DrawWholeMapView
	msgbox EverGrandeCity_ChampionsRoom_Text_PostBattleSpeech, MSGBOX_DEFAULT
	msgbox EverGrandeCity_ChampionsRoom_Text_WallaceComeWithMe, MSGBOX_DEFAULT
	closemessage
	delay 30
	applymovement LOCALID_CHAMPIONS_ROOM_WALLACE, EverGrandeCity_ChampionsRoom_Movement_WallaceExitStart
	applymovement LOCALID_PLAYER, EverGrandeCity_ChampionsRoom_Movement_PlayerExitStart
	waitmovement 0
	msgbox EverGrandeCity_ChampionsRoom_Text_WallaceWaitOutside, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CHAMPIONS_ROOM_WALLACE, EverGrandeCity_ChampionsRoom_Movement_WallaceExit
	applymovement LOCALID_PLAYER, EverGrandeCity_ChampionsRoom_Movement_PlayerExit
	waitmovement 0
	warp MAP_EVER_GRANDE_CITY_HALL_OF_FAME, 7, 16
	waitstate
	releaseall
	end
"""


def edit(path, fn):
    with open(path, encoding="utf-8") as f:
        old = f.read()
    new = fn(old)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)


def maps():
    for room in ROOMS:
        p = os.path.join(MAPS, f"EverGrandeCity_{room}", "map.json")
        with open(p, encoding="utf-8") as f:
            m = json.load(f)
        m["region_map_section"] = "MAPSEC_HALUNA_GIPFELLIGA"
        for o in m["object_events"]:
            o["graphics_id"] = SPRITES.get(o["graphics_id"], o["graphics_id"])
        for w in m["warp_events"]:
            if w["dest_map"] == "MAP_EVER_GRANDE_CITY_POKEMON_LEAGUE_1F":
                w["dest_map"] = "MAP_HALUNA_GIPFELLIGA_HALLE"
        with open(p, "w", encoding="utf-8") as f:
            json.dump(m, f, indent=2, ensure_ascii=False)
            f.write("\n")


def texts():
    for room, labels in TEXTS.items():
        def fn(text, room=room, labels=labels):
            for label, body in labels.items():
                pat = re.compile(rf"({room}_Text_{label}:\n)(.*?)(?=\n\S|\Z)", re.S)
                m = pat.search(text)
                assert m, (room, label)
                text = text[:m.start(2)] + body.rstrip("\n") + text[m.end(2):]
            return text
        edit(os.path.join(MAPS, room, "scripts.inc"), fn)


def champion_scene(text):
    pat = re.compile(r"EverGrandeCity_ChampionsRoom_EventScript_Defeated::\n.*?\n\tend\n", re.S)
    if "Movement_PlayerExitStart\n\twaitmovement 0\n\tmsgbox EverGrandeCity_ChampionsRoom_Text_WallaceWaitOutside" in text:
        return text
    m = pat.search(text)
    assert m
    return text[:m.start()] + CHAMPION_DEFEATED + text[m.end():]


def hall_of_fame(text):
    text = text.replace("setrespawn HEAL_LOCATION_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F",
                        "setrespawn HEAL_LOCATION_HALUNA_MUSCHELBUCHT")
    return text.replace("setrespawn HEAL_LOCATION_LITTLEROOT_TOWN_MAYS_HOUSE_2F",
                        "setrespawn HEAL_LOCATION_HALUNA_MUSCHELBUCHT")


if __name__ == "__main__":
    maps()
    texts()
    edit(os.path.join(MAPS, "EverGrandeCity_ChampionsRoom", "scripts.inc"), champion_scene)
    edit(os.path.join(MAPS, "EverGrandeCity_HallOfFame", "scripts.inc"), hall_of_fame)
    print("Gipfelliga rooms updated")
