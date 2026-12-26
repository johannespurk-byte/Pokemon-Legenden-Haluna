"""
Post-game chapters 23-27 of Pokemon Legenden Haluna: the song of the deep (three tide tablets on the
seabed, the Sunken Temple, Lugia), the isles in the sky (Aeria, Ho-Oh; only with Rayquaza in the ISLAND
PAD) and the spring stones behind the waterfalls (Suicune), plus the trainers of these places.

story.py writes SCRIPTS + the English texts into haluna_story.inc and calls write_german();
route_trainers.py takes ROUTES. Maps: tools/haluna_map/depths_sky.py.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_quests"))
from sidequests import text  # noqa: E402

TEXTS = []          # (label, English, German)


def T(label, en, de):
    TEXTS.append((label, en, de))


def wild(species, level, flag, stay="HalunaStory_Rift_BeastStay"):
    """script part: a scripted wild battle; goes on when the Pokemon was caught or beaten"""
    return (f"\twaitse\n\tplaymoncry SPECIES_{species}, CRY_MODE_ENCOUNTER\n\tdelay 40\n\twaitmoncry\n"
            f"\tsetwildbattle SPECIES_{species}, {level}\n\tsetvar VAR_0x8004, 0\n\tspecial HalunaScaleWildBattle\n"
            "\tsetflag FLAG_SYS_CTRL_OBJ_DELETE\n\tdowildbattle\n\tclearflag FLAG_SYS_CTRL_OBJ_DELETE\n"
            "\tspecialvar VAR_RESULT, GetBattleOutcome\n"
            f"\tgoto_if_eq VAR_RESULT, B_OUTCOME_RAN, {stay}\n"
            f"\tgoto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, {stay}\n"
            f"\tsetflag {flag}\n")


def static(label, species, level, flag, intro=None):
    return (f"{label}::\n\tlock\n" + (f"\tmsgbox {intro}, MSGBOX_DEFAULT\n\tclosemessage\n" if intro else "")
            + wild(species, level, flag) + "\tgoto Common_EventScript_RemoveStaticPokemon\n\tend\n\n")


S = []

# ------------------------------------------------------------------ the deep
S.append("""@ ---- chapters 23-27 (tools/haluna_story/depths_sky_story.py)
@ called by the map script of Perlendorf: PERLA at the shore while the deep calls
HalunaDeep_Perlendorf::
	setflag FLAG_TEMP_1C
	goto_if_lt VAR_HALUNA_TOURNEY, 3, HalunaDeep_Return
	goto_if_ge VAR_HALUNA_DEPTH, 4, HalunaDeep_Return
	clearflag FLAG_TEMP_1C
HalunaDeep_Return:
	return

HalunaDeep_EventScript_Perla::
	lock
	faceplayer
	goto_if_eq VAR_HALUNA_DEPTH, 1, HalunaDeep_Perla_Search
	goto_if_eq VAR_HALUNA_DEPTH, 2, HalunaDeep_Perla_Temple
	goto_if_eq VAR_HALUNA_DEPTH, 3, HalunaDeep_Perla_Thanks
	msgbox HalunaDeep_Text_PerlaSong, MSGBOX_DEFAULT
	setvar VAR_HALUNA_DEPTH, 1
	release
	end

HalunaDeep_Perla_Search:
	msgbox HalunaDeep_Text_PerlaSearch, MSGBOX_DEFAULT
	release
	end

HalunaDeep_Perla_Temple:
	msgbox HalunaDeep_Text_PerlaTemple, MSGBOX_DEFAULT
	release
	end

HalunaDeep_Perla_Thanks:
	msgbox HalunaDeep_Text_PerlaThanks, MSGBOX_DEFAULT
	giveitem ITEM_ABILITY_PATCH
	goto_if_eq VAR_RESULT, FALSE, HalunaDeep_BagFull
	giveitem ITEM_GOLD_BOTTLE_CAP
	msgbox HalunaDeep_Text_PerlaBye, MSGBOX_DEFAULT
	closemessage
	setvar VAR_HALUNA_DEPTH, 4
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_HALUNA_DEEP_PERLA
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaDeep_BagFull:
	msgbox HalunaDeep_Text_BagFull, MSGBOX_DEFAULT
	release
	end

HalunaDeep_Release:
	releaseall
	end

