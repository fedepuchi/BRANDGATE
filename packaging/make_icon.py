"""Genera el icono de BrandGate: una M hecha con dos arcos (dos puertas), la segunda en ámbar, sobre azul oscuro.

    uv run --no-project --with pillow python packaging/make_icon.py

La geometría es la de docs/assets/logo/brandgate-simbolo.svg (lienzo de 160 x 160). Salen .png y .ico.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
BRAND = (30, 58, 138, 255)  # #1e3a8a
INK = (255, 255, 255, 255)
ACCENT = (245, 165, 36, 255)  # #f5a524


def half_circle(cx: float, cy: float, r: float) -> list[tuple[float, float]]:
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(180, 361, 2)]


# Dos puertas: el primer arco y la pata del medio en blanco; el segundo arco y la pata derecha en ámbar.
WHITE = [(42, 110), (42, 72), *half_circle(61, 72, 19), (80, 110)]
AMBER = [(80, 72), *half_circle(99, 72, 19), (118, 110)]


def draw(size: int, stroke: float = 9) -> Image.Image:
    k = 4
    s = size * k
    u = s / 160
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(36 * u), fill=BRAND)
    width = int(stroke * u)
    for points, color in ((WHITE, INK), (AMBER, ACCENT)):
        pts = [(x * u, y * u) for x, y in points]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):  # un pincel redondo a lo largo del trazo
            steps = max(int(math.dist((x0, y0), (x1, y1)) / (width / 10)), 1)
            for i in range(steps + 1):
                x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
                d.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=color)
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    draw(1024).save(HERE / "brandgate.png")
    draw(256, stroke=12).save(HERE / "brandgate.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
    print("Icono generado en", HERE)


if __name__ == "__main__":
    main()
