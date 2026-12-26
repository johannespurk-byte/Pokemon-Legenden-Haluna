# Pokémon Legenden Haluna – Story

![Titelbildschirm](haluna_titel.png)

Die Story wird Kapitel für Kapitel eingebaut. Fortschritt steht in `VAR_HALUNA_STORY`.

## Teil 1: Die Geschichte

Vorgeschichte, Figuren, die Kapitel der Reise und die Inselwächter.

### Vorspann

Vor dem Titelbild stellt der Vorspann die Inseln, die Starter, Jonah, die Inselkönige, die Totem-Pokémon, Team Ebbe und die Wächter vor (`src/haluna_intro.c`).

![Der Vorspann](haluna_vorspann.png)

### Figuren

- **Professor Marino**: Pokémon-Forscher in Muschelbucht. Er gibt den Starter. Ein schlaksiger, entspannter Inseltyp mit länglichem Gesicht, Sonnenbrille auf der Nase, kurzen Dreads und Ziegenbärtchen. Unter dem offenen, kurzärmeligen Laborkittel trägt er ein Hemd in Rot, Gelb und Grün.
  - Im schattierten Gen-3-Stil (`tools/haluna_characters/marino.py`). Grundlage sind zwei schmale Figuren des Grundspiels (`marino_base/`), die Köpfe sind neu gezeichnet. Das gilt für das Overworld-Sprite und das Begrüßungsbild; Baukasten und `sprites.py` lassen ihn aus.

  ![Professor Marino](haluna_marino.png)
  - Sein Strandlabor ist ein Insellabor (`tools/haluna_ui/island_lab.py`, eigenes Tileset `haluna_lab`, Layout `LAYOUT_HALUNA_LAB`):
    - Holzdielen und ein Flechtteppich
    - ein Korallenriff-Aquarium statt der Bücherregale
    - Kisten mit Muscheln, Korallenglas und Kokosnüssen
    - ein Surfbrett in der Ecke, Tiki-Maske und Surfbrett an der Wand
    - Hibiskus-Töpfe

  ![Insellabor](haluna_lab.png)
- **Jonah**: freundlicher Rivale, Nachbarskind aus Muschelbucht.
  - Er nimmt das Alola-Pokémon mit Typvorteil gegen deinen Starter. Hast du Pflanze gewählt, nimmt er Flamiau, bei Feuer Robball, bei Wasser Bauz.
  - Er kämpft fünfmal mit dir, im Post-Game ein sechstes Mal im Urzeitwald. Gespeichert wird das in `VAR_HALUNA_STARTER`: 0 = Pflanze, 1 = Feuer, 2 = Wasser.
- **Nova**: Agentin der Risswache, die die Grenzen zwischen den Welten bewacht (Post-Game, Kapitel 10–12).
- **Silas**: Schatzjäger, gräbt seit Jahren die Ruinen des Archipels aus (Post-Game, Kapitel 16–18).
- **Die Inselwächter**: die drei legendären Pokémon von Haluna. Gezeitora hütet die Gezeiten, Selenara den Mond und Solkoa die Sonne. Nach dem Turnier erwachen sie, um den neuen König zu treffen (Post-Game, Kapitel 22).
- **Team Ebbe**: will das Meer zurückdrängen.
  - Ihr Ziel: Korallen und Salz abbauen und neues Land für eine Firmen-Insel gewinnen.
  - Erkennungszeichen: dunkles Petrol wie nasses Watt mit Bernstein wie trockener Sand bei Ebbe. Die Crew ist für die Arbeit im Watt angezogen:
    - **Rüpel:** bernsteinfarbener Südwester mit dem Team-Zeichen, petrolfarbene Wathose mit Hosenträgern, Gummistiefel. Er trägt eine Salzkiste, sie hat braunes Haar.
    - **Marina:** Taucherin mit langem türkisem Haar, Taucherbrille, Neoprenanzug und bernsteinfarbener Schwimmweste.
    - **Kapitän Grauwal:** alter Seebär mit Kapitänsmütze, grauem Vollbart, Ringelhemd und langem Mantel.
    - **Captain Brack:** sturmgrauer Anzug mit Blitz, bernsteinfarbenes Kopftuch, Augenklappe.
  - Kampfbilder und Laufbilder zeichnet `tools/haluna_characters/ebbe.py` im schattierten Gen-3-Stil. Die Körperhaltungen kommen von Figuren des Grundspiels (`ebbe_base/`), Köpfe, Hüte und Kleidung sind neu.

  ![Team Ebbe](haluna_ebbe.png)
  - Das Zeichen von Team Ebbe: ein Sichelmond, der das Meer wegzieht, mit zwei Wellen, die in ihm auslaufen. Zusammen ergeben sie ein „E“.
    - Zu sehen beim Übergang in jeden Kampf gegen Team Ebbe, groß hinter der Crew im Opening, auf Südwestern, Latzhose, Marinas Weste und Grauwals Mütze.
    - In den Lagern am Korallenriff, im Glutkrater, in den Dschungelruinen und in der Salzhöhle stehen Banner. Man kann sie ansprechen, und sie verschwinden mit der Crew.
    - Captain Brack trägt es nicht mehr, er hat den Blitz.
    - Gezeichnet von `tools/haluna_ui/ebbe_sign.py`.

  ![Das Zeichen von Team Ebbe](haluna_ebbe_zeichen.png)
  - Rüpel: „Ebbe-Rüpel“.
  - Admiralin: **Marina**.
  - Anführer: **Kapitän Grauwal**.
  - Abtrünniger: **Captain Brack**. Er will nach Grauwals Aufgabe nicht aufhören und ruft mit Splittern des Gezeitensteins Stürme herbei (Post-Game).

#### Könige, Königinnen, Top Vier und Champion

Alle 13 sind im schattierten Gen-3-Stil neu gezeichnet (`tools/haluna_characters/royals.py`). Die Posen stammen aus dem Grundspiel (`royals_base/`); Haare, Kronen und Kostüme sind eigene. Kampfbild und Overworld-Figur passen zusammen. Baukasten, `battle_pics.py` und `sprites.py` lassen sie aus.

| Figur | Typ | Aussehen |
|---|---|---|
| Koralia | Wasser | Lagunen-Pareo mit Seestern, lange korallenrote Haare, Muschelkrone |
| Sandro | Boden | Wüstenkönig mit Turban, Bart und sandfarbenem Hemd |
| Helios | Feuer | Flammenhaar, Jacke mit Feuersaum |
| Falko | Flug | Flügelumhang, weiße Haare im Wind, Stirnreif mit Feder |
| Flora | Pflanze | Blättergewand, Blütenkrone |
| Rocco | Gestein | Steinponcho mit Webband, großer Bart, rotes Kopftuch |
| Selene | Psycho | nachtblaue Haare voller Sterne, Monddiadem |
| Perla | Fee | Perlenkleid, Dutt, Muscheldiadem |
| Nox | Unlicht | Nachtmantel, schwarze Mähne mit weißer Strähne |
| Mara | Geist | blasses langes Haar, Geisterorchidee, Irrlichter |
| Borea | Eis | Pelzkapuze, Eisanzug, weißer Schal |
| Draco | Drache | Hörner am Stirnband, Goldtunika, Umhang |
| Aurelia | Champion | Sonnenkrone, Weiß und Gold, türkiser Umhang |

![Könige, Königinnen, Top Vier und Champion](haluna_royals.png)

#### Arenatrainer

Die 24 Trainer der Inselprüfungen haben eigene Bilder (`tools/haluna_characters/gym_crew.py`): Arenafarben, Arena-Motiv, Blumenkette und eine passende Overworld-Figur. Je Arena gibt es eine Palette. Dieselben Trainerklassen auf den Routen bleiben unverändert.

- Das Skript trägt auch die C-Tabellen und die Arenakarten ein. Nach `build_maps.py` muss es erneut laufen, weil `build_maps.py` die normalen Figuren einsetzt.

![Arenatrainer](haluna_gym_crew.png)

#### Inselfarben der Leute

Die normalen Leute in der Overworld (Wanderer, Schwimmer, Fischer, Camper, Lass usw.) tragen Inselfarben (`tools/haluna_characters/npc_colors.py`):

- Lagunen-Türkis statt Hellblau, Hibiskus-Koralle statt Rosa, Stroh und Sand statt Khaki.
- Mango statt Gelb, Hibiskusrot statt Rot, Palmengrün statt Grasgrün, Muschelweiß statt Lavendel, Plumeria-Pink statt Magenta.
- Die Haut ist leicht sonnengebräunt. Haare in Braun, Schwarz und Grau bleiben.
- Die Leute bekommen dafür vier eigene Paletten (`haluna_npc_1.pal` bis `haluna_npc_4.pal`). Steine, Felsbrocken, schneidbare Bäume, Puppen und alte Pokémon-Sprites teilen sich die Hoenn-Paletten und behalten ihre Farben.
- Das Skript baut die Paletten immer aus den unveränderten `npc_N.pal` und kann gefahrlos erneut laufen.

![Inselfarben der Leute: oben Hoenn, unten Haluna](haluna_npc_farben.png)

**Alle übrigen Figuren** sind ebenfalls im Gen-3-Stil neu gezeichnet:

- `tools/haluna_characters/townsfolk.py`: die acht Captains, Jonah, Nova (mit eigener Figur, vorher teilte sie sich Kianas), das Personal in Centern und Märkten, 41 Leute mit Strohhut, Blumenkranz, Kette oder Sonnenbrille und 28 Kampfbilder der normalen Trainer-Klassen.
- `tools/haluna_characters/player.py`: beide Spielfiguren. Das Outfit ist jetzt beim Laufen, Rennen, Radfahren, Surfen, Angeln, Gießen und bei Attacken im Feld gleich.

Reihenfolge der Generatoren: `paperdoll.py`, `npc_colors.py`, `island_people.py`, `trainer_colors.py`, `gym_crew.py`, `townsfolk.py`, `player.py`.

![Spielfiguren in allen Zuständen](haluna_spielfiguren.png)

Die Kampfbilder der 39 normalen Trainer-Klassen passen dazu (`tools/haluna_characters/trainer_colors.py`):

- Jede Kleidungsfarbe wird über ihren Farbton verschoben: Blau wird Türkis, Rosa wird Koralle, Khaki wird Sand, Gelb wird Mango, Rot wird Hibiskusrot, Grün wird Palmengrün, Lila wird Plumeria oder Orchidee.
- Die Helligkeit bleibt, damit die Schattierung stimmt. Die Haut wird leicht gebräunt. Grau, Schwarz, Weiß und dunkle Brauntöne bleiben.
- Die Originale liegen in `tools/haluna_characters/original_front_pics/`. Das Skript startet immer von dort und kann gefahrlos erneut laufen.
- Die Story-Figuren haben eigene Bilder und werden nicht verändert.

![Kampfbilder in Inselfarben](haluna_trainer_farben.png)

#### Neue Formen der Leute

`tools/haluna_characters/island_people.py` (nach `npc_colors.py` ausführen):

- **Aus dem Figuren-Baukasten neu gebaut:** Knirps, Göre, Mädchen, Camper, Picknickerin, Schönheit, Frau 2 und Mann 3. Sie haben neue Kopf-und-Outfit-Kombinationen im Stil der Story-Figuren und teilen sich drei Inselpaletten:
  - Lagune: türkis, Ozeanblau, Korallenkappe.
  - Dschungel: Mango, Palmengrün, Strohhut.
  - Hibiskus: Korallenrosa, Sand, Hibiskushut.
- **Mit Insel-Details:** Alle anderen behalten ihre Form, damit man sie erkennt (Rucksack, Angel, alte Leute). Sie bekommen eine Blumenkette (Lei), Hawaiihemd-Blüten auf dem Oberteil oder eine Blüte im Haar.
- **Kampfbilder:** Die 35 Trainer-Klassen mit Hals tragen eine Blumenkette in Weiß und einer Blütenfarbe des Bildes. Die Position steht von Hand in `LEIS` in `trainer_colors.py`. Die Baukasten-Kampfbilder gehören alle schon Story-Figuren, deshalb bekommen auch die jungen Trainer im Kampf Details statt neuer Bilder.
- Die Originale liegen in `original_people/` und `original_front_pics/`. Beide Skripte können gefahrlos erneut laufen.
- Test: `--pilot start` zeigt am Ende Leute in Sternhafen und an der Gipfelliga.

![Captains, Personal und Leute](haluna_island_people.png)

### Kapitel

