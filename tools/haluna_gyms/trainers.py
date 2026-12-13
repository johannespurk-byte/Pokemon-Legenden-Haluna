#!/usr/bin/env python3
"""
Haluna island kings / queens (grand trials) and the trainers of the island trials.
Kings use the class Leader (shown as INSELKOENIG), queens the class Island Queen.

The Haluna gyms reuse the trainer ids of the Hoenn gyms (so the boss level
scaling rules and Common_EventScript_SetGymTrainers keep working) but get new
names, classes and parties. This script rewrites those blocks in
src/data/trainers.party. Re-running is safe.

Run from the repository root:  python3 tools/haluna_gyms/trainers.py
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PARTY = os.path.join(ROOT, "src", "data", "trainers.party")
sys.path.insert(0, os.path.join(ROOT, "tools", "haluna_mons"))
from species2 import THIRD  # noqa: E402  (second stage -> (level, third stage))


def evolved(species, level):
    """A Haluna second stage at or above its evolution level is shown as its third stage."""
    lv, third = THIRD.get(species, (None, None))
    return third if lv is not None and level >= lv else species


def trainer(name, cls, pic, gender, music, mons, items=None, ai="Basic Trainer", iv=20, ev=0):
    head = [f"Name: {name}", f"Class: {cls}", f"Pic: {pic}", f"Gender: {gender}", f"Music: {music}"]
    if items:
        head.append("Items: " + " / ".join(items))
    head += ["Double Battle: No", f"AI: {ai}", ""]
    body = []
    for species, level, *rest in mons:
        line = evolved(species, level) + (f" @ {rest[0]}" if rest else "")
        body += [line, f"Level: {level}"]
        if ev:
            body.append(f"EVs: {ev} HP / {ev} Atk / {ev} Def / {ev} SpA / {ev} SpD / {ev} Spe")
        body += [f"IVs: {iv} HP / {iv} Atk / {iv} Def / {iv} SpA / {iv} SpD / {iv} Spe", ""]
    return "\n".join(head + body)


# the type item of each island (1st to 8th), then what the other Pokemon of the king / queen hold
TYPE_ITEM = ["Mystic Water", "Soft Sand", "Charcoal", "Sharp Beak", "Miracle Seed", "Hard Stone", "Twisted Spoon", "Pixie Plate"]
EARLY = ["Oran Berry", "Oran Berry", "Quick Claw", "Oran Berry"]
MIDDLE = ["Muscle Band", "Lum Berry", "Wise Glasses", "Quick Claw"]
LATE = ["Focus Sash", "Life Orb", "Expert Belt", "Rocky Helmet"]


def king(n, name, cls, pic, gender, music, mons, items):
    """island king / queen of the n-th trial: smart AI, perfect IVs, every Pokemon holds an item, EVs grow
    with the island and from the 4th on there is a third potion. Levels: KING_SCALING in level_scaling_rules.h"""
    pool = [TYPE_ITEM[n - 1]] + (EARLY if n <= 2 else MIDDLE if n <= 5 else LATE)
    used = {m[2] for m in mons if len(m) > 2}
    pool = [i for i in pool if i not in used or i == "Oran Berry"]
    armed = [m if len(m) > 2 else (*m, pool.pop(0)) for m in mons]
    if n >= 4:
        items = items + items[-1:]
    return trainer(name, cls, pic, gender, music, armed, items=items, ai="Smart Trainer", iv=31, ev=8 * n)


def trial(n, *args):
    """trial trainer of the n-th island: Pokemon of the island's type (three, from the 3rd island on four),
    the last one holds a berry, IVs 14 + 2n;
    the battle picture is the trainer's own one (tools/haluna_characters/gym_crew.py)"""
    mons = args[5] + ([(FOURTH[args[0]], args[5][-1][1])] if n >= 3 else [])
    mons[-1] = (*mons[-1], "Oran Berry" if n <= 2 else "Sitrus Berry")
    return trainer(args[0], args[1], "Gym " + args[0].title(), *args[3:5], mons, ai="Basic Trainer", iv=14 + 2 * n)


