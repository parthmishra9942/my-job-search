"""Record a short demo of the autofill on the local sample form.

    python examples/antigravity_autofill/run_demo.py

Uses only profile.example.json (placeholder details), so the recording is safe to
publish. Output goes to media/: autofill_demo.mp4, autofill_demo.gif and a still
image. Needs Playwright with Chromium, and ffmpeg on PATH for the conversion.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
MEDIA = REPO / "media"
sys.path.insert(0, str(HERE))
from autofill_engine import EXAMPLE_PROFILE, fill_page  # noqa: E402

FORM = (HERE / "demo" / "demo_form.html").as_uri()
SIZE = {"width": 1280, "height": 720}

CAPTION_JS = """
(text) => {
  let bar = document.getElementById('demo-caption');
  if (!bar) {
    bar = document.createElement('div');
    bar.id = 'demo-caption';
    bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483646;background:#0f172a;' +
      'color:#fff;padding:16px 28px;font:600 20px system-ui,sans-serif;border-top:4px solid #10b981';
    document.body.appendChild(bar);
  }
  bar.textContent = text;
}
"""


def record() -> Path:
    from playwright.sync_api import sync_playwright

    profile = json.loads(EXAMPLE_PROFILE.read_text(encoding="utf-8"))
    tmp = Path(tempfile.mkdtemp(prefix="autofill_demo_"))
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport=SIZE, record_video_dir=str(tmp), record_video_size=SIZE)
        page = ctx.new_page()
        page.goto(FORM)
        page.evaluate(CAPTION_JS, "1/3  A blank application form. The right side shows what the page's own code sees.")
        page.wait_for_timeout(2800)
        page.evaluate(CAPTION_JS, "2/3  The agent fills only what the profile covers, using real input events (React-safe).")
        result = fill_page(page, profile, stagger_ms=380)
        page.wait_for_timeout(1500)
        page.locator("#submit").scroll_into_view_if_needed()
        page.evaluate("document.getElementById('submit').style.outline='3px solid #f59e0b'")
        page.evaluate(
            CAPTION_JS,
            f"3/3  Filled {result['filled']} fields. Amber = needs a human. It stops here: YOU review and press Submit.",
        )
        page.wait_for_timeout(4500)
        MEDIA.mkdir(exist_ok=True)
        page.screenshot(path=str(MEDIA / "autofill_demo_still.png"))
        video = page.video
        ctx.close()
        browser.close()
        return Path(video.path())


def convert(webm: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        shutil.copy(webm, MEDIA / "autofill_demo.webm")
        print("ffmpeg not found: kept the .webm only.")
        return
    mp4 = MEDIA / "autofill_demo.mp4"
    gif = MEDIA / "autofill_demo.gif"
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(webm), "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", "-crf", "24", str(mp4)],
        check=True,
    )
    palette = webm.with_suffix(".png")
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(webm), "-vf", "fps=10,scale=800:-1:flags=lanczos,palettegen", str(palette)],
        check=True,
    )
    subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(webm), "-i", str(palette), "-lavfi",
         "fps=10,scale=800:-1:flags=lanczos[x];[x][1:v]paletteuse", str(gif)],
        check=True,
    )


def main() -> None:
    webm = record()
    convert(webm)
    print("Wrote:", ", ".join(sorted(f.name for f in MEDIA.glob("autofill_demo*"))))


if __name__ == "__main__":
    main()
