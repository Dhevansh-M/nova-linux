#!/usr/bin/env python3
"""Generate original NOVA Linux visual assets (SVG logos, wallpapers, GRUB, Plymouth, Calamares)."""

import math
import os
import subprocess
from pathlib import Path

import cairo
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(os.environ.get("NOVA_ROOT", "/work"))
CHROOT = ROOT / "config" / "includes.chroot"
BINARY = ROOT / "config" / "includes.binary"


NOVA_LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E2440"/>
      <stop offset="50%" stop-color="#2A2356"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>
    <linearGradient id="starGrad" x1="15%" y1="10%" x2="85%" y2="90%">
      <stop offset="0%" stop-color="#64D2FF"/>
      <stop offset="50%" stop-color="#5E5CE6"/>
      <stop offset="100%" stop-color="#BF5AF2"/>
    </linearGradient>
    <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#70D7FF" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#AF52DE" stop-opacity="0.4"/>
    </linearGradient>
  </defs>
  <rect x="16" y="16" width="224" height="224" rx="54" fill="url(#bgGrad)"/>
  <rect x="18" y="18" width="220" height="220" rx="52" fill="none" stroke="rgba(255,255,255,0.16)" stroke-width="2"/>
  <circle cx="128" cy="128" r="68" fill="none" stroke="url(#ringGrad)" stroke-width="5"/>
  <path d="M128 46 C135 98, 158 121, 210 128 C158 135, 135 158, 128 210 C121 158, 98 135, 46 128 C98 121, 121 98, 128 46 Z" fill="url(#starGrad)"/>
  <circle cx="128" cy="128" r="14" fill="#FFFFFF" fill-opacity="0.92"/>
</svg>
"""


NOVA_LAUNCHER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#64D2FF"/>
      <stop offset="55%" stop-color="#5E5CE6"/>
      <stop offset="100%" stop-color="#BF5AF2"/>
    </linearGradient>
  </defs>
  <circle cx="32" cy="32" r="24" fill="none" stroke="url(#g)" stroke-width="2.5" opacity="0.85"/>
  <path d="M32 9 C34.5 24, 40 29.5, 55 32 C40 34.5, 34.5 40, 32 55 C29.5 40, 24 34.5, 9 32 C24 29.5, 29.5 24, 32 9 Z" fill="url(#g)"/>
  <circle cx="32" cy="32" r="4" fill="#FFFFFF"/>
</svg>
"""


def write_svg_and_png(svg_text: str, svg_path: Path, png_outputs: list[tuple[Path, int]]):
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg_text, encoding="utf-8")
    for png_path, size in png_outputs:
        png_path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png_path)],
            check=True,
        )


def render_wallpaper(path: Path, width: int, height: int, palette: dict):
    """Render a smooth, macOS-inspired layered abstract ribbon & aurora wallpaper using Cairo."""
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Base multi-stop diagonal background gradient
    bg = cairo.LinearGradient(0, 0, width, height)
    for stop, (r, g, b) in palette["bg"]:
        bg.add_color_stop_rgb(stop, r, g, b)
    ctx.set_source(bg)
    ctx.paint()

    # Soft radial ambient glows
    for cx_f, cy_f, rad_f, (r, g, b, a) in palette["glows"]:
        rg = cairo.RadialGradient(
            width * cx_f, height * cy_f, 0,
            width * cx_f, height * cy_f, width * rad_f,
        )
        rg.add_color_stop_rgba(0.0, r, g, b, a)
        rg.add_color_stop_rgba(0.55, r, g, b, a * 0.35)
        rg.add_color_stop_rgba(1.0, r, g, b, 0.0)
        ctx.set_source(rg)
        ctx.paint()

    # Flowing layered translucent ribbons
    for idx, wave in enumerate(palette["waves"]):
        y_base = height * wave["y"]
        amp = height * wave["amp"]
        phase = wave["phase"]

        ctx.new_path()
        ctx.move_to(0, height)
        steps = 80
        for i in range(steps + 1):
            t = i / steps
            x = t * width
            y = (
                y_base
                + math.sin(t * math.pi * 2.1 + phase) * amp
                + math.cos(t * math.pi * 3.4 - phase * 0.7) * (amp * 0.45)
            )
            ctx.line_to(x, y)
        ctx.line_to(width, height)
        ctx.close_path()

        wg = cairo.LinearGradient(0, y_base - amp, width, height)
        r1, g1, b1, a1 = wave["c1"]
        r2, g2, b2, a2 = wave["c2"]
        wg.add_color_stop_rgba(0.0, r1, g1, b1, a1)
        wg.add_color_stop_rgba(1.0, r2, g2, b2, a2)
        ctx.set_source(wg)
        ctx.fill()

        # Crisp subtle top highlight rim
        ctx.new_path()
        for i in range(steps + 1):
            t = i / steps
            x = t * width
            y = (
                y_base
                + math.sin(t * math.pi * 2.1 + phase) * amp
                + math.cos(t * math.pi * 3.4 - phase * 0.7) * (amp * 0.45)
            )
            if i == 0:
                ctx.move_to(x, y)
            else:
                ctx.line_to(x, y)
        ctx.set_source_rgba(1, 1, 1, wave.get("rim", 0.14))
        ctx.set_line_width(max(1.5, width / 900.0))
        ctx.stroke()

    path.parent.mkdir(parents=True, exist_ok=True)
    raw_png = path.with_suffix(".raw.png")
    surface.write_to_png(str(raw_png))

    # Gentle gaussian soften on background + subtle vignette polish via Pillow
    img = Image.open(raw_png).convert("RGB")
    img.save(path, format="PNG", optimize=True)
    raw_png.unlink(missing_ok=True)