""")
T("HalunaDeep_Text_BagFull", "Oh, your BAG is full! Come back when you have some room.",
  "Oh, dein BEUTEL ist voll! Komm wieder, wenn du Platz hast.")
T("HalunaDeep_Text_PerlaSong",
  "PERLA: {PLAYER}! Do you hear it too? Every night a song rises from the sea."
  "\\pOur oldest pearl divers knew it. A temple sank beneath the waves off HALUNA, and something in it still sings."
  "\\pThree tide tablets show the way. They lie on the seabed below the CORAL REEF, ROUTE 8 and ROUTE 9."
  "\\pLook for dark water and dive with RELICANTH. But be careful: strong POKéMON guard the tablets!",
  "PERLA: {PLAYER}! Hörst du es auch? Jede Nacht steigt ein Lied aus dem Meer."
  "\\pUnsere ältesten Perlentaucher kannten es. Vor HALUNA versank einst ein Tempel, und etwas darin singt noch immer."
  "\\pDrei Gezeitentafeln weisen den Weg. Sie liegen am Meeresgrund unter dem KORALLENRIFF, ROUTE 8 und ROUTE 9."
  "\\pSuch nach dunklem Wasser und tauch mit RELICANTH. Aber Vorsicht: Starke POKéMON bewachen die Tafeln!")
T("HalunaDeep_Text_PerlaSearch",
  "PERLA: The three tablets lie on the seabed below the CORAL REEF, ROUTE 8 and ROUTE 9."
  "\\pWhere the water is dark, you can dive!",
  "PERLA: Die drei Tafeln liegen am Meeresgrund unter dem KORALLENRIFF, ROUTE 8 und ROUTE 9."
  "\\pWo das Wasser dunkel ist, kannst du tauchen!")
T("HalunaDeep_Text_PerlaTemple",
  "PERLA: You found all three! Then the gate below ROUTE 12 must be open now.\\pThe song is getting louder…",
  "PERLA: Du hast alle drei gefunden! Dann muss das Tor unter ROUTE 12 jetzt offen sein.\\pDas Lied wird lauter…")
T("HalunaDeep_Text_PerlaThanks",
  "PERLA: The song has changed. It sounds happy now! You met the guardian of the deep, didn't you?"
  "\\pMURENA was my best pupil. She only wanted to prove herself. I'll talk to her."
  "\\pThis is the treasure of the pearl divers. It belongs to you now!",
  "PERLA: Das Lied klingt anders. Jetzt klingt es fröhlich! Du warst beim Hüter der Tiefe, stimmt's?"
  "\\pMURENA war meine beste Schülerin. Sie wollte sich nur beweisen. Ich rede mit ihr."
  "\\pDas hier ist der Schatz der Perlentaucher. Er gehört jetzt dir!")
T("HalunaDeep_Text_PerlaBye", "PERLA: I'm going home to my arena. Come by and listen to the sea with me!",
  "PERLA: Ich gehe zurück in meine Arena. Komm vorbei und hör mit mir dem Meer zu!")

GUARDS = [("KORALLENRIFF", "DHELMISE", 76), ("ROUTE_8", "KINGDRA", 77), ("ROUTE_9", "MILOTIC", 78)]
for n, (_, mon, lvl) in enumerate(GUARDS, 1):
    S.append(f"""HalunaDeep_EventScript_Tablet{n}::
	lockall
	goto_if_set FLAG_HALUNA_TIDE_TABLET_{n}, HalunaDeep_Tablet{n}_Read
	goto_if_eq VAR_HALUNA_DEPTH, 0, HalunaDeep_Tablet_Asleep
	msgbox HalunaDeep_Text_TabletGuard, MSGBOX_DEFAULT
	closemessage
{wild(mon, lvl, f"FLAG_HALUNA_TIDE_TABLET_{n}", "HalunaDeep_Release")}	playfanfare MUS_OBTAIN_ITEM
	msgbox HalunaDeep_Text_TabletFound, MSGBOX_DEFAULT
	waitfanfare
	msgbox HalunaDeep_Text_Tablet{n}, MSGBOX_DEFAULT
	call HalunaDeep_CountTablets
	releaseall
	end

HalunaDeep_Tablet{n}_Read:
	msgbox HalunaDeep_Text_Tablet{n}, MSGBOX_DEFAULT
	releaseall
	end

""")
S.append("""HalunaDeep_Tablet_Asleep:
	msgbox HalunaDeep_Text_TabletAsleep, MSGBOX_DEFAULT
	releaseall
	end

HalunaDeep_CountTablets:
	goto_if_unset FLAG_HALUNA_TIDE_TABLET_1, HalunaDeep_Return
	goto_if_unset FLAG_HALUNA_TIDE_TABLET_2, HalunaDeep_Return
	goto_if_unset FLAG_HALUNA_TIDE_TABLET_3, HalunaDeep_Return
	setvar VAR_HALUNA_DEPTH, 2
	playse SE_M_EARTHQUAKE
	msgbox HalunaDeep_Text_GateOpens, MSGBOX_DEFAULT
	return

HalunaDeep_Gate_OnTransition::
	call_if_ge VAR_HALUNA_DEPTH, 2, HalunaDeep_OpenGate
	end

HalunaDeep_OpenGate:
	setflag FLAG_TEMP_1A
	return