FOURTH = {"FINN": "Magby", "LENA": "Ponyta", "KARL": "Numel", "PAUL": "Swellow", "TOBI": "Pelipper", "MIRA": "Swablu",
          "JONAS": "Leavanny", "ROSA": "Roselia", "LUKAS": "Gogoat", "ODA": "Graveler", "GRETA": "Lunatone", "EMIL": "Rhydon",
          "VIKTOR": "Hypno", "LUNA": "Gothorita", "IRIS": "Slowbro", "AMELIE": "Granbull", "BELLA": "Wigglytuff",
          "CLARA": "Grimmsnarl"}


# Arena 1 - Palmenhain, Wasser (Kapitaen MARLIN, Wellenreiter)
TRAINERS = {
    "TRAINER_ROXANNE_1": king(1, "KORALIA", "Island Queen", "Leader Roxanne", "Female", "Female", [("Muschli", 12), ("Finizen", 12), ("Dewpider", 13), ("Surfli", 12), ("Wimpod", 13, "Oran Berry"), ("Clauncher", 14, "Sitrus Berry")], items=["Potion", "Potion"]),
    "TRAINER_JOSH": trial(1, "JANNIK", "Sailor", "Sailor", "Male", "Male", [("Wingull", 10), ("Surfli", 10), ("Arrokuda", 11)]),
    "TRAINER_TOMMY": trial(1, "LOTTA", "Tuber F", "Tuber F", "Female", "Girl", [("Finizen", 10), ("Wishiwashi", 10), ("Muschli", 11)]),
    "TRAINER_MARC": trial(1, "BERND", "Fisherman", "Fisherman", "Male", "Hiker", [("Flunki", 10), ("Mareanie", 11), ("Bruxish", 12)]),
    # Arena 2 - Aschental, Boden (Kapitaen BALDUR, Aschenwanderer)
    "TRAINER_BRAWLY_1": king(2, "SANDRO", "Leader", "Leader Brawly", "Male", "Male", [("Sandile", 17), ("Hippopotas", 18), ("Sandoli", 18), ("Wurmi", 18), ("Gligar", 19, "Oran Berry"), ("Mudbray", 20, "Sitrus Berry")], items=["Super Potion", "Super Potion"]),
    "TRAINER_TAKAO": trial(2, "HUGO", "Hiker", "Hiker", "Male", "Hiker", [("Diglett", 16), ("Mudbray", 16), ("Sandoli", 17)]),
    "TRAINER_JOCELYN": trial(2, "ELLA", "Picnicker", "Picnicker", "Female", "Girl", [("Sandygast", 16), ("Staubi", 17), ("Hippopotas", 17)]),
    "TRAINER_LAURA": trial(2, "TIM", "Camper", "Camper", "Male", "Male", [("Barboach", 16), ("Wurmi", 16), ("Silicobra", 17)]),
    # Arena 3 - Thermalstadt, Feuer (Kapitaenin KIANA, Glutwaechter)
    "TRAINER_FLANNERY_1": king(3, "HELIOS", "Leader", "Leader Flannery", "Male", "Male", [("Salandit", 24), ("Litleo", 24), ("Charcadet", 25), ("Fackli", 24), ("Lavadi", 25, "Charcoal"), ("Turtonator", 26, "Sitrus Berry")], items=["Super Potion", "Super Potion"]),
    "TRAINER_COLE": trial(3, "FINN", "Kindler", "Kindler", "Male", "Hiker", [("Sizzlipede", 22), ("Lavadi", 22), ("Charcadet", 23)]),
    "TRAINER_GERALD": trial(3, "LENA", "Beauty", "Beauty", "Female", "Female", [("Litleo", 22), ("Fackli", 22), ("Salandit", 23)]),
    "TRAINER_AXLE": trial(3, "KARL", "Hiker", "Hiker", "Male", "Hiker", [("Growlithe", 22), ("Carkol", 23), ("Torkoal", 24)]),
    # Arena 4 - Fallhoehe, Flug (Kapitaen AURO, Windreiter)
    "TRAINER_WINONA_1": king(4, "FALKO", "Leader", "Leader Winona", "Male", "Male", [("Corvisquire", 30, "Sharp Beak"), ("Oricorio", 30), ("Hawlucha", 31), ("Brandor", 30), ("Donnerfalk", 31), ("Toucannon", 32, "Sitrus Berry")], items=["Hyper Potion", "Hyper Potion"]),
    "TRAINER_JARED": trial(4, "PAUL", "Bird Keeper", "Bird Keeper", "Male", "Cool", [("Gewitti", 28), ("Rufflet", 28), ("Trumbeak", 29)]),
    "TRAINER_FLINT": trial(4, "TOBI", "Camper", "Camper", "Male", "Male", [("Kueki", 28), ("Wingull", 28), ("Fletchinder", 29)]),
    "TRAINER_ASHLEY": trial(4, "MIRA", "Parasol Lady", "Parasol Lady", "Female", "Female", [("Surfli", 28), ("Masquerain", 29), ("Oricorio", 29)]),
    # Arena 5 - Lianendorf, Pflanze (Kapitaenin MAILE, Rankengaertner)
    "TRAINER_WATTSON_1": king(5, "FLORA", "Island Queen", "Leader Wattson", "Female", "Female", [("Shiinotic", 35), ("Banaffe", 36), ("Tropius", 36), ("Tikiwi", 36), ("Palmagon", 37, "Miracle Seed"), ("Tsareena", 38, "Sitrus Berry")], items=["Hyper Potion", "Hyper Potion"]),
    "TRAINER_SHAWN": trial(5, "JONAS", "Bug Maniac", "Bug Maniac", "Male", "Suspicious", [("Tikiwi", 33), ("Bramblin", 33), ("Fomantis", 34)]),
    "TRAINER_VIVIAN": trial(5, "ROSA", "Aroma Lady", "Aroma Lady", "Female", "Female", [("Banani", 33), ("Cottonee", 33), ("Steenee", 35)]),
    "TRAINER_BEN": trial(5, "LUKAS", "Pkmn Ranger", "Pokemon Ranger M", "Male", "Cool", [("Petilil", 33), ("Dolliv", 34), ("Kokolu", 35)]),
    # Arena 6 - Duenenposten, Gestein (Kapitaen KOA, Felshueter)
    "TRAINER_NORMAN_1": king(6, "ROCCO", "Leader", "Leader Norman", "Male", "Male", [("Carbink", 41), ("Garganacl", 42, "Leftovers"), ("Glimmora", 42), ("Kristoll", 42), ("Duenkrab", 43), ("Lycanroc", 44, "Sitrus Berry")], items=["Hyper Potion", "Hyper Potion"]),
    "TRAINER_RANDALL": trial(6, "ODA", "Hiker", "Hiker", "Male", "Hiker", [("Boldore", 39), ("Naclstack", 39), ("Kristoll", 40)]),
    "TRAINER_MARY": trial(6, "GRETA", "Picnicker", "Picnicker", "Female", "Girl", [("Rockruff", 39), ("Crustle", 39), ("Totemoa", 40)]),
    "TRAINER_PARKER": trial(6, "EMIL", "Ruin Maniac", "Ruin Maniac", "Male", "Hiker", [("Barbaracle", 39), ("Duenkrab", 40), ("Carracosta", 40)]),
    # Arena 7 - Sternhafen, Psycho (Kapitaenin NOA, Sterndeuter)
    "TRAINER_TATE_AND_LIZA_1": king(7, "SELENE", "Island Queen", "Leader Tate And Liza", "Female", "Female", [("Oranguru", 47), ("Honustar", 47), ("Hatterene", 48), ("Nautilor", 47), ("Alakazam", 48, "Twisted Spoon"), ("Espathra", 50, "Sitrus Berry")], items=["Hyper Potion", "Full Restore"]),
    "TRAINER_PRESTON": trial(7, "VIKTOR", "Psychic", "Psychic M", "Male", "Intense", [("Kadabra", 45), ("Metang", 45), ("Honustar", 46)]),
    "TRAINER_MAURA": trial(7, "LUNA", "Psychic", "Psychic F", "Female", "Intense", [("Musharna", 45), ("Nautilor", 45), ("Indeedee", 46)]),
    "TRAINER_SAMANTHA": trial(7, "IRIS", "Hex Maniac", "Hex Maniac", "Female", "Suspicious", [("Munna", 45), ("Eisqualle", 45), ("Rabsca", 46)]),
    # Arena 8 - Perlendorf, Fee (Kapitaenin LANI, Perlentaucher)
    "TRAINER_JUAN_1": king(8, "PERLA", "Island Queen", "Leader Juan", "Female", "Female", [("Tinkaton", 52), ("Hulala", 53), ("Florges", 53), ("Sirupfee", 52), ("Togekiss", 53, "Leftovers"), ("Sylveon", 55, "Sitrus Berry")], items=["Full Restore", "Full Restore"]),
    "TRAINER_ANDREA": trial(8, "AMELIE", "Beauty", "Beauty", "Female", "Female", [("Ribombee", 50), ("Aromatisse", 50), ("Sirupfee", 51)]),
    "TRAINER_CRISSY": trial(8, "BELLA", "Lass", "Lass", "Female", "Female", [("Comfey", 50), ("Hulala", 50), ("Clefable", 51)]),
    "TRAINER_BRIANNA": trial(8, "CLARA", "Parasol Lady", "Parasol Lady", "Female", "Female", [("Tinkatuff", 50), ("Whimsicott", 51), ("Korallon", 51)]),
    # Gipfelliga - Top Vier und Champ
    "TRAINER_SIDNEY": trainer("NOX", "Elite Four", "Elite Four Sidney", "Male", "Elite Four", [("Honchkrow", 61), ("Zoroark", 61), ("Skraitor", 61), ("Grimmsnarl", 62), ("Nachtaal", 62), ("Kingambit", 63, "Sitrus Berry")], items=["Full Restore", "Full Restore"], ai="Smart Trainer"),
    "TRAINER_PHOEBE": trainer("MARA", "Elite Four", "Elite Four Phoebe", "Female", "Elite Four", [("Gengar", 62), ("Staubspuk", 62), ("Moderpilz", 62), ("Totemoa", 63), ("Ceruledge", 63), ("Gholdengo", 64, "Sitrus Berry")], items=["Full Restore", "Full Restore"], ai="Smart Trainer"),
    "TRAINER_GLACIA": trainer("BOREA", "Elite Four", "Elite Four Glacia", "Female", "Elite Four", [("Weavile", 62), ("Eisqualle", 62), ("Kristoll", 62), ("Avalugg", 63), ("Cetitan", 63), ("Baxcalibur", 64, "Sitrus Berry")], items=["Full Restore", "Full Restore"], ai="Smart Trainer"),
    "TRAINER_DRAKE": trainer("DRACO", "Elite Four", "Elite Four Drake", "Male", "Elite Four", [("Drakfru", 63), ("Vulkadrak", 63), ("Duendrache", 63), ("Goodra", 64), ("Dragapult", 64), ("Kommo-o", 65, "Sitrus Berry")], items=["Full Restore", "Full Restore"], ai="Smart Trainer"),
    "TRAINER_WALLACE": trainer("AURELIA", "Champion", "Champion Wallace", "Female", "Female", [("Golisopod", 64), ("Korallon", 64), ("Banaffe", 65), ("Togekiss", 65), ("Garchomp", 65), ("Primarina", 66, "Sitrus Berry")], items=["Full Restore", "Full Restore", "Full Restore", "Full Restore"], ai="Smart Trainer"),
}


def main():
    with open(PARTY, encoding="utf-8") as f:
        text = f.read()
    for tid, block in TRAINERS.items():
        pat = re.compile(rf"(=== {tid} ===\n)(.*?)(?=\n=== |\Z)", re.S)
        m = pat.search(text)
        assert m, tid
        text = text[:m.start(2)] + block.rstrip("\n") + "\n" + text[m.end(2):]
    with open(PARTY, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"{len(TRAINERS)} trainers written")


if __name__ == "__main__":
    main()
