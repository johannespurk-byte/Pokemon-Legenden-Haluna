#!/usr/bin/env python3
"""
Side quests of the island people (Pokemon Legenden Haluna).

Writes
  data/scripts/haluna_sidequests.inc     all scripts and English texts
  tools/haluna_lang/de/sidequests.txt    the German texts
and patches in place (re-running is safe)
  the scripts.inc of the people: their script jumps to the quest, the old line stays as small talk
  for afterwards,
  the map.json of the maps with a runaway Pokemon (objects with a HalunaSide_Lost_ script),
  data/event_scripts.s (the include).
tools/haluna_test/sidequests_table.h is the same list for the test (run_trial_test.py --pilot sidequests).
tools/haluna_quests/quests.py takes the entries of the quest log from QUESTS. build_maps.py runs this
at the very end.

Kinds:
  show    bring a Pokemon in the party, it stays with the player
  bring   hand over items
  lost    find a runaway Pokemon on a map and report back
  parcel  carry something to another person, who gives the reward

Run from the repository root:  python3 tools/haluna_quests/sidequests.py   (then quests.py)
"""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ANCHOR = '\t.include "data/scripts/haluna_dexgoals.inc"\n'
INCLUDE = '\t.include "data/scripts/haluna_sidequests.inc"\n'

# folder part -> English / German name
TOWNS = {
    "Muschelbucht": ("SHELLCOVE", "MUSCHELBUCHT"), "Palmenhain": ("PALMGROVE", "PALMENHAIN"),
    "Aschental": ("ASHVALE", "ASCHENTAL"), "Thermalstadt": ("THERMAL CITY", "THERMALSTADT"),
    "Fallhoehe": ("FALLTOP", "FALLHÖHE"), "Lianendorf": ("VINEVILLE", "LIANENDORF"),
    "Duenenposten": ("DUNE POST", "DÜNENPOSTEN"), "Sternhafen": ("STARHAVEN", "STERNHAFEN"),
    "Perlendorf": ("PEARLTON", "PERLENDORF"), "Bluetenhain": ("BLOOMGROVE", "BLÜTENHAIN"),
    "Sternenatoll": ("STAR ATOLL", "STERNENATOLL"),
}


def Q(key, kind, giver, reward, title, goal, ask, thanks, **kw):
    """giver: (map, person); title / goal / ask / thanks / after: (English, German)"""
    return dict(key=key, kind=kind, giver=giver, reward=reward, title=title, goal=goal, ask=ask, thanks=thanks,
                town=giver[0].split("_")[0], **kw)