| Nr. | Ort | Ereignis | Stand |
|---|---|---|---|
| 1 | Muschelbucht | Jonah wartet im Labor. Nach deiner Starterwahl gibt Professor Marino ihm den Starter derselben Region, der gegen deinen stark ist. Mit ihm kämpft Jonah sofort gegen dich (Test: `--pilot lab`). Eine Niederlage endet nicht im Bildschirm-aus. | gebaut |
| 2 | Korallenriff / Palmenhain | Drei Ebbe-Rüpel bohren am Riff, ihr Truppführer zieht sich nach dem Kampf zurück. Danach gibt der Matrose in Palmenhain VM Surfer (nutzbar ab Orden 1) und Jonah kämpft in Palmenhain (Kampf 2). | gebaut |
| 3 | Thermalstadt / Glutkrater | Ein Ebbe-Rüpel sperrt den Strand von Thermalstadt (kein Weg nach Route 4). Im Glutkrater warten zwei Rüpel und Admiralin Marina. Nach ihrem Sieg ist der Hafen frei, und Marina verrät den Gezeitenstein in den Dschungelruinen. | gebaut |
| 4 | Dschungelruinen / Lianendorf | Zwei Rüpel und ihr Truppführer graben in den Ruinen. Sie finden den Gezeitenstein und fliehen damit zum Versteck auf der Sichelinsel. Danach kämpft Jonah in Lianendorf (Kampf 3) und berichtet von Ebbe-Booten Richtung Westen. | gebaut |
| 5 | Salzhöhle (Versteck) / Sternhafen | Ebbe-Boote sperren die Slipanlage von Sternhafen (kein Weg nach Route 8). In der Salzhöhle warten zwei Rüpel und Marina vor dem Gang zur Kristallkammer. Dort warten ein Rüpel und Kapitän Grauwal. Nach seinem Sieg gibt Team Ebbe auf, der Hafen ist frei, und Jonah kämpft in Sternhafen (Kampf 4). | gebaut |
| 6 | Himmelspfad | Jonah hält dich auf dem Gipfelweg an und kämpft ein letztes Mal (Kampf 5). Danach geht es zur Gipfelliga. | gebaut |
| Post-Game | Sternenatoll / Wächterschrein | Grauwal und Marina entschuldigen sich am Sternenatoll. Grauwal schenkt einen Meisterball für die vier großen Wächter im Wächterschrein und erzählt von Captain Brack. | gebaut |
| 7 (Post-Game) | Sturmfels | „Die Sturmflut“: Nur als Champion sind dort zwei Rüpel aus Bracks Crew und Captain Brack (Kampf 1). Nach seiner Niederlage segelt er zur Mondgrotte. `VAR_HALUNA_FLOOD` 0 → 1. | gebaut |
| 8 (Post-Game) | Mondgrotte (Perlendorf) | Drei Rüpel laden die Splitter mit Mondlicht auf. Marina hilft: Sind alle drei besiegt, heilt sie dein Team und verrät, dass Brack am Glasstrand ein uraltes Meeres-Pokémon wecken will. 1 → 2. | gebaut |
| 9 (Post-Game) | Glasstrand | Zwei Rüpel und Captain Brack (Endkampf, Lv. 65–68). Danach fliegen die Splitter in die Lagune, Kyogre erwacht und Grauwal führt Brack ab. Grauwal schenkt den Blauen Edelstein, Kyogre (Lv. 70) wartet in der Lagune. 2 → 3. | gebaut |
| 10 (Post-Game) | Muschelbucht / Blütenhain | „Risse im Himmel“: Nach der Sturmflut wartet Jonah in Muschelbucht und erzählt vom Riss über Blütenhain. Dort testet dich Nova von der Risswache im Kampf, schenkt 5 Ultrabälle, und Anego (Lv. 70) schwebt über den Blumen. `VAR_HALUNA_RIFT` 0 → 1 → 2. | gebaut |
| 11 (Post-Game) | Urzeitwald | Jonah kämpft ein sechstes Mal (Lv. 67–70). Danach posiert Masskito (Lv. 70) auf der Lichtung. 2 → 3. | gebaut |
| 12 (Post-Game) | Sternenatoll | Novas Endkampf (Lv. 70–72). Sie schenkt ein Fähigkeitspflaster, danach landet Kopplosio (Lv. 70) an der Lagune. 3 → 4. | gebaut |
| 13 (Post-Game) | Glutkrater | „Himmel, Meer und Erde“: Nova erzählt, dass sich unter dem Glutkrater etwas regt. Dort wartet Inselkönig Helios zum Rückkampf (Lv. 70–72). Er schenkt die Rote Kugel, danach steigt Groudon (Lv. 70) aus dem Fels. `VAR_HALUNA_LEGEND` 0 → 1. | gebaut |
| 14 (Post-Game) | Himmelspfad | Draco aus den Top Vier prüft dich am Gipfelweg (Lv. 72–74). Danach steigt Rayquaza (Lv. 70) aus den Wolken herab. 1 → 2. | gebaut |
| 15 (Post-Game) | Perlenhalle (Perlendorf) | Finale: Championesse Aurelia fordert dich zu „Champion gegen Champion“ heraus (Lv. 75–77) und schenkt einen Goldkronkorken. Danach schickt sie dich zu Marina. 2 → 3. | gebaut |
| 16 (Post-Game) | Sternenatoll / Dünenposten | „Die Schatzkarte“: Marina gibt dir das erste Stück von Grauwals Schatzkarte zum KRISTALLHERZ. In Dünenposten gräbt Schatzjäger Silas, und du gewinnst im Kampf sein Stück (Lv. 72–74). `VAR_HALUNA_TREASURE` 0 → 1 → 2. | gebaut |
| 17 (Post-Game) | Lianendorf | Inselkönigin Flora hütet das letzte Kartenstück und gibt es erst nach einem Rückkampf her (Lv. 74–76). 2 → 3. | gebaut |
| 18 (Post-Game) | Kristallkammer der Salzhöhle | Silas hat sich schon zur Kristallwand durchgegraben. Nach dem letzten Kampf (Lv. 76–78) schenkt er dir das Diancit, und Diancie (Lv. 70) schwebt aus dem Kristall. 3 → 4. | gebaut |
| 19 (Post-Game) | Palmenhain | „Turnier der Inselkönige“: Nach der Schatzsuche lädt Silas dich ein. Koralia und Sandro kämpfen nacheinander gegen dich, ohne Heilpause (Lv. 76–78). Belohnung: 3 Sonderbonbons. `VAR_HALUNA_TOURNEY` 0 → 1. | gebaut |
| 20 (Post-Game) | Fallhöhe | Runde zwei: Falko und Rocco direkt hintereinander (Lv. 77–79). Belohnung: 3 Silberkronkorken. 1 → 2. | gebaut |
| 21 (Post-Game) | Perlendorf | Finale: Selene und Perla (Lv. 78–80). Wer alle sechs Könige besiegt, erhält die „Krone aller Inseln“: Schillerpin und Meisterball. Danach sieht Selene die drei Wächter in den Sternen. 2 → 3. | gebaut |
| 22 (Post-Game) | Korallenriff / Mondgrotte / Route 7 | „Die Inselwächter“: Nach dem Turnier sieht Selene drei Lichter in den Sternen. Die drei Wächter von Haluna warten, in beliebiger Reihenfolge: Gezeitora auf der Sandbank im Korallenriff, Selenara auf der Insel im Mondsee, Solkoa im versteckten Wüstental auf Route 7 (je Lv. 75). Abschluss der Post-Game-Story. `FLAG_HALUNA_MET_GEZEITORA` / `_SELENARA` / `_SOLKOA`. | gebaut |
| 23 (Post-Game) | Perlendorf | „Das Lied der Tiefe“: Nach dem Turnier steht Perla am Strand und hört ein Lied aus dem Meer. `VAR_HALUNA_DEPTH` 0 → 1. | gebaut |
| 24 (Post-Game) | Meeresgrund unter Korallenriff / Route 8 / Route 9 | Drei Gezeitentafeln, bewacht von Moruda (Lv. 76), Seedraking (77) und Milotic (78). Mit allen dreien öffnet sich das Tor unter Route 12. 1 → 2. | gebaut |
| 25 (Post-Game) | Versunkener Tempel | Taucherin Murena (Lv. 82–86, danach täglich wieder), dann erwacht Lugia (Lv. 80). 2 → 3. Perla gibt den Schatz der Perlentaucher. 3 → 4. | gebaut |
| 26 (Post-Game) | Wolkeninseln / Himmelsthron | Nur mit gefangenem Rayquaza über das Insel-Pad erreichbar. Aeria (Lv. 82–86, danach täglich wieder) hütet den Wirbel zum Thron, dort wartet Ho-Oh (Lv. 80). `VAR_HALUNA_SKY` 0 → 1. | gebaut |
| 27 (Post-Game) | Urzeitwald / Mondgrotte / Quellgrotte | Drei Quellsteine hinter drei Wasserfällen. Fließen alle, erscheint Suicune (Lv. 75) in der Quellgrotte. | gebaut |

#### Schauplätze nach dem Champion-Titel

![Die Sturmflut (Kapitel 7–9)](haluna_story_flood.png)

![Risse im Himmel (Kapitel 10–12)](haluna_story_rifts.png)

![Himmel, Meer und Erde (Kapitel 13–15)](haluna_story_legend.png)

![Die Schatzkarte (Kapitel 16–18)](haluna_story_treasure.png)

![Turnier der Inselkönige (Kapitel 19–21)](haluna_story_tourney.png)

### Legendäre Inselwächter

Haluna hat sieben eigene Legendäre (`tools/haluna_mons/mons5.py` und `mons6.py`, Daten in `species2.py`). Sie stehen am Ende des Haluna-Dex, sind geschlechtslos, haben 3 perfekte DVs und einen Basiswert von 600.

| Wächter | Typ | Fähigkeiten | Fundort |
|---|---|---|---|
| Gezeitora – Seeschlange mit dem Gezeitenstein auf der Stirn | Wasser/Drache | Niesel, versteckt Wassertempo | Sandbank im Korallenriff |
| Selenara – Mondmotte mit Sichelflügeln, schwebt im Kampf | Fee/Geist | Nebelfeld, versteckt Tastfluch | Insel im Mondsee der Mondgrotte |
| Solkoa – Bronzewidder mit Sonnenscheibe | Feuer/Stahl | Dürre, versteckt Feuerfänger | Wüstental auf Route 7 |
| Tikivolt – Donnervogel mit Tiki-Maske auf der Brust, schwebt im Kampf | Elektro/Flug | Transistor, versteckt Blitzfänger | Wächterschrein, Norden |
| Traumoai – schwebender Steinkopf mit drittem Auge und Kristallkrone | Psycho/Gestein | Psycho-Erzeuger, versteckt Felskern | Wächterschrein, Westen |
| Urwaleon – Dschungellöwe mit Blättermähne und Hibiskus | Pflanze/Kampf | Gras-Erzeuger, versteckt Bedroher | Wächterschrein, Osten |
| Atollora – Riesenschildkröte mit einer Vulkaninsel auf dem Panzer | Wasser/Boden | Zähigkeit, versteckt Sturmsog | Wächterschrein, Südwesten |

- Gezeitora, Selenara und Solkoa: freigeschaltet nach dem Turnier der Inselkönige (Kapitel 22). Selene verrät dann die drei Orte.
- Wer flieht, kann es später erneut versuchen. Erst nach Fangen oder Besiegen verschwindet der Wächter.
- **Rufsteine:** Jeder Wächter ist beim Betreten der Karte unsichtbar. Erst am Rufstein auf seinem Platz erscheint er, wenn ein Pokémon seines Typs im Team ist (`HalunaParty_HasType` in `src/haluna_guardians.c`): Gezeitora braucht ein Wasser-, Selenara ein Fee- und Solkoa ein Feuer-Pokémon. Selenara kommt nur nachts, Solkoa nur am Tag (Tag und Nacht lassen sich im Bett des Pokémon-Centers wechseln).
- **Wächterschrein:** Tikivolt, Traumoai, Urwaleon und Atollora ersetzen dort die vier Kapus, die es jetzt in den Arena-Eiern gibt. Alle vier lernen Naturzorn; mit Kapium Z wird daraus die Z-Attacke. Wer in einem alten Spielstand schon die Kapus getroffen hat, kann die neuen Wächter trotzdem rufen.
- Die vier Wächter im Schrein haben ebenfalls Rufsteine: Tikivolt braucht ein Elektro-, Traumoai ein Psycho-, Urwaleon ein Pflanzen- und Atollora ein Wasser-Pokémon (`shrine_calls` in `build_maps.py`).
- Test: Der Post-Game-Pilot kämpft gegen alle drei, und der Durchspiel-Checker prüft die drei Begegnungen.

![Inselwächter](haluna_legendaere.png)

Die vier Wächter im Schrein (zwei Bilder, Rücken, schillernd):

![Wächter im Schrein](haluna_waechter_schrein.png)

Im Spiel (Testlauf `--pilot shrine`):

![Wächter im Spiel](haluna_waechter_spiel.png)

## Teil 2: Inselprüfungen und Arenen

Die acht Prüfungen, die Arenen der Inselkönige und der Kampfbaum.

### Prüfungsorte der Inseln

Die Inselprüfungen mit Captain, drei Prüfungs-Trainern, einer eigenen Aufgabe und Totem-Pokémon finden nicht mehr in den Arenen statt. Jede hat einen eigenen Ort auf der Insel (`tools/haluna_map/ritual_sites.py`, Karten `Haluna<Ort>_Ritual`). Zwei Tiki-Statuen markieren den Eingang.

| Prüfung | Ort | Eingang | Totem (Mindestlevel) |
|---|---|---|---|
| Palmenhain | Lagune der Wellen | Route 1, Westen | Kappalores (13) |
| Aschental | Aschenlichtung | Route 3, Süden | Lepumentas (19) |
| Thermalstadt | Lava-Altar | Glutkrater, Osten | Hundemon (25) |
| Fallhöhe | Windterrassen | Fallhöhe, Süden | Krarmor (31) |
| Lianendorf | Blütenlichtung | Route 5, Dschungel | Sarzenia (37) |
| Dünenposten | Steinkreis | Route 7, Süden | Brockoloss (43) |
| Sternhafen | Sternenhügel | Sternhafen, Westen | Morbitesse (49) |
| Perlendorf | Perlengrotte | Mondgrotte, Westen | Milotic (54) |

So läuft eine Prüfung ab:

1. Am Prüfungsort mit dem Captain sprechen und seine drei Trainer besiegen.
2. Die Aufgabe des Ortes lösen (siehe „Die acht Aufgaben“). Vorher bleiben die Tiki-Fackeln kalt.
3. Das Totem-Pokémon erscheint auf dem Mosaik. Nach dem Sieg ist die Inselprüfung bestanden.
4. In der Arena der Stadt wartet jetzt König oder Königin zur Großen Prüfung. Dafür gibt es das Siegel.

- Vor der bestandenen Inselprüfung kämpfen König und Königin nicht. Sie und eine Helferfigur am Arena-Eingang sagen, wo der Prüfungsort liegt.
- Die Level in der Tabelle sind Mindestwerte. Totems haben das Level des stärksten eigenen Pokémon plus Zuschlag (siehe „Schwierigkeit der Prüfungen“).
- Das Questlog hat je Insel zwei Aufgaben: „Prüfung“ und „Arena“. Rotoms Pfeil zeigt zum Eingang des Prüfungsorts.
- Die Bauteile (Platz, Mosaik, Totempfahl, Tor, Statuen, Fackeln, Trittsteine) zeichnet `tools/haluna_map/ritual_art.py` in acht Themen. Nach `tools/haluna_ui/island_huts.py` muss dieses Skript erneut laufen.
- Alte Spielstände: Eine bestandene Prüfung bleibt bestanden. Wer nur König oder Königin besiegt hatte, holt das Totem am Prüfungsort nach und bekommt das Siegel dann in der Arena.

![Die acht Prüfungsorte](haluna_pruefungsorte.png)

![Prüfungsorte im Spiel: Eingangstor und Totem](haluna_pruefungsorte_spiel.png)

#### Die acht Aufgaben

Jeder Prüfungsort stellt eine eigene Aufgabe. Vier sind Fackelrätsel, vier haben mit Fackeln nichts zu tun. Der Captain und der Totempfahl erklären die Regel.

| Prüfung | Aufgabe | So geht es |
|---|---|---|
| Palmenhain | Reihenfolge | Vier Fackeln in der Reihenfolge der Welle entzünden. Eine falsche Fackel löscht alle. |
| Aschental | Ascheregen | Fünf Fackeln auf der ganzen Lichtung. Ab der ersten Flamme bleiben 45 Schritte für die übrigen (leicht 60, schwer 42). Der kürzeste Weg braucht 29. |
| Thermalstadt | Feuerring | Fünf Fackeln im Ring. Jede schaltet auch ihre beiden Nachbarn um. Alle müssen brennen. |
| Fallhöhe | Böen | Sechs Fackeln. Jede neue Flamme löscht die Nachbarfackel in Windrichtung. Der Wind dreht jedes Mal: Osten, Süden, Westen, Norden. |
| Lianendorf | Sonnennektar | In drei von 16 Blumen steckt Nektar. Je näher, desto stärker der Duft. Nach 8 falschen Blumen wandert er weiter. |
| Dünenposten | Felsen | Drei Felsen auf drei Steinplatten schieben. |
| Sternhafen | Sternenpfad | Jeden Stern genau einmal betreten, bis das Sternbild leuchtet. Drei Sternbilder nacheinander. |
| Perlendorf | Perlenpaare | Acht Perlen zeigen vier Pokémon-Paare. Nach 6 Fehlern tauschen alle die Plätze. |

- Am Totempfahl lässt sich die Aufgabe jederzeit neu beginnen. Auch Verlassen des Ortes setzt sie zurück.
- Eine gelöste Aufgabe bleibt gelöst. Wer gegen das Totem verliert, trifft es beim nächsten Besuch gleich wieder an.
- In den Aufgaben 5 bis 8 entzünden sich die beiden Fackeln am Ende von selbst.
- Der Schwierigkeitsgrad ändert den Spielraum:

| Grenze | Leicht | Normal | Schwer |
|---|---|---|---|
| Aschental: Schritte | 50 | 38 | 35 |
| Lianendorf: falsche Blumen | 10 | 8 | 6 |
| Perlendorf: Fehler | 7 | 6 | 5 |

- Lösungen: Palmenhain vorn links, hinten rechts, vorn rechts, hinten links. Dünenposten braucht mindestens 18 Schübe. Thermalstadt ist immer mit drei Berührungen lösbar. Die Sternbilder beginnen auch unten rechts oder links, nicht nur oben.
- Technik: Orte, Texte und Grenzen stehen in `tools/haluna_map/rites.py`, die Regeln in `src/haluna_rites.c`, die Skripte in `data/scripts/haluna_rites.inc`. `VAR_HALUNA_RITES` merkt sich gelöste Aufgaben.

![Die acht Aufgaben im Spiel](haluna_aufgaben.png)

#### Geschenke der Könige und Königinnen

Nach dem Sieg gibt es zusätzlich zu Siegel, TM und Z-Kristall einen Mega-Stein und ein geheimnisvolles Ei.

- **Mega-Stein:** Er passt zu einem Pokémon im Team oder zu dessen Entwicklung und ist einer, den man noch nicht hat. Passt keiner, gibt es den Stein der Arena. Den Mega-Ring gibt weiterhin Falko in Fallhöhe, dort auch den Stein des Partners.
- **Ei:** Der Inhalt ist in jeder Arena ganz zufällig: zur Hälfte eines von 93 legendären (auch Titel-Legenden wie Mewtu, mysteriöse Pokémon und die vier Kapus), zur Hälfte eines von 20 Paradox-Pokémon. Was man schon hat, kommt nicht noch einmal. Nur die sieben eigenen Wächter von Haluna sind nicht dabei.
- **Schlüpfen:** nach rund 2.500 Schritten im Team, mit Flammkörper im Team nach etwa der Hälfte.
- **Level:** 10 unter dem stärksten Pokémon des Teams (höchstens 10 unter dem Levellimit, mindestens Level 5).
- Bei vollem Team kommt das Ei in die Box. Wer ein Siegel schon hat, spricht König oder Königin einfach noch einmal an.

| Arena | Stein, wenn keiner passt |
|---|---|
| Palmenhain | Tohaido |
| Aschental | Golgantes |
| Thermalstadt | Pyroleo |
| Fallhöhe | Garados |
| Lianendorf | Halupenjo |
| Dünenposten | Despotar |
| Sternhafen | Metagross |
| Perlendorf | Pixi |

Technik: `src/haluna_arena_gifts.c` und `data/scripts/haluna_arena_gifts.inc`.

#### Sternhafen aufgeräumt

Am Ostrand von Sternhafen waren Gebäude und Boote zerstückelt, weil dort schon das Tileset von Route 8 gilt. Hafenhalle, Arena, Marktzelte und Segelboote stehen jetzt weiter westlich. Im Osten liegt ein kleiner Strand, von dem man nach Route 8 surft.

#### Schwierigkeit der Prüfungen

| Insel | Totem | Zuschlag | Aura | Item des Totems | König/-in über dem Levellimit |
|---|---|---|---|---|---|
| 1 Palmenhain | Kappalores | – | VERT +1, SP. VERT +1 | Sinelbeere | – |
| 2 Aschental | Lepumentas | +1 | VERT +1 | Tsitrubeere | +1 |
| 3 Thermalstadt | Hundemon | +1 | SP. VERT +2 | Tsitrubeere | +1 |
| 4 Fallhöhe | Krarmor | +2 | ANGR +2 | Tsitrubeere | +2 |
| 5 Lianendorf | Sarzenia | +2 | ANGR +2, VERT +2 | Überreste | +2 |
| 6 Dünenposten | Brockoloss | +2 | VERT +2 | Schwächenschutz | +2 |
| 7 Sternhafen | Morbitesse | +3 | SP. ANGR +2, SP. VERT +2 | Überreste | +3 |
| 8 Perlendorf | Milotic | +3 | VERT, INIT, SP. ANGR je +1 | Leben-Orb | +3 |

- **Totems** (`src/haluna_totem.c`): vier ausgewählte Attacken, ein Item, perfekte IVs und KP-EVs, die mit jeder Insel wachsen. Sie wählen ihre Attacken wie ein Trainer statt zufällig.
- **Größe und Aura:** Im Kampf ist das Totem ein Viertel größer als normal und hat eine leuchtende, pulsierende Aura.
- **Helfer:** Nach der ersten Runde ruft das Totem einen Helfer. Es sind Pokémon aus Haluna, drei Level unter dem Totem: Surfli, Sandoli, Skraiti, Donnerfalk, Hulala, Duenkrab, Honustar, Rochvolt (in der Reihenfolge der Inseln). Deshalb ist der Kampf von Anfang an ein Doppelkampf. Wer nur ein kampffähiges Pokémon hat, kämpft ohne Helfer gegen das Totem.
- **Zweite Phase:** Hat das Totem am Ende einer Runde höchstens die halben KP, gerät es einmal in Rage. Statusprobleme und gesenkte Werte verschwinden. Auf Leicht steigt INIT, auf Normal dazu ANGR und SP. ANGR, auf Schwer auch VERT und SP. VERT. Die Aura lodert dann rot. Wer das Totem vorher in einem Zug besiegt, überspringt diese Phase.
- **Könige und Königinnen** (`tools/haluna_gyms/trainers.py`): Alle sechs Pokémon tragen ein Item, haben perfekte IVs und mit jeder Insel mehr EVs. Ab der vierten Insel haben sie drei statt zwei Heilitems.
- **Prüfungstrainer:** ab der dritten Insel vier statt drei Pokémon, höhere IVs, eine bessere KI und eine Beere beim letzten Pokémon.
- Test mit echten Leveln: `python3 tools/haluna_test/run_trial_test.py --scaling`
- Test der Totem-Kämpfe (Helfer, zweite Phase, Bilder): `python3 tools/haluna_test/run_trial_test.py --pilot totem`

![Totem-Kämpfe: Helfer gerufen und zweite Phase](haluna_totems.png)

### Arenen der Inselprüfungen

In den Arenen warten König oder Königin und eine Helferfigur. Jede der 8 Arenen hat einen eigenen Raum (`tools/haluna_ui/island_arenas.py`): eigenes Tileset `haluna_arena_<insel>` (eingefärbte Kopie der Metarost-Arena) und eigenes Layout `LAYOUT_HALUNA_ARENA_<INSEL>` (13×20).

| Arena | Thema | Grundriss | Motiv |
|---|---|---|---|
| Palmenhain | weißer Strandsand, türkise Lagunenbecken | Wellenbänder | Muschel |
| Aschental | schwarzer Vulkanstrand, Terrakotta | 2×2-Felsen | Aschesteine |
| Thermalstadt | Sonnenuntergang: Mango, Hibiskusrot, Basalt | Säulenreihen | Flamme |
| Fallhöhe | Tropenhimmel über weißem Sand | Wolkenblöcke | Feder |
| Lianendorf | Bambusboden, Palmengrün, Hibiskuspink | Heckengänge | Hibiskusblüte |
| Dünenposten | goldene Dünen, Terrakotta, Oasen-Türkis | Felsen in der Mitte | Kristall |
| Sternhafen | Tropennacht: Lagunen-Petrol, Gold, Violett | verstreute Blöcke | Stern |
| Perlendorf | rosa Muschelsand, Koralle, Perlmutt | Kammern | Perle |

Die Farben sind auf tropisch abgestimmt (`THEMES` in `island_arenas.py`): Der Boden ist überall Sand, Holz oder Bambus. Die Fugen im Boden haben eigene, sanfte Farben (Plätze 3 und 5 der Palette 6), damit die kräftigen Lagunen-, Korallen- und Palmenfarben nur auf Blöcken, Wänden und Deko liegen.

- Insel-Deko (Palette 10 der Arena-Tilesets, `DECOR` in `island_arenas.py`): geschnitzte Tiki-Statuen statt der Hoenn-Statuen (mit dem Arena-Motiv auf der Brust), zwei Tiki-Fackeln neben dem Podest, die in den Arena-Farben brennen, ein gewebter Teppich vom Eingang in den Blockfarben und das Motiv als Einlage auf der obersten Reihe der Blöcke.
- In Palmenhain, Lianendorf und Sternhafen sind die oberste und unterste Blockreihe jetzt zwei Felder hoch. 

#### Hindernisse in den Arenen

Vor dem Podest liegt in jeder Arena ein Hindernis (`PLANS` in `island_arenas.py`, Bodenfelder mit Emerald-Verhalten). Die Helferfigur am Eingang erklärt es.

| Arena | Hindernis | So geht es |
|---|---|---|
| Palmenhain | Strömungen | Die breite Strömung trägt zu den Wänden, erst von dort geht es nach oben. |
| Aschental | Aschestufen | Die Stufen kann man nur hinunterspringen. Je Reihe führt eine Stufe nach oben. |
| Thermalstadt | Lavarutschen | Rutschen tragen bis zur nächsten Wand. Nur zwei führen nach oben. |
| Fallhöhe | Windböen | Wirbelfelder drehen den Spieler weiter, bis er gegen eine Wand oder auf einen goldenen Ring stößt. |
| Lianendorf | Lianen und Wurzelstufen | Lianen ziehen mit, Wurzelstufen gehen nur in eine Richtung. |
| Dünenposten | Geröllhang | Man rutscht, bis ein Fels bremst. |
| Sternhafen | Psycho-Wirbel | Wirbel bis zur Wand oder zum goldenen Ring. |
| Perlendorf | Perlmutt-Eis und Feenwirbel | Über das Eis zum Ring, dann trägt ein Wirbel nach oben. |