HalunaDeep_EventScript_Seal::
	lockall
	msgbox HalunaDeep_Text_Seal, MSGBOX_DEFAULT
	releaseall
	end

HalunaDeep_Temple_OnTransition::
	setflag FLAG_TEMP_1B
	call_if_ge VAR_HALUNA_DEPTH, 3, HalunaDeep_ShowLugia
	call_if_set FLAG_HALUNA_MET_LUGIA, HalunaDeep_HideMon
	end

HalunaDeep_ShowLugia:
	clearflag FLAG_TEMP_1B
	return

HalunaDeep_HideMon:
	setflag FLAG_TEMP_1B
	return

HalunaDeep_EventScript_TempleStone::
	msgbox HalunaDeep_Text_TempleStone, MSGBOX_SIGN
	end

HalunaDeep_EventScript_Murena::
	lock
	faceplayer
	goto_if_ge VAR_HALUNA_DEPTH, 3, HalunaDeep_Murena_Again
	msgbox HalunaDeep_Text_MurenaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_JUAN_3, HalunaDeep_Text_MurenaDefeat
	msgbox HalunaDeep_Text_MurenaAfter, MSGBOX_DEFAULT
	closemessage
	setvar VAR_HALUNA_DEPTH, 3
	playse SE_M_EARTHQUAKE
	fadescreen FADE_TO_BLACK
	clearflag FLAG_TEMP_1B
	addobject LOCALID_HALUNA_DEEP_LUGIA
	fadescreen FADE_FROM_BLACK
	playmoncry SPECIES_LUGIA, CRY_MODE_ENCOUNTER
	waitmoncry
	msgbox HalunaDeep_Text_LugiaAppears, MSGBOX_DEFAULT
	release
	end

HalunaDeep_Murena_Again:
	goto_if_set FLAG_HALUNA_DAILY_MURENA, HalunaDeep_Murena_Tomorrow
	msgbox HalunaDeep_Text_MurenaAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaDeep_Murena_Tomorrow
	trainerbattle_no_intro TRAINER_JUAN_4, HalunaDeep_Text_MurenaDefeat
	setflag FLAG_HALUNA_DAILY_MURENA
	msgbox HalunaDeep_Text_MurenaPearls, MSGBOX_DEFAULT
	giveitem ITEM_BIG_PEARL, 3
	release
	end

HalunaDeep_Murena_Tomorrow:
	msgbox HalunaDeep_Text_MurenaTomorrow, MSGBOX_DEFAULT
	release
	end