# A quest shows up in the log once the town has been visited. Order = order in the log.
QUESTS = [
    Q("PIKIPEK", "show", ("Muschelbucht_Nachbarhaus", "Npc2"), ("ISLAND_BALL", 5),
      ("The girl next door", "Das Mädchen von nebenan"),
      ("Show the girl next door in SHELLCOVE a PIKIPEK.",
       "Zeig dem Mädchen im Nachbarhaus in MUSCHELBUCHT ein PEPPECK."),
      ("I want a Pokémon too! Preferably a Pikipek!\\pWill you catch one and show it to me? They live on ROUTE 1!",
       "Ich will auch ein Pokémon! Am liebsten ein Peppeck!\\pFängst du eins und zeigst es mir? Sie leben auf ROUTE 1!"),
      ("Wow, a real Pikipek! It pecked my finger. That tickles!\\pHere, I found these on the beach!",
       "Wow, ein echtes Peppeck! Es hat mir in den Finger gepickt. Das kitzelt!\\pHier, die habe ich am Strand gefunden!"),
      species="PIKIPEK",
      after=("When I'm big, I'll go on a journey with a Pikipek!", "Wenn ich groß bin, gehe ich mit einem Peppeck auf Reisen!")),
    Q("LUNCH", "parcel", ("Muschelbucht_Nachbarhaus", "Npc1"), ("LAVA_COOKIE", 5),
      ("The forgotten lunch", "Die vergessene Brotdose"),
      ("Take the lunch box from SHELLCOVE to the sailor in ASHVALE.",
       "Bring die Brotdose aus MUSCHELBUCHT zum Seemann in ASCHENTAL."),
      ("Every morning my husband takes the boat to Ember Isle. Today he forgot his lunch box!"
       "\\pCould you take it to him? He's a sailor in ASHVALE.",
       "Jeden Morgen fährt mein Mann mit dem Boot zur Glutinsel. Heute hat er seine Brotdose vergessen!"
       "\\pBringst du sie ihm? Er ist Seemann in ASCHENTAL."),
      ("My lunch box! My wife thinks of everything. And you came all this way!"
       "\\pHere, these are still warm from the volcano!",
       "Meine Brotdose! Meine Frau denkt an alles. Und du bist extra hergekommen!"
       "\\pHier, die sind noch warm vom Vulkan!"),
      to=("Aschental", "Sailor"), parcel=("the lunch box", "die Brotdose")),
    Q("BERRIES", "bring", ("Palmenhain_House1", "Npc2"), ("SOOTHE_BELL", 1),
      ("Grandpa's berry juice", "Opas Beerensaft"),
      ("Bring three ORAN BERRIES to the house in PALMGROVE.",
       "Bring drei SINELBEEREN in das Haus in PALMENHAIN."),
      ("My grandpa tells the same story every day. Only berry juice makes him stop!"
       "\\pCould you bring me three Oran Berries?",
       "Mein Opa erzählt jeden Tag dieselbe Geschichte. Nur bei Beerensaft macht er mal Pause!"
       "\\pBringst du mir drei Sinelbeeren?"),
      ("Thank you! Listen… how quiet it is!\\pThis bell is for you. Pokémon love its sound!",
       "Danke! Hör mal… wie still es ist!\\pDiese Glocke ist für dich. Pokémon lieben ihren Klang!"),
      item=("ORAN_BERRY", 3)),
    Q("GROWLITHE", "lost", ("Aschental_House1", "Npc1"), ("CHARCOAL", 1),
      ("Lost in the ash", "Verirrt in der Asche"),
      ("Find the old man's GROWLITHE on ROUTE 3 near ASHVALE!",
       "Finde das FUKANO des alten Mannes auf ROUTE 3 bei ASCHENTAL!"),
      ("My Growlithe ran off while I was sweeping up the ash.\\pIt loves ROUTE 3. Please send it home!",
       "Mein Fukano ist weggelaufen, als ich die Asche gefegt habe.\\pEs liebt ROUTE 3. Bitte schick es nach Hause!"),
      ("My Growlithe is back! It ran straight in and lay down by the stove.\\pPlease take this as a thank-you!",
       "Mein Fukano ist wieder da! Es kam hereingerannt und hat sich gleich an den Ofen gelegt.\\pNimm das als Dank!"),
      species="GROWLITHE_HISUI", at=("ROUTE_3", "Route3", 39, 13), name=("Growlithe", "Fukano")),
    Q("TURTONATOR", "show", ("Aschental_House2", "Npc2"), ("FIRE_STONE", 1),
      ("The giant of the crater", "Der Riese vom Krater"),
      ("Show the boy in ASHVALE a TURTONATOR.", "Zeig dem Jungen in ASCHENTAL ein TORTUNATOR."),
      ("Dad says a giant Turtonator lives in Ember Crater!\\pIf you ever catch a Turtonator, show it to me. Please!",
       "Papa sagt, im Glutkrater lebt ein riesiges Tortunator!\\pWenn du mal ein Tortunator fängst, zeig es mir. Bitte!"),
      ("Whoa! It's even cooler than Dad said!\\pYou can have my glowing stone for that!",
       "Boah! Das ist ja noch cooler, als Papa gesagt hat!\\pDafür bekommst du meinen glühenden Stein!"),
      species="TURTONATOR"),
    Q("TREMORS", "parcel", ("Aschental_House2", "Npc1"), ("RARE_CANDY", 3),
      ("Tremor readings", "Die Messdaten"),
      ("Take the readings from ASHVALE to the shipyard in STARHAVEN.",
       "Bring die Messdaten aus ASCHENTAL in die Hafenhalle von STERNHAFEN."),
      ("I measure the volcano's tremors. My colleague in the harbor hall of STARHAVEN needs the readings for the new ship."
       "\\pWould you take them along?",
       "Ich messe die Beben des Vulkans. Mein Kollege in der Hafenhalle von STERNHAFEN braucht die Daten für das neue Schiff."
       "\\pNimmst du sie mit?"),
      ("The readings from ASHVALE! Now we know how strong the mast has to be.\\pYou've earned a proper reward!",
       "Die Messdaten aus ASCHENTAL! Jetzt wissen wir, wie stark der Mast sein muss."
       "\\pDu hast dir eine ordentliche Belohnung verdient!"),
      to=("Sternhafen_Hafenhalle", "Npc1"), parcel=("the readings", "die Messdaten")),
    Q("HERBS", "bring", ("Thermalstadt_House1", "Npc1"), ("REVIVAL_HERB", 3),
      ("Bitter medicine", "Bittere Medizin"),
      ("Bring three RAWST BERRIES to the herbalist in THERMAL CITY.",
       "Bring der Kräuterfrau in THERMALSTADT drei FRAGIABEEREN."),
      ("I'm brewing a medicine from Mistwood herbs. It's so bitter that nobody drinks it!"
       "\\pThree Rawst Berries would help. Could you bring me some?",
       "Ich braue eine Medizin aus Kräutern vom Nebelwald. Sie ist so bitter, dass sie keiner trinkt!"
       "\\pMit drei Fragiabeeren würde es gehen. Bringst du mir welche?"),
      ("Perfect! Hmm… still bitter. But it helps!\\pTake some of my best herbs with you!",
       "Perfekt! Hm… immer noch bitter. Aber sie hilft!\\pNimm ein paar von meinen besten Kräutern mit!"),
      item=("RAWST_BERRY", 3)),
    Q("TOGEDEMARU", "show", ("Thermalstadt_House2", "Npc1"), ("MAGNET", 1),
      ("The living battery", "Die lebende Batterie"),
      ("Show the man in THERMAL CITY a TOGEDEMARU.", "Zeig dem Mann in THERMALSTADT ein TOGEDEMARU."),
      ("They say Togedemaru can store electricity from the hot springs. I want to see that for myself!"
       "\\pWill you show me one? They live on ROUTE 1.",
       "Togedemaru soll Strom aus den heißen Quellen speichern können. Das will ich mit eigenen Augen sehen!"
       "\\pZeigst du mir eins? Sie leben auf ROUTE 1."),
      ("Ouch! I got zapped! So it's true!\\pThis magnet was stuck to its spikes. Keep it!",
       "Autsch! Ich habe einen Schlag bekommen! Es stimmt also!\\pDieser Magnet klebte an seinen Stacheln. Behalt ihn!"),
      species="TOGEDEMARU"),
    Q("SQUAWKABILLY", "lost", ("Fallhoehe_House1", "Npc1"), ("SHARP_BEAK", 1),
      ("The loud lullaby", "Das laute Schlaflied"),
      ("Find the old man's SQUAWKABILLY on ROUTE 5 near FALLTOP!",
       "Finde das KRAWALLORO des alten Mannes auf ROUTE 5 bei FALLHÖHE!"),
      ("Every night my Squawkabilly sings along with the waterfall. Now it's gone, and I can't sleep!"
       "\\pIt must be down on ROUTE 5. Will you look for it?",
       "Jede Nacht singt mein Krawalloro mit dem Wasserfall um die Wette. Jetzt ist es weg, und ich kann nicht schlafen!"
       "\\pEs ist sicher unten auf ROUTE 5. Suchst du es?"),
      ("KRAAAH! Ah, what a lovely noise! Now I'll sleep like a Snorlax.\\pIt dropped this for you!",
       "KRAAAH! Ah, was für ein schöner Lärm! Jetzt schlafe ich wie ein Relaxo.\\pDas hier hat es für dich fallen gelassen!"),
      species="SQUAWKABILLY", at=("ROUTE_5", "Route5", 10, 11), name=("Squawkabilly", "Krawalloro")),
    Q("ROPE", "parcel", ("Fallhoehe_House2", "Npc1"), ("MIRACLE_SEED", 1),
      ("A rope for my brother", "Ein Seil für den Bruder"),
      ("Take the rope from FALLTOP to the brother in VINEVILLE.",
       "Bring das Seil aus FALLHÖHE zum Bruder in LIANENDORF."),
      ("My brother climbs the vines in VINEVILLE every day. Without a rope! I'm so worried!\\pWill you take him this one?",
       "Mein Bruder klettert in LIANENDORF jeden Tag an den Lianen. Ohne Seil! Ich mache mir solche Sorgen!"
       "\\pBringst du ihm dieses hier?"),
      ("A rope from my sister? She worries too much… But a Squawkabilly just stole my old one!"
       "\\pI found this seed way up high. It's yours!",
       "Ein Seil von meiner Schwester? Sie macht sich zu viele Sorgen… Aber ein Krawalloro hat mir gerade mein altes geklaut!"
       "\\pDiesen Samen habe ich ganz weit oben gefunden. Er gehört dir!"),
      to=("Lianendorf_House2", "Npc1"), parcel=("the rope", "das Seil")),
    Q("COMFEY", "show", ("Lianendorf_House1", "Npc1"), ("LEFTOVERS", 1),
      ("Fresh flowers", "Frische Blumen"),
      ("Show the old woman in VINEVILLE a COMFEY.", "Zeig der alten Frau in LIANENDORF ein CURELEI."),
      ("A Comfey used to bring me fresh flowers every morning. It hasn't come for days…"
       "\\pIf you have a Comfey, would you visit me with it?",
       "Ein Curelei hat mir jeden Morgen frische Blumen gebracht. Seit Tagen kommt es nicht mehr…"
       "\\pWenn du ein Curelei hast, besuchst du mich dann mit ihm?"),
      ("What a lovely scent! It made me a whole wreath.\\pYou must be hungry. Take this with you!",
       "Was für ein herrlicher Duft! Es hat mir einen ganzen Kranz geflochten.\\pDu hast sicher Hunger. Nimm das mit!"),
      species="COMFEY"),
    Q("STARDUST", "bring", ("Lianendorf_House3", "Npc1"), ("WIDE_LENS", 1),
      ("A handful of stars", "Eine Handvoll Sterne"),
      ("Bring STARDUST to the girl in the treehouse in VINEVILLE.",
       "Bring dem Mädchen im Baumhaus in LIANENDORF STERNENSTAUB."),
      ("At night I count the stars above Sky Isle. I'd love to hold one in my hand!"
       "\\pCould you bring me some Stardust? MIGHTYENA can sniff it out!",
       "Nachts zähle ich die Sterne über der Himmelsinsel. Ich würde so gern einen in der Hand halten!"
       "\\pBringst du mir Sternenstaub? MAGNAYEN kann ihn erschnüffeln!"),
      ("It glitters! Now I have my very own star!\\pYou can have my telescope lens for it!",
       "Es glitzert! Jetzt habe ich meinen eigenen Stern!\\pDafür bekommst du die Linse von meinem Fernrohr!"),
      item=("STARDUST", 1)),
    Q("MUDBRAY", "lost", ("Duenenposten_House1", "Npc1"), ("SOFT_SAND", 1),
      ("The last of the caravan", "Das Letzte der Karawane"),
      ("Find the caravan's old MUDBRAY in the desert of ROUTE 7!",
       "Finde das alte PAMPULI der Karawane in der Wüste von ROUTE 7!"),
      ("A caravan used to cross the desert to Starhaven. My Mudbray still walks the old path, all alone!"
       "\\pThis time it hasn't come back. Please look on ROUTE 7!",
       "Früher zog eine Karawane durch die Wüste bis nach Sternhafen. Mein Pampuli läuft den alten Weg noch heute, ganz allein!"
       "\\pDiesmal kam es nicht zurück. Such bitte auf ROUTE 7!"),
      ("My faithful friend is back! It's covered in sand from ears to hooves.\\pHere, the finest sand of the desert!",
       "Mein treuer Freund ist wieder da! Voller Sand, von den Ohren bis zu den Hufen.\\pHier, der feinste Sand der Wüste!"),
      species="MUDBRAY", at=("ROUTE_7", "Route7", 24, 18), name=("Mudbray", "Pampuli")),
    Q("VAROOM", "show", ("Duenenposten_House2", "Npc1"), ("METAL_COAT", 1),
      ("Faster than any car", "Schneller als jedes Auto"),
      ("Show the girl in DUNE POST a VAROOM.", "Zeig dem Mädchen in DÜNENPOSTEN ein KNATTOX."),
      ("I saw a Varoom in the dunes. It was faster than any car! Nobody believes me!"
       "\\pThere are some in the EMBER CRATER. Bring me one as proof!",
       "Ich habe in den Dünen ein Knattox gesehen. Es war schneller als jedes Auto! Keiner glaubt mir!"
       "\\pIm GLUTKRATER gibt es welche. Bring mir eins als Beweis!"),
      ("Vroom, vroom! I knew it! Now they have to believe me!\\pThis part fell off. It doesn't seem to need it!",
       "Brumm, brumm! Ich wusste es! Jetzt müssen mir alle glauben!\\pDas Teil hier ist abgefallen. Es braucht das wohl nicht!"),
      species="VAROOM"),
    Q("MINIOR", "show", ("Sternhafen_House1", "Npc2"), ("STAR_PIECE", 3),
      ("The Star Club", "Der Sternenclub"),
      ("Show the girl in the Star Club of STARHAVEN a MINIOR.",
       "Zeig dem Mädchen im Sternenclub von STERNHAFEN ein METENO."),
      ("Last week a Minior fell from the sky, right onto the marketplace! But it rolled away before I could draw it."
       "\\pDo you have a Minior I could look at?",
       "Letzte Woche fiel ein Meteno vom Himmel, mitten auf den Marktplatz! Aber es ist weggerollt, bevor ich es malen konnte."
       "\\pHast du ein Meteno, das ich ansehen darf?"),
      ("It's beautiful! I'll draw it in our star book right away.\\pThe Star Club thanks you!",
       "Ist das schön! Das male ich sofort in unser Sternenbuch.\\pDer Sternenclub bedankt sich!"),
      species="MINIOR"),
    Q("BALLS", "bring", ("Sternhafen_House2", "Npc1"), ("SCOPE_LENS", 1),
      ("The one that got away", "Der Fang, der entkam"),
      ("Bring three DIVE BALLS to the fisherman in STARHAVEN.",
       "Bring dem Angler in STERNHAFEN drei TAUCHBÄLLE."),
      ("There's a huge Frillish in the harbor. It has already swallowed all my Poké Balls!"
       "\\pWith three Dive Balls I'd get it. Can you help me out?",
       "Im Hafen schwimmt ein riesiges Quabbel. Es hat schon alle meine Pokébälle verschluckt!"
       "\\pMit drei Tauchbällen würde ich es kriegen. Hilfst du mir aus?"),
      ("Off to the pier… One, two, three… and gone. It swallowed those, too!"
       "\\pOh well. You have my lens. I'll stick to fishing!",
       "Ab zum Steg… Eins, zwei, drei… und weg. Die hat es auch verschluckt!"
       "\\pNa ja. Nimm du meine Linse. Ich bleibe beim Angeln!"),
      item=("DIVE_BALL", 3)),
    Q("ALOMOMOLA", "show", ("Perlendorf_House1", "Npc1"), ("MAX_REVIVE", 2),
      ("Always in pairs", "Immer zu zweit"),
      ("Show the fisherman in PEARLTON an ALOMOMOLA.", "Zeig dem Angler in PERLENDORF ein MAMOLIDA."),
      ("Alomomola always swim in pairs. But the one in our lagoon is alone, and it looks so sad!"
       "\\pDo you have an Alomomola to keep it company for a while?",
       "Mamolida schwimmen immer zu zweit. Aber das in unserer Lagune ist allein und schaut so traurig!"
       "\\pHast du ein Mamolida, das ihm kurz Gesellschaft leistet?"),
      ("Look how they dance! Now ours has found a friend.\\pAlomomola can heal others. So can this!",
       "Schau, wie sie tanzen! Jetzt ist unseres nicht mehr allein.\\pMamolida heilen andere. Das hier kann es auch!"),
      species="ALOMOMOLA"),
    Q("CORSOLA", "lost", ("Perlendorf_House2", "Npc1"), ("PEARL_STRING", 1),
      ("In love with the sea", "Verliebt ins Meer"),
      ("Find the woman's CORSOLA at the CORAL REEF!", "Finde das CORASONN der Frau am KORALLENRIFF!"),
      ("My Corsola fell in love with the sea. Its trail leads to the CORAL REEF…\\pWill you tell it that I miss it?",
       "Mein Corasonn hat sich ins Meer verliebt. Seine Spur führt zum KORALLENRIFF…\\pSagst du ihm, dass ich es vermisse?"),
      ("It's back! And it brought pearls with it. Now it simply has two homes!\\pPlease take some!",
       "Es ist wieder da! Und es hat Perlen mitgebracht. Jetzt hat es eben zwei Zuhause!\\pNimm bitte welche!"),
      species="CORSOLA", at=("KORALLENRIFF", "Korallenriff", 28, 6), name=("Corsola", "Corasonn"),
      after=("My Corsola visits the reef every morning. And every evening it comes home!",
             "Mein Corasonn besucht jeden Morgen das Riff. Und jeden Abend kommt es nach Hause!")),
    Q("FLOWERS", "bring", ("Bluetenhain_House1", "Npc1"), ("PP_MAX", 1),
      ("Food for the flowers", "Futter für die Blumen"),
      ("Bring three LUM BERRIES to the gardener in BLOOMGROVE.",
       "Bring dem Gärtner in BLÜTENHAIN drei PRUNUSBEEREN."),
      ("I've grown flowers since I was a little boy. But this year they're hanging their heads."
       "\\pThree Lum Berries in the soil would help. Could you bring me some?",
       "Ich züchte Blumen, seit ich ein kleiner Junge war. Aber dieses Jahr lassen sie die Köpfe hängen."
       "\\pDrei Prunusbeeren in der Erde würden helfen. Bringst du mir welche?"),
      ("My Tsareena is already digging them in. Look, the first bud!\\pYou have a green thumb. Take this!",
       "Mein Fruyal gräbt sie schon ein. Schau, die erste Knospe!\\pDu hast einen grünen Daumen. Nimm das!"),
      item=("LUM_BERRY", 3)),
    Q("LILLIGANT", "show", ("Bluetenhain_House2", "Npc1"), ("ABILITY_CAPSULE", 1),
      ("The dancing flower", "Die tanzende Blüte"),
      ("Show the dancer in BLOOMGROVE a HISUIAN LILLIGANT.",
       "Zeig der Tänzerin in BLÜTENHAIN ein HISUI-DRESSELLA."),
      ("I'm learning the flower dance. The best teacher is a Hisuian Lilligant! They live right here in BLOOMGROVE."
       "\\pWould you bring one along?",
       "Ich lerne den Blütentanz. Am besten kann ihn ein Hisui-Dressella! Sie leben gleich hier in BLÜTENHAIN."
       "\\pBringst du mal eins mit?"),
      ("One, two, spin! Now I get it! It's all in the toes!\\pThank you for the lesson!",
       "Eins, zwei, drehen! Jetzt hab ich's! Es kommt auf die Zehen an!\\pDanke für die Tanzstunde!"),
      species="LILLIGANT_HISUI"),
    Q("KINGDRA", "show", ("Sternenatoll_House1", "Npc1"), ("BOTTLE_CAP", 2),
      ("Grandfather's dragon", "Großvaters Drache"),
      ("Show the old man on STAR ATOLL a KINGDRA.", "Zeig dem alten Mann auf dem STERNENATOLL ein SEEDRAKING."),
      ("My grandfather saw the Tapu with his own eyes. And a dragon that slept in the whirlpool of the atoll!"
       "\\pI think it was a Kingdra. I'd love to see one!",
       "Mein Großvater hat die Kapu mit eigenen Augen gesehen. Und einen Drachen, der im Strudel des Atolls schlief!"
       "\\pIch glaube, es war ein Seedraking. Ich würde so gern mal eins sehen!"),
      ("That's exactly how he described it! So the story was true!\\pHe left these to me. Now they're yours!",
       "Genau so hat er es beschrieben! Dann ist die Geschichte also wahr!\\pDie hier sind von ihm. Jetzt gehören sie dir!"),
      species="KINGDRA"),
]