def render_grub_box_assets(grub_dir: Path):
    """Create sleek rounded selection & box PNGs for GRUB theme."""
    grub_dir.mkdir(parents=True, exist_ok=True)
    # 9-slice style selection bar (select_c.png)
    sel = Image.new("RGBA", (32, 42), (94, 92, 230, 175))
    sel.save(grub_dir / "select_c.png")

    # Menu box backdrop (terminal/menu_c.png)
    box = Image.new("RGBA", (32, 32), (14, 18, 32, 185))
    box.save(grub_dir / "menu_c.png")


def render_plymouth_assets(ply_dir: Path):
    """Generate Plymouth progress bar and watermark graphics."""
    ply_dir.mkdir(parents=True, exist_ok=True)
    # Progress bar track
    track = Image.new("RGBA", (260, 6), (255, 255, 255, 38))
    mask = Image.new("L", (260, 6), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, 259, 5), radius=3, fill=255)
    track.putalpha(mask.point(lambda p: int(p * 0.22)))
    track.save(ply_dir / "progress_bar_bg.png")

    # Progress bar fill
    fill = Image.new("RGBA", (260, 6), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(fill)
    for x in range(260):
        t = x / 259.0
        r = int(100 + (94 - 100) * t + (191 - 94) * max(0.0, t - 0.5) * 2)
        g = int(210 + (92 - 210) * t)
        b = int(255 + (242 - 255) * max(0.0, t - 0.5) * 2)
        fdraw.line([(x, 0), (x, 5)], fill=(r, g, b, 245))
    fill.putalpha(mask)
    fill.save(ply_dir / "progress_bar_fg.png")

    # Password entry box
    pbox = Image.new("RGBA", (320, 40), (22, 27, 45, 220))
    pdraw = ImageDraw.Draw(pbox)
    pdraw.rounded_rectangle((0, 0, 319, 39), radius=10, outline=(100, 210, 255, 160), width=2)
    pbox.save(ply_dir / "entry.png")

    # Bullet dot
    bullet = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bullet)
    bdraw.ellipse((1, 1, 8, 8), fill=(240, 246, 255, 240))
    bullet.save(ply_dir / "bullet.png")


