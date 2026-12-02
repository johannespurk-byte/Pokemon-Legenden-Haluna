#!/usr/bin/env python3
"""
Character concept sheet for Pokemon Legenden Haluna.

CHARACTERS holds the agreed look of every story character (palette + outfit parts).
The same data will drive the in-game sprites later. This script draws a small
pixel figure per character and writes docs/haluna_characters.png.

Run from the repository root:  python3 tools/haluna_characters/design_sheet.py
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "docs", "haluna_characters.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SKIN_L, SKIN_M, SKIN_D = (247, 214, 181), (214, 166, 120), (150, 104, 70)


def C(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# hair: short / long / spiky / bun / tied / bald ; bottom: shorts / pants / skirt / robe
# extras: cap, strawhat, headband, helmet, goggles, cape, scarf, crown, flowers, hood,
#         mask, backpack, apron, coat, lantern, pearls, beard, sunglasses, bag
CHARACTERS = [
    dict(key="player_m", name="Spieler", role="Hauptfigur (männlich)",
         skin=SKIN_M, hair=C("3b2a20"), hair_style="short", top=C("f5f5f0"), bottom=C("f08a24"),
         bottom_style="shorts", shoes=C("2fb5b0"), accent=C("2fb5b0"), extras=["cap", "bag"],
         text="Strandjunge aus Muschelbucht. Türkise Kappe mit Muschel-Emblem, weißes Tanktop, "
              "orange Board-Shorts, türkise Sandalen und Umhängetasche."),
    dict(key="player_f", name="Spielerin", role="Hauptfigur (weiblich)",
         skin=SKIN_M, hair=C("5a3020"), hair_style="long", top=C("ffd23f"), bottom=C("2fb5b0"),
         bottom_style="skirt", shoes=C("f08a24"), accent=C("ff7b8a"), extras=["strawhat", "bag"],
         text="Strohhut mit korallenrotem Band, gelbes Top, türkiser Rock, orange Sandalen. "
              "Lange braune Haare und eine Umhängetasche."),
    dict(key="rival", name="Jonah", role="Rivale",
         skin=SKIN_L, hair=C("d9442b"), hair_style="spiky", top=C("4f9d3a"), bottom=C("3b4a6b"),
         bottom_style="shorts", shoes=C("f5f5f0"), accent=C("ffd23f"), extras=["headband", "backpack"],
         text="Nachbar aus Muschelbucht. Wuschelige rote Haare mit gelbem Stirnband, grüne Weste, "
              "blaue Shorts und ein großer Rucksack. Immer gut gelaunt."),
    dict(key="professor", name="Prof. Marino", role="Professor",
         skin=SKIN_M, hair=C("9a9a9a"), hair_style="short", top=C("2f6fd0"), bottom=C("e8dcc0"),
         bottom_style="pants", shoes=C("6b4a2a"), accent=C("f5f5f0"), extras=["coat", "beard", "sunglasses"],
         text="Offener Laborkittel über einem blauen Hawaiihemd, helle Leinenhose, Sonnenbrille im "
              "grauen Haar und ein kurzer Bart."),
    dict(key="koralia", name="Koralia", role="Arena 1 · Wasser",
         skin=SKIN_L, hair=C("2fd0c8"), hair_style="long", top=C("1f5fa8"), bottom=C("1f5fa8"),
         bottom_style="pants", shoes=C("ff7b6b"), accent=C("ff7b6b"), extras=["goggles"],
         text="Taucherin in blauem Neoprenanzug mit korallenroten Streifen. Türkise lange Haare, "
              "Taucherbrille auf der Stirn und Muschel-Haarspange."),
    dict(key="sandro", name="Sandro", role="Arena 2 · Boden",
         skin=SKIN_D, hair=C("2a1a10"), hair_style="short", top=C("c98a3c"), bottom=C("6b4a2a"),
         bottom_style="pants", shoes=C("3a2a1a"), accent=C("ffd23f"), extras=["helmet", "beard"],
         text="Bergmann der Glutinsel. Gelber Helm mit Grubenlampe, ockerfarbenes Hemd, braune "
              "Latzhose und schwere Stiefel. Voller Bart."),
    dict(key="helios", name="Helios", role="Arena 3 · Feuer",
         skin=SKIN_M, hair=C("ff5a1f"), hair_style="spiky", top=C("3a3a3a"), bottom=C("3a3a3a"),
         bottom_style="pants", shoes=C("1a1a1a"), accent=C("ff9a1f"), extras=["apron"],
         text="Schmied aus Thermalstadt. Flammenrote Stachelhaare, schwarzes Shirt, Lederschürze "
              "und feuerfeste Handschuhe."),
    dict(key="falko", name="Falko", role="Arena 4 · Flug",
         skin=SKIN_L, hair=C("d8c070"), hair_style="short", top=C("7a5230"), bottom=C("4a5a3a"),
         bottom_style="pants", shoes=C("2a2a2a"), accent=C("f5f5f0"), extras=["goggles", "scarf"],
         text="Pilot vom Wasserfall. Braune Fliegerjacke, langer weißer Schal, Fliegerbrille und "
              "blonde Haare."),
    dict(key="flora", name="Flora", role="Arena 5 · Pflanze",
         skin=SKIN_M, hair=C("3a7a2a"), hair_style="long", top=C("8ad06a"), bottom=C("4f9d3a"),
         bottom_style="robe", shoes=C("6b4a2a"), accent=C("ff8ac8"), extras=["flowers"],
         text="Gärtnerin des Nebelwalds. Blütenkranz auf grünen Haaren, hellgrünes Kleid mit "
              "Blattsaum, barfuß mit Ranken-Armband."),
    dict(key="rocco", name="Rocco", role="Arena 6 · Gestein",
         skin=SKIN_M, hair=C("5a3a20"), hair_style="short", top=C("c8b48a"), bottom=C("8a7a5a"),
         bottom_style="pants", shoes=C("5a3a20"), accent=C("e8dcc0"), extras=["helmet", "bag"],
         text="Wüstenforscher. Heller Tropenhelm, Khaki-Hemd mit vielen Taschen, Lupe am Gürtel "
              "und eine Fossilien-Tasche."),
    dict(key="selene", name="Selene", role="Arena 7 · Psycho",
         skin=SKIN_L, hair=C("d8d8f0"), hair_style="long", top=C("2a2a6a"), bottom=C("2a2a6a"),
         bottom_style="robe", shoes=C("1a1a3a"), accent=C("ffd23f"), extras=["cape", "crown"],
         text="Sterndeuterin. Lange silberne Haare, dunkelblauer Umhang mit goldenen Sternen und "
              "ein Mond-Diadem."),
    dict(key="perla", name="Perla", role="Arena 8 · Fee",
         skin=SKIN_D, hair=C("f5f5ff"), hair_style="bun", top=C("ff9ac8"), bottom=C("ffc8e0"),
         bottom_style="skirt", shoes=C("f5f5ff"), accent=C("f5f5ff"), extras=["pearls"],
         text="Perlentaucherin. Weißer Haarknoten, rosa Badeanzug mit Wickelrock und eine lange "
              "Perlenkette."),
    dict(key="nox", name="Nox", role="Top Vier · Unlicht",
         skin=SKIN_L, hair=C("1a1a1a"), hair_style="short", top=C("2a2a2a"), bottom=C("1a1a1a"),
         bottom_style="pants", shoes=C("6a2a8a"), accent=C("8a3ad0"), extras=["hood", "mask"],
         text="Schwarze Kapuzenjacke mit violetten Nähten, Halbmaske, dunkle Hose. Spricht leise, "
              "lächelt selten."),
    dict(key="mara", name="Mara", role="Top Vier · Geist",
         skin=C("e8e0f0"), hair=C("8a5ad0"), hair_style="long", top=C("d8d0e8"), bottom=C("b8a8d8"),
         bottom_style="robe", shoes=C("4a3a6a"), accent=C("7ad0ff"), extras=["lantern"],
         text="Blasses, fließendes Kleid, lange violette Haare und eine Laterne mit blauem "
              "Geisterlicht."),
    dict(key="borea", name="Borea", role="Top Vier · Eis",
         skin=SKIN_L, hair=C("a8e0ff"), hair_style="tied", top=C("f5f5ff"), bottom=C("6ab0e0"),
         bottom_style="pants", shoes=C("f5f5ff"), accent=C("6ab0e0"), extras=["coat", "scarf"],
         text="Kommt aus der Salzhöhle. Weißer Pelzmantel, eisblauer Pferdeschwanz, blauer Schal "
              "und Salzkristall-Ohrringe."),
    dict(key="draco", name="Draco", role="Top Vier · Drache",
         skin=SKIN_D, hair=C("2a2a2a"), hair_style="spiky", top=C("8a1f1f"), bottom=C("3a2a1a"),
         bottom_style="pants", shoes=C("2a1a0a"), accent=C("ffc83a"), extras=["cape", "helmet"],
         text="Drachenkrieger. Roter Umhang mit Goldborte, Helm mit Hörnern, Lederrüstung und eine "
              "Narbe über dem Auge."),
    dict(key="ebbe_m", name="Ebbe-Rüpel", role="Team Ebbe",
         skin=SKIN_M, hair=C("2a2a2a"), hair_style="short", top=C("8a919a"), bottom=C("1f2a44"),
         bottom_style="pants", shoes=C("1a1a1a"), accent=C("1f2a44"), extras=["cap", "scarf"],
         text="Graue Seemannsjacke, dunkelblaues Halstuch und eine Schirmmütze mit weißem "
              "Wellen-Emblem. Team Ebbe will das Meer zurückdrängen."),
    dict(key="ebbe_f", name="Ebbe-Rüpelin", role="Team Ebbe",
         skin=SKIN_L, hair=C("5a3a5a"), hair_style="tied", top=C("8a919a"), bottom=C("1f2a44"),
         bottom_style="skirt", shoes=C("1a1a1a"), accent=C("1f2a44"), extras=["cap", "scarf"],
         text="Graue Seemannsjacke, dunkelblauer Rock, Pferdeschwanz und dieselbe Schirmmütze "
              "mit Wellen-Emblem."),
    dict(key="marina", name="Marina", role="Team Ebbe · Admiralin",
         skin=SKIN_L, hair=C("23356b"), hair_style="long", top=C("1f2a44"), bottom=C("1f2a44"),
         bottom_style="skirt", shoes=C("f5f5f0"), accent=C("f5f5f0"), extras=["cap", "coat", "scarf"],
         text="Admiralin von Team Ebbe. Weiße Kapitänsmütze, dunkelblauer Uniformmantel mit weißem "
              "Halstuch und lange marineblaue Haare. Kühl und berechnend."),
    dict(key="grauwal", name="Kapitän Grauwal", role="Team Ebbe · Anführer",
         skin=SKIN_M, hair=C("a8a8b0"), hair_style="short", top=C("3a4250"), bottom=C("2a2f3a"),
         bottom_style="pants", shoes=C("1a1a1a"), accent=C("1f2a44"), extras=["cap", "coat", "beard"],
         text="Anführer von Team Ebbe. Breiter Seemann mit grauem Vollbart, dunkler Kapitänsmütze "
              "und langem grauem Kapitänsmantel. Will dem Meer Land abringen."),
    dict(key="aurelia", name="Aurelia", role="Champ",
         skin=SKIN_M, hair=C("ffcf5a"), hair_style="long", top=C("f5f5f0"), bottom=C("f5f5f0"),
         bottom_style="robe", shoes=C("ffcf5a"), accent=C("ffb000"), extras=["cape", "crown"],
         text="Champ des Archipels. Weiß-goldenes Gewand, langer Umhang, goldene Haare und ein "
              "Sonnen-Diadem."),
]


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def draw_figure(ch):
    """32x48 pixel figure, drawn from simple parts."""
    W, H = 32, 48
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p = im.load()

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            p[x, y] = c + (255,)

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, c)

    ex = set(ch["extras"])
    skin, hair, top, bot, shoe, acc = ch["skin"], ch["hair"], ch["top"], ch["bottom"], ch["shoes"], ch["accent"]
    # cape behind the body
    if "cape" in ex:
        rect(7, 19, 24, 41, shade(acc if ch["key"] != "selene" else top, 0.8))
    if "backpack" in ex:
        rect(8, 20, 23, 31, shade(acc, 0.7))
    # legs and shoes
    rect(12, 37, 14, 43, skin if ch["bottom_style"] in ("shorts", "skirt") else bot)
    rect(17, 37, 19, 43, skin if ch["bottom_style"] in ("shorts", "skirt") else bot)
    rect(11, 44, 14, 46, shoe)
    rect(17, 44, 20, 46, shoe)
    # bottom
    if ch["bottom_style"] == "robe":
        rect(10, 29, 21, 43, bot)
    elif ch["bottom_style"] == "skirt":
        rect(10, 29, 21, 36, bot)
    elif ch["bottom_style"] == "shorts":
        rect(11, 29, 20, 35, bot)
    else:
        rect(11, 29, 20, 43, bot)
    # body and arms
    rect(10, 19, 21, 29, top)
    rect(8, 20, 9, 28, top if "coat" in ex else skin)
    rect(22, 20, 23, 28, top if "coat" in ex else skin)
    rect(8, 29, 9, 30, skin)
    rect(22, 29, 23, 30, skin)
    if "coat" in ex:
        rect(8, 19, 11, 38, C("f5f5f0") if ch["key"] == "professor" else top)
        rect(20, 19, 23, 38, C("f5f5f0") if ch["key"] == "professor" else top)
        if ch["key"] == "professor":
            rect(12, 20, 19, 28, top)
            for x, y in ((13, 22), (17, 25), (15, 27)):
                put(x, y, C("ffd23f"))
    if "apron" in ex:
        rect(11, 23, 20, 38, C("8a5a30"))
    if "scarf" in ex:
        rect(10, 18, 21, 20, acc)
        rect(18, 21, 20, 26, acc)
    if "pearls" in ex:
        for x in range(11, 21, 2):
            put(x, 21, acc)
        put(15, 23, acc)
        put(16, 24, acc)
    if "bag" in ex:
        for i in range(10):
            put(10 + i, 19 + i, shade(acc, 0.7))
        rect(19, 28, 23, 32, shade(acc, 0.8))
    if "lantern" in ex:
        rect(24, 27, 27, 32, C("3a3a3a"))
        rect(25, 28, 26, 31, acc)
    # head
    rect(11, 7, 20, 17, skin)
    rect(10, 9, 21, 15, skin)
    # hair
    hs = ch["hair_style"]
    if hs != "bald":
        rect(10, 5, 21, 9, hair)
        rect(9, 7, 10, 13, hair)
        rect(21, 7, 22, 13, hair)
    if hs == "long":
        rect(8, 10, 10, 26, hair)
        rect(21, 10, 23, 26, hair)
    elif hs == "spiky":
        for x in range(9, 23, 3):
            put(x, 3, hair)
            rect(x, 4, x + 1, 5, hair)
    elif hs == "bun":
        rect(13, 1, 18, 5, hair)
    elif hs == "tied":
        rect(21, 9, 25, 11, hair)
        rect(24, 12, 25, 22, hair)
    # face
    rect(13, 11, 14, 12, C("1a1a2a"))
    rect(17, 11, 18, 12, C("1a1a2a"))
    put(15, 14, shade(skin, 0.75))
    put(16, 14, shade(skin, 0.75))
    if "beard" in ex:
        rect(11, 14, 20, 17, hair)
        rect(14, 14, 17, 14, shade(skin, 0.75))
    if "mask" in ex:
        rect(11, 13, 20, 17, C("2a2a2a"))
        rect(12, 13, 19, 13, acc)
    if "sunglasses" in ex:
        rect(12, 6, 19, 7, C("1a1a1a"))
    if "goggles" in ex:
        rect(11, 6, 20, 8, shade(acc, 0.8))
        rect(12, 6, 14, 7, C("a8e0ff"))
        rect(17, 6, 19, 7, C("a8e0ff"))
    # headwear
    if "cap" in ex:
        rect(10, 3, 21, 7, acc)
        rect(18, 7, 24, 8, shade(acc, 0.8))
        put(15, 5, C("f5f5f0"))
    if "strawhat" in ex:
        rect(6, 6, 25, 7, C("e8c870"))
        rect(11, 2, 20, 6, C("e8c870"))
        rect(11, 5, 20, 5, acc)
    if "headband" in ex:
        rect(10, 7, 21, 8, acc)
    if "helmet" in ex:
        col = C("ffd23f") if ch["key"] == "sandro" else (C("e8dcc0") if ch["key"] == "rocco" else C("8a8a8a"))
        rect(9, 2, 22, 7, col)
        rect(8, 7, 23, 8, shade(col, 0.85))
        if ch["key"] == "sandro":
            rect(14, 3, 17, 5, C("f5f5f0"))
        if ch["key"] == "draco":
            rect(7, 0, 8, 4, C("f5f5f0"))
            rect(23, 0, 24, 4, C("f5f5f0"))
    if "hood" in ex:
        rect(8, 3, 23, 9, top)
        rect(8, 9, 10, 18, top)
        rect(21, 9, 23, 18, top)
    if "crown" in ex:
        rect(11, 3, 20, 4, acc)
        for x in (11, 15, 16, 20):
            put(x, 2, acc)
    if "flowers" in ex:
        for x, c in ((10, acc), (13, C("f5f5f0")), (16, acc), (19, C("ffd23f")), (21, acc)):
            rect(x, 4, x + 1, 5, c)
    return im


def outline(im):
    w, h = im.size
    src = im.load()
    out = im.copy()
    o = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0 and any(
                    0 <= x + dx < w and 0 <= y + dy < h and src[x + dx, y + dy][3]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                o[x, y] = (30, 26, 40, 255)
    return out


def main():
    scale, cols = 4, 4
    cell_w, cell_h = 470, 300
    rows = (len(CHARACTERS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w + 40, rows * cell_h + 110), (250, 246, 236))
    d = ImageDraw.Draw(sheet)
    title = ImageFont.truetype(FONT_B, 34)
    f_name = ImageFont.truetype(FONT_B, 22)
    f_role = ImageFont.truetype(FONT, 16)
    f_text = ImageFont.truetype(FONT, 15)
    d.text((20, 20), "Pokémon Legenden Haluna – Figuren-Konzept", font=title, fill=(40, 60, 90))
    d.text((22, 66), "Entwurf zum Absegnen: Aussehen, Farbpalette und Pixel-Vorschau je Figur",
           font=f_role, fill=(90, 90, 90))
    for i, ch in enumerate(CHARACTERS):
        cx, cy = 20 + (i % cols) * cell_w, 100 + (i // cols) * cell_h
        d.rounded_rectangle([cx, cy, cx + cell_w - 16, cy + cell_h - 16], 14, fill=(255, 255, 255),
                            outline=(210, 200, 180), width=2)
        fig = outline(draw_figure(ch)).resize((32 * scale, 48 * scale), Image.NEAREST)
        sheet.paste(fig, (cx + 12, cy + 50), fig)
        d.text((cx + 16, cy + 12), ch["name"], font=f_name, fill=(30, 30, 50))
        d.text((cx + 16 + d.textlength(ch["name"], font=f_name) + 10, cy + 18), ch["role"],
               font=f_role, fill=(120, 110, 100))
        # palette
        sw = [ch["skin"], ch["hair"], ch["top"], ch["bottom"], ch["shoes"], ch["accent"]]
        for k, c in enumerate(sw):
            x0 = cx + 160 + k * 26
            d.rectangle([x0, cy + 54, x0 + 20, cy + 74], fill=c, outline=(80, 80, 80))
        y = cy + 88
        for line in textwrap.wrap(ch["text"], 34):
            d.text((cx + 160, y), line, font=f_text, fill=(50, 50, 60))
            y += 20
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
