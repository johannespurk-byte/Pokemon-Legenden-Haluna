"""Renders a contact sheet of all Haluna Pokémon views (for checking the art)."""
import sys
from PIL import Image
from engine import render, to_image
import mons

out = sys.argv[1] if len(sys.argv) > 1 else 'haluna_mons_preview.png'
Z = 4
rows = []
for m in mons.MONS:
    tiles = []
    for pal in (m.palette, m.shiny):
        for view in ('front', 'back'):
            if view not in m.views:
                continue
            for f in (0, 1) if view == 'front' else (0,):
                px = render(m.views[view](f), m.regions, 64, shift=m.shift.get(f))
                tiles.append(to_image(px, pal).convert('RGB'))
    rows.append(tiles)
w = max(len(r) for r in rows) * 64
sheet = Image.new('RGB', (w, 64 * len(rows)), (60, 60, 60))
for j, r in enumerate(rows):
    for i, t in enumerate(r):
        sheet.paste(t, (i * 64, j * 64))
sheet = sheet.resize((sheet.width * Z, sheet.height * Z), Image.NEAREST)
sheet.save(out)
