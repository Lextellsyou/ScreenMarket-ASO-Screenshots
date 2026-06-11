#!/usr/bin/env python3
"""Render App Store screenshot PNGs from a ScreenMarket JSON config."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError as exc:
    raise SystemExit(
        "Pillow is required. Install with: python3 -m pip install Pillow"
    ) from exc


DEFAULT_WIDTH = 1284
DEFAULT_HEIGHT = 2778
DEFAULT_THEME = "#2f80ed"


def parse_hex_color(value: str, fallback: str = DEFAULT_THEME) -> tuple[int, int, int]:
    text = (value or fallback).strip().lstrip("#")
    if len(text) == 3:
        text = "".join(char * 2 for char in text)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", text):
        text = fallback.lstrip("#")
    return tuple(int(text[index : index + 2], 16) for index in (0, 2, 4))


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[index] + (b[index] - a[index]) * t) for index in range(3))


def find_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    if bold:
        candidates = [
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Black.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/HelveticaNeue.ttc",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
            "/Library/Fonts/Arial Unicode.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        if not path:
            continue
        try:
            return ImageFont.truetype(path, size)
        except Exception:  # noqa: BLE001
            continue
    return ImageFont.load_default()


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    max_size: int,
    min_size: int,
    bold: bool = False,
) -> ImageFont.ImageFont:
    for size in range(max_size, min_size - 1, -2):
        font = find_font(size, bold=bold)
        if text_width(draw, text, font) <= max_width:
            return font
    return find_font(min_size, bold=bold)


def wrap_text(
    draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int
) -> list[str]:
    text = str(text or "")
    tokens = re.split(r"(\s+)", text) if " " in text else list(text)
    lines: list[str] = []
    line = ""
    for token in tokens:
        candidate = line + token
        if line and text_width(draw, candidate, font) > max_width:
            lines.append(line.rstrip())
            line = token.lstrip()
        else:
            line = candidate
    if line:
        lines.append(line.rstrip())
    return lines or [""]


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    center_x: int,
    center_y: int,
    max_width: int,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    line_height: int,
    stroke_width: int = 0,
) -> None:
    lines = wrap_text(draw, text, font, max_width)
    total_height = line_height * len(lines)
    y = center_y - total_height / 2
    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        x = center_x - (box[2] - box[0]) / 2
        draw.text((x, y), line, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=fill)
        y += line_height


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask


def paste_cover(base: Image.Image, image: Image.Image, box: tuple[int, int, int, int], radius: int) -> None:
    x, y, width, height = box
    src = image.convert("RGB")
    source_ratio = src.width / src.height
    target_ratio = width / height
    if source_ratio > target_ratio:
        crop_width = round(src.height * target_ratio)
        left = (src.width - crop_width) // 2
        src = src.crop((left, 0, left + crop_width, src.height))
    else:
        crop_height = round(src.width / target_ratio)
        top = (src.height - crop_height) // 2
        src = src.crop((0, top, src.width, top + crop_height))
    resized = src.resize((width, height), Image.Resampling.LANCZOS)
    base.paste(resized, (x, y), rounded_mask((width, height), radius))


def draw_background(image: Image.Image, theme: tuple[int, int, int]) -> None:
    width, height = image.size
    pixels = image.load()
    top = mix((255, 255, 255), theme, 0.15)
    mid = mix((250, 252, 255), theme, 0.04)
    bottom = mix((255, 255, 255), theme, 0.24)

    for y in range(height):
        t = y / max(height - 1, 1)
        if t < 0.48:
            color = mix(top, mid, t / 0.48)
        else:
            color = mix(mid, bottom, (t - 0.48) / 0.52)
        for x in range(width):
            pixels[x, y] = color

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    band_height = int(height * 0.42)
    for y in range(band_height):
        alpha = round(22 * (1 - y / band_height))
        draw.line((0, y, width, y), fill=(*theme, alpha))

    for index in range(6):
        y = int(height * 0.08 + index * height * 0.055)
        points = cubic_points(
            (-width * 0.1, y),
            (width * 0.22, y - 80),
            (width * 0.62, y + 120),
            (width * 1.1, y - 30),
        )
        draw.line(points, fill=(*theme, 22), width=max(2, int(width * 0.003)))

    gap = int(width * 0.07)
    for x in range(gap, width, gap):
        draw.line((x, 0, x, int(height * 0.28)), fill=(23, 23, 23, 8), width=1)
    for y in range(gap, int(height * 0.28), gap):
        draw.line((0, y, width, y), fill=(23, 23, 23, 8), width=1)
    image.alpha_composite(overlay)


def cubic_points(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    steps: int = 80,
) -> list[tuple[int, int]]:
    points = []
    for index in range(steps + 1):
        t = index / steps
        x = (
            (1 - t) ** 3 * p0[0]
            + 3 * (1 - t) ** 2 * t * p1[0]
            + 3 * (1 - t) * t**2 * p2[0]
            + t**3 * p3[0]
        )
        y = (
            (1 - t) ** 3 * p0[1]
            + 3 * (1 - t) ** 2 * t * p1[1]
            + 3 * (1 - t) * t**2 * p2[1]
            + t**3 * p3[1]
        )
        points.append((round(x), round(y)))
    return points


def draw_text_block(draw: ImageDraw.ImageDraw, width: int, item: dict[str, Any]) -> None:
    headline = str(item.get("headline") or "核心卖点")
    subheadline = str(item.get("subheadline") or "清晰展示你的 App 价值")
    max_width = round(width * 0.84)

    headline_font = fit_font(
        draw,
        headline,
        max_width,
        round(width * 0.118),
        round(width * 0.072),
        bold=True,
    )
    subtitle_font = fit_font(
        draw,
        subheadline,
        max_width,
        round(width * 0.054),
        round(width * 0.036),
        bold=False,
    )

    draw_centered_text(
        draw,
        headline,
        width // 2,
        round(width * 0.205),
        max_width,
        headline_font,
        (23, 23, 23),
        round(width * 0.122),
        stroke_width=max(1, round(width * 0.002)),
    )
    draw_centered_text(
        draw,
        subheadline,
        width // 2,
        round(width * 0.332),
        max_width,
        subtitle_font,
        (82, 72, 65),
        round(width * 0.064),
    )


def draw_phone(
    canvas: Image.Image,
    item: dict[str, Any],
    app_name: str,
    frame_color: str,
    theme: tuple[int, int, int],
    config_path: Path,
) -> None:
    width, height = canvas.size
    phone_width = min(round(width * 0.82), 1070)
    phone_height = round(phone_width * 2.08)
    phone_x = round((width - phone_width) / 2)
    phone_y = round(height * 0.318)
    radius = round(phone_width * 0.108)
    bezel = round(phone_width * 0.035)
    screen_x = phone_x + bezel
    screen_y = phone_y + bezel
    screen_width = phone_width - bezel * 2
    screen_height = phone_height - bezel * 2
    screen_radius = round(radius * 0.78)

    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        (phone_x, phone_y, phone_x + phone_width, phone_y + phone_height),
        radius=radius,
        fill=(*mix((0, 0, 0), theme, 0.18), 42),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(round(phone_width * 0.045)))
    canvas.alpha_composite(shadow)

    draw = ImageDraw.Draw(canvas, "RGBA")
    frame_fill = (248, 248, 247, 255) if frame_color == "white" else (7, 7, 7, 255)
    draw.rounded_rectangle(
        (phone_x, phone_y, phone_x + phone_width, phone_y + phone_height),
        radius=radius,
        fill=frame_fill,
    )

    screenshot_path = str(item.get("screenshotPath") or "").strip()
    screenshot = load_screenshot(screenshot_path, config_path)
    if screenshot:
        paste_cover(canvas, screenshot, (screen_x, screen_y, screen_width, screen_height), screen_radius)
    else:
        placeholder = make_placeholder_screen(
            (screen_width, screen_height),
            app_name,
            str(item.get("headline") or "核心卖点"),
            str(item.get("recommendedScreen") or "页面截图"),
            theme,
        )
        canvas.paste(placeholder, (screen_x, screen_y), rounded_mask((screen_width, screen_height), screen_radius))

    stroke = (30, 30, 30, 42) if frame_color == "white" else (0, 0, 0, 96)
    draw.rounded_rectangle(
        (phone_x, phone_y, phone_x + phone_width, phone_y + phone_height),
        radius=radius,
        outline=stroke,
        width=max(2, round(phone_width * 0.006)),
    )


def load_screenshot(value: str, config_path: Path) -> Image.Image | None:
    if not value:
        return None
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = config_path.parent / path
    if not path.exists():
        return None
    try:
        return Image.open(path).convert("RGB")
    except Exception:  # noqa: BLE001
        return None


def make_placeholder_screen(
    size: tuple[int, int],
    app_name: str,
    headline: str,
    screen_name: str,
    theme: tuple[int, int, int],
) -> Image.Image:
    width, height = size
    image = Image.new("RGB", size, (251, 251, 250))
    draw = ImageDraw.Draw(image, "RGBA")
    title_font = find_font(round(width * 0.072), bold=True)
    card_font = find_font(round(width * 0.05), bold=True)

    draw.text((round(width * 0.08), round(height * 0.095)), app_name, font=title_font, fill=(23, 23, 23))
    draw_card(draw, width * 0.08, height * 0.17, width * 0.84, height * 0.18, mix((255, 240, 231), theme, 0.08), headline, card_font)
    draw_card(draw, width * 0.08, height * 0.39, width * 0.39, height * 0.14, (234, 247, 240), "概览", card_font)
    draw_card(draw, width * 0.53, height * 0.39, width * 0.39, height * 0.14, (238, 242, 255), "趋势", card_font)
    draw_card(draw, width * 0.08, height * 0.58, width * 0.84, height * 0.2, (247, 244, 240), screen_name, card_font)

    draw.arc(
        (
            round(width * 0.38),
            round(height * 0.43),
            round(width * 0.62),
            round(height * 0.55),
        ),
        start=0,
        end=280,
        fill=(*theme, 255),
        width=max(8, round(width * 0.022)),
    )
    return image


def draw_card(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    width: float,
    height: float,
    color: tuple[int, int, int],
    title: str,
    font: ImageFont.ImageFont,
) -> None:
    box = (round(x), round(y), round(x + width), round(y + height))
    draw.rounded_rectangle(box, radius=round(width * 0.055), fill=(*color, 255))
    draw.text(
        (round(x + width * 0.08), round(y + height * 0.38)),
        str(title)[:12],
        font=font,
        fill=(23, 23, 23),
    )


def render_item(
    config: dict[str, Any],
    item: dict[str, Any],
    out_dir: Path,
    index: int,
    config_path: Path,
) -> dict[str, Any]:
    width = int(config.get("width") or DEFAULT_WIDTH)
    height = int(config.get("height") or DEFAULT_HEIGHT)
    theme = parse_hex_color(str(config.get("themeColor") or DEFAULT_THEME))
    frame_color = str(config.get("frameColor") or "black").lower()
    app_name = str(config.get("appName") or "我的 App")

    canvas = Image.new("RGBA", (width, height), (255, 255, 255, 255))
    draw_background(canvas, theme)
    draw = ImageDraw.Draw(canvas, "RGBA")
    draw_text_block(draw, width, item)
    draw_phone(canvas, item, app_name, frame_color, theme, config_path)

    output_name = str(item.get("outputName") or make_output_name(item, index))
    if not output_name.lower().endswith(".png"):
        output_name += ".png"
    out_path = out_dir / output_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, "PNG", optimize=True)
    return {
        "index": index + 1,
        "headline": item.get("headline", ""),
        "path": str(out_path),
        "width": width,
        "height": height,
    }


def make_output_name(item: dict[str, Any], index: int) -> str:
    text = str(item.get("headline") or "screenshot").lower()
    slug = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text, flags=re.UNICODE).strip("-")
    return f"{index + 1:02d}-{slug or 'screenshot'}.png"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", help="Render config JSON.")
    parser.add_argument("--out", default="", help="Output directory. Overrides config outputDir.")
    args = parser.parse_args()

    config_path = Path(args.config).expanduser().resolve()
    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    items = config.get("items") or []
    if not isinstance(items, list) or not items:
        print("Config must include a non-empty items array.", file=sys.stderr)
        return 2

    out_dir = Path(args.out or config.get("outputDir") or "output/appstore-screenshots").expanduser()
    if not out_dir.is_absolute():
        out_dir = Path.cwd() / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = [render_item(config, item, out_dir, index, config_path) for index, item in enumerate(items)]
    manifest = {"outputs": outputs}
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
