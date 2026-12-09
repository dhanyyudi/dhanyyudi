"""Builds the GitHub README header plates for dark and light themes.

Run from the repository root:
    python3 scripts/build_assets.py

To swap the backdrop with a real QGIS or CloudCompare LiDAR export, replace
assets/src/lidar-corridor.jpg and re-run this script.
"""
import base64
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SRC_IMAGE = ASSETS / "src" / "lidar-corridor.jpg"

WIDTH = 832
HEIGHT = 236
SCALE = 2

THEMES = {
    "dark": dict(
        bg="#161914",
        border="#30363d",
        title="#f2f0e9",
        subtitle="#d5dfd0",
        coord="#d5dfd0",
        datum="#f2f0e9",
        dot="#f04e23",
        left_scrim=(
            "linear-gradient(90deg, "
            "rgba(16, 19, 15, 0.96) 0%, "
            "rgba(16, 19, 15, 0.88) 46%, "
            "rgba(16, 19, 15, 0.32) 74%, "
            "rgba(16, 19, 15, 0.22) 100%)"
        ),
        top_scrim=(
            "linear-gradient(180deg, "
            "rgba(16, 19, 15, 0.78) 0%, "
            "rgba(16, 19, 15, 0.22) 34%, "
            "rgba(16, 19, 15, 0) 54%)"
        ),
        coord_weight="400",
        subtitle_weight="400",
    ),
    "light": dict(
        bg="#f1f0e9",
        border="#cccec1",
        title="#20231d",
        subtitle="#4d6246",
        coord="#4d6246",
        datum="#20231d",
        dot="#f04e23",
        left_scrim=(
            "linear-gradient(90deg, "
            "rgba(241, 240, 233, 0.98) 0%, "
            "rgba(241, 240, 233, 0.92) 48%, "
            "rgba(241, 240, 233, 0.32) 76%, "
            "rgba(241, 240, 233, 0.12) 100%)"
        ),
        top_scrim=(
            "linear-gradient(180deg, "
            "rgba(241, 240, 233, 0.82) 0%, "
            "rgba(241, 240, 233, 0) 44%)"
        ),
        coord_weight="500",
        subtitle_weight="500",
    ),
}


def find_browser() -> str:
    candidates = [
        shutil.which("chromium"),
        shutil.which("google-chrome"),
        "/opt/homebrew/bin/chromium",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    raise RuntimeError("No Chromium or Chrome executable found to render header plates.")


def render_html(theme_cfg: dict, img_b64: str) -> str:
    c = theme_cfg
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {WIDTH}px;
    height: {HEIGHT}px;
    background: transparent;
    overflow: hidden;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
  }}
  .plate {{
    position: relative;
    width: {WIDTH}px;
    height: {HEIGHT}px;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid {c["border"]};
    background-color: {c["bg"]};
  }}
  .bg {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center 48%;
  }}
  .scrim-left {{
    position: absolute;
    inset: 0;
    background: {c["left_scrim"]};
  }}
  .scrim-top {{
    position: absolute;
    inset: 0;
    background: {c["top_scrim"]};
  }}
  .content {{
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    width: 100%;
    height: 100%;
    padding: 24px 28px;
  }}
  .meta {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 11px;
    line-height: 16px;
    letter-spacing: 0.06em;
  }}
  .station {{
    display: flex;
    align-items: center;
    gap: 8px;
    color: {c["coord"]};
    font-weight: {c["coord_weight"]};
  }}
  .dot {{
    width: 7px;
    height: 7px;
    border-radius: 999px;
    background-color: {c["dot"]};
    flex-shrink: 0;
  }}
  .datum {{
    color: {c["datum"]};
    font-weight: {c["coord_weight"]};
  }}
  .title-group {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    max-width: 560px;
  }}
  h1 {{
    font-family: 'New York', 'Iowan Old Style', Charter, Georgia, serif;
    font-size: 36px;
    line-height: 40px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: {c["title"]};
  }}
  p {{
    font-family: 'Hanken Grotesk', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
    font-size: 15px;
    line-height: 22px;
    font-weight: {c["subtitle_weight"]};
    color: {c["subtitle"]};
  }}
</style>
</head>
<body>
  <div class="plate">
    <img class="bg" src="data:image/jpeg;base64,{img_b64}" alt="" />
    <div class="scrim-left"></div>
    <div class="scrim-top"></div>
    <div class="content">
      <div class="meta">
        <div class="station">
          <span class="dot"></span>
          <span>JAKARTA · 06°12′S 106°49′E</span>
        </div>
        <span class="datum">DATUM WGS84 · EPSG:4326</span>
      </div>
      <div class="title-group">
        <h1>Dhany Yudi Prasetyo</h1>
        <p>Geospatial &amp; GIS Engineer · Routing Engines, WebGIS &amp; Spatial Data Systems</p>
      </div>
    </div>
  </div>
</body>
</html>
"""


def build() -> None:
    if not SRC_IMAGE.exists():
        raise FileNotFoundError(f"Missing source image: {SRC_IMAGE}")

    browser = find_browser()
    img_b64 = base64.b64encode(SRC_IMAGE.read_bytes()).decode("ascii")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        cwebp = shutil.which("cwebp") or "/opt/homebrew/bin/cwebp"
        use_webp = Path(cwebp).exists()
        for name, cfg in THEMES.items():
            html_file = tmp / f"header-{name}.html"
            png_file = tmp / f"header-{name}.png"
            out_file = ASSETS / f"header-{name}.{'webp' if use_webp else 'png'}"
            html_file.write_text(render_html(cfg, img_b64), encoding="utf-8")
            cmd = [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--default-background-color=00000000",
                f"--force-device-scale-factor={SCALE}",
                f"--window-size={WIDTH},{HEIGHT}",
                f"--screenshot={png_file}",
                f"file://{html_file}",
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if use_webp:
                subprocess.run(
                    [cwebp, "-q", "90", "-m", "6", str(png_file), "-o", str(out_file)],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                shutil.copyfile(png_file, out_file)
            print(f"wrote {out_file.relative_to(ROOT)} ({out_file.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build()