- Beim Erzeugen prüft ein Löser in `island_arenas.py`, der die Engine nachspielt: Jede Figur und jede Fackel ist erreichbar, von überall kommt man zum Eingang zurück (keine Sackgasse), und ohne das Hindernis käme man nicht zum Podest.
- Der Durchspiel-Checker (`tools/haluna_test/progression.py`) kennt jetzt Strömungen, Rutschen, Eis, Wirbel und Stufen.

#### Fackeln in den Arenen

Die beiden Tiki-Fackeln neben dem Podest sind Deko: Sie brennen, sobald die Inselprüfung am Prüfungsort bestanden ist.

#### Teams der Prüfungen

`tools/haluna_gyms/trainers.py` schreibt die Teams in `src/data/trainers.party`.

- Jeder Prüfungs-Trainer hat jetzt drei Pokémon, alle vom Typ seiner Insel. Fehlgriffe sind ersetzt: Cutiefly in der Flug-Arena wurde Maskeregen, Comfey bei Flora wurde Tropius, die reinen Gesteins-Pokémon Klonkett in der Feuer-Arena wurden Fukano, Wagong und Thermopod.
- Die DVs steigen mit der Insel: Prüfungs-Trainer 13 (1. Insel) bis 20 (8. Insel), Könige und Königinnen 20 bis 31.
- Die Könige und Königinnen tragen ein zweites Item: Sinelbeere, Holzkohle, Hackattack, Wundersaat, Überreste oder Krummlöffel, je nach Typ.

- Feste Plätze: König/Königin (6,2), Helferfigur (4,18), Eingang (6,19)/(7,19).
- `build_maps.py` ruft `island_arenas.apply()` für jede Arena auf. Beim Erzeugen prüft das Skript, dass alle Figuren vom Eingang aus erreichbar sind.
- Die Layout-Nummern stehen im Spielstand. `build_maps.py` behält deshalb die Reihenfolge in `data/layouts/layouts.json` bei und hängt neue Layouts hinten an.
- Test: `python3 tools/haluna_test/run_trial_test.py` spielt alle acht Prüfungen durch: Arena zu früh, Weg zum Prüfungsort, Captain, Fackel zu früh, drei Trainer, die Aufgabe (mit einem absichtlichen Fehler), Totem, Rückweg, König oder Königin, Siegel.

![Arenen](haluna_arenen.png)

### Trainertexte und Teams

Nennt ein Trainer ein Pokémon, gehört es auch zu seinem Team. Das prüft `python3 tools/haluna_trainers/check_texts.py`.

### Tiefe, Wasserfälle und Himmel

Karten: `tools/haluna_map/depths_sky.py`, Story und Trainer: `tools/haluna_story/depths_sky_story.py`, Himmels-Tileset: `tools/haluna_map/sky_art.py`.

| Ort | Zugang | Was es dort gibt |
|---|---|---|
| Meeresgrund unter Korallenriff, Route 8, Route 9 und Route 12 | dunkles Wasser, A drücken (Relicanth); mit B wieder auftauchen | Seegras mit wilden Pokémon, je 2 Trainer, Items, drei Gezeitentafeln |
| Versunkener Tempel | Tor unter Route 12, wenn alle Tafeln gefunden sind | Murena, 2 Trainer, Lugia |
| Quellgrotte | Wasserfall in Fallhöhe (Garados) | 2 Trainer, Items, zweiter Wasserfall, Suicune |
| Wasserfälle im Urzeitwald und in der Mondgrotte | Garados | je ein Quellstein |
| Wolkeninseln und Himmelsthron | Rayquaza im Insel-Pad | 5 Trainer, Heilerin, wilde Pokémon Lv. 70–78, Aeria, Ho-Oh |

- **Rayquaza im Insel-Pad:** Rayquaza muss gefangen sein. Wird es nur besiegt, kommt es wieder. Ein Tipp auf die App (oder im SELECT-Menü) trägt dich draußen zu den Wolkeninseln, dort oben wieder hinunter zum Himmelspfad. Ältere Spielstände mit gefangenem Rayquaza bekommen die App von selbst.
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot depths`.

![Meeresgrund, Wasserfälle und Himmel](haluna_tiefe_himmel.png)

### Kampfbaum (Post-Game)

Ab dem Champion-Titel bringt dich eine Empfangsdame auf dem Gipfelliga-Plateau (rechts unten, neben dem Pokémon-Center) in den **Kampfbaum** (im Spiel: Battle Tree). Erzeugt von `tools/haluna_tree/tree.py`, Skripte in `data/scripts/haluna_tree.inc`.

- **Herausforderung:** Einzelkämpfe gegen zufällige Trainer, einer nach dem anderen. Nach jedem Sieg wird das Team geheilt, dann fragt das Spiel, ob du weiterkämpfst. Eine Niederlage beendet nur die Serie, ohne Ohnmacht (`B_FLAG_NO_WHITEOUT` = `FLAG_HALUNA_TREE_CHALLENGE`).
- **Gegner:** 18 Trainer in drei Stufen. Kampf 1–10: 3 Pokémon. Kampf 11–30: 4 Pokémon mit Items. Ab 31: 6 Pokémon. Die Level folgen deinem stärksten Pokémon, Stufe 2 mit +2, Stufe 3 mit +4.
- **Baumherrin Liana** (im Spiel: Tree Master): Bei Kampf 20 mit 4 Pokémon (+5 Level), bei Kampf 50, 100, 150 … mit 6 Pokémon (+8 Level).
- **Kampfpunkte (BP):** 1 BP pro Sieg in Kampf 1–10, 2 BP in Kampf 11–30, danach 3 BP. Liana gibt +10 bzw. +20 BP. Höchstens 9999 BP.
- **Tauschschalter:** Sonderbonbon 5, Silberkronkorken 20, Goldkronkorken 50, Fähigkeiten-Kapsel 20, Fähigkeiten-Pflaster 50, vier Minzen je 10, Wahlband/-brille/-schal 30, Leben-Orb 30, Fokusgurt 25, Überreste 30, Offensivweste 30.
- **Rekordtafel:** zeigt die beste Serie und deine BP.
- Variablen: `VAR_HALUNA_TREE_STREAK`, `VAR_HALUNA_TREE_BEST`, `VAR_HALUNA_TREE_BP`. Test: `python3 tools/haluna_test/run_trial_test.py --pilot tree`.

![Kampfbaum: Empfang, Kampf, Tauschschalter](haluna_kampfbaum.png)

## Teil 3: Die Haluna-Pokémon

Alle neuen Pokémon, ihre Grafiken und Entwicklungen.

### Die Haluna-Pokémon im Überblick

Haluna hat 91 eigene Pokémon:

| Gruppe | Anzahl | Datei |
|---|---|---|
| 3 Starter-Familien (Pflanze, Feuer, Wasser) mit je 3 Stufen | 9 | `tools/haluna_mons/mons.py` (Stufe 1 und 2), `mons4.py` (Stufe 3) |
| 25 wilde Familien mit je 3 Stufen | 75 | `mons2.py`, `mons3.py` (Stufe 1 und 2), `mons4.py` (Stufe 3) |
| Legendäre Inselwächter | 3 | `mons5.py` |

- Werte, Typen, Fähigkeiten und Pokédex-Texte (Englisch und Deutsch) stehen in `tools/haluna_mons/species2.py`. `gen_species.py` schreibt daraus die Spieldaten.
- Im Haluna-Dex steht jede Familie zusammen, die Inselwächter stehen am Ende.

![Die 50 wilden Haluna-Pokémon](haluna_wild_pokemon.png)

### Grafiken der Haluna-Pokémon

Alle 91 Haluna-Pokémon zeichnet `tools/haluna_mons/draw.py` mit der Pixel-Engine `tools/haluna_mons/engine.py` (Front mit 2 Bildern, Rücken, Icon, Overworld). Die Engine schattiert seit dem Update schöner:

- **Farbige Umrisse:** Auf der Lichtseite oben links nimmt der Umriss die dunkle Farbe des Körperteils an, auf der Schattenseite bleibt er dunkel.
- **Gen-3-Stil wie in Rubin/Saphir/Smaragd:** Kein Raster-Muster mehr, sondern klare Farbflächen. Runde Körperteile werden wie Kugeln schattiert: Licht kommt von oben links, der Schatten liegt als gebogene Sichel unten rechts.
- **Bauchschuppen und Flecken:** Schlangen, Drachen, Echsen, Würmer und Käfer haben gestreifte Bauchplatten; Pilzhüte, Steine und Rochen haben Flecken (`TEXTURES` in `tools/haluna_mons/mons3.py`).
- **Glanzpunkte:** Runde Körperteile bekommen oben links einen Lichtpunkt.
- **Starter-Details:** Die sechs Starter haben handgesetzte Details wie Zehen, Flecken, Schuppen, Barthaare, Korallenspitzen und Lavablasen.
- **Details für die ersten 56 (Stufe 1 und 2):** Auch die übrigen 50 nach den Startern haben jetzt handgesetzte Details (`tools/haluna_mons/details.py`): Federstriche und Flügeladern, Schuppen und Fellbüschel, Zehen und Krallen, Flecken, Nieten, Holzmaserung, Pilzlamellen, Saugnäpfe und Sandkörner. Sie werden flach oben drauf gemalt, nur innerhalb des Körperteils, zu dem sie gehören. So bleiben Umriss und Schattierung gleich, und die Details bewegen sich in der Animation mit. Icons und Overworld-Sprites bleiben ohne sie, damit sie bei 32 Pixeln klar bleiben. Vergleich: [haluna_mons_details.png](haluna_mons_details.png).
- Keine neuen Palettenfarben, Größen und Positionen unverändert. Die dritten Stufen und die Inselwächter wurden gleich in diesem Stil gezeichnet. Vergleich der ersten 56, jeweils links alt und rechts neu:

![Gen-3-Stil](haluna_mons_gen3_stil.png)

- **Weichere Formen:** Ecken an Flügeln, Blättern, Flossen und Körpern sind abgerundet, Schwänze, Arme und Hälse sind fließende Bögen mit runden Enden. Alle Teile werden wie weiche, runde Körper schattiert. Kristalle, Zähne, Blitze und Sterne bleiben spitz.
- **Stimmige Größen:** Wie groß ein Haluna-Pokémon gezeichnet wird, richtet sich nach seiner Pokédex-Größe, von 38 Pixeln bei 0,3 m bis zum vollen Bild bei den Riesen (`SIZE` in `tools/haluna_mons/draw.py`). Endstufen bekommen etwas mehr, die Wächter füllen das ganze Bild. Kein Flügel oder Schwanz wird mehr am Bildrand abgeschnitten, und alle stehen mit den Füßen auf dem Boden.

Jeweils links vorher, rechts nachher:

![Weichere Formen](haluna_mons_weich.png)

### Overworld-Größe der Haluna-Pokémon

Folgende und wilde Haluna-Pokémon sind auf der Karte knapp halb so groß gezeichnet wie im Kampf (`OW_SIZE` in `tools/haluna_mons/draw.py`). Kleine Arten reichen der Spielfigur bis zum Bauch, große Endstufen überragen sie.

### Dritte Entwicklungsstufen

Alle 28 Haluna-Familien haben jetzt eine dritte Stufe (`tools/haluna_mons/mons4.py`). Jede baut auf ihrer zweiten Stufe auf: neue Farben, größere Hörner, Kronen, Panzer und Flügel. Die Werte steigen: die drei besten Werte um 12, die anderen um 5.

| Stufe 2 → Stufe 3 | Level |
|---|---|
| Palmagon → Tropidrak, Magmarok → Eruptor, Korallon → Korallina (Starter) | 36 |
| Mungard → Mungmeister, Hahnoa → Hahnkrieger | 36 |
| Hulala → Lualani | 38 |
| Brandor → Sturmador, Tausendra → Tausendor | 40 |
| Rochvolt → Mantodon, Donnerfalk → Blitzadler, Fackelhund → Fackelwolf | 42 |
| Duenkrab → Burgkrab, Skraitor → Kobrona, Panzrimp → Kanonrimp, Banaffe → Gorillana | 44 |
| Totemoa → Totemkoloss, Kristoll → Salzgigant, Honustar → Sternhonu, Drakfru → Mangodrak, Hornkaefer → Hornkoloss, Sirupfee → Parfeia, Moderpilz → Pilzfuerst, Nachtaal → Abyssaal | 46 |
| Vulkadrak → Infernodrak, Eisqualle → Polarqualle, Nautilor → Ammonitor | 48 |
| Staubspuk → Sandpharao, Duendrache → Wuestenwyrm | 50 |

- Neue Arten und Dex-Nummern stehen hinten, damit alte Spielstände passen. Im Haluna-Dex steht jede dritte Stufe direkt hinter ihrer zweiten.
- Trainer: 103 Pokémon, die auf ihrem Level schon entwickelt wären, sind jetzt die dritte Stufe. Das macht der Trainer-Generator selbst (`evolved()` in `tools/haluna_gyms/trainers.py`), damit es beim Neuschreiben der Teams erhalten bleibt.
- Die Rivalen-Teams nutzen die Starter-Endstufen (`src/haluna_starters.c`).
- Vergleich: jeweils Stufe 2, dann Stufe 3 von vorne, von hinten und als Shiny.

![Dritte Stufen](haluna_dritte_stufen.png)

#### Neue Entwicklungen für zehn Pokémon ohne Entwicklung

Zehn Pokémon von außerhalb Halunas haben jetzt eine eigene Entwicklung (`tools/haluna_mons/mons7.py`, Werte in `species2.py`):

| Pokémon | Entwicklung | Typ | Wie | Grundform fangen |
|---|---|---|---|---|
| Lapras | Laprarche | Wasser/Eis | Level 42 | Surfen: Route 4, 8, 10, Salzhöhle |
| Plaudagei | Maestrara | Normal/Flug | Level 36 | Lianendorf (neu) |
| Venuflibis | Venuschlund | Pflanze/Gift | Blattstein | Route 5 (neu) |
| Maracamba | Karnevalero | Pflanze/Feuer | Feuerstein | Route 7, nur am Tag (neu) |
| Tortunator | Vulkatunator | Feuer/Drache | Level 45 | Route 3, Glasstrand |
| Koalelu | Koalompus | Normal/Pflanze | Level 40 | Blütenhain (neu) |
| Kommandutan | Tikiutan | Normal/Psycho | Level 42 | Lianendorf |
| Curelei | Kurelani | Fee/Pflanze | Leuchtstein | Palmenhain, Blütenhain |
| Mamolida | Mamoriff | Wasser/Fee | Level 40 | Angeln: Route 2, 6, 10, Muschelbucht |
| Moruda | Morudalas | Geist/Pflanze | Level 44 | Korallenriff, Glasstrand |

- **Mega-Pokémon bleiben, wie sie sind:** Kangama, Aerodactyl, Ohrdoch, Resladero, Sen-Long und Legios haben eine Mega-Form und bekommen deshalb keine neue Entwicklung.
- Lapras kann seine Gigadynamax-Form nur als Lapras nutzen.
- Grundform und Entwicklung stehen zusammen im Haluna-Dex. Die Entwicklungen kommen im PC in die Box „HALUNA“.
- **Spielstände:** Der Pokédex im Spielstand hatte nur noch Platz für drei Arten. Die neuen Einträge liegen in vier früher ungenutzten Bytes (`DexFlagByte` in `src/pokedex.c`), alles andere bleibt an seinem Platz. So passen noch 10 weitere Arten hinein.
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot evos`
- Bild: Grundform, dann die Entwicklung von vorne, von hinten und als Shiny.