COMMON = {
    "Full": ("Oh, your BAG is full! Come back when you have some room.",
             "Oh, dein BEUTEL ist voll! Komm wieder, wenn du Platz hast."),
    "Give": ("Do you want to hand it over?", "Möchtest du das abgeben?"),
}


def text(label, s, width=36):
    """paragraphs split at \\p, word-wrapped; lines joined with \\n then \\l"""
    rows = []
    paras = s.split("\\p")
    for pi, para in enumerate(paras):
        lines, cur = [], ""
        for wd in para.split():
            if cur and len(cur) + 1 + len(wd) > width:
                lines.append(cur)
                cur = wd
            else:
                cur = f"{cur} {wd}" if cur else wd
        lines.append(cur)
        for li, line in enumerate(lines):
            last = li == len(lines) - 1
            end = ("$" if pi == len(paras) - 1 else "\\p") if last else ("\\n" if li == 0 else "\\l")
            rows.append(f'\t.string "{line}{end}"')
    return f"{label}:\n" + "\n".join(rows) + "\n\n"


def done_flag(q):
    return f"FLAG_HALUNA_SIDE_{q['key']}"


def step_flag(q):
    """lost: the Pokemon was found (hides it); parcel: the player carries it"""
    return done_flag(q) + ("_FOUND" if q["kind"] == "lost" else "_PARCEL")


