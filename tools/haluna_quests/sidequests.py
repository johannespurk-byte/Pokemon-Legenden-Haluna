#!/usr/bin/env python3
"""
Side quests of the island people (Pokemon Legenden Haluna).

Writes
  data/scripts/haluna_sidequests.inc     all scripts and English texts
  tools/haluna_lang/de/sidequests.txt    the German texts
  src/data/trainers.party                the trainers of the quests with a battle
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

The quests get harder from island to island: none of the first three towns has a battle, the middle
ones have a wild Pokemon or two on the party's level, the late ones bosses with a bonus (fight=...,
levels of the trainers in src/data/level_scaling_rules.h). Quests with a battle have an extra reward.

Run from the repository root:  python3 tools/haluna_quests/sidequests.py   (then quests.py)
"""
import json
import os
import re
import sys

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
    "Korallenriff": ("CORAL REEF", "KORALLENRIFF"), "Quellgrotte": ("SPRING GROTTO", "QUELLGROTTE"),
    "Tiefentempel": ("SUNKEN TEMPLE", "VERSUNKENER TEMPEL"), "Wolkeninseln": ("ISLES IN THE SKY", "WOLKENINSELN"),
}


def Q(key, kind, giver, reward, title, goal, ask, thanks, **kw):
    """giver: (map, person); title / goal / ask / thanks / after: (English, German)"""
    return dict(key=key, kind=kind, giver=giver, reward=reward, title=title, goal=goal, ask=ask, thanks=thanks,
                town=giver[0].split("_")[0], **kw)