![Neue Entwicklungen](haluna_neue_entwicklungen.png)

![Neue Entwicklungen im Kampf](haluna_neue_entwicklungen_kampf.png)

## Teil 4: Pokémon finden, fangen und begleiten

Wilde Pokémon in der Overworld, Fangziele, Bälle und Begleiter.

### Wilde Pokémon in der Overworld

Wilde Pokémon laufen sichtbar herum (Overworld-Begegnungen der Expansion, `src/wild_encounter_ow.c`).

- **Rufe:** beim Erscheinen, ab und zu als Umgebungsruf, und neu: laut, wenn ein Pokémon dich bemerkt (Ausrufezeichen) und auf dich zukommt, flieht oder verschwindet.
- **Schillernde Pokémon:** erscheinen mit Funkeln und Glanz-Ton und verschwinden nicht mehr, solange du auf der Karte bist (`WE_OWE_SHINY_SPARKLE`, `WE_OWE_PREVENT_SHINY_DESPAWN`).
- **Formen:** Wilde Pokémon mit mehreren Formen erscheinen in allen davon, auch im Kampf: Flabébé/Floette/Florges (5 Blütenfarben), Meteno (7 Farben), Schalellos/Gastrodon (West und Ost), Krawalloro (4 Gefieder), Nigiragi (3 Formen), Servol (männlich/weiblich), Wolwerock je nach Tageszeit. Choreogel und Barschwa haben schon je Ort ihre eigene Form. Geschlechtsunterschiede sind sichtbar.
- **Größe:** 44 große Arten (z. B. Wailord) haben große 64×64-Sprites, alle anderen 32×32.
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot owe`.

![Wilde Pokémon auf Route 1](haluna_overworld_pokemon.png)

### Schleichen

Wer B gedrückt hält, schleicht; ohne B läuft die Figur wie bisher. Wilde Pokémon auf der Karte bemerken eine schleichende
Figur nur direkt vor sich (`CanAwareOWESeePlayer` in `src/wild_encounter_ow.c`). Das klappt auch beim Surfen.

### Pfeifen

Die **R-Taste** pfeift (`src/haluna_whistle.c`), ohne Menü und ohne Text; man kann dabei weiterlaufen. Ist hohes Gras in der Nähe, kommt
ein besonders scheues Pokémon heraus und schleicht sich langsam an (`TrySpawnShyOWE` in `src/wild_encounter_ow.c`).

- Es ist immer eine der seltenen Arten des Gebiets (Plätze mit 5 % oder weniger), passend zu Tag und Nacht.
- Es hat seine versteckte Fähigkeit, falls die Art eine hat, und mindestens drei perfekte DV.
- Wer rennt, verscheucht es. Wer mit B schleicht, kommt heran.
- Nach einem Pokémon dauert es 50 Schritte, bis das nächste auf das Pfeifen hört. Unter Schutz kommt keins.
- Ist im DexNav ein Pokémon registriert, sucht R danach; dann pfeift B + R.
- Beim ersten Mal im hohen Gras erklärt Rotom die Taste (einmalig, mit Insel-Pad).
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot whistle`

![Pfeifen, das Pokémon bemerkt die Figur und kommt näher](haluna_pfeifen.png)

### Magnayens Schnüffeln

`src/haluna_sniff.c`: Über jedem versteckten Item, das auf dem Bildschirm liegt, erscheint zwölf Sekunden lang ein gelber
Pfeil, darunter funkelt genau das richtige Feld. Wer das Item aufhebt, sieht den Pfeil verschwinden. Das Textfeld nennt die Schritte zum nächsten
Item („2 nach rechts, 4 nach oben“), auch wenn es weiter weg auf derselben Karte liegt. Steht man davor oder darauf, sagt
Magnayen das; sonst meldet es, dass hier nichts mehr versteckt ist. Den Pfeil zeichnet `tools/haluna_ui/sniff_mark.py`.

![Magnayen zeigt das versteckte Item](haluna_schnueffeln.png)

### Fangziele (Professor Marino)

Professor Marino belohnt, wie viele Arten du gefangen hast. Die Belohnung kommt von selbst: Sobald du nach einem Fang oder einer Entwicklung wieder laufen kannst, bringt Rotom das Paket (`HalunaDexGoals_TryReward` in `src/haluna_quests.c`). Mehrere Ziele auf einmal werden nacheinander ausgezahlt. Ist der Beutel voll, kommt das Paket auf der nächsten Karte noch einmal. Im Gespräch nennt Marino das nächste Ziel. Erzeugt von `tools/haluna_dexgoals/dexgoals.py`, Skripte in `data/scripts/haluna_dexgoals.inc`.

| Gefangene Arten | Belohnung | Geld |
|---|---|---|
| 10 | 10 Superbälle | 1.000 ¥ |
| 25 | Glücks-Ei | 2.000 ¥ |
| 40 | 10 Hyperbälle | 3.000 ¥ |
| 60 | Münzamulett | 4.000 ¥ |
| 80 | Fähigkeiten-Kapsel | 5.000 ¥ |
| 100 | Goldkronkorken | 6.000 ¥ |
| 130 | 3 Silberkronkorken | 7.000 ¥ |
| 160 | Fähigkeiten-Pflaster | 8.000 ¥ |
| 200 | Meisterball | 10.000 ¥ |
| 240 | Superfangpin (bessere Fangchance) | 11.000 ¥ |
| 280 | Ovalpin (öfter Eier in der Pension) | 12.000 ¥ |
| 320 | EP-Pin (mehr Erfahrungspunkte) | 15.000 ¥ |

- Mit Entwicklungen lassen sich in Haluna etwa 540 Arten fangen, das letzte Ziel (320) ist also gut erreichbar.
- Variable: `VAR_HALUNA_DEX_REWARDS` (Anzahl erhaltener Belohnungen, 0–12). Test: `python3 tools/haluna_test/run_trial_test.py --pilot dexgoals`.

![Fangziele](haluna_fangziele.png)

### Haluna-Bälle

Alle Bälle des Spiels sind im Haluna-Stil neu gezeichnet: Kampf-Sprite, Beutel-Icon und Folge-Ball kommen aus einem Generator (`python3 tools/haluna_balls/balls.py`). Jeder Ball hat eigene Farben und ein Insel-Motiv (Wellen, Blumenkette, Sonnenstrahlen, Lava-Adern, Tiki-Augen …). Die Wirkung der bekannten Bälle bleibt gleich.

Dazu kommen vier eigene Bälle der Region (je 1.000 Pokédollar, Fangrate x3,5 unter ihrer Bedingung):

| Ball | Im Spiel | Wirkt gut bei | Zu kaufen |
|---|---|---|---|
| Inselball | Island Ball | Pokémon aus Haluna (Kokolu bis Solkoa) | in jedem Haluna-Markt |
| Brandungsball | Surf Ball | Begegnungen beim Surfen und Angeln, am Strand, an Teichen, unter Wasser | Inselstand Palmenhain, Sternhafen, Sternenatoll |
| Lavaball | Lava Ball | Feuer-, Gestein- und Boden-Pokémon | Inselstand Aschental, Thermalstadt, Sternenatoll |
| Tikiball | Tiki Ball | Geist- und Pflanzen-Pokémon | Inselstand Fallhöhe, Dünenposten, Blütenhain, Sternenatoll |

- Code: `BALL_ISLAND` … `BALL_TIKI` in `include/constants/pokeball.h`, Fangrate in `ComputeBallData` (`src/battle_script_commands.c`).
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot balls` wirft jeden der vier Bälle mit R (zuletzt benutzter Ball) und prüft, dass das Pokémon im richtigen Ball landet.

![Haluna-Bälle](haluna_baelle.png)

![Würfe mit den neuen Bällen](haluna_baelle_wurf.png)

### Folgende Pokémon

Das erste Pokémon im Team läuft dir in der Overworld hinterher, wie in HeartGold/SoulSilver (`OW_FOLLOWERS_ENABLED` in `include/config/overworld.h`).

- Alle 91 Haluna-Pokémon haben dafür eigene Overworld-Sprites, die übrigen Arten nutzen die der Expansion.
- Beim Surfen, Fliegen und Tauchen geht es in seinen Ball zurück und kommt danach wieder heraus, aus dem Ball, in dem es gefangen wurde.
- Sprich es mit A an, dann reagiert es je nach Laune und Ort.
- Test: Alle Piloten laufen mit folgendem Pokémon. Die Wegsuche des Prüfungs-Piloten läuft durch das folgende Pokémon hindurch, wie der Spieler.

### Begleiter in den Ball rufen

Die **L-Taste** ruft das Pokémon hinter der Figur in seinen Ball zurück, mit der Ball-Animation. Noch einmal L, und es kommt beim
nächsten Schritt wieder heraus. Die Wahl bleibt auf allen Karten und im Spielstand erhalten (`FLAG_HALUNA_FOLLOWER_IN_BALL`,
`ToggleFollowerInBall` in `src/event_object_movement.c`).

- Ohne Begleiter bemerken wilde Pokémon die Figur erst auf 2 statt 4 Felder. Rennen verscheucht sie weiterhin, Schleichen (B) bleibt am leisesten.
- Außerdem stößt der Begleiter dann im Gras keine wilden Pokémon mehr an.
- Beim ersten Mal im hohen Gras mit Begleiter erklärt Rotom die Taste (einmalig, mit Insel-Pad).
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot follower`

## Teil 5: Kampf

Entwicklung im Kampf, Mega-Entwicklung, Z-Attacken, Inselkraft und die Kampfszenen.

### Entwicklung im Kampf

Pokémon entwickeln sich mitten im Kampf, sobald sie das nötige Level erreichen (`src/battle_evolution.c`, Aufruf in `Cmd_getexp`). Danach geht der Kampf mit dem entwickelten Pokémon weiter.

- Das gilt für das kämpfende Pokémon und für alle, die über den EP-Teiler aufsteigen, in Trainerkämpfen und in Doppelkämpfen gegen wilde Pokémon.
- Art, Name, Typ, Fähigkeit, Werte, KP und Attacken gelten sofort. Veränderte Statuswerte (etwa nach Schwerttanz) bleiben.
- B bricht die Entwicklung ab. Beim nächsten Levelaufstieg wird wieder gefragt.
- Ist kein Gegner mehr übrig, kommt die Entwicklung wie bisher nach dem Kampf. Dann kommen auch Pokémon dran, die gerade verwandelt sind (Wandler, Mega, Dynamax, Tera, Inselkraft).
- Testlauf: `python3 tools/haluna_test/run_trial_test.py --pilot battleevo`.

### Mega-Entwicklung

Den Mega-Ring gibt es nach dem 4. Siegel (Fallhöhe). Alle 37 Mega-fähigen Arten, die man in Haluna bekommen kann, haben ihren Mega-Stein (`tools/haluna_map/gimmicks.py`). Neu ist Garchompit Z im Wächterschrein. Er liegt auf der letzten Karte, damit sich die Item-Flags der anderen Karten nicht verschieben. Guardevoir ist nicht fangbar, deshalb gibt es kein Guardevoirnit.

### Inselkraft

Die Leiste neben dem Pokémon füllt sich im Kampf (`src/battle_island_power.c`): durch Treffer, stärker durch sehr effektive
Attacken und Siege; auch die Seite, die ein Pokémon verliert, bekommt etwas dazu. Ist sie golden, wählt START im
Attackenmenü die Hibiskusblüte, und die nächste Attacke wird zur Inselattacke. Leiste und Blüte zeichnet
`tools/haluna_ui/island_gauge.py`.

![Leiste, Hibiskusknopf und Inselattacke](haluna_inselkraft.png)

Jeder Typ bringt einen eigenen Segen mit:

| Typ | Segen |
|---|---|
| Normal | Angriff und Sp. Angriff steigen |
| Kampf | Angriff steigt stark |
| Flug | Initiative steigt |
| Gift | schwere Vergiftung |
| Boden | Initiative des Gegners sinkt |
| Gestein | Sandsturm |
| Käfer | Angriff und Sp. Angriff des Gegners sinken |
| Geist | Verteidigung des Gegners sinkt |
| Stahl | Reflektor |
| Feuer | Verbrennung |
| Wasser | Regen |
| Pflanze | Grasfeld |
| Elektro | Paralyse |
| Psycho | Psychofeld |
| Eis | Hagel |
| Drache | Angriff und Initiative steigen |
| Unlicht | Sp. Verteidigung des Gegners sinkt |
| Fee | Nebelfeld |

Dafür zahlt immer das Pokémon, das die Inselkraft einsetzt:

- Verteidigung und Sp. Verteidigung sinken um je eine Stufe.
- Es verliert ein Viertel seiner maximalen KP durch Rückstoß und kann dabei besiegt werden.
- Es muss in der nächsten Runde aussetzen.

Trifft die Attacke nicht (zum Beispiel Geist gegen Normal), gibt es weder Segen noch Nachteile; die Leiste ist trotzdem leer.
Die 18 Inselattacken sind eigene Attacken (`FIRST_ISLAND_MOVE` bis `LAST_ISLAND_MOVE`); Segen und Preis stehen als
`additionalEffects` in `src/data/moves_info.h`.

### Mega, Z-Attacke und Inselkraft nebeneinander

Die drei Kräfte blockieren sich nicht mehr. Jede geht einmal pro Kampf, auch alle drei im selben Kampf. **START** im
Attackenmenü schaltet durch alles, was zur gewählten Attacke passt, und am Ende wieder aus. Das Symbol zeigt, was gerade gewählt ist.

![Aus, Mega, Z-Attacke, Inselkraft](haluna_kampfkraefte.png)

| Kraft | Was man braucht | Wirkung |
|---|---|---|
| Mega-Entwicklung | Mega-Ring und Mega-Stein | bleibt bis zum Ende des Kampfes |
| Z-Attacke | Z-Kraftring und passender Z-Kristall | starke Attacke, ohne Segen und ohne Preis |
| Inselkraft | volle Leiste | starke Attacke mit Segen und Preis |

- Pro Pokémon und Runde geht eine Kraft. Im Doppelkampf können die beiden Pokémon in derselben Runde verschiedene einsetzen.
- Ein Mega-Pokémon kann die Inselkraft nutzen und bleibt danach Mega. Rayquaza braucht keinen Mega-Stein und kann daher auch mit Z-Kristall alle drei nutzen.
- Nach einer Z-Attacke füllt sich die Leiste weiter.
- Trainer und Totem-Pokémon nutzen die Inselkraft, sobald ihre Leiste voll ist, eine mögliche Mega-Entwicklung kommt zuerst.
- Code: `GIMMICK_ISLAND`, `GetNextGimmickForMove` (`src/battle_gimmick.c`), `GetZMoveKind` und `EndZMove` (`src/battle_z_move.c`).
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot zpower`

### Kampftempo

Kämpfe laufen doppelt so schnell wie in Emerald (`HALUNA_BATTLE_SPEED` 2 in `include/config/battle.h`, `BattleMainCB2` in `src/battle_main.c`): Animationen, Texte, HP- und EP-Balken bekommen zwei Schritte pro Bild. Ein Tastendruck zählt trotzdem nur einmal. Nur Farbblenden laufen in normalem Tempo. Dazu kommen das schnelle Kampf-Intro und kurze Textpausen. Link- und aufgezeichnete Kämpfe laufen normal.

### Kampfszenen mit Tiefe (2,5D)

Alle acht Kampfszenen sind räumlich gebaut (`src/haluna_battle_scene.c`): Jede Bildzeile des Hintergrunds wird einzeln
verschoben. Der Hintergrund dreht in die eine Richtung, der Boden vorne in die andere – so wirkt es, als kreise eine
Kamera langsam um das Kampffeld. Die Pokémon bewegen sich mit dem Boden, auf dem sie stehen, und atmen leicht (im
Schlaf langsamer, eingefroren gar nicht). Während einer Attacke fährt die Kamera in die Mitte, damit alle Effekte
treffen; die Verschiebung gibt es nur im Bild, die Kampflogik merkt davon nichts.

| Szene | Was sich bewegt |
|---|---|
| Wiese | Wolken, glitzerndes Meer, Wind im Gras |
| Strand | Wolken, glitzerndes Meer, Brandung |
| Ozean | Wolken, Wellen, Schaumringe um die Pokémon |
| Vulkan | Rauch, flimmernde Hitze, Funken, Lavastrom und Lavabecken |
| Dschungel | Blätterdach nah an der Kamera, Glühwürmchen, Wind im Gras |
| Höhle | Tropfsteine nah an der Kamera, funkelnde Kristalle und Pfützen |
| Riff | Wasser und Algen schwanken, Blasen steigen, Lichtnetz auf dem Sand |
| Gipfel | Wolken, Wolkenmeer unter dem Gipfel, glitzernder Schnee |

Gemalt werden die Szenen in `tools/haluna_battle/backgrounds.py`. `DEPTH_SCENES` legt Bewegung und Farbwechsel fest;
das Skript schreibt daraus auch `src/data/haluna_battle_depth.h`. Regeln: Boden ab Zeile `GROUND`, alles Aufrechte
darüber, nichts über die Grenze der obersten Ebene (`top`), höchstens 512 Kacheln.
Prüfung: `python3 tools/haluna_test/run_trial_test.py --pilot scene`.

![Die acht Kampfszenen](haluna_kampfszenen.png)

### EP-Teiler zum Start

Professor Marino gibt nach der Starterwahl auch den EP-Teiler, schon eingeschaltet: Das ganze Team bekommt in jedem Kampf
Erfahrung. Im Beutel (Basisitems) lässt er sich aus- und wieder einschalten. Wer schon weiter ist, bekommt ihn beim nächsten
Gespräch mit Marino (`FLAG_HALUNA_EXP_SHARE`).

### VM-Attacken verlernen

VM-Attacken wie Surfer oder Zerschneider lassen sich wie jede andere Attacke durch eine neue ersetzen: beim Levelaufstieg, bei der Entwicklung, mit einer TM und beim Wiedererlernen im Bericht. Für Haluna braucht man sie nicht, das erledigen die Reit-Pokémon im Insel-Pad.

## Teil 6: Schwierigkeit und Spielmodi

Schwierigkeitsgrade, Level-Caps und der Nuzlocke-Modus.

### Schwierigkeitsgrad

Vor der Rede des Professors wählt man Leicht, Normal oder Schwer. In den Optionen lässt sich das jederzeit ändern. Ältere Spielstände stehen auf Normal.

![Auswahl des Schwierigkeitsgrads im neuen Spiel](haluna_schwierigkeit.png)

| | Leicht | Normal | Schwer |
|---|---|---|---|
| Level der Trainer, Totems, Quest-Gegner und Legendären | 1 bis 7 niedriger | wie bisher | ab Level 10: 1 bis 6 höher |
| Verhalten der Gegner | einfach, auch bei Königen und Liga | wird mit jedem Siegel klüger | drei Siegel weiter als normal |
| Heilitems der Gegner | keine | wie bisher | wie bisher |
| Werte der Trainer-Pokémon | wie bisher | wie bisher | perfekte IVs |
| Aura der Totems | höchstens +1 | wie in der Tabelle oben | je eine Stufe mehr |
| Preisgeld | wie bisher | wie bisher | +50 % |

- Gewöhnliche wilde Pokémon, das Levellimit und die Belohnungen der Quests sind überall gleich.
- Code: `src/haluna_difficulty.c`, Auswahl in `src/main_menu.c` und `src/option_menu.c`.
- Test: `python3 tools/haluna_test/run_trial_test.py --scaling --difficulty easy` (oder `hard`)

### Level-Caps und Gehorsam

Über das Level-Cap hinaus bekommen Pokémon keine Erfahrung, auch Sonderbonbons und die Pension helfen dann nicht (`src/caps.c`).

| Abschnitt | Cap |
|---|---|
| bis zum 1. Siegel (Palmenhain) | 16 |
| bis zum 2. Siegel (Aschental) | 23 |
| bis zum 3. Siegel (Thermalstadt) | 29 |
| bis zum 4. Siegel (Fallhöhe) | 35 |
| bis zum 5. Siegel (Lianendorf) | 41 |
| bis zum 6. Siegel (Dünenposten) | 47 |
| bis zum 7. Siegel (Sternhafen) | 53 |
| bis zum 8. Siegel (Perlendorf) | 59 |
| bis zum Champion und danach im Post-Game | 70 |
| nach Sturmfels (Team Ebbe, Kapitel 7) | 75 |
| nach der Mondgrotte (Team Ebbe, Kapitel 8) | 80 |
| nach Glasstrand (Team Ebbe, Kapitel 9) | 85 |
| nach „Risse im Himmel“ (Kapitel 12) | 90 |
| nach „Himmel, Meer und Erde“ (Kapitel 15) | 95 |
| nach „Die Schatzkarte“ (Kapitel 18) | 100 |

- Die Arenen und die Liga treten auf dem Cap an, spätere Arenen bis zu 3 Level darüber (`src/data/level_scaling_rules.h`). Andere Trainer und wilde Pokémon richten sich nach deinem stärksten Pokémon.
- Selbst gefangene Pokémon gehorchen immer. Getauschte gehorchen bis zum Cap, nach dem 8. Siegel immer.

### Nuzlocke-Modus

In den Optionen an- und abschaltbar, anstelle des früheren Tastenmodus. Ohne Auswahl ist er aus.

![Optionen mit Schwierigkeitsgrad und Nuzlocke-Modus](haluna_optionen.png)

- Ein besiegtes Pokémon bleibt besiegt. POKéMON-CENTER, Poké-Phiole, Boxen, Beleber und Sonderbonbons helfen ihm nicht mehr.
- In jedem Gebiet darf nur das erste wilde Pokémon gefangen werden. Ohne Bälle im Beutel wird kein Gebiet verbraucht.
- Schon gefangene Arten lassen sich nicht noch einmal fangen, verbrauchen das Gebiet aber auch nicht.
- Schillernde Pokémon, Legendäre und Quest-Pokémon sind immer fangbar.
- Ist das ganze Team besiegt, endet die Herausforderung: Der Modus schaltet sich aus, das Team wird geheilt und die Reise geht normal weiter.
- Im Kampfbaum geht kein Pokémon verloren.
- Code: `src/haluna_nuzlocke.c`. Test: `python3 tools/haluna_test/run_trial_test.py --pilot nuzlocke`

## Teil 7: Menüs und Alltag

Startmenü, Beutel, Insel-Pad, Questlog, PC, Spielstände, Märkte und Pokémon-Center.

### Startmenü

Das Startmenü hat keinen Eintrag „BOX“ mehr. Die Boxen erreichst du über den PC im Pokémon-Center und über „PC-BOX“ im Pokémon-Menü.

### Beutel

Jede Spielfigur hat ihre eigene Tasche: der Junge einen dunkelblauen Rucksack mit korallfarbener Klappe, das Mädchen eine
braune Umhängetasche mit heller Klappe und Hibiskusblüte. Aus der geöffneten Tasche schaut etwas Passendes heraus
(Trank, Ball, TM, Beere). Der Bildschirm ist lagunenblau (Junge) oder korallfarben (Mädchen).
Taschen und Farben zeichnet `python3 tools/haluna_ui/bag.py`.

Es gibt acht Fächer: Items, Pokébälle, TM & VM, Beeren, EVO-ITEMS (Steine und andere Entwicklungsitems), MEGA-STEINE
(dazu Roter und Blauer Edelstein), Z-KRISTALLE und Basisitems. Die drei neuen liegen am Ende von `SaveBlock3`
(`struct BagExtra`) und haben für jedes Item ihrer Art einen Platz. Beim Fortsetzen eines älteren Spielstands sortiert
`MoveItemsToTheirPockets` (`src/item.c`) die Items aus dem ersten Fach um.

![Die acht Fächer beider Taschen](haluna_beutel.png)

### Mehrere Items auf SELECT

Im Beutel lassen sich bis zu acht Basis-Items auf SELECT legen (Item wählen, „REG.“). Alle registrierten Items tragen das SELECT-Zeichen (`src/haluna_select.c`):

- Liegt nur ein Item auf SELECT, wird es wie bisher sofort benutzt.
- Liegen mehrere darauf, öffnet SELECT eine kleine Auswahl auf der Karte. A benutzt das Item, B schließt sie. Der Cursor merkt sich das zuletzt benutzte Item.
- Sind alle acht Plätze belegt, sagt der Beutel Bescheid. Das Item aus einem alten Spielstand bleibt registriert.
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot select`.

![Auswahl auf SELECT](haluna_select_menu.png)

### Insel-Pad auf SELECT

Ist das Insel-Pad auf SELECT registriert, öffnet SELECT ein kleines Auswahlmenü direkt auf der Karte (`HalunaPad_OpenFieldMenu` in `src/haluna_pad.c`):