def flags():
    return [done_flag(q) for q in QUESTS] + [step_flag(q) for q in QUESTS if q["kind"] in ("lost", "parcel")]


def label(q):
    return "HalunaSide_" + q["key"].capitalize()


def lost_label(q):
    return "HalunaSide_Lost_" + q["key"].capitalize()


def small_talk(who):
    return f"Haluna{who[0]}_Text_{who[1]}"


def scripts():
    out = ["@ Generated by tools/haluna_quests/sidequests.py - do not edit by hand.\n\n"
           "HalunaSide_Full:\n\tmsgbox HalunaSide_Text_Full, MSGBOX_DEFAULT\n\trelease\n\tend\n\n"
           "HalunaSide_End:\n\trelease\n\tend\n\n"]
    texts = [(f"HalunaSide_Text_{k}", *v) for k, v in COMMON.items()]
    for q in QUESTS:
        name, done = label(q), done_flag(q)
        item, n = q["reward"]
        head = f"{name}::\n\tlock\n\tfaceplayer\n\tgoto_if_set {done}, {name}_Talk\n"
        ask = f"\tmsgbox {name}_Text_Ask, MSGBOX_DEFAULT\n"
        thanks = (f"\tmsgbox {name}_Text_Thanks, MSGBOX_DEFAULT\n\tgiveitem ITEM_{item}, {n}\n"
                  "\tgoto_if_eq VAR_RESULT, FALSE, HalunaSide_Full\n")
        tail = f"\tsetflag {done}\n\trelease\n\tend\n\n"
        if q["kind"] == "show":
            out.append(head + ask + f"\tcheckspecies SPECIES_{q['species']}\n"
                       "\tgoto_if_eq VAR_RESULT, FALSE, HalunaSide_End\n"
                       f"\tplaymoncry SPECIES_{q['species']}, CRY_MODE_NORMAL\n" + thanks + tail)
        elif q["kind"] == "bring":
            want, count = q["item"]
            out.append(head + ask + f"\tcheckitem ITEM_{want}, {count}\n"
                       "\tgoto_if_eq VAR_RESULT, FALSE, HalunaSide_End\n"
                       "\tmsgbox HalunaSide_Text_Give, MSGBOX_YESNO\n"
                       "\tgoto_if_eq VAR_RESULT, NO, HalunaSide_End\n" + thanks
                       + f"\tremoveitem ITEM_{want}, {count}\n" + tail)
        elif q["kind"] == "lost":
            found = step_flag(q)
            out.append(head + f"\tgoto_if_set {found}, {name}_Home\n" + ask + "\trelease\n\tend\n\n"
                       + f"{name}_Home:\n" + thanks + tail)
            out.append(f"{lost_label(q)}::\n\tlock\n\tfaceplayer\n\tplaymoncry SPECIES_{q['species']}, CRY_MODE_NORMAL\n"
                       f"\tmsgbox {name}_Text_Found, MSGBOX_DEFAULT\n\twaitmoncry\n\tclosemessage\n"
                       "\tfadescreen FADE_TO_BLACK\n\tremoveobject VAR_LAST_TALKED\n"
                       f"\tsetflag {found}\n\tfadescreen FADE_FROM_BLACK\n"
                       f"\tmsgbox {name}_Text_Gone, MSGBOX_DEFAULT\n\trelease\n\tend\n\n")
            en, de = q["name"]
            town_en, town_de = TOWNS[q["town"]]
            texts.append((f"{name}_Text_Found", f"It's a {en} with a collar! The tag says: “{town_en}”.",
                          f"Ein {de} mit Halsband! Auf der Marke steht: “{town_de}”."))
            texts.append((f"{name}_Text_Gone", f"The {en} set off for home! Someone in {town_en} will be happy.",
                          f"Das {de} macht sich auf den Heimweg! In {town_de} freut sich bestimmt jemand."))
        else:
            has = step_flag(q)
            out.append(head + f"\tgoto_if_set {has}, {name}_Talk\n"
                       f"\tmsgbox {name}_Text_Ask, MSGBOX_YESNO\n"
                       "\tgoto_if_eq VAR_RESULT, NO, HalunaSide_End\n"
                       f"\tsetflag {has}\n\tmsgbox {name}_Text_Take, MSGBOX_DEFAULT\n\trelease\n\tend\n\n")
            out.append(f"{name}_To::\n\tlock\n\tfaceplayer\n\tgoto_if_set {done}, {name}_ToTalk\n"
                       f"\tgoto_if_unset {has}, {name}_ToTalk\n" + thanks + tail)
            out.append(f"{name}_ToTalk:\n\tmsgbox {small_talk(q['to'])}, MSGBOX_DEFAULT\n\trelease\n\tend\n\n")
            en, de = q["parcel"]
            texts.append((f"{name}_Text_Take", f"{{PLAYER}} took {en}!\\pThank you! Have a safe trip!",
                          f"{{PLAYER}} nimmt {de} mit!\\pDanke! Gute Reise!"))
        talk = small_talk(q["giver"])
        if "after" in q:
            talk = f"{name}_Text_After"
            texts.append((talk, *q["after"]))
        out.append(f"{name}_Talk:\n\tmsgbox {talk}, MSGBOX_DEFAULT\n\trelease\n\tend\n\n")
        texts.append((f"{name}_Text_Ask", *q["ask"]))
        texts.append((f"{name}_Text_Thanks", *q["thanks"]))
    german = ["# Side quests of the island people (generated by tools/haluna_quests/sidequests.py - do not edit).", ""]
    for lab, en, de in texts:
        out.append(text(lab, en))
        german += [lab, de, ""]
    return "".join(out), "\n".join(german)


