# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.50"]
# ///
"""Record an animated flow diagram page to MP4 and GIF.

The page is rendered frame by frame through window.flowDiagram.renderAt(t), so timing is exact and
every frame is sharp, whatever the machine's speed. Needs ffmpeg on PATH.

    uv run record.py flow.html --out flow                     # landscape 1280x720, MP4 + GIF
    uv run record.py flow.html --size square --scenarios order,denied --formats mp4
"""

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

SIZES = {"landscape": (1280, 720), "square": (1080, 1080), "portrait": (1080, 1350)}


def parse_size(value: str) -> tuple[int, int]:
    if value in SIZES:
        return SIZES[value]
    width, height = (int(part) for part in value.lower().split("x"))
    return width - width % 2, height - height % 2  # H.264 needs even sizes


def page_url(page: str, scenarios: str) -> str:
    url = page if page.startswith(("http://", "https://", "file://")) else Path(page).resolve().as_uri()
    url += ("&" if "?" in url else "?") + "record=1"
    return url + (f"&scenario={scenarios}" if scenarios else "")


def launch(playwright):
    try:
        return playwright.chromium.launch()
    except PlaywrightError as error:
        if "Executable doesn't exist" not in str(error):
            raise
        print("Installing Chromium for Playwright (one time)...", flush=True)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        return playwright.chromium.launch()


def capture(url: str, size: tuple[int, int], fps: int, theme: str, frames: Path) -> int:
    with sync_playwright() as playwright:
        browser = launch(playwright)
        page = browser.new_page(
            viewport={"width": size[0], "height": size[1]}, device_scale_factor=2, color_scheme=theme
        )
        page.goto(url)
        page.wait_for_function("window.flowDiagram && window.flowDiagram.ready")
        total = page.evaluate("window.flowDiagram.recordLength()")
        count = int(total / 1000 * fps) + 1
        print(f"Rendering {count} frames ({total / 1000:.1f} s at {fps} fps)...", flush=True)
        for i in range(count):
            page.evaluate("t => window.flowDiagram.renderAt(t)", i * 1000 / fps)
            page.screenshot(path=frames / f"{i:05d}.png")
        browser.close()
    return count


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("page", help="the diagram's HTML file or URL")
    parser.add_argument("--out", default="flow", help="output path without extension (default: flow)")
    parser.add_argument("--size", default="landscape", help="landscape (1280x720), square (1080x1080), portrait (1080x1350) or WxH")
    parser.add_argument("--scenarios", default="", help="comma-separated scenario ids, in order (default: all)")
    parser.add_argument("--fps", type=int, default=24, help="frames per second for the MP4 (default: 24)")
    parser.add_argument("--gif-fps", type=int, default=12, help="frames per second for the GIF (default: 12)")
    parser.add_argument("--gif-width", type=int, default=960, help="GIF width in pixels (default: 960)")
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    parser.add_argument("--formats", default="mp4,gif", help="mp4, gif or both (default: mp4,gif)")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is required: brew install ffmpeg (macOS) or apt install ffmpeg (Linux)")
    size = parse_size(args.size)
    formats = {f.strip() for f in args.formats.split(",")}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="flow-frames-") as tmp:
        frames = Path(tmp)
        capture(page_url(args.page, args.scenarios), size, args.fps, args.theme, frames)
        pattern = str(frames / "%05d.png")
        if "mp4" in formats:
            ffmpeg("-framerate", str(args.fps), "-i", pattern,
                   "-vf", f"scale={size[0]}:{size[1]}:flags=lanczos,format=yuv420p",
                   "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", f"{out}.mp4")
        if "gif" in formats:
            ffmpeg("-framerate", str(args.fps), "-i", pattern,
                   "-vf", f"fps={args.gif_fps},scale={args.gif_width}:-1:flags=lanczos,split[a][b];"
                          "[a]palettegen=max_colors=128:stats_mode=diff[p];"
                          "[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
                   "-loop", "0", f"{out}.gif")

    for ext in ("mp4", "gif"):
        path = Path(f"{out}.{ext}")
        if ext in formats and path.exists():
            print(f"{path}  {path.stat().st_size / 1_000_000:.1f} MB")


if __name__ == "__main__":
    main()
