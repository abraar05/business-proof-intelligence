"""Generate the Windows icon and installer artwork for BPI.

Run with the build virtual environment:
    .buildvenv\\Scripts\\python.exe desktop\\make_assets.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for candidate in (Path(r"C:\Windows\Fonts") / name, Path(name)):
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default(size=size)


def _linear_gradient(size: tuple[int, int], stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    width, height = size
    y = np.linspace(0.0, 1.0, height)[:, None]
    positions = np.array([stop[0] for stop in stops])
    colors = np.array([stop[1] for stop in stops], dtype=float)
    channels = []
    for channel in range(3):
        channels.append(np.interp(y, positions, colors[:, channel]).astype(np.uint8))
    row = np.stack(channels, axis=-1)  # h x 1 x 3
    return Image.fromarray(np.repeat(row, width, axis=1), "RGB").convert("RGBA")


def _rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def _icon(px: int = 1024) -> Image.Image:
    canvas = Image.new("RGBA", (px, px), (0, 0, 0, 0))

    # Card background with a cool, deep gradient.
    background = _linear_gradient((px, px), [
        (0.0, (12, 24, 42)),
        (0.52, (8, 17, 31)),
        (1.0, (6, 12, 23)),
    ])
    mask = _rounded_mask(px, int(px * 0.235))
    canvas.paste(background, (0, 0), mask)

    # Soft blue aura.
    aura = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    ad.ellipse(
        (-int(px * 0.22), -int(px * 0.30), int(px * 0.70), int(px * 0.62)),
        fill=(56, 189, 248, 46),
    )
    aura = aura.filter(ImageFilter.GaussianBlur(px * 0.09))
    canvas.alpha_composite(Image.composite(aura, Image.new("RGBA", aura.size), mask))

    # Border highlight.
    border = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle(
        (int(px * 0.012), int(px * 0.012), px - int(px * 0.012), px - int(px * 0.012)),
        radius=int(px * 0.225), outline=(56, 189, 248, 72), width=max(2, int(px * 0.006)),
    )
    canvas.alpha_composite(Image.composite(border, Image.new("RGBA", border.size), mask))

    # Shield.
    s = px / 1024.0
    shield = [
        (512 * s, 150 * s),
        (812 * s, 262 * s),
        (798 * s, 566 * s),
        (760 * s, 690 * s),
        (674 * s, 784 * s),
        (512 * s, 872 * s),
        (350 * s, 784 * s),
        (264 * s, 690 * s),
        (226 * s, 566 * s),
        (212 * s, 262 * s),
    ]
    shield_layer = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    shield_grad = _linear_gradient((px, px), [
        (0.0, (56, 189, 248)),
        (0.55, (129, 140, 248)),
        (1.0, (99, 102, 241)),
    ])
    shield_mask = Image.new("L", (px, px), 0)
    ImageDraw.Draw(shield_mask).polygon(shield, fill=255)
    shield_layer.paste(shield_grad, (0, 0), shield_mask)

    glow = shield_layer.filter(ImageFilter.GaussianBlur(px * 0.035))
    canvas.alpha_composite(glow)

    # Inner shadow at the base of the shield.
    shade = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    ImageDraw.Draw(shade).polygon(shield, fill=(4, 12, 24, 34))
    shade = shade.filter(ImageFilter.GaussianBlur(px * 0.012))
    shade.putalpha(shade.getchannel("A").point(lambda value: value // 2))
    canvas.alpha_composite(shade)

    canvas.alpha_composite(shield_layer)

    # Inner rim.
    rim = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    inner = [(int(x * 0.965 + 512 * s * 0.035), int(y * 0.965 + 512 * s * 0.035)) for x, y in shield]
    ImageDraw.Draw(rim).line(inner + [inner[0]], fill=(255, 255, 255, 46), width=max(2, int(4 * s)), joint="curve")
    canvas.alpha_composite(rim)

    # Check mark, with a soft light bloom.
    check_points = [(392 * s, 510 * s), (474 * s, 594 * s), (646 * s, 408 * s)]
    check = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    cd = ImageDraw.Draw(check)
    cd.line(check_points, fill=(244, 251, 255, 255), width=int(66 * s), joint="curve")
    for x, y in (check_points[0], check_points[-1]):
        cd.ellipse((x - 33 * s, y - 33 * s, x + 33 * s, y + 33 * s), fill=(244, 251, 255, 255))
    bloom = check.filter(ImageFilter.GaussianBlur(px * 0.04))
    canvas.alpha_composite(bloom)
    canvas.alpha_composite(check)

    # Very subtle top sheen.
    sheen = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).ellipse(
        (int(px * 0.08), -int(px * 0.42), int(px * 0.92), int(px * 0.30)),
        fill=(255, 255, 255, 16),
    )
    sheen = sheen.filter(ImageFilter.GaussianBlur(px * 0.05))
    canvas.alpha_composite(Image.composite(sheen, Image.new("RGBA", sheen.size), mask))

    return canvas


def _wizard_large() -> Image.Image:
    width, height = 164, 314
    image = _linear_gradient((width, height), [
        (0.0, (11, 24, 42)),
        (0.55, (8, 18, 32)),
        (1.0, (6, 12, 23)),
    ])

    aura = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(aura).ellipse((-56, -70, 150, 146), fill=(56, 189, 248, 58))
    image.alpha_composite(aura.filter(ImageFilter.GaussianBlur(26)))

    icon = _icon(512).resize((84, 84), Image.LANCZOS)
    image.alpha_composite(icon, ((width - 84) // 2, 34))

    draw = ImageDraw.Draw(image)
    bold = _font("segoeuib.ttf", 15)
    small = _font("segoeui.ttf", 8)
    tiny = _font("segoeui.ttf", 7)

    draw.text((width // 2, 136), "BUSINESS", font=bold, fill=(230, 238, 251), anchor="ma")
    draw.text((width // 2, 153), "PROOF", font=bold, fill=(56, 189, 248), anchor="ma")
    draw.text((width // 2, 170), "INTELLIGENCE", font=bold, fill=(230, 238, 251), anchor="ma")

    draw.line((36, 194, width - 36, 194), fill=(30, 51, 80), width=1)

    for index, line in enumerate(("Verified records.", "Traceable proof.", "Fully local.")):
        draw.text((width // 2, 210 + index * 14), line, font=small, fill=(142, 163, 194), anchor="ma")

    draw.text((width // 2, height - 18), "BPI  ·  1.0.0", font=tiny, fill=(75, 95, 126), anchor="ma")
    return image.convert("RGB")


def _wizard_small() -> Image.Image:
    image = _icon(256).resize((55, 55), Image.LANCZOS)
    background = Image.new("RGB", (55, 55), (8, 18, 32))
    background.paste(image, (0, 0), image)
    return background


def main() -> None:
    icon = _icon(1024)
    icon.save(ASSETS / "bpi-1024.png")
    sizes = [256, 128, 64, 48, 32, 24, 16]
    icon.save(
        ASSETS / "bpi.ico",
        format="ICO",
        sizes=[(size, size) for size in sizes],
    )
    _wizard_large().save(ASSETS / "wizard-large.bmp", format="BMP")
    _wizard_small().save(ASSETS / "wizard-small.bmp", format="BMP")
    print("Wrote", ASSETS / "bpi.ico")
    print("Wrote", ASSETS / "wizard-large.bmp")
    print("Wrote", ASSETS / "wizard-small.bmp")


if __name__ == "__main__":
    main()
