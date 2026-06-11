#!/usr/bin/env python3
"""Inspect app screen captures for ASO screenshot generation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageStat
except ImportError as exc:
    raise SystemExit(
        "Pillow is required. Install with: python3 -m pip install Pillow"
    ) from exc


SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def collect_paths(inputs: list[str]) -> list[Path]:
    paths: list[Path] = []
    for value in inputs:
        path = Path(value).expanduser()
        if path.is_dir():
            paths.extend(
                item
                for item in sorted(path.rglob("*"))
                if item.is_file() and item.suffix.lower() in SUPPORTED_EXTENSIONS
            )
        elif path.is_file():
            paths.append(path)
        else:
            matches = sorted(Path().glob(value))
            paths.extend(item for item in matches if item.is_file())
    return paths


def estimate_flatness(image: Image.Image) -> float:
    thumb = image.convert("L")
    thumb.thumbnail((96, 96))
    stat = ImageStat.Stat(thumb)
    return float(stat.stddev[0])


def inspect_image(path: Path, recommended_screen: str | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "path": str(path),
        "fileName": path.name,
        "rating": "Retake",
        "width": None,
        "height": None,
        "issues": [],
        "summary": "",
        "retakeInstruction": "",
    }

    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            width, height = image.size
            result["width"] = width
            result["height"] = height
            ratio = height / width if width else 0
            flatness = estimate_flatness(image)
    except Exception as exc:  # noqa: BLE001
        result["issues"].append(f"Cannot open image: {exc}")
        result["summary"] = "文件无法作为截图使用。"
        result["retakeInstruction"] = "请重新导出 PNG 或 JPG 格式的手机竖屏截图。"
        return result

    issues: list[str] = []
    if height <= width:
        issues.append("Screenshot is landscape; App Store portrait assets need portrait app screens.")
    if width < 720 or height < 1280:
        issues.append("Resolution is low; use a larger simulator/device screenshot when possible.")
    if ratio < 1.75 or ratio > 2.35:
        issues.append("Aspect ratio differs from common iPhone portrait screenshots; crop may be noticeable.")
    if flatness < 8:
        issues.append("Image appears visually sparse or flat; check for empty states or placeholder content.")

    if recommended_screen:
        issues.append(
            f"Manual semantic check needed: confirm this shows the recommended screen '{recommended_screen}'."
        )

    if height <= width or width < 480 or height < 900:
        rating = "Retake"
    elif width < 720 or height < 1280 or ratio < 1.75 or ratio > 2.35 or flatness < 8:
        rating = "Usable"
    else:
        rating = "Great"

    result["rating"] = rating
    result["issues"] = issues
    result["summary"] = {
        "Great": "竖屏比例和清晰度良好，适合生成商店截图。",
        "Usable": "截图可用，但建议根据问题优化后再生成。",
        "Retake": "截图不适合作为商店图素材，建议重截。",
    }[rating]
    result["retakeInstruction"] = make_retake_instruction(rating, issues, recommended_screen)
    return result


def make_retake_instruction(
    rating: str, issues: list[str], recommended_screen: str | None
) -> str:
    if rating == "Great":
        return ""

    target = f"请重新截取“{recommended_screen}”页面，" if recommended_screen else "请重新截取对应 App 页面，"
    tips = [
        "使用手机竖屏截图",
        "保证页面内容真实且饱满",
        "避免空状态、调试 UI、弹窗和键盘遮挡",
        "尽量使用 720x1280 以上分辨率",
    ]
    if any("landscape" in issue for issue in issues):
        tips.insert(0, "不要使用横屏截图")
    return target + "；".join(tips) + "。"


def print_markdown(results: list[dict[str, Any]]) -> None:
    print("| File | Size | Rating | Notes |")
    print("| --- | --- | --- | --- |")
    for item in results:
        size = (
            f"{item['width']}x{item['height']}"
            if item.get("width") and item.get("height")
            else "-"
        )
        notes = item["summary"]
        if item["issues"]:
            notes += " " + " ".join(item["issues"][:2])
        print(f"| {item['fileName']} | {size} | {item['rating']} | {notes} |")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Image files, directories, or glob patterns.")
    parser.add_argument("--recommended-screen", default="", help="Expected app screen name.")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of Markdown.")
    args = parser.parse_args()

    paths = collect_paths(args.paths)
    if not paths:
        print("No supported screenshots found.", file=sys.stderr)
        return 2

    results = [inspect_image(path, args.recommended_screen or None) for path in paths]
    if args.json:
        print(json.dumps({"screenshots": results}, ensure_ascii=False, indent=2))
    else:
        print_markdown(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