""" + static("HalunaDeep_EventScript_Lugia", "LUGIA", 80, "FLAG_HALUNA_MET_LUGIA", "HalunaDeep_Text_Lugia"))
T("HalunaDeep_Text_TabletAsleep", "A stone slab covered with shells. The old signs on it are dark.",
  "Eine Steintafel voller Muscheln. Die alten Zeichen darauf sind dunkel.")
T("HalunaDeep_Text_TabletGuard", "The signs on the tablet light up! A shadow darts out of the seaweed!",
  "Die Zeichen auf der Tafel leuchten auf! Ein Schatten schießt aus dem Seegras!")
T("HalunaDeep_Text_TabletFound", "{PLAYER} copied the signs of the tide tablet!",
  "{PLAYER} zeichnet die Zeichen der Gezeitentafel ab!")
T("HalunaDeep_Text_Tablet1", "“When the sea was angry, one voice calmed the waves.”",
  "“Als das Meer zornig war, beruhigte eine einzige Stimme die Wellen.”")
T("HalunaDeep_Text_Tablet2", "“We built it a house of stone. The sea took the house, but not the song.”",
  "“Wir bauten ihr ein Haus aus Stein. Das Meer nahm das Haus, aber nicht das Lied.”")
T("HalunaDeep_Text_Tablet3", "“Where the water is warmest, the gate sleeps. Three signs open it.”",
  "“Wo das Wasser am wärmsten ist, schläft das Tor. Drei Zeichen öffnen es.”")
T("HalunaDeep_Text_GateOpens",
  "The seabed trembles…\\pROTOM: Bzzt! Three of three! Something opened deep below ROUTE 12!",
  "Der Meeresboden bebt…\\pROTOM: Bzzt! Drei von drei! Tief unter ROUTE 12 hat sich etwas geöffnet!")
T("HalunaDeep_Text_Seal", "A stone figure with three empty signs blocks the gate. It won't move at all.",
  "Eine Steinfigur mit drei leeren Zeichen versperrt das Tor. Sie bewegt sich kein Stück.")
T("HalunaDeep_Text_TempleStone", "“Bow your head and listen. The one who sings does not need words.”",
  "“Senke den Kopf und lausche. Wer hier singt, braucht keine Worte.”")
T("HalunaDeep_Text_MurenaIntro",
  "MURENA: So PERLA sent you. Of course. She never believed that I would find the temple."
  "\\pI've been diving for this song for ten years. And now the CHAMPION strolls in?"
  "\\pShow me that you deserve to hear it!",
  "MURENA: PERLA schickt dich also. Natürlich. Sie hat nie geglaubt, dass ich den Tempel finde."
  "\\pSeit zehn Jahren tauche ich nach diesem Lied. Und jetzt kommt einfach der CHAMPION hereinspaziert?"
  "\\pZeig mir, dass du es verdienst, das Lied zu hören!")
T("HalunaDeep_Text_MurenaDefeat", "I ran out of air…", "Mir geht die Luft aus…")
T("HalunaDeep_Text_MurenaAfter",
  "MURENA: You're not here for fame. I can hear it in your POKéMON.\\p…Wait. The song! It's right behind me!",
  "MURENA: Du bist nicht wegen des Ruhms hier. Das höre ich deinen POKéMON an.\\p…Warte. Das Lied! Es ist direkt hinter mir!")
T("HalunaDeep_Text_LugiaAppears", "The singer of the deep has awakened on the altar!",
  "Der Sänger der Tiefe ist auf dem Altar erwacht!")
T("HalunaDeep_Text_MurenaAgain", "MURENA: The temple is a good place to train. One more battle for a few pearls?",
  "MURENA: Der Tempel ist ein guter Ort zum Trainieren. Noch ein Kampf um ein paar Perlen?")
T("HalunaDeep_Text_MurenaPearls", "MURENA: You dive deeper every time! Here, I promised you pearls.",
  "MURENA: Du tauchst jedes Mal tiefer! Hier, die Perlen habe ich dir versprochen.")
T("HalunaDeep_Text_MurenaTomorrow", "MURENA: I'll be here tomorrow, too. The sea isn't going anywhere.",
  "MURENA: Ich bin auch morgen hier. Das Meer läuft ja nicht weg.")
T("HalunaDeep_Text_Lugia", "A deep, calm song fills the temple…\\pThe water stands perfectly still.",
  "Ein tiefes, ruhiges Lied erfüllt den Tempel…\\pDas Wasser steht ganz still.")

# ------------------------------------------------------------------ the springs behind the waterfalls
for n in (1, 2, 3):
    S.append(f"""HalunaDeep_EventScript_Spring{n}::
	lockall
	goto_if_set FLAG_HALUNA_SPRING_{n}, HalunaDeep_Spring_Glows
	msgbox HalunaDeep_Text_SpringTouch, MSGBOX_DEFAULT
	playse SE_M_BUBBLE
	setflag FLAG_HALUNA_SPRING_{n}
	goto HalunaDeep_Spring_Count
	end

""")
S.append("""HalunaDeep_Spring_Glows:
	msgbox HalunaDeep_Text_SpringGlows, MSGBOX_DEFAULT
	releaseall
	end

HalunaDeep_Spring_Count:
	goto_if_unset FLAG_HALUNA_SPRING_1, HalunaDeep_Spring_More
	goto_if_unset FLAG_HALUNA_SPRING_2, HalunaDeep_Spring_More
	goto_if_unset FLAG_HALUNA_SPRING_3, HalunaDeep_Spring_More
	msgbox HalunaDeep_Text_SpringAll, MSGBOX_DEFAULT
	getplayermapsec_placeholder
	releaseall
	end

HalunaDeep_Spring_More:
	msgbox HalunaDeep_Text_SpringMore, MSGBOX_DEFAULT
	releaseall
	end

HalunaDeep_Grotto_OnTransition::
	setflag FLAG_TEMP_1B
	goto_if_set FLAG_HALUNA_MET_SUICUNE, HalunaDeep_End
	goto_if_unset FLAG_HALUNA_SPRING_1, HalunaDeep_End
	goto_if_unset FLAG_HALUNA_SPRING_2, HalunaDeep_End
	goto_if_unset FLAG_HALUNA_SPRING_3, HalunaDeep_End
	clearflag FLAG_TEMP_1B
HalunaDeep_End:
	end

