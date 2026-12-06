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


def trainer(name, cls, pic, gender, music, mons, items=None, ai="Basic Trainer"):
    head = [f"Name: {name}", f"Class: {cls}", f"Pic: {pic}", f"Gender: {gender}", f"Music: {music}"]
    if items:
        head.append("Items: " + " / ".join(items))
    head += ["Double Battle: No", f"AI: {ai}", ""]
    body = []
    for species, level, *rest in mons:
        line = evolved(species, level) + (f" @ {rest[0]}" if rest else "")
        body += [line, f"Level: {level}", "IVs: 20 HP / 20 Atk / 20 Def / 20 SpA / 20 SpD / 20 Spe", ""]
    return "\n".join(head + body)


# Arena 1 - Palmenhain, Wasser
TRAINERS = {
    "TRAINER_ROXANNE_1": trainer("KORALIA", "Island Queen", "Leader Roxanne", "Female", "Female", [("Muschli", 12), ("Finizen", 12), ("Dewpider", 13), ("Surfli", 12), ("Wimpod", 13), ("Clauncher", 14, "Sitrus Berry")], items=["Potion", "Potion"], ai="Smart Trainer"),
    "TRAINER_JOSH": trainer("JANNIK", "Sailor", "Sailor", "Male", "Male", [("Surfli", 10), ("Arrokuda", 11)], ai="Check Bad Move"),
    "TRAINER_TOMMY": trainer("LOTTA", "Tuber F", "Tuber F", "Female", "Girl", [("Wishiwashi", 11), ("Muschli", 11)], ai="Check Bad Move"),
    "TRAINER_MARC": trainer("BERND", "Fisherman", "Fisherman", "Male", "Hiker", [("Flunki", 10), ("Mareanie", 11), ("Bruxish", 12)], ai="Check Bad Move"),
    # Arena 2 - Aschental, Boden
    "TRAINER_BRAWLY_1": trainer("SANDRO", "Leader", "Leader Brawly", "Male", "Male", [("Sandile", 17), ("Hippopotas", 18), ("Sandoli", 18), ("Wurmi", 18), ("Gligar", 19), ("Mudbray", 20, "Sitrus Berry")], items=["Super Potion", "Super Potion"], ai="Smart Trainer"),
    "TRAINER_TAKAO": trainer("HUGO", "Hiker", "Hiker", "Male", "Hiker", [("Diglett", 16), ("Sandoli", 17)], ai="Check Bad Move"),
    "TRAINER_JOCELYN": trainer("ELLA", "Picnicker", "Picnicker", "Female", "Girl", [("Staubi", 17), ("Hippopotas", 17)], ai="Check Bad Move"),
    "TRAINER_LAURA": trainer("TIM", "Camper", "Camper", "Male", "Male", [("Wurmi", 16), ("Silicobra", 17)], ai="Check Bad Move"),
    # Arena 3 - Thermalstadt, Feuer
    "TRAINER_FLANNERY_1": trainer("HELIOS", "Leader", "Leader Flannery", "Male", "Male", [("Salandit", 24), ("Litleo", 24), ("Charcadet", 25), ("Fackli", 24), ("Lavadi", 25), ("Turtonator", 26, "Sitrus Berry")], items=["Super Potion", "Super Potion"], ai="Smart Trainer"),
    "TRAINER_COLE": trainer("FINN", "Kindler", "Kindler", "Male", "Hiker", [("Lavadi", 22), ("Rolycoly", 23)], ai="Check Bad Move"),
    "TRAINER_GERALD": trainer("LENA", "Beauty", "Beauty", "Female", "Female", [("Fackli", 22), ("Litleo", 23)], ai="Check Bad Move"),
    "TRAINER_AXLE": trainer("KARL", "Hiker", "Hiker", "Male", "Hiker", [
        ("Rolycoly", 22), ("Torkoal", 24),
    ], ai="Check Bad Move"),
    # Arena 4 - Fallhoehe, Flug
    "TRAINER_WINONA_1": trainer("FALKO", "Leader", "Leader Winona", "Male", "Male", [("Corvisquire", 30), ("Oricorio", 30), ("Hawlucha", 31), ("Brandor", 30), ("Donnerfalk", 31), ("Toucannon", 32, "Sitrus Berry")], items=["Hyper Potion", "Hyper Potion"], ai="Smart Trainer"),
    "TRAINER_JARED": trainer("PAUL", "Bird Keeper", "Bird Keeper", "Male", "Cool", [("Gewitti", 28), ("Rufflet", 29)], ai="Check Bad Move"),
    "TRAINER_FLINT": trainer("TOBI", "Camper", "Camper", "Male", "Male", [("Kueki", 28), ("Fletchinder", 29)], ai="Check Bad Move"),
    "TRAINER_ASHLEY": trainer("MIRA", "Parasol Lady", "Parasol Lady", "Female", "Female", [("Surfli", 28), ("Cutiefly", 28), ("Trumbeak", 29)], ai="Check Bad Move"),
    # Arena 5 - Lianendorf, Pflanze
    "TRAINER_WATTSON_1": trainer("FLORA", "Island Queen", "Leader Wattson", "Female", "Female", [("Shiinotic", 35), ("Banaffe", 36), ("Comfey", 36), ("Tikiwi", 36), ("Palmagon", 37), ("Tsareena", 38, "Sitrus Berry")], items=["Hyper Potion", "Hyper Potion"], ai="Smart Trainer"),
    "TRAINER_SHAWN": trainer("JONAS", "Bug Maniac", "Bug Maniac", "Male", "Suspicious", [("Tikiwi", 33), ("Fomantis", 34)], ai="Check Bad Move"),
    "TRAINER_VIVIAN": trainer("ROSA", "Aroma Lady", "Aroma Lady", "Female", "Female", [("Banani", 33), ("Cottonee", 33), ("Steenee", 35)], ai="Check Bad Move"),
    "TRAINER_BEN": trainer("LUKAS", "Pkmn Ranger", "Pokemon Ranger M", "Male", "Cool", [("Kokolu", 34), ("Bounsweet", 34)], ai="Check Bad Move"),
    # Arena 6 - Duenenposten, Gestein
    "TRAINER_NORMAN_1": trainer("ROCCO", "Leader", "Leader Norman", "Male", "Male", [("Carbink", 41), ("Garganacl", 42), ("Glimmora", 42), ("Kristoll", 42), ("Duenkrab", 43), ("Lycanroc", 44, "Sitrus Berry")], items=["Hyper Potion", "Hyper Potion"], ai="Smart Trainer"),
    "TRAINER_RANDALL": trainer("ODA", "Hiker", "Hiker", "Male", "Hiker", [("Boldore", 39), ("Kristoll", 40)], ai="Check Bad Move"),
    "TRAINER_MARY": trainer("GRETA", "Picnicker", "Picnicker", "Female", "Girl", [("Rockruff", 39), ("Totemoa", 40)], ai="Check Bad Move"),
    "TRAINER_PARKER": trainer("EMIL", "Ruin Maniac", "Ruin Maniac", "Male", "Hiker", [("Duenkrab", 39), ("Tirtouga", 40)], ai="Check Bad Move"),
    # Arena 7 - Sternhafen, Psycho
    "TRAINER_TATE_AND_LIZA_1": trainer("SELENE", "Island Queen", "Leader Tate And Liza", "Female", "Female", [("Oranguru", 47), ("Honustar", 47), ("Hatterene", 48), ("Nautilor", 47), ("Alakazam", 48), ("Espathra", 50, "Sitrus Berry")], items=["Hyper Potion", "Full Restore"], ai="Smart Trainer"),
    "TRAINER_PRESTON": trainer("VIKTOR", "Psychic", "Psychic M", "Male", "Intense", [("Kadabra", 45), ("Honustar", 46)], ai="Check Bad Move"),
    "TRAINER_MAURA": trainer("LUNA", "Psychic", "Psychic F", "Female", "Intense", [("Nautilor", 45), ("Indeedee", 46)], ai="Check Bad Move"),
    "TRAINER_SAMANTHA": trainer("IRIS", "Hex Maniac", "Hex Maniac", "Female", "Suspicious", [("Eisqualle", 45), ("Rabsca", 46), ("Munna", 45)], ai="Check Bad Move"),
    # Arena 8 - Perlendorf, Fee
    "TRAINER_JUAN_1": trainer("PERLA", "Island Queen", "Leader Juan", "Female", "Female", [("Tinkaton", 52), ("Hulala", 53), ("Florges", 53), ("Sirupfee", 52), ("Togekiss", 53), ("Sylveon", 55, "Sitrus Berry")], items=["Full Restore", "Full Restore"], ai="Smart Trainer"),
    "TRAINER_ANDREA": trainer("AMELIE", "Beauty", "Beauty", "Female", "Female", [("Aromatisse", 50), ("Sirupfee", 51)], ai="Check Bad Move"),
    "TRAINER_CRISSY": trainer("BELLA", "Lass", "Lass", "Female", "Female", [("Clefable", 51), ("Hulala", 50)], ai="Check Bad Move"),
    "TRAINER_BRIANNA": trainer("CLARA", "Parasol Lady", "Parasol Lady", "Female", "Female", [("Tinkatuff", 50), ("Whimsicott", 51), ("Korallon", 51)], ai="Check Bad Move"),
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