- Darin stehen nur die freigeschalteten Reit-Pokémon mit Aktion: Donphan (Zertrümmerer), Wailord (Surfer), Brutalanda (Fliegen), Hariyama (Stärke), Magnayen (Schnüffeln) und Rayquaza (Himmel). Garados und Relicanth arbeiten von selbst und fehlen deshalb.
- Mit „INSEL-PAD öffnen“ kommt der ganze Pad-Bildschirm mit Rotom, mit „Zurück“ oder B schließt sich das Menü.
- Passt die Aktion gerade nicht, sagt Rotom im Textfeld, was zu tun ist (z. B. „Schau erst aufs offene Meer“).
- Bricht man die Flugkarte mit B ab, geht es zurück auf die Karte. Der Cursor merkt sich die zuletzt gewählte Aktion.
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot start` öffnet das Menü und probiert Pad, Surfer, Rotoms Hinweis, Fliegen und Zertrümmerer durch.

![Insel-Pad-Menü](haluna_pad_menu.png)

### Questlog im Insel-Pad

START im Insel-Pad, ein Tipp auf Rotom oder „Questlog“ im SELECT-Menü öffnet das Questlog (`src/haluna_quests.c`, Tabelle aus `tools/haluna_quests/quests.py`).

- **Hauptquests (46):** die Story von Kapitel 1 bis zu Perlas Schatz, in Story-Reihenfolge: erledigte Quests und die nächste offene. Wer zu früh in eine spätere Quest gerät, sieht sie trotzdem als erledigt.
- **Nebenquests (45):** die 27 Quests der Inselbewohner (siehe unten), Fangziele von Professor Marino (mit Zähler, z. B. 3/12), die vier Wächter im Schrein, die Legendären der Post-Game-Kapitel (Kyogre, Anego, Masskito, Kopplosio, Groudon, Rayquaza, Diancie, Lugia, Ho-Oh, Suicune), die Wolkeninseln und Baumherrin Liana im Kampfbaum (Serie 20 und 50, mit Zähler). Sie erscheinen, sobald sie freigeschaltet sind.
- Offene Quests stehen oben (oranges Kästchen), erledigte darunter (grünes Kästchen, „ERLEDIGT“). Rechts steht der Ort oder der Zähler.
- Rotom liest im Textfeld das Ziel der gewählten Quest vor. Links/Rechts oder L/R wechselt zwischen Haupt- und Nebenquests, B oder START geht zurück zu den Apps.
- Rotoms Tipp beim Öffnen des Pads nennt jetzt die nächste Hauptquest; nach der Story die Zahl der offenen Nebenquests.
- Eine Quest gilt als erledigt, wenn alle ihre Flags gesetzt sind und ihre Variable den Wert erreicht hat. Neue Quests kommen in `quests.py`. Das Skript schreibt `src/data/haluna_quests.h` und die deutschen Texte in `tools/haluna_lang/de/quests.txt`.
- Test: `--pilot start` öffnet das Questlog, blättert und wechselt zu den Nebenquests.

![Questlog](haluna_questlog.png)

#### Nebenquests der Inselbewohner

27 Leute brauchen Hilfe, die meisten in den Häusern der Orte. Ihre Quests stehen im Questlog, sobald du den Ort besucht hast. `tools/haluna_quests/sidequests.py` enthält alle Texte und schreibt die Skripte; danach `quests.py` und `lang.py build` ausführen.

- **Zeigen:** Das Pokémon muss im Team sein und bleibt bei dir.
- **Bringen:** Die Items werden abgegeben.
- **Suchen:** Ein entlaufenes Pokémon mit Halsband steht auf einer Route. Sprich es an, dann läuft es heim.
- **Botengang:** Die Belohnung gibt es beim Empfänger.
- **Geld:** Zu den Items kommt Geld dazu, je später die Insel, desto mehr. Quests mit Kampf zahlen die Hälfte obendrauf (`MONEY` in `sidequests.py`).
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot sidequests` spielt alle Quests durch.

Die Quests werden von Insel zu Insel schwerer:

- **Früh (Muschelbucht, Palmenhain, Aschental):** ohne Kampf.
- **Mitte (Thermalstadt bis Dünenposten):** einzelne wilde Gegner oder ein kleiner Trainerkampf.
- **Spät (Sternhafen bis Sternenatoll):** Trainer mit drei bis fünf Pokémon und zwei verstärkte Riesen-Pokémon.
- Gegner haben das Level deines stärksten Pokémon plus den Zuschlag in der Spalte „Kampf“, mindestens aber ein festes Level für den Ort (`fight=` in `sidequests.py`, Trainer in `src/data/level_scaling_rules.h`).
- Wer verliert oder flieht, kann es wieder versuchen. Ein gewonnener Kampf kommt nicht noch einmal, auch wenn der Beutel voll war.
- Die Wächter und die Legendären haben jetzt das Level deines stärksten Pokémon, mindestens 70 bzw. 75 (`HalunaScaleWildBattle`).

| Ort | Quest | Aufgabe | Kampf | Belohnung | Geld |
|---|---|---|---|---|---|
| Muschelbucht | Das Mädchen von nebenan | Zeig dem Mädchen im Nachbarhaus in MUSCHELBUCHT ein PEPPECK. | – | 5× Inselball | 500 ¥ |
| Muschelbucht | Die vergessene Brotdose | Bring die Brotdose aus MUSCHELBUCHT zum Seemann in ASCHENTAL. | – | 5× Lavakeks | 1.200 ¥ |
| Palmenhain | Opas Beerensaft | Bring drei SINELBEEREN in das Haus in PALMENHAIN. | – | Sanftglocke | 800 ¥ |
| Aschental | Verirrt in der Asche | Finde das FUKANO des alten Mannes auf ROUTE 3 bei ASCHENTAL! | – | Holzkohle | 1.200 ¥ |
| Aschental | Der Riese vom Krater | Zeig dem Jungen in ASCHENTAL ein TORTUNATOR. | – | Feuerstein | 1.200 ¥ |
| Aschental | Die Messdaten | Bring die Messdaten aus ASCHENTAL in die Hafenhalle von STERNHAFEN. | PIET, 3 Pokémon, +1 | 5× Sonderbonbon, Expertengurt | 5.250 ¥ |
| Thermalstadt | Bittere Medizin | Bring der Kräuterfrau in THERMALSTADT drei FRAGIABEEREN. | – | 3× Vitalkraut | 1.600 ¥ |
| Thermalstadt | Die lebende Batterie | Zeig dem Mann in THERMALSTADT ein TOGEDEMARU. | – | Magnet | 1.600 ¥ |
| Fallhöhe | Das laute Schlaflied | Finde das KRAWALLORO des alten Mannes auf ROUTE 5 bei FALLHÖHE! | UHaFnir (wild) | Spitzer Schnabel, 2× Sonderbonbon | 3.000 ¥ |
| Fallhöhe | Ein Seil für den Bruder | Bring das Seil aus FALLHÖHE zum Bruder in LIANENDORF. | Krawalloro (wild), +1 | Wundersaat, 2× Sonderbonbon | 3.750 ¥ |
| Lianendorf | Frische Blumen | Zeig der alten Frau in LIANENDORF ein CURELEI. | – | Überreste | 2.500 ¥ |
| Lianendorf | Eine Handvoll Sterne | Bring dem Mädchen im Baumhaus in LIANENDORF STERNENSTAUB. | – | Großlinse | 2.500 ¥ |
| Dünenposten | Das Letzte der Karawane | Finde das alte PAMPULI der Karawane in der Wüste von ROUTE 7! | Rabigator (wild), +1 | Pudersand, 2× AP-Plus | 4.500 ¥ |
| Dünenposten | Schneller als jedes Auto | Zeig dem Mädchen in DÜNENPOSTEN ein KNATTOX. | MILA, 2 Pokémon | Metallmantel, Nugget | 4.500 ¥ |
| Sternhafen | Der Sternenclub | Zeig dem Mädchen im Sternenclub von STERNHAFEN ein METENO. | STELLA, 3 Pokémon, +1 | 3× Sternenstück, Kometstück | 5.250 ¥ |
| Sternhafen | Der Fang, der entkam | Bring dem Angler in STERNHAFEN drei TAUCHBÄLLE. | Riesen-Apoquallyp, +3, verstärkt | Scope-Linse, Leben-Orb | 5.250 ¥ |
| Perlendorf | Immer zu zweit | Zeig dem Angler in PERLENDORF ein MAMOLIDA. | – | 2× Top-Beleber | 4.000 ¥ |
| Perlendorf | Verliebt ins Meer | Finde das CORASONN der Frau am KORALLENRIFF! | Riesen-Aggrostella, +3, verstärkt | Triperle, Silberkronkorken | 6.000 ¥ |
| Blütenhain | Futter für die Blumen | Bring dem Gärtner in BLÜTENHAIN drei PRUNUSBEEREN. | – | AP-Top | 5.000 ¥ |
| Blütenhain | Die tanzende Blüte | Zeig der Tänzerin in BLÜTENHAIN ein HISUI-DRESSELLA. | TAMIKA, 4 Pokémon, +2 | Fähigkeiten-Kapsel, Fähigkeiten-Pflaster | 7.500 ¥ |
| Sternenatoll | Großvaters Drache | Zeig dem alten Mann auf dem STERNENATOLL ein SEEDRAKING. | KAIRO, 5 Drachen, +2 | 2× Silberkronkorken, Goldkronkorken | 9.000 ¥ |
| Korallenriff | Licht in der Tiefe | Zeig dem Angler am KORALLENRIFF ein LAMPI. | – | Abyssschuppe | 4.000 ¥ |
| Sternhafen | Das ausgebüxte Seepferdchen | Finde das SEEPER aus STERNHAFEN am Meeresgrund von ROUTE 8! | Tohaido (wild), +2 | Drachenschuppe, 2× Riesenperle | 5.250 ¥ |
| Fallhöhe | Köder für den Bruder | Bring den Köder den Wasserfall hinauf zum Bruder in der QUELLGROTTE. | Riesen-Garados, +3, verstärkt | Zauberwasser, 3× Sonderbonbon | 7.500 ¥ |
| Versunkener Tempel | Augen aus Perlen | Bring dem Forscher im VERSUNKENEN TEMPEL zwei RIESENPERLEN. | – | 2× Fähigkeiten-Kapsel | 8.000 ¥ |
| Wolkeninseln | Verflogen über den Wolken | Finde das TOGETIC der alten Frau auf dem HIMMELSTHRON! | – | Leuchtstein, 2× Silberkronkorken | 8.000 ¥ |
| Wolkeninseln | Ein Brief vom Himmel | Bring den Brief des Mädchens hinunter zur alten Frau in BLÜTENHAIN. | ELVIRA, 5 Pokémon, +2 | Glücks-Ei, Goldkronkorken | 7.500 ¥ |

![Nebenquests im Spiel und im Questlog](haluna_nebenquests.png)

![Kämpfe in den Nebenquests](haluna_nebenquest_kaempfe.png)

#### Rotom-Hinweise im Feld

Mit dem Insel-Pad in der Tasche meldet sich Rotom auch außerhalb des Pads (`src/haluna_rotom.c`). Liegt auf der aktuellen Karte etwas, das eine offene Quest braucht, erscheint Rotom oben links mit einer Sprechblase:

- Kurz nach dem Betreten der Karte: „Bzzt! Ärger am Riff! 14 Schritte Richtung Südosten!“
- Ein zweites Mal, wenn man höchstens 4 Schritte entfernt ist: „Es ist ganz nah, im Süden!“
- Nebenquests melden sich nur, wenn man höchstens 10 Schritte entfernt ist; bei zwei Zielen gewinnt die Hauptquest.
- Die Blase hält den Spieler nicht an. Sie verschwindet nach gut drei Sekunden, bei einem Tastendruck (A, B, START, SELECT) oder sobald ein Skript, ein Menü oder ein Kampf beginnt.
- Ziele sind Personen (über ihr Skript), Schilder und Eingänge (Warp zur Zielkarte). Sie stehen in `TARGETS` in `tools/haluna_quests/quests.py`; das Skript sucht die Koordinaten in den `map.json` und bricht ab, wenn eine Quest kein Ziel hat. Ziele, deren Person schon verschwunden ist (Objekt-Flag gesetzt), oder ein schon erledigter Teil (z. B. ein Inselwächter) zählen nicht.
- Test: `--pilot start` geht zum Korallenriff und prüft den fernen Hinweis, den nahen Hinweis und das Wegdrücken mit B.

![Rotom-Hinweise](haluna_rotom_hints.png)

### HALUNA-Box im PC

- Jede Region hat ihre eigene Box. Halunas eigene Pokémon (Kokolu bis Solkoa) haben die Box „HALUNA“ mit Strand-Hintergrund, zwischen PALDEA und HISUI. Gefangene und abgelegte Haluna-Pokémon kommen von selbst hinein.
- Alle Regionsboxen bleiben von selbst nach Pokédex-Nummer sortiert (`HalunaBoxes_Sort`): beim Öffnen des PCs und jedes Mal, wenn ein Pokémon abgelegt wird. Liegt es in der Box einer anderen Region, zieht es in seine eigene um. Die EXTRA-Boxen ordnest du selbst, dort wird nichts verschoben.
- Die Region Hisui hat ebenfalls eine eigene Box „HISUI“ mit Schnee-Hintergrund, direkt nach HALUNA. Hinein kommen alle Hisui-Formen (z. B. Hisui-Fukano) und die neuen Pokémon aus Hisui (Damythir bis Cupidos). Vorher lagen sie bei SINNOH. Für eigene Ordnung bleiben EXTRA 1 bis EXTRA 3.
- In die Box passen 30 Pokémon. Ist sie voll, gehen weitere wie bei den anderen Regionen in die EXTRA-Boxen.
- Ältere Spielstände werden beim ersten Laden einmal umgeräumt (`HalunaBoxes_SortOldSave`): Aus der jeweils ersten EXTRA-Box wird die HALUNA- und danach die HISUI-Box, und die passenden Pokémon werden nach Pokédex-Nummer einsortiert. Die bisherigen Bewohner ziehen gemeinsam in eine leere EXTRA-Box um, ihre Anordnung und der Boxname bleiben. Ist keine leer, kommen sie in ihre Regions- oder eine andere EXTRA-Box. Selbst vergebene Namen der übrigen Boxen bleiben.
- Test: `python3 tools/haluna_test/run_trial_test.py --pilot boxes`.