def patch_person(who, target):
    """the person's script jumps to the quest; the old text stays (small talk after the quest)"""
    path = os.path.join(ROOT, "data", "maps", "Haluna" + who[0], "scripts.inc")
    with open(path, encoding="utf-8") as f:
        old = f.read()
    lab = f"Haluna{who[0]}_EventScript_{who[1]}::\n"
    assert lab in old and small_talk(who) + ":" in old, who
    new = re.sub(re.escape(lab) + r"(?:\t.*\n)+",
                 lambda m: lab + f"\tgoto {target}   @ tools/haluna_quests/sidequests.py\n", old, count=1)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)


def place_lost(q):
    _, folder, x, y = q["at"]
    path = os.path.join(ROOT, "data", "maps", "Haluna" + folder, "map.json")
    with open(path, encoding="utf-8") as f:
        m = json.load(f)
    m["object_events"] = [o for o in m["object_events"] if o.get("script") != lost_label(q)]
    for k in ("object_events", "bg_events", "coord_events", "warp_events"):
        for o in m.get(k) or []:
            assert (o["x"], o["y"]) != (x, y), f"{lost_label(q)}: {x},{y} is taken"
    m["object_events"].append({
        "graphics_id": f"OBJ_EVENT_GFX_SPECIES({q['species']})", "x": x, "y": y, "elevation": 3,
        "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
        "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0",
        "script": lost_label(q), "flag": step_flag(q)})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)
        f.write("\n")


