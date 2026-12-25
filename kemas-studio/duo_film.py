"""Make film-scene pictures (1254-unit square, 2.4x) from front-and-back cutouts: python3 duo_film.py uniten utm26"""
import sys
from PIL import Image
for n in sys.argv[1:]:
    m = Image.open(f"out/cut/{n}-duo.png").convert("RGBA"); k = 3010 / max(1254, *m.size)
    m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS); q = Image.new("RGBA", (3010, 3010))
    q.paste(m, ((3010 - m.width) // 2, (3010 - m.height) // 2), m); q.save(f"out/cut/{n}-film.png")