![HALUNA-Box](haluna_box.png)

![HISUI-Box](haluna_box_hisui.png)

### Zwei Spielstände (STAND A und STAND B)

- **Hauptmenü:** Oben rechts steht der angezeigte Spielstand. Links/Rechts wechselt zwischen A und B. Das Menü öffnet mit dem zuletzt gesicherten Stand. Ein leerer Stand zeigt nur NEUES SPIEL.
- **Sichern:** Nach „Möchtest du das Spiel sichern?“ wählt man STAND A oder STAND B. Liegt im anderen Stand schon ein Spiel, fragt das Spiel nach, und der Cursor steht auf NEIN. Bei einem neuen Spiel ist der freie Stand vorgewählt.
- **Getrennt:** Jeder Stand hat seine eigene Ruhmeshalle (27 statt 30 Teams). **Gemeinsam:** die Uhr, das aufgezeichnete Kampfvideo und die Daten des Trainerhügels.
- **Keine Sicherheitskopie mehr:** Smaragd schreibt abwechselnd in zwei Plätze und behält so eine ältere Kopie. Diese beiden Plätze sind jetzt A und B. Wird das Spiel während des Sicherns ausgeschaltet, ist dieser Stand verloren.
- **Alte Spielstände** laufen weiter. Wer schon öfter gesichert hat, findet dasselbe Spiel in A und B, einmal etwas älter. Den älteren Stand kann man überschreiben.
- Code: `src/save.c` (`gSaveFileSlot`, `SaveFile_*`), `src/main_menu.c`, `src/start_menu.c`. Test: `python3 tools/haluna_test/run_trial_test.py --pilot saves`.

### Sortimente der Märkte

Die Märkte bieten nach Story-Fortschritt mehr an (`SHOP_ITEMS` in `tools/haluna_map/build_maps.py`, gilt auch für die Gipfelliga-Halle):

| Markt | Neu im Sortiment |
|---|---|
| Palmenhain | Poké-, Insel- und Netzball, Trank, Gegengift, Para-Heiler, Aufwecker, Feuerheiler, Eisheiler, Schutz, Fluchtseil |
| Aschental | Superball, Supertrank, X-Angriff, X-Abwehr, Megablock |
| Thermalstadt | Beleber, Superschutz, X-Spezialangriff, X-Spezialabwehr |
| Fallhöhe | Hyperheiler, X-Tempo, X-Treffer, Angriffplus |
| Dünenposten | Hyperball, Hypertrank, Top-Schutz, Äther |
| Sternhafen | Elixier |
| Gipfelliga-Halle | Flott- und Timerball, Top-Trank, Top-Genesung, Top-Beleber |
| Blütenhain (Post-Game) | zusätzlich Wiederball und Top-Äther |
| Sternenatoll (Post-Game) | zusätzlich Top-Elixier, Sonderbonbon, AP-Plus und die Vitamine (KP-Plus, Protein, Eisen, Kalzium, Zink, Carbon) |

Die Spezialitäten der Inselstände (Bälle, Steine, Beeren) bleiben wie bisher.

### Bett im Pokémon-Center (Tag und Nacht)

In allen 12 Insel-Pokémon-Centern steht rechts ein Inselbett (`bed()` in `tools/haluna_ui/island_interiors.py`, Skript `data/scripts/haluna_bed.inc`, Code `src/haluna_bed.c`).

- Morgens und tagsüber: „Bis zur Nacht schlafen?“ stellt die Spieluhr auf 21 Uhr.
- Abends und nachts: „Bis zum Morgen schlafen?“ stellt sie auf 9 Uhr (vor Mitternacht: 9 Uhr am nächsten Tag).
- Damit wechseln wilde Pokémon (Tag/Nacht-Tabellen) und das Licht draußen sofort. Die Uhr wird über den Zeit-Versatz im Spielstand verstellt, wie bei der Wanduhr.

![Pokémon-Center mit Bett](haluna_center_mart.png)

## Teil 8: Musik und Klang

Die Musikstücke, Umgebungsgeräusche und Fund-Melodien.

### Musik: Professor und Labor

- **„Willkommen in Haluna“** (`mus_haluna_professor`): läuft bei der Begrüßung durch Professor Marino und der Charaktererstellung (`src/main_menu.c`). 88 BPM, G-Dur, Flöte, Harfe, Streicher.
- **„Strandlabor“** (`mus_haluna_lab`): Musik im Strand-Labor. 112 BPM, C-Dur, Xylophon, Flöte, Walking Bass.
- Beide erzeugt `tools/haluna_music/professor.py`.

### Musik: alle übrigen Stücke

`tools/haluna_music/island_score.py` enthält 54 eigene Stücke. Sie ersetzen die MIDI-Dateien der Original-Titel mit derselben Nummer, deshalb muss an Karten und Skripten nichts geändert werden.

| Ort oder Anlass | Stück |
|---|---|
| Pokémon-Center | Inselruhe |
| Markt | Marktstand |
| Spielerhaus | Zuhause am Strand |
| Thermalstadt | Dampf und Quellen |
| Aschental | Aschewind |
| Glutkrater | Glutkrater |
| Gipfelliga außen / Halle | Gipfelliga / Halle der Besten |
| Arenen | Arenarhythmus |
| Kampfbaum / Baumherrin | Der Kampfbaum / Die Baumherrin |
| Salzhöhle | Salzkristall |
| Mondgrotte | Mondgrotte |
| Dschungelruinen, Wächterschrein | Der Wächterschrein |
| Surfen, Fahrrad, Tauchen | Wellenreiter, Rückenwind, Unter dem Riff |
| Trainerkampf | Inselduell |
| Arenaleiter | Arenaleiter von Haluna |
| Jonah | Jonah gibt Gas |
| Team Ebbe / Anführer | Kampf gegen die Ebbe / Sturmflut |
| Top 4 / Champion | Die vier vom Gipfel / Champion der Inseln |

Dazu kommen elf Stücke für Trainerbegegnungen, fünf Siegesthemen, Fang, Entwicklung und zwölf Fanfaren.

- Melodien stehen dort als Tonstufen (1 bis 7), Akkorde ebenfalls. `--check` prüft Harmonien, Tonumfang und Fanfarenlängen.
- `run_trial_test.py --pilot music` spielt nach dem Komponieren jedes Stück im Spiel ab und misst Lautstärke, Übersteuerung, Schleife und Ende.
- Original geblieben sind Titel, die in Haluna nicht vorkommen (Wettbewerbe, Kampfzone, Abspann), und die kurzen Soundeffekte.

### Umgebungsgeräusche

Auf Außenkarten spielt alle 4 bis 9 Sekunden ein leises, eigenes Geräusch (`src/haluna_ambience.c`, Klänge und Kartentabelle aus `tools/haluna_music/ambience.py`):

- **Meeresrauschen:** Seerouten (1, 2, 4, 6, 8–12), Strände und Hafenorte.
- **Wind:** Route 7, Dünenposten, Himmelspfad, Gipfelliga.
- **Vögel:** Route 5, Palmenhain, Lianendorf, Fallhöhe, Urzeitwald, Blütenhain.
- **Lava-Blubbern:** Route 3, Aschental, Glutkrater.
- **Tropfen mit Echo:** Salzhöhle, Mondgrotte, Dschungelruinen, Wächterschrein.
- Regen und Gewitter des Wetters haben Vorrang. Test: `--pilot owe`.

### Sanfte Fund-Melodien

Beim Finden oder Bekommen von Items, TMs, Beeren, Basisitems und Pokémon erklingt eine kurze, tiefe Harfe mit Gitarre.
Der höchste Ton liegt bei etwa 466 Hz (B4); die alten Fanfaren reichten bis über 1000 Hz. Die vier Stücke stehen im Stil `warm` in
`tools/haluna_music/island_score.py`, die Wartezeiten in `sFanfares` in `src/sound.c`.

### Texte ohne Sprechlaute

Die früheren Sprechlaute (Plappern beim Text) und die Option „STIMMEN“ sind entfernt. Texte erscheinen still. Das alte Options-Bit `optionsTalkSoundOff` bleibt ungenutzt im Spielstand stehen, damit alte Spielstände passen.

## Teil 9: Sprache und Namen

Deutsche Texte und die Namen der englischen Fassung.

### Deutsche Texte des Grundspiels

Texte ohne eigenes Label stehen als Paar „Englisch, Tabulator, Deutsch“ in `tools/haluna_lang/de/`:

- `names_extra.tsv`: von Hand gepflegte Namen, darunter alle Trainer-Klassen, Z-Attacken und G-Max-Attacken.
- `names_mons.tsv`: Kategorien der Haluna-Pokémon. Diese Datei schreibt `gen_species.py`, nicht von Hand ändern.
- `names_game.tsv`: Beutel, Item-PC, Angeln und die Beereninfo aller Beeren.
- `names_messages.tsv`: Reaktionen des Begleiter-Pokémon und die Texte nach einer Niederlage. Sie werden automatisch umbrochen.

Nicht übersetzt sind Teile des Grundspiels, die in Haluna nicht vorkommen: Wettbewerbe, Geheimbasen, Kampfzone und Link-Funktionen. Der Abspann ist für Haluna neu geschrieben (`src/data/credits.h`, deutsch in `tools/haluna_lang/de/credits.txt`).

![Trainer-Klassen auf Deutsch](haluna_german_classes.png)
![Begleiter, Angeln, Item-PC und Beereninfo auf Deutsch](haluna_german_texts_4.png)

### Namen im Spiel (Englisch)

Seit der Übersetzung ins Englische heißen Orte, Gruppen und Begriffe im Spiel so:

| Deutsch | Im Spiel |
|---|---|
| Muschelbucht / Strand-Labor | Shellcove / Beach Lab |
| Palmenhain / Korallenriff / Korallinsel | Palmgrove / Coral Reef / Coral Isle |
| Glutinsel / Aschental / Glutkrater / Thermalstadt | Ember Isle / Ashvale / Ember Crater / Thermal City |
| Nebelwaldinsel / Fallhöhe / Lianendorf / Dschungelruinen | Mistwood Isle / Falltop / Vineville / Jungle Ruins |
| Sichelinsel / Dünenposten / Sternhafen / Salzhöhle | Sickle Isle / Dune Post / Starhaven / Salt Cave |
| Himmelsinsel / Himmelspfad / Gipfelliga | Sky Isle / Sky Path / Summit League |
| Inselball / Brandungsball / Lavaball / Tikiball | Island Ball / Surf Ball / Lava Ball / Tiki Ball |
| Perlendorf / Mondgrotte / Blütenhain / Sturmfels / Glasstrand | Pearlton / Moon Grotto / Bloomgrove / Stormrock / Glass Beach |
| Sternenatoll / Urzeitwald / Wächterschrein | Star Atoll / Primeval Forest / Guardian Shrine |
| Quellgrotte / Versunkener Tempel / Wolkeninseln / Himmelsthron | Spring Grotto / Sunken Temple / Isles in the Sky / Sky Throne |
| Team Ebbe / Ebbe-Rüpel / Admiralin Marina / Kapitän Grauwal | Team Ebb / Ebb Grunt / Admin Marina / Captain Graywhale |
| Gezeitenstein | Tide Stone |
| Inselwächter (Gezeitora, Selenara, Solkoa) | Guardians of Haluna (Namen gleich) |
| Inselkönig/-in / Inselprüfung / Herrscher-Pokémon / Top Vier | Island King/Queen / Island Trial / Totem Pokémon / Elite Four |
| Inselkraft / Insel-Ansturm | Island Power / Island Rush |
| Poké-Phiole / Schillerpin / Flottball | Poké Vial / Shiny Charm / Quick Ball |
| Siegel (z. B. Korallensiegel) | Seal (z. B. Coral Seal) |

## Anhang

Behobene Fehler und wie diese Dokumentation entsteht.

### Leere Textboxen nach dem Heilen (behoben)

Nach dem ersten Heilen in einem Insel-Pokémon-Center waren alle Texte und Menüs leer, bis zum Neustart. Ursache: Die Union-Room-Prüfung der Schwester kopierte einen zu langen Namen in `gStringVar1` und überschrieb dabei die Schrift-Tabelle `gFonts`. Behoben mit `OW_UNION_DISABLE_CHECK TRUE` und einer begrenzten Kopie in `BufferUnionRoomPlayerName` (`src/union_room.c`).

### Freeze bei Stärke im Insel-Pad (behoben in 1.1)

Ein Tipp auf Hariyama im Insel-Pad fror das Spiel ein. Ursache: Das Skript wartete mit `waitstate` auf den Effekt `FLDEFF_FIELD_MOVE_SHOW_MON_INIT`, der sich nie zurückmeldet. Behoben mit `waitfieldeffect FLDEFF_FIELD_MOVE_SHOW_MON` (`data/scripts/haluna_pad.inc`). Test: `--pilot depths`.

### Doku als PDF

`python3 tools/haluna_docs/pdf.py` macht aus dieser Datei `docs/haluna_story.pdf`, mit allen Bildern.