def spot(who):
    """map id, x, y of a person or a runaway Pokemon"""
    with open(os.path.join(ROOT, "data", "maps", "Haluna" + who[0], "map.json"), encoding="utf-8") as f:
        m = json.load(f)
    for o in m["object_events"]:
        if o.get("script") == who[1]:
            return f"{m['id']}, {o['x']}, {o['y']}"
    raise SystemExit(f"side quests: no {who[1]} on {who[0]}")


def test_table():
    rows = ["// Generated by tools/haluna_quests/sidequests.py - do not edit.",
            "static const struct Side sSides[] =", "{"]
    for q in QUESTS:
        person = spot((q["giver"][0], f"Haluna{q['giver'][0]}_EventScript_{q['giver'][1]}"))
        other = "0, 0, 0"
        if q["kind"] == "lost":
            other = spot((q["at"][1], lost_label(q)))
        if q["kind"] == "parcel":
            other = spot((q["to"][0], f"Haluna{q['to'][0]}_EventScript_{q['to'][1]}"))
        item, n = q.get("item", ("NONE", 0))
        rows.append(f"    {{\"{q['key']}\", KIND_{q['kind'].upper()}, {person}, {other}, SPECIES_{q.get('species', 'NONE')}, "
                    f"ITEM_{item}, {n}, ITEM_{q['reward'][0]}, {q['reward'][1]}, {done_flag(q)}, "
                    f"{step_flag(q) if q['kind'] in ('lost', 'parcel') else 0}}},")
    return "\n".join(rows + ["};", ""])