""".replace("\tgetplayermapsec_placeholder\n", "")
         + static("HalunaDeep_EventScript_Suicune", "SUICUNE", 75, "FLAG_HALUNA_MET_SUICUNE", "HalunaDeep_Text_Suicune"))
T("HalunaDeep_Text_SpringTouch", "An old spring stone. {PLAYER} puts a hand on it…\\pClear water bubbles up!",
  "Ein alter Quellstein. {PLAYER} legt eine Hand darauf…\\pKlares Wasser sprudelt hervor!")
T("HalunaDeep_Text_SpringGlows", "Clear water runs over the spring stone.", "Klares Wasser läuft über den Quellstein.")
T("HalunaDeep_Text_SpringMore",
  "Letters shine through the water: “Three springs behind three waterfalls. In a grove, in a grotto, in the heart of the falls.”",
  "Im Wasser leuchtet eine Schrift: “Drei Quellen hinter drei Wasserfällen. Im Wald, in der Grotte, im Herzen der Fälle.”")
T("HalunaDeep_Text_SpringAll",
  "All three springs flow again!\\pA cool wind rises. It blows towards the SPRING GROTTO behind the falls of FALLTOP.",
  "Alle drei Quellen fließen wieder!\\pEin kühler Wind kommt auf. Er weht zur QUELLGROTTE hinter den Fällen von FALLHÖHE.")
T("HalunaDeep_Text_Suicune", "A POKéMON walks across the water without a sound…",
  "Ein POKéMON läuft lautlos über das Wasser…")

# ------------------------------------------------------------------ the sky
S.append("""HalunaSky_Isles_OnTransition::
	goto_if_ge VAR_HALUNA_SKY, 1, HalunaSky_Isles_Open
	setflag FLAG_TEMP_1B
	end

HalunaSky_Isles_Open:
	setflag FLAG_TEMP_1A
	end

HalunaSky_EventScript_Sign::
	msgbox HalunaSky_Text_Sign, MSGBOX_SIGN
	end

HalunaSky_EventScript_Healer::
	lock
	faceplayer
	msgbox HalunaSky_Text_Healer, MSGBOX_DEFAULT
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox HalunaSky_Text_Healed, MSGBOX_DEFAULT
	release
	end

HalunaSky_EventScript_Aeria::
	lock
	faceplayer
	msgbox HalunaSky_Text_AeriaIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_WINONA_3, HalunaSky_Text_AeriaDefeat
	msgbox HalunaSky_Text_AeriaAfter, MSGBOX_DEFAULT
	giveitem ITEM_RARE_CANDY, 5
	closemessage
	setvar VAR_HALUNA_SKY, 1
	fadescreen FADE_TO_BLACK
	setflag FLAG_TEMP_1A
	removeobject LOCALID_HALUNA_SKY_AERIA
	clearflag FLAG_TEMP_1B
	addobject LOCALID_HALUNA_SKY_AERIA_2
	fadescreen FADE_FROM_BLACK
	release
	end

HalunaSky_EventScript_AeriaDaily::
	lock
	faceplayer
	goto_if_set FLAG_HALUNA_DAILY_AERIA, HalunaSky_Aeria_Tomorrow
	msgbox HalunaSky_Text_AeriaAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HalunaSky_Aeria_Tomorrow
	trainerbattle_no_intro TRAINER_WINONA_4, HalunaSky_Text_AeriaDefeat
	setflag FLAG_HALUNA_DAILY_AERIA
	msgbox HalunaSky_Text_AeriaCandy, MSGBOX_DEFAULT
	giveitem ITEM_RARE_CANDY, 3
	release
	end

HalunaSky_Aeria_Tomorrow:
	msgbox HalunaSky_Text_AeriaTomorrow, MSGBOX_DEFAULT
	release
	end

HalunaSky_Throne_OnTransition::
	call_if_set FLAG_HALUNA_MET_HOOH, HalunaDeep_HideMon
	end