def main():
    # 1. Logos & Icons
    logo_svg = CHROOT / "usr/share/icons/hicolor/scalable/apps/nova-logo.svg"
    write_svg_and_png(
        NOVA_LOGO_SVG,
        logo_svg,
        [
            (CHROOT / "usr/share/pixmaps/nova-logo.png", 128),
            (CHROOT / "usr/share/pixmaps/nova-logo-small.png", 48),
            (CHROOT / "usr/share/plymouth/themes/nova/nova-logo.png", 144),
            (CHROOT / "boot/grub/themes/nova/nova-logo.png", 96),
            (BINARY / "boot/grub/themes/nova/nova-logo.png", 96),
            (CHROOT / "etc/calamares/branding/nova/nova-logo.png", 128),
        ],
    )

    launcher_svg = CHROOT / "usr/share/icons/hicolor/scalable/apps/nova-launcher.svg"
    write_svg_and_png(
        NOVA_LAUNCHER_SVG,
        launcher_svg,
        [
            (CHROOT / "usr/share/pixmaps/nova-launcher.png", 64),
        ],
    )

    # 2. Original macOS-Inspired Wallpapers (1920x1080)
    palettes = {
        "nova-horizon-light.png": {
            "bg": [(0.0, (0.86, 0.92, 0.99)), (0.5, (0.82, 0.85, 0.98)), (1.0, (0.93, 0.86, 0.96))],
            "glows": [
                (0.22, 0.25, 0.55, (0.45, 0.78, 1.0, 0.45)),
                (0.78, 0.30, 0.50, (0.72, 0.55, 0.98, 0.35)),
                (0.50, 0.75, 0.60, (0.35, 0.85, 0.88, 0.32)),
            ],
            "waves": [
                {"y": 0.42, "amp": 0.08, "phase": 0.3, "c1": (0.36, 0.62, 0.98, 0.30), "c2": (0.58, 0.48, 0.95, 0.22), "rim": 0.35},
                {"y": 0.58, "amp": 0.09, "phase": 1.6, "c1": (0.28, 0.75, 0.92, 0.34), "c2": (0.42, 0.45, 0.92, 0.30), "rim": 0.30},
                {"y": 0.74, "amp": 0.07, "phase": 3.1, "c1": (0.46, 0.48, 0.94, 0.36), "c2": (0.74, 0.52, 0.96, 0.28), "rim": 0.24},
            ],
        },
        "nova-horizon-dark.png": {
            "bg": [(0.0, (0.04, 0.06, 0.13)), (0.5, (0.07, 0.08, 0.20)), (1.0, (0.05, 0.11, 0.22))],
            "glows": [
                (0.24, 0.28, 0.50, (0.24, 0.56, 0.98, 0.34)),
                (0.76, 0.24, 0.45, (0.68, 0.30, 0.94, 0.28)),
                (0.52, 0.78, 0.55, (0.16, 0.76, 0.82, 0.24)),
            ],
            "waves": [
                {"y": 0.44, "amp": 0.085, "phase": 0.5, "c1": (0.20, 0.45, 0.95, 0.26), "c2": (0.45, 0.25, 0.85, 0.20), "rim": 0.18},
                {"y": 0.60, "amp": 0.095, "phase": 1.9, "c1": (0.12, 0.68, 0.88, 0.28), "c2": (0.28, 0.32, 0.82, 0.28), "rim": 0.16},
                {"y": 0.76, "amp": 0.07, "phase": 3.4, "c1": (0.36, 0.24, 0.78, 0.34), "c2": (0.08, 0.12, 0.26, 0.45), "rim": 0.12},
            ],
        },
        "nova-aurora.png": {
            "bg": [(0.0, (0.03, 0.08, 0.12)), (0.5, (0.05, 0.13, 0.19)), (1.0, (0.08, 0.07, 0.18))],
            "glows": [
                (0.30, 0.32, 0.52, (0.14, 0.86, 0.72, 0.30)),
                (0.75, 0.35, 0.48, (0.44, 0.42, 0.96, 0.28)),
                (0.50, 0.82, 0.50, (0.10, 0.54, 0.86, 0.22)),
            ],
            "waves": [
                {"y": 0.40, "amp": 0.09, "phase": 0.9, "c1": (0.12, 0.82, 0.72, 0.22), "c2": (0.30, 0.48, 0.94, 0.18), "rim": 0.18},
                {"y": 0.57, "amp": 0.08, "phase": 2.4, "c1": (0.16, 0.62, 0.88, 0.26), "c2": (0.46, 0.32, 0.88, 0.24), "rim": 0.14},
                {"y": 0.74, "amp": 0.06, "phase": 4.0, "c1": (0.08, 0.22, 0.38, 0.42), "c2": (0.04, 0.07, 0.14, 0.55), "rim": 0.10},
            ],
        },
    }

    bg_dir = CHROOT / "usr/share/backgrounds/nova"
    for fname, pal in palettes.items():
        render_wallpaper(bg_dir / fname, 1920, 1080, pal)

    # Copy dark wallpaper for GRUB & Calamares welcome banner
    grub_bg = Image.open(bg_dir / "nova-horizon-dark.png")
    for gdir in [CHROOT / "boot/grub/themes/nova", BINARY / "boot/grub/themes/nova"]:
        gdir.mkdir(parents=True, exist_ok=True)
        grub_bg.save(gdir / "background.png", optimize=True)
        render_grub_box_assets(gdir)

    cal_banner = grub_bg.resize((960, 540), Image.Resampling.LANCZOS)
    cal_banner.save(CHROOT / "etc/calamares/branding/nova/banner.png", optimize=True)

    # 3. Plymouth assets
    render_plymouth_assets(CHROOT / "usr/share/plymouth/themes/nova")
    print("NOVA Linux assets generated successfully.")


if __name__ == "__main__":
    main()