def apply():
    with open(os.path.join(ROOT, "include", "constants", "flags.h"), encoding="utf-8") as f:
        known = f.read()
    for flag in flags():
        assert flag + " " in known, "not in flags.h: " + flag
    inc, german = scripts()
    with open(os.path.join(ROOT, "data", "scripts", "haluna_sidequests.inc"), "w", encoding="utf-8", newline="\n") as f:
        f.write(inc)
    with open(os.path.join(ROOT, "tools", "haluna_lang", "de", "sidequests.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(german)
    for q in QUESTS:
        patch_person(q["giver"], label(q))
        if q["kind"] == "parcel":
            patch_person(q["to"], label(q) + "_To")
        if q["kind"] == "lost":
            place_lost(q)
    with open(os.path.join(ROOT, "tools", "haluna_test", "sidequests_table.h"), "w", encoding="utf-8", newline="\n") as f:
        f.write(test_table())
    es = os.path.join(ROOT, "data", "event_scripts.s")
    with open(es, encoding="utf-8") as f:
        t = f.read()
    if INCLUDE not in t:
        assert ANCHOR in t
        with open(es, "w", encoding="utf-8") as f:
            f.write(t.replace(ANCHOR, ANCHOR + INCLUDE))
    print(f"side quests of the islanders: {len(QUESTS)}")


if __name__ == "__main__":
    apply()