# A quest shows up in the log once the town has been visited (or with the flags in unlock). Order = order in the log.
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
    Q("TREMORS", "parcel", ("Aschental_House2", "Npc1"), ("RARE_CANDY", 5),
      ("Tremor readings", "Die Messdaten"),
      ("Take the readings from ASHVALE to the shipyard in STARHAVEN.",
       "Bring die Messdaten aus ASCHENTAL in die Hafenhalle von STERNHAFEN."),
      ("I measure the volcano's tremors. My colleague in the harbor hall of STARHAVEN needs the readings for the new ship."
       "\\pWould you take them along?",
       "Ich messe die Beben des Vulkans. Mein Kollege in der Hafenhalle von STERNHAFEN braucht die Daten für das neue Schiff."
       "\\pNimmst du sie mit?"),
      ("That spy won't be back! Now we know how strong the mast has to be.\\pYou've earned a proper reward!",
       "Der Spion kommt nicht wieder! Jetzt wissen wir, wie stark der Mast sein muss."
       "\\pDu hast dir eine ordentliche Belohnung verdient!"),
      to=("Sternhafen_Hafenhalle", "Npc1"), parcel=("the readings", "die Messdaten"),
      extra=("EXPERT_BELT", 1),
      fight=dict(trainer="TRAINER_RACHEL", party=("PIET", "Sailor", "Sailor", "Male", "Male",
                                                    [("Krookodile", 48), ("Grimmsnarl", 49), ("Toxapex", 50, "Sitrus Berry")]), iv=20,
                 text=("The readings from ASHVALE? At last!\\pPIET: Not so fast! My shipyard needs those!\\pA sailor blocks your way. Will you fight him now?",
                       "Die Messdaten aus ASCHENTAL? Endlich!\\pPIET: Nicht so schnell! Die braucht meine Werft!\\pEin Seemann versperrt dir den Weg. Willst du jetzt gegen ihn kämpfen?"),
                 lose=("Man overboard…", "Mann über Bord…"))),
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
      species="SQUAWKABILLY", at=("ROUTE_5", "Route5", 10, 11), name=("Squawkabilly", "Krawalloro"),
      extra=("RARE_CANDY", 2),
      fight=dict(wild="NOIVERN", level=32,
                 text=("But a wild Noivern is screeching at it! They're having a shouting match!\\pThe Noivern turns on you!",
                       "Aber ein wildes UHaFnir kreischt es an! Die beiden brüllen um die Wette!\\pDas UHaFnir geht auf dich los!"))),
    Q("ROPE", "parcel", ("Fallhoehe_House2", "Npc1"), ("MIRACLE_SEED", 1),
      ("A rope for my brother", "Ein Seil für den Bruder"),
      ("Take the rope from FALLTOP to the brother in VINEVILLE.",
       "Bring das Seil aus FALLHÖHE zum Bruder in LIANENDORF."),
      ("My brother climbs the vines in VINEVILLE every day. Without a rope! I'm so worried!\\pWill you take him this one?",
       "Mein Bruder klettert in LIANENDORF jeden Tag an den Lianen. Ohne Seil! Ich mache mir solche Sorgen!"
       "\\pBringst du ihm dieses hier?"),
      ("You drove it off! It had already stolen my old rope. My sister was right to worry…"
       "\\pI found this seed way up high. It's yours!",
       "Du hast es verjagt! Mein altes Seil hatte es schon geklaut. Meine Schwester macht sich wohl zu Recht Sorgen…"
       "\\pDiesen Samen habe ich ganz weit oben gefunden. Er gehört dir!"),
      to=("Lianendorf_House2", "Npc1"), parcel=("the rope", "das Seil"),
      extra=("RARE_CANDY", 2),
      fight=dict(wild="SQUAWKABILLY", level=37, bonus=1,
                 text=("A rope from my sister? Just in time! That cheeky Squawkabilly… Watch out, it wants this one, too!",
                       "Ein Seil von meiner Schwester? Wie gerufen! Dieses freche Krawalloro… Pass auf, es will auch dieses klauen!"))),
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
      species="MUDBRAY", at=("ROUTE_7", "Route7", 24, 18), name=("Mudbray", "Pampuli"),
      extra=("PP_UP", 2),
      fight=dict(wild="KROOKODILE", level=42, bonus=1,
                 text=("It doesn't dare to move. A wild Krookodile is lurking in the sand!\\pIt jumps out at you!",
                       "Es traut sich nicht vom Fleck. Im Sand lauert ein wildes Rabigator!\\pEs springt auf dich zu!"))),
    Q("VAROOM", "show", ("Duenenposten_House2", "Npc1"), ("METAL_COAT", 1),
      ("Faster than any car", "Schneller als jedes Auto"),
      ("Show the girl in DUNE POST a VAROOM.", "Zeig dem Mädchen in DÜNENPOSTEN ein KNATTOX."),
      ("I saw a Varoom in the dunes. It was faster than any car! Nobody believes me!"
       "\\pThere are some in the EMBER CRATER. Bring me one as proof!",
       "Ich habe in den Dünen ein Knattox gesehen. Es war schneller als jedes Auto! Keiner glaubt mir!"
       "\\pIm GLUTKRATER gibt es welche. Bring mir eins als Beweis!"),
      ("Vroom, vroom! I knew it! Now they have to believe me!\\pThis part fell off. It doesn't seem to need it!",
       "Brumm, brumm! Ich wusste es! Jetzt müssen mir alle glauben!\\pDas Teil hier ist abgefallen. Es braucht das wohl nicht!"),
      species="VAROOM",
      extra=("NUGGET", 1),
      fight=dict(trainer="TRAINER_DEVAN", party=("MILA", "Lass", "Lass", "Female", "Girl", [("Rapidash", 42), ("Boltund", 43)]), iv=15,
                 text=("A Varoom! But is it really that fast? I have the fastest Pokémon in DUNE POST!\\pReady for a battle?",
                       "Ein Knattox! Aber ist es wirklich so schnell? Ich habe die schnellsten Pokémon in DÜNENPOSTEN!\\pBereit für einen Kampf?"),
                 lose=("You left me in the dust!", "Du hast mich abgehängt!"))),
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
      species="MINIOR",
      extra=("COMET_SHARD", 1),
      fight=dict(trainer="TRAINER_MELINA", party=("STELLA", "Psychic", "Psychic F", "Female", "Female",
                                                    [("Lunatone", 48), ("Solrock", 48), ("Clefable", 50, "Sitrus Berry")]), iv=20,
                 text=("A Minior! Only members of the Star Club may enter it in our book. And for that you have to beat me!\\pAre you ready?",
                       "Ein Meteno! Aber nur Mitglieder dürfen es in unser Sternenbuch eintragen. Dafür musst du mich besiegen!\\pBist du bereit?"),
                 lose=("You shine brighter than me!", "Du strahlst heller als ich!"))),
    Q("BALLS", "bring", ("Sternhafen_House2", "Npc1"), ("SCOPE_LENS", 1),
      ("The one that got away", "Der Fang, der entkam"),
      ("Bring three DIVE BALLS to the fisherman in STARHAVEN.",
       "Bring dem Angler in STERNHAFEN drei TAUCHBÄLLE."),
      ("There's a huge Frillish in the harbor. It has already swallowed all my Poké Balls!"
       "\\pWith three Dive Balls I'd get it. Can you help me out?",
       "Im Hafen schwimmt ein riesiges Quabbel. Es hat schon alle meine Pokébälle verschluckt!"
       "\\pMit drei Tauchbällen würde ich es kriegen. Hilfst du mir aus?"),
      ("What a monster! And you stood up to it! I'd have jumped into the harbor!"
       "\\pYou have my lens. I'll stick to small fish!",
       "Was für ein Brocken! Und du hast ihm die Stirn geboten! Ich wäre ins Hafenbecken gesprungen!"
       "\\pNimm du meine Linse. Ich bleibe bei kleinen Fischen!"),
      item=("DIVE_BALL", 3),
      extra=("LIFE_ORB", 1),
      fight=dict(wild="JELLICENT", level=50, bonus=3, boost="0, 1, 0, 1, 1", item="LEFTOVERS",
                 text=("Off to the pier… One, two, three… and gone. It swallowed those, too!"
                       "\\pWait… the water is bubbling! That's no Frillish anymore. It's a giant JELLICENT!",
                       "Ab zum Steg… Eins, zwei, drei… und weg. Die hat es auch verschluckt!"
                       "\\pMoment… das Wasser brodelt! Das ist kein Quabbel mehr. Das ist ein riesiges APOQUALLYP!"))),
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
             "Mein Corasonn besucht jeden Morgen das Riff. Und jeden Abend kommt es nach Hause!"),
      extra=("BOTTLE_CAP", 1),
      fight=dict(wild="TOXAPEX", level=52, bonus=3, boost="1, 0, 0, 0, 1", item="BLACK_SLUDGE",
                 text=("It's hiding behind a rock. A huge Toxapex is hunting it!\\pIt raises its spikes and attacks!",
                       "Es versteckt sich hinter einem Felsen. Ein riesiges Aggrostella macht Jagd auf es!\\pEs stellt die Stacheln auf und greift an!"))),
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
      species="LILLIGANT_HISUI",
      extra=("ABILITY_PATCH", 1),
      fight=dict(trainer="TRAINER_MAKAYLA", party=("TAMIKA", "Beauty", "Beauty", "Female", "Female",
                                                     [("Oricorio", 55), ("Ludicolo", 55), ("Lilligant", 56), ("Tsareena", 57, "Sitrus Berry")]), iv=25,
                 text=("A Hisuian Lilligant! A dance is like a battle: you only learn it by doing it!\\pMay I have this dance?",
                       "Ein Hisui-Dressella! Ein Tanz ist wie ein Kampf: Man lernt ihn nur, wenn man ihn wagt!\\pDarf ich bitten?"),
                 lose=("What a finale!", "Was für ein Finale!"))),
    Q("KINGDRA", "show", ("Sternenatoll_House1", "Npc1"), ("BOTTLE_CAP", 2),
      ("Grandfather's dragon", "Großvaters Drache"),
      ("Show the old man on STAR ATOLL a KINGDRA.", "Zeig dem alten Mann auf dem STERNENATOLL ein SEEDRAKING."),
      ("My grandfather saw the guardians with his own eyes. And a dragon that slept in the whirlpool of the atoll!"
       "\\pI think it was a Kingdra. I'd love to see one!",
       "Mein Großvater hat die Wächter mit eigenen Augen gesehen. Und einen Drachen, der im Strudel des Atolls schlief!"
       "\\pIch glaube, es war ein Seedraking. Ich würde so gern mal eins sehen!"),
      ("That's exactly how he described it! So the story was true!\\pHe left these to me. Now they're yours!",
       "Genau so hat er es beschrieben! Dann ist die Geschichte also wahr!\\pDie hier sind von ihm. Jetzt gehören sie dir!"),
      species="KINGDRA",
      extra=("GOLD_BOTTLE_CAP", 1),
      fight=dict(trainer="TRAINER_CALLIE", party=("KAIRO", "Expert", "Expert M", "Male", "Male",
                                                    [("Dragalge", 60), ("Druddigon", 60), ("Altaria", 61), ("Dragonite", 62),
                                                     ("Kingdra", 63, "Sitrus Berry")]), iv=31, ai="Smart Trainer", items=["Full Restore"],
                 text=("A Kingdra! My old heart is racing! I was once the dragon master of these islands, like my grandfather."
                       "\\pOne last battle, with everything we have. Are you ready?",
                       "Ein Seedraking! Mein altes Herz klopft! Ich war einst der Drachenmeister dieser Inseln, wie mein Großvater."
                       "\\pEin letzter Kampf, mit allem, was wir haben. Bist du bereit?"),
                 lose=("The dragons have found their new master!", "Die Drachen haben ihren neuen Meister gefunden!"))),
    # ------------------------------------------------ the deep, the falls and the sky (post-game)
    Q("NIGHTLIGHT", "show", ("Korallenriff", "Fisherman"), ("DEEP_SEA_SCALE", 1),
      ("Light in the deep", "Licht in der Tiefe"),
      ("Show the angler at the CORAL REEF a CHINCHOU.", "Zeig dem Angler am KORALLENRIFF ein LAMPI."),
      ("At night I see two little lights down in the dark water. My grandson says it's a Chinchou!"
       "\\pYou can dive, can't you? Please show me one!",
       "Nachts sehe ich zwei kleine Lichter unten im dunklen Wasser. Mein Enkel sagt, das ist ein Lampi!"
       "\\pDu kannst doch tauchen, oder? Zeig mir bitte mal eins!"),
      ("There they are, my two lights! So it was winking at me all this time!\\pThis was in my net. A diver like you can use it!",
       "Da sind sie ja, meine zwei Lichter! Es hat mir also die ganze Zeit zugezwinkert!\\pDas hing in meinem Netz. Du kannst es bestimmt brauchen!"),
      species="CHINCHOU", unlock=["FLAG_RECEIVED_HM_DIVE"],
      after=("Good night, little lights. I wave to them every evening now.", "Gute Nacht, kleine Lichter. Jetzt winke ich ihnen jeden Abend zu.")),
    Q("HORSEA", "lost", ("Sternhafen", "Kid"), ("DRAGON_SCALE", 1),
      ("The runaway seahorse", "Das ausgebüxte Seepferdchen"),
      ("Find the HORSEA from STARHAVEN on the seabed of ROUTE 8!",
       "Finde das SEEPER aus STERNHAFEN am Meeresgrund von ROUTE 8!"),
      ("My Horsea jumped out of the bucket and dived down on ROUTE 8!\\pI can't dive yet. Can you look for it on the seabed?",
       "Mein Seeper ist aus dem Eimer gehüpft und auf ROUTE 8 abgetaucht!\\pIch kann noch nicht tauchen. Suchst du es am Meeresgrund?"),
      ("It's back in its bucket! And it's grown so big!\\pIt brought a shiny scale along. That's for you!",
       "Es ist wieder in seinem Eimer! Und es ist so groß geworden!\\pEs hat eine glänzende Schuppe mitgebracht. Die ist für dich!"),
      species="HORSEA", at=("UNTERWASSER_ROUTE_8", "Unterwasser_Route8", 44, 9), name=("Horsea", "Seeper"),
      unlock=["FLAG_RECEIVED_HM_DIVE"], extra=("BIG_PEARL", 2),
      after=("I bought a bigger bucket. With a lid!", "Ich habe einen größeren Eimer gekauft. Mit Deckel!"),
      fight=dict(wild="SHARPEDO", level=52, bonus=2,
                 text=("A Sharpedo is circling the little Horsea!\\pIt turns around and charges at you!",
                       "Ein Tohaido kreist um das kleine Seeper!\\pEs dreht um und schießt auf dich zu!"))),
    Q("BAIT", "parcel", ("Fallhoehe", "Fisherman"), ("MYSTIC_WATER", 1),
      ("Bait for the brother", "Köder für den Bruder"),
      ("Take the bait up the waterfall to the brother in the SPRING GROTTO.",
       "Bring den Köder den Wasserfall hinauf zum Bruder in der QUELLGROTTE."),
      ("My brother camps in the SPRING GROTTO, on top of the waterfall. And I still have his bait!"
       "\\pI can't climb falls. Would you take it up to him?",
       "Mein Bruder zeltet in der QUELLGROTTE, oben hinter dem Wasserfall. Und ich habe noch seinen Köder!"
       "\\pIch komme da nicht hoch. Bringst du ihn ihm?"),
      ("That was the biggest one I've ever seen! And you simply chased it off!\\pHere, you've earned this. Greetings to my brother!",
       "Das war das größte, das ich je gesehen habe! Und du hast es einfach verjagt!\\pHier, das hast du dir verdient. Grüß meinen Bruder!"),
      to=("Quellgrotte", "Hiker"), parcel=("the bait", "den Köder"), unlock=["FLAG_RECEIVED_HM_WATERFALL"],
      extra=("RARE_CANDY", 3),
      after=("My brother always takes the highest pool. He's crazy!", "Mein Bruder sucht sich immer den höchsten See aus. Verrückt!"),
      fight=dict(wild="GYARADOS", level=58, bonus=3, boost="1, 0, 0, 1, 0", item="SITRUS_BERRY",
                 text=("My bait! Wonderful! It smells so strong that…\\p…something huge is coming up! Watch out!",
                       "Mein Köder! Wunderbar! Der riecht so stark, dass…\\p…da kommt etwas Riesiges hoch! Pass auf!"))),
    Q("RELICS", "bring", ("Tiefentempel", "Scholar"), ("ABILITY_CAPSULE", 2),
      ("Eyes of pearl", "Augen aus Perlen"),
      ("Bring the scholar in the SUNKEN TEMPLE two BIG PEARLS.",
       "Bring dem Forscher im VERSUNKENEN TEMPEL zwei RIESENPERLEN."),
      ("These statues once had eyes of pearl. Thieves took them long ago."
       "\\pWith two Big Pearls the temple could see again. Will you help me?",
       "Diese Statuen hatten einst Augen aus Perlen. Diebe haben sie vor langer Zeit gestohlen."
       "\\pMit zwei Riesenperlen könnte der Tempel wieder sehen. Hilfst du mir?"),
      ("There! Look how they shine! It feels as if the whole temple were smiling.\\pTake these. I found them behind the altar.",
       "So! Schau, wie sie leuchten! Es ist, als würde der ganze Tempel lächeln.\\pNimm die hier. Sie lagen hinter dem Altar."),
      item=("BIG_PEARL", 2), unlock=["FLAG_HALUNA_TIDE_TABLET_1", "FLAG_HALUNA_TIDE_TABLET_2", "FLAG_HALUNA_TIDE_TABLET_3"]),
    Q("TOGETIC", "lost", ("Wolkeninseln", "Elder"), ("SHINY_STONE", 1),
      ("Lost above the clouds", "Verflogen über den Wolken"),
      ("Find the old woman's TOGETIC on the SKY THRONE!", "Finde das TOGETIC der alten Frau auf dem HIMMELSTHRON!"),
      ("My Togetic follows every happy person. Yesterday it flew through the whirl behind AERIA and didn't come back."
       "\\pPlease look for it on the throne!",
       "Mein Togetic fliegt jedem fröhlichen Menschen nach. Gestern ist es durch den Wirbel hinter AERIA geflogen und nicht zurückgekommen."
       "\\pBitte such es auf dem Thron!"),
      ("There you are, you little rascal! It says that you're a very happy person.\\pPlease accept this stone!",
       "Da bist du ja, du kleiner Schlingel! Es sagt, du bist ein sehr fröhlicher Mensch.\\pBitte nimm diesen Stein!"),
      species="TOGETIC", at=("HIMMELSTHRON", "Himmelsthron", 8, 14), name=("Togetic", "Togetic"),
      unlock=["FLAG_HALUNA_RIDE_RAYQUAZA"], extra=("BOTTLE_CAP", 2),
      after=("If you're happy, a Togetic is never far away!", "Wer fröhlich ist, hat immer ein Togetic in der Nähe!")),
    Q("SKYLETTER", "parcel", ("Wolkeninseln", "Girl"), ("LUCKY_EGG", 1),
      ("A letter from the sky", "Ein Brief vom Himmel"),
      ("Take the girl's letter down to the old woman in BLOOMGROVE.",
       "Bring den Brief des Mädchens hinunter zur alten Frau in BLÜTENHAIN."),
      ("My great-grandma lives down there, in BLOOMGROVE. She used to dance on the clouds!"
       "\\pI can't get down. Would you take her my letter?",
       "Meine Uroma wohnt da unten in BLÜTENHAIN. Früher hat sie auf den Wolken getanzt!"
       "\\pIch komme nicht hinunter. Bringst du ihr meinen Brief?"),
      ("I feel as light as a feather! Tell the little one I'll visit her. RAYQUAZA surely has room for two!"
       "\\pThis brought me luck all my life. Now it's yours!",
       "Ich fühle mich federleicht! Sag der Kleinen, ich komme sie besuchen. Auf RAYQUAZA ist sicher Platz für zwei!"
       "\\pDas hier hat mir mein Leben lang Glück gebracht. Jetzt gehört es dir!"),
      to=("Bluetenhain", "OldWoman"), parcel=("the letter", "den Brief"), unlock=["FLAG_HALUNA_RIDE_RAYQUAZA"],
      extra=("GOLD_BOTTLE_CAP", 1),
      after=("Great-grandma dances again! I can see her from up here!", "Uroma tanzt wieder! Ich kann sie von hier oben sehen!"),
      fight=dict(trainer="TRAINER_JULIE", party=("ELVIRA", "Expert", "Expert F", "Female", "Female",
                                                    [("Altaria", 76), ("Oricorio", 76), ("Togekiss", 77), ("Volcarona", 77),
                                                     ("Dragonite", 78, "Sitrus Berry")]), iv=31, ai="Smart Trainer", items=["Full Restore"],
                 text=("A letter from my little one! From the clouds! Oh, how my legs are itching now!"
                       "\\pI was once the best sky dancer. One dance, one battle?",
                       "Ein Brief von meiner Kleinen! Von den Wolken! Oh, wie es mir da in den Beinen kribbelt!"
                       "\\pIch war einst die beste Himmelstänzerin. Ein Tanz, ein Kampf?"),
                 lose=("My old bones are flying again!", "Meine alten Knochen fliegen wieder!"))),
]