""" + static("HalunaSky_EventScript_HoOh", "HO_OH", 80, "FLAG_HALUNA_MET_HOOH", "HalunaSky_Text_HoOh"))
T("HalunaSky_Text_Sign", "ISLES IN THE SKY. “Only the wind and the sky dragon know the way.”",
  "WOLKENINSELN. “Nur der Wind und der Himmelsdrache kennen den Weg.”")
T("HalunaSky_Text_Healer", "You came here on RAYQUAZA? Wow! Your POKéMON must be dizzy. Let me take care of them!",
  "Du bist auf RAYQUAZA hergekommen? Wahnsinn! Deinen POKéMON ist bestimmt schwindelig. Ich kümmere mich um sie!")
T("HalunaSky_Text_Healed", "All better! Tap RAYQUAZA in your ISLAND PAD when you want to go back down.",
  "Alle wieder fit! Wenn du wieder hinunter willst, tipp im INSELPAD auf RAYQUAZA.")
T("HalunaSky_Text_AeriaIntro",
  "AERIA: A visitor! No one has come up here since my grandmother's time."
  "\\pI'm AERIA. My family guards the rainbow gate behind me. It leads to the SKY THRONE."
  "\\pRAYQUAZA trusts you. But the one on the throne wants to see a brave heart. Fly against me!",
  "AERIA: Besuch! Seit der Zeit meiner Großmutter war niemand mehr hier oben."
  "\\pIch bin AERIA. Meine Familie hütet das Tor hinter mir. Es führt zum HIMMELSTHRON."
  "\\pRAYQUAZA vertraut dir. Aber wer auf dem Thron sitzt, will ein mutiges Herz sehen. Flieg gegen mich!")
T("HalunaSky_Text_AeriaDefeat", "What a storm! You blew me right off the clouds!",
  "Was für ein Sturm! Du hast mich glatt von den Wolken gepustet!")
T("HalunaSky_Text_AeriaAfter",
  "AERIA: Now I know why the sky dragon carries you.\\pThe gate is open. Step into the whirl, and be polite up there!",
  "AERIA: Jetzt weiß ich, warum der Himmelsdrache dich trägt.\\pDas Tor ist offen. Tritt in den Wirbel, und sei höflich da oben!")
T("HalunaSky_Text_AeriaAgain", "AERIA: The wind is perfect today! Shall we have another battle?",
  "AERIA: Der Wind ist heute perfekt! Wollen wir noch einmal kämpfen?")
T("HalunaSky_Text_AeriaCandy", "AERIA: Wonderful! These fell out of a cloud this morning. Take them!",
  "AERIA: Wunderbar! Die sind heute Morgen aus einer Wolke gefallen. Nimm sie!")
T("HalunaSky_Text_AeriaTomorrow", "AERIA: Come back when the wind has turned. Tomorrow, maybe?",
  "AERIA: Komm wieder, wenn der Wind gedreht hat. Morgen vielleicht?")
T("HalunaSky_Text_HoOh", "Seven colors shine on the clouds…\\pWarm feathers drift down from the throne!",
  "Sieben Farben leuchten auf den Wolken…\\pWarme Federn schweben vom Thron herab!")

# ------------------------------------------------------------------ Rayquaza has to be caught
T("HalunaStory_Legend_Text_RayquazaFlees", "RAYQUAZA shot up into the clouds!\\pIt will come back. Catch it, and it may carry you!",
  "RAYQUAZA ist in die Wolken geschossen!\\pEs kommt wieder. Wenn du es fängst, trägt es dich vielleicht!")
T("HalunaStory_Legend_Text_RayquazaCaught", "RAYQUAZA looks up at the sky. It wants to show you something!",
  "RAYQUAZA schaut zum Himmel. Es möchte dir etwas zeigen!")

# ------------------------------------------------------------------ people who are quest givers on the new maps
PEOPLE = [
    ("HalunaQuellgrotte", "Hiker", "The falls sound like music in here. I could listen all day!",
     "Die Fälle klingen hier drin wie Musik. Ich könnte den ganzen Tag zuhören!"),
    ("HalunaTiefentempel", "Scholar", "These walls are older than all the towns of HALUNA. And not a single crack!",
     "Diese Mauern sind älter als alle Orte von HALUNA. Und kein einziger Riss!"),
    ("HalunaWolkeninseln", "Elder", "Long ago, ships sailed past down there and thought our isles were just clouds.",
     "Früher fuhren da unten Schiffe vorbei und hielten unsere Inseln einfach für Wolken."),
    ("HalunaWolkeninseln", "Girl", "If you jump on the clouds, they bounce! But don't go too close to the edge!",
     "Wenn man auf den Wolken hüpft, federn sie! Aber geh nicht zu nah an den Rand!"),
]
def people_script(m):
    """for the scripts.inc of the map: the plain talk, sidequests.py turns it into the quest"""
    return "".join(f"\n{mm}_EventScript_{who}::\n\tmsgbox {mm}_Text_{who}, MSGBOX_NPC\n\tend\n\n"
                   + text(f"{mm}_Text_{who}", en) for mm, who, en, _ in PEOPLE if mm == m)


# ------------------------------------------------------------------ trainers
def R(tid, name, cls, x, y, mons, intro, defeat, post, sight=3):
    return dict(tid="TRAINER_" + tid, name=name, cls=cls, x=x, y=y, mons=mons, texts=(intro, defeat, post), sight=sight)


TRAINERS = {
    "MAP_HALUNA_UNTERWASSER_KORALLENRIFF": [
        R("FREDRICK", "NILS", "swimmer_m", 16, 7, [("Lanturn", 45), ("Golisopod", 46)],
          ("Blub! I didn't expect anyone down here!", "Blub! Hier unten habe ich niemanden erwartet!"),
          ("Blub, blub…", "Blub, blub…"),
          ("With a Relicanth you can breathe down here for hours!", "Mit einem Relicanth bekommt man hier stundenlang Luft!")),
        R("GWEN", "CORA", "swimmer_f", 28, 10, [("Corsola", 45), ("Gorebyss", 46), ("Huntail", 46)],
          ("These reefs are my garden. Hands off!", "Diese Riffe sind mein Garten. Finger weg!"),
          ("You swim like a Finizen!", "Du schwimmst ja wie ein Normifin!"),
          ("There's an odd stone slab in the north-east.", "Im Nordosten liegt eine seltsame Steintafel.")),
    ],
    "MAP_HALUNA_UNTERWASSER_ROUTE_8": [
        R("SIMON", "OLE", "swimmer_m", 22, 7, [("Seaking", 50), ("Clawitzer", 51)],
          ("Down here I'm the fastest!", "Hier unten bin ich der Schnellste!"),
          ("Except for you.", "Außer dir."),
          ("The trench goes on far to the east. Follow the seaweed!", "Der Graben führt weit nach Osten. Folge dem Seegras!")),
        R("ALEXIA", "MARE", "swimmer_f", 58, 21, [("Dragalge", 51), ("Jellicent", 52), ("Starmie", 52)],
          ("Careful, my Dragalge looks just like seaweed!", "Vorsicht, mein Tandrak sieht aus wie Seegras!"),
          ("So you did see it!", "Du hast es also doch gesehen!"),
          ("Sometimes I hear singing. Do you hear it too?", "Manchmal höre ich ein Lied. Hörst du es auch?")),
    ],
    "MAP_HALUNA_UNTERWASSER_ROUTE_9": [
        R("CHARLIE", "FIETE", "swimmer_m", 25, 12, [("Kingler", 52), ("Overqwil", 53)],
          ("I'm looking for my lost watch. Have you seen it?", "Ich suche meine verlorene Uhr. Hast du sie gesehen?"),
          ("Time to give up…", "Zeit aufzugeben…"),
          ("A Pyukumuku probably ate it.", "Bestimmt hat sie ein Gufa gefressen.")),
        R("JODY", "THEA", "swimmer_f", 9, 11, [("Milotic", 54), ("Bruxish", 53), ("Araquanid", 54)],
          ("The deeper, the more beautiful. Just like my Milotic!", "Je tiefer, desto schöner. Genau wie mein Milotic!"),
          ("Beautifully fought!", "Wunderschön gekämpft!"),
          ("The seaweed in the north-west hides something old.", "Das Seegras im Nordwesten verbirgt etwas Altes.")),
    ],
    "MAP_HALUNA_UNTERWASSER_ROUTE_12": [
        R("GEORGE", "JARO", "swimmer_m", 14, 11, [("Sharpedo", 56), ("Cloyster", 57)],
          ("It's warm down here, like in a bathtub!", "Hier unten ist es warm wie in der Badewanne!"),
          ("Someone pulled the plug!", "Da hat jemand den Stöpsel gezogen!"),
          ("There's a gate up ahead. People can't have built it. Or can they?", "Da vorne ist ein Tor. Das haben doch keine Menschen gebaut. Oder?")),
        R("WENDY", "RONJA", "swimmer_f", 19, 7, [("Dondozo", 58), ("Dhelmise", 57)],
          ("I guard this gate. Well, I do now!", "Ich bewache dieses Tor. Also, ab jetzt!"),
          ("A guard without luck.", "Eine Wächterin ohne Glück."),
          ("MURENA told me to look out. She's a bit intense.", "MURENA hat gesagt, ich soll aufpassen. Sie ist etwas streng.")),
    ],
    "MAP_HALUNA_QUELLGROTTE": [
        R("BERKE", "HOLGER", "hiker", 7, 20, [("Golem", 56), ("Swampert", 57)],
          ("You climbed the waterfall? Respect! Now for me!", "Du bist den Wasserfall hoch? Respekt! Jetzt bin ich dran!"),
          ("Washed away!", "Weggespült!"),
          ("One more waterfall inside the cave. Your legs won't thank you!", "In der Höhle kommt gleich noch ein Wasserfall!")),
        R("KEIRA", "YUNA", "ace_f", 23, 8, [("Froslass", 57), ("Gastrodon", 57), ("Lapras", 58)],
          ("The water here is so clear that you see every scale!", "Das Wasser hier ist so klar, dass man jede Schuppe sieht!"),
          ("Clear defeat.", "Eine klare Niederlage."),
          ("They say a POKéMON runs across this lake at night.", "Man sagt, nachts läuft ein POKéMON über diesen See.")),
    ],
    "MAP_HALUNA_TIEFENTEMPEL": [
        R("BRAXTON", "TORBEN", "ruinmaniac", 5, 18, [("Runerigus", 76), ("Relicanth", 76), ("Bastiodon", 77)],
          ("MURENA found it, I carry the bags. Stop right there!", "MURENA hat ihn gefunden, ich trage die Taschen. Halt!"),
          ("My back! And my pride!", "Mein Rücken! Und mein Stolz!"),
          ("Between us: I'm afraid of the dark.", "Unter uns: Ich habe Angst im Dunkeln.")),
        R("HOPE", "SVEA", "hexmaniac", 22, 18, [("Jellicent", 76), ("Cursola", 77), ("Milotic", 78)],
          ("The song… it wants you to lose!", "Das Lied… es will, dass du verlierst!"),
          ("Or did it mean me?", "Oder meinte es mich?"),
          ("It has been singing since before there were people.", "Es singt schon länger, als es Menschen gibt.")),
    ],
    "MAP_HALUNA_WOLKENINSELN": [
        R("VINCENT", "ARVID", "bird", 20, 27, [("Staraptor", 75), ("Talonflame", 76), ("Braviary", 76)],
          ("Nobody gets past my birds up here!", "An meinen Vögeln kommt hier oben keiner vorbei!"),
          ("Feathers everywhere!", "Überall Federn!"),
          ("The wind up here is the best trainer of all.", "Der Wind hier oben ist der beste Trainer von allen.")),
        R("JENNIFER", "FAYE", "ace_f", 28, 24, [("Togekiss", 76), ("Altaria", 76), ("Sylveon", 77)],
          ("My POKéMON sleep on clouds. Yours too, in a minute!", "Meine POKéMON schlafen auf Wolken. Deine auch gleich!"),
          ("What a rude awakening!", "Was für ein böses Erwachen!"),
          ("The bridges are made of rainbows. You can really walk on them!", "Die Brücken sind aus Regenbögen. Man kann wirklich darauf laufen!")),
        R("LEROY", "BOREAS", "dragon", 7, 27, [("Dragonite", 77), ("Noivern", 77), ("Salamence", 78)],
          ("Dragons were born in the sky. Let me prove it!", "Drachen wurden im Himmel geboren. Ich beweise es dir!"),
          ("Even the sky has its limits.", "Selbst der Himmel hat Grenzen."),
          ("RAYQUAZA sleeps above us, where the air is thin.", "RAYQUAZA schläft noch weiter oben, wo die Luft dünn ist.")),
        R("SAMUEL", "ORIN", "psychic", 41, 25, [("Sigilyph", 76), ("Minior", 77), ("Metagross", 78)],
          ("I count the stars. You are number 4,012.", "Ich zähle die Sterne. Du bist Nummer 4012."),
          ("A shooting star!", "Eine Sternschnuppe!"),
          ("Now I've lost count. I'll have to start over…", "Jetzt habe ich mich verzählt. Also noch mal von vorn…")),
        R("BROOKE_1", "LUMI", "ace_f", 28, 10, [("Aegislash", 78), ("Volcarona", 78), ("Garchomp", 79)],
          ("AERIA is waiting back there. First you have me to deal with!", "Dahinten wartet AERIA. Aber erst bekommst du es mit mir zu tun!"),
          ("You're really heading for the throne!", "Du willst also wirklich zum Thron!"),
          ("Whoever sits on the throne can bring back the light.", "Wer auf dem Thron sitzt, kann das Licht zurückbringen.")),
    ],
}
LEADERS = {
    "TRAINER_JUAN_3": ("MURENA", "Cooltrainer", "Swimmer F", "Female", ["Full Restore", "Full Restore"],
                       [("Dragalge", 82), ("Lanturn", 82), ("Dhelmise", 83), ("Milotic", 84), ("Gyarados", 84),
                        ("Eelektross", 86, "Sitrus Berry")]),
    "TRAINER_WINONA_3": ("AERIA", "Cooltrainer", "Beauty", "Female", ["Full Restore", "Full Restore"],
                         [("Altaria", 82), ("Corviknight", 83), ("Togekiss", 83), ("Gliscor", 84), ("Donnerfalk", 84),
                          ("Dragonite", 86, "Sitrus Berry")]),
}
LEADERS["TRAINER_JUAN_4"] = LEADERS["TRAINER_JUAN_3"]
LEADERS["TRAINER_WINONA_4"] = LEADERS["TRAINER_WINONA_3"]


def wrap(s, width=38):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > width:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur]


def routes(t):
    """for route_trainers.py: ROUTES of the new maps, made with its t()"""
    return {m: [t(r["tid"], r["name"], r["cls"], r["x"], r["y"], "DOWN", r["sight"], r["mons"],
                  *(wrap(x[0]) for x in r["texts"])) for r in rs] for m, rs in TRAINERS.items()}


def scripts():
    return "\n" + "".join(S) + "".join(text(lab, en) for lab, en, _ in TEXTS)


def write_german():
    out = ["# Post-game 23-27: the deep, the springs and the sky (generated by tools/haluna_story/depths_sky_story.py).", ""]
    rows = [(lab, de) for lab, _, de in TEXTS] + [(f"{m}_Text_{who}", de) for m, who, _, de in PEOPLE]
    for rs in TRAINERS.values():
        for r in rs:
            lab = "HalunaRouteTrainer_" + r["tid"][len("TRAINER_"):].title().replace("_", "")
            rows += [(f"{lab}_Text_{k}", x[1]) for k, x in zip(("Intro", "Defeat", "Post"), r["texts"])]
    for lab, de in rows:
        out += [lab, de, ""]
    with open(os.path.join(ROOT, "tools", "haluna_lang", "de", "story_deep_sky.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
