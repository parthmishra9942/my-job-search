"""Build a one-click browser bookmarklet from your profile.json.

    python examples/antigravity_autofill/build_bookmarklet.py

Writes bookmarklet.html (gitignored, because it embeds your details). Open it in
Chrome and drag the button to the bookmarks bar. Clicking it on an application page
runs the same autofill.js as the Python runner, then leaves Submit to you.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent


def build(profile_path: Path | None = None) -> str:
    profile_path = profile_path or HERE / "profile.json"
    if not profile_path.exists():
        profile_path = HERE / "profile.example.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    profile.pop("_note", None)
    profile.pop("resume_path", None)  # a bookmarklet cannot attach files
    js = (HERE / "autofill.js").read_text(encoding="utf-8")
    js = re.sub(r"/\*.*?\*/", "", js, flags=re.S).strip()  # drop the header comment
    # Newlines are kept (percent-encoded) so trailing // comments cannot swallow code.
    code = "window.__AUTOFILL_PROFILE__=" + json.dumps(profile, ensure_ascii=False) + ";\n" + js
    return "javascript:" + quote(code, safe="")


def main() -> None:
    href = build()
    html = (
        "<!doctype html><meta charset='utf-8'><title>Autofill bookmarklet</title>"
        "<body style='font-family:system-ui;max-width:560px;margin:3rem auto'>"
        "<h1>Autofill bookmarklet</h1>"
        "<p>Drag this button to your bookmarks bar:</p>"
        f"<p><a href=\"{href}\" style='padding:.6rem 1rem;background:#064e3b;color:#fff;"
        "border-radius:8px;text-decoration:none;font-weight:600'>Autofill</a></p>"
        "<p>It fills what your profile covers and highlights the fields still needing you. "
        "You review and press Submit yourself.</p></body>"
    )
    out = HERE / "bookmarklet.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