# money on top of the reward, by the town that gives it; half as much again for quests with a battle
MONEY = {"Muschelbucht": 500, "Palmenhain": 800, "Aschental": 1200, "Thermalstadt": 1600, "Fallhoehe": 2000,
         "Lianendorf": 2500, "Duenenposten": 3000, "Sternhafen": 3500, "Perlendorf": 4000, "Bluetenhain": 5000,
         "Sternenatoll": 6000, "Korallenriff": 4000, "Quellgrotte": 5000, "Tiefentempel": 8000, "Wolkeninseln": 8000}


def money(q):
    base = MONEY[q["to"][0].split("_")[0] if q["kind"] == "parcel" else q["town"]]
    return base * 3 // 2 if "fight" in q else base


def give_money(n):
    """script part, also for the catch goals (tools/haluna_dexgoals/dexgoals.py)"""
    assert n < 0x4000, "buffernumberstring would read a variable"
    return f"\taddmoney {n}\n\tbuffernumberstring STR_VAR_1, {n}\n\tcall HalunaSide_Money\n"


COMMON = {
    "Money": ("{PLAYER} also received ¥{STR_VAR_1}!", "{PLAYER} bekommt außerdem ¥{STR_VAR_1}!"),
    "Full": ("Oh, your BAG is full! Come back when you have some room.",
             "Oh, dein BEUTEL ist voll! Komm wieder, wenn du Platz hast."),
    "FoeStays": ("It's still around… Come back when you're ready for it!",
                 "Es ist noch da… Komm wieder, wenn du bereit dafür bist!"),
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


def won_flag(q):
    """a wild battle on delivery is won (a lost Pokemon has its FOUND flag, trainers have their own)"""
    f = q.get("fight", {})
    return done_flag(q) + "_WON" if "wild" in f and q["kind"] != "lost" else None


def fight(q, name):
    """script part: the battle of the quest; goes on behind it only when it is won"""
    f = q.get("fight")
    if not f:
        return ""
    if "trainer" in f:
        return (f"\tgoto_if_defeated {f['trainer']}, {name}_Won\n"
                f"\tmsgbox {name}_Text_Fight, MSGBOX_YESNO\n\tgoto_if_eq VAR_RESULT, NO, HalunaSide_End\n"
                f"\ttrainerbattle_no_intro {f['trainer']}, {name}_Text_Lose\n{name}_Won:\n")
    won = won_flag(q)
    boost, item = f.get("boost"), f.get("item")
    return ((f"\tgoto_if_set {won}, {name}_Won\n" if won else "")
            + f"\tmsgbox {name}_Text_Fight, MSGBOX_DEFAULT\n\tclosemessage\n"
            f"\tplaymoncry SPECIES_{f['wild']}, CRY_MODE_ENCOUNTER\n\tdelay 40\n\twaitmoncry\n"
            + (f"\tsetflag FLAG_HALUNA_TOTEM_BATTLE\n\tsettotemboost B_POSITION_OPPONENT_LEFT, {boost}\n" if boost else "")
            + f"\tsetwildbattle SPECIES_{f['wild']}, {f['level']}" + (f", ITEM_{item}" if item else "") + "\n"
            f"\tsetvar VAR_0x8004, {f.get('bonus', 0)}\n\tspecial HalunaScaleWildBattle\n"
            "\tsetflag FLAG_SYS_CTRL_OBJ_DELETE\n\tdowildbattle\n\tclearflag FLAG_SYS_CTRL_OBJ_DELETE\n"
            + ("\tclearflag FLAG_HALUNA_TOTEM_BATTLE\n" if boost else "")
            + "\tspecialvar VAR_RESULT, GetBattleOutcome\n"
            "\tgoto_if_eq VAR_RESULT, B_OUTCOME_RAN, HalunaSide_FoeStays\n"
            "\tgoto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, HalunaSide_FoeStays\n"
            + (f"\tsetflag {won}\n{name}_Won:\n" if won else ""))


def write_trainers():
    sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_gyms"))
    import trainers as gym
    keep = dict(gym.TRAINERS)
    gym.TRAINERS.clear()
    for q in QUESTS:
        f = q.get("fight", {})
        if "trainer" in f:
            gym.TRAINERS[f["trainer"]] = gym.trainer(*f["party"], items=f.get("items"), ai=f.get("ai", "Basic Trainer"), iv=f["iv"])
    gym.main()
    gym.TRAINERS.clear()
    gym.TRAINERS.update(keep)


def flags():
    return [won_flag(q) for q in QUESTS if won_flag(q)] + [done_flag(q) for q in QUESTS] + [step_flag(q) for q in QUESTS if q["kind"] in ("lost", "parcel")]


def label(q):
    return "HalunaSide_" + q["key"].capitalize()


def lost_label(q):
    return "HalunaSide_Lost_" + q["key"].capitalize()


def small_talk(who):
    return f"Haluna{who[0]}_Text_{who[1]}"


def scripts():
    out = ["@ Generated by tools/haluna_quests/sidequests.py - do not edit by hand.\n\n"
           "HalunaSide_Full:\n\tmsgbox HalunaSide_Text_Full, MSGBOX_DEFAULT\n\trelease\n\tend\n\n"
           "HalunaSide_FoeStays:\n\tmsgbox HalunaSide_Text_FoeStays, MSGBOX_DEFAULT\n\trelease\n\tend\n\n"
           "@ the money is given already, STR_VAR_1 is the amount\n"
           "HalunaSide_Money::\n\tplayse SE_SHOP\n\tmsgbox HalunaSide_Text_Money, MSGBOX_DEFAULT\n\treturn\n\n"
           "HalunaSide_End:\n\trelease\n\tend\n\n"]
    texts = [(f"HalunaSide_Text_{k}", *v) for k, v in COMMON.items()]
    for q in QUESTS:
        name, done = label(q), done_flag(q)
        item, n = q["reward"]
        head = f"{name}::\n\tlock\n\tfaceplayer\n\tgoto_if_set {done}, {name}_Talk\n"
        ask = f"\tmsgbox {name}_Text_Ask, MSGBOX_DEFAULT\n"
        battle = fight(q, name)
        thanks = "" if q["kind"] == "lost" else battle
        for i, c in [q["reward"]] + ([q["extra"]] if "extra" in q else []):
            thanks += f"\tcheckitemspace ITEM_{i}, {c}\n\tgoto_if_eq VAR_RESULT, FALSE, HalunaSide_Full\n"
        thanks += (f"\tmsgbox {name}_Text_Thanks, MSGBOX_DEFAULT\n\tgiveitem ITEM_{item}, {n}\n"
                   "\tgoto_if_eq VAR_RESULT, FALSE, HalunaSide_Full\n")
        if "extra" in q:
            thanks += f"\tgiveitem ITEM_{q['extra'][0]}, {q['extra'][1]}\n"
        thanks += give_money(money(q))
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
                       + battle + "\tfadescreen FADE_TO_BLACK\n\tremoveobject VAR_LAST_TALKED\n"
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
        if battle:
            texts.append((f"{name}_Text_Fight", *q["fight"]["text"]))
            if "lose" in q["fight"]:
                texts.append((f"{name}_Text_Lose", *q["fight"]["lose"]))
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


def fight_row(q):
    """extra reward, trainer (or 0), first enemy species, its minimum level, bonus on the party's highest level, flag,
    money"""
    f, (xi, xn) = q.get("fight", {}), q.get("extra", ("NONE", 0))
    t, sp = f.get("trainer", 0), f.get("wild", "NONE")
    return f"ITEM_{xi}, {xn}, {t}, SPECIES_{sp}, {f.get('level', 0)}, {f.get('bonus', 0)}, {won_flag(q) or 0}, {money(q)}"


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
                    f"{step_flag(q) if q['kind'] in ('lost', 'parcel') else 0}, "
                    f"{fight_row(q)}}},")
    return "\n".join(rows + ["};", ""])


def apply():
    with open(os.path.join(ROOT, "include", "constants", "flags.h"), encoding="utf-8") as f:
        known = f.read()
    for flag in flags():
        assert flag + " " in known, "not in flags.h: " + flag
    write_trainers()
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
