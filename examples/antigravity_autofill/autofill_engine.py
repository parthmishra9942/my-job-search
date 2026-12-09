"""Human-in-the-loop application autofill runner.

Opens a visible browser on a job application page, fills the fields it can match
from your profile, attaches your resume if the form has a file input, and then
STOPS. You review the page, solve any captcha, and press Submit yourself.

    python examples/antigravity_autofill/autofill_engine.py <job_url> [--profile profile.json]

After you press Enter in the terminal, it saves a proof screenshot and appends one
row to applications_log.csv. A URL already in that log is skipped, so the same job
is never filled twice. profile.json, proofs/ and applications_log.csv are gitignored.

It does not hide that it is automated, never signs in for you, never types a
password or one-time code, and never clicks Submit.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTOFILL_JS = HERE / "autofill.js"
DEFAULT_PROFILE = HERE / "profile.json"
EXAMPLE_PROFILE = HERE / "profile.example.json"
PROOF_DIR = HERE / "proofs"
LOG_PATH = HERE / "applications_log.csv"


def load_profile(path: Path | None = None) -> dict:
    """Load profile.json, or fall back to the placeholder example (clearly marked)."""
    path = Path(path) if path else DEFAULT_PROFILE
    if not path.exists():
        print(f"No {path.name} found, using the placeholder {EXAMPLE_PROFILE.name}.")
        path = EXAMPLE_PROFILE
    return json.loads(path.read_text(encoding="utf-8"))


def fill_page(page, profile: dict, stagger_ms: int = 0) -> dict:
    """Inject the profile and run autofill.js. Returns {"filled": n, "needsHuman": [...]}."""
    page.evaluate(
        "([p, s]) => { window.__AUTOFILL_PROFILE__ = p; window.__AUTOFILL_STAGGER_MS__ = s; }",
        [profile, stagger_ms],
    )
    return page.evaluate(AUTOFILL_JS.read_text(encoding="utf-8"))


def attach_resume(page, profile: dict) -> bool:
    """Attach the resume to the first file input, if the profile points at a real file."""
    resume = profile.get("resume_path")
    if not resume or not Path(resume).is_file():
        return False
    inputs = page.locator("input[type='file']")
    if inputs.count() == 0:
        return False
    inputs.first.set_input_files(str(resume))
    return True


def type_approved_answers(page, proposals: dict, ask=input) -> list:
    """Type a drafted answer into a field ONLY after the human approves that exact text.

    `proposals` maps a field name to proposed text. Each one is shown and needs a literal
    "yes"; anything else leaves the field empty. Submit is never clicked here.
    Returns the field names that were typed.
    """
    typed = []
    for name, text in proposals.items():
        print(f'\nProposed answer for "{name}":\n  {text}')
        if ask('Type exactly this into the form? Type "yes" to approve: ').strip().lower() != "yes":
            print("  Not approved, left empty.")
            continue
        field = page.locator(f"[name='{name}']")
        if field.count() == 0:
            print(f"  No field named {name}, skipped.")
            continue
        field.first.fill(text)  # fill() fires input events, so controlled forms see it
        typed.append(name)
    return typed


def already_logged(url: str) -> bool:
    if not LOG_PATH.exists():
        return False
    with LOG_PATH.open(encoding="utf-8", newline="") as fh:
        return any(row and row[-1] == url for row in csv.reader(fh))


def log_application(company: str, role: str, url: str) -> None:
    new = not LOG_PATH.exists()
    with LOG_PATH.open("a", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        if new:
            writer.writerow(["date", "company", "role", "url"])
        writer.writerow([date.today().isoformat(), company, role, url])


def run(url: str, profile_path: Path | None, channel: str | None, proposals: dict | None = None) -> int:
    from playwright.sync_api import sync_playwright

    if already_logged(url):
        print(f"Already in {LOG_PATH.name}, skipping: {url}")
        return 0
    profile = load_profile(profile_path)
    with sync_playwright() as p:
        launch = {"headless": False}
        if channel:
            launch["channel"] = channel
        browser = p.chromium.launch(**launch)
        page = browser.new_page()
        page.goto(url)
        page.wait_for_load_state("domcontentloaded")
        result = fill_page(page, profile)
        attached = attach_resume(page, profile)
        print(f"Filled {result['filled']} field(s). Resume attached: {attached}.")
        if result["needsHuman"]:
            print("Needs you: " + ", ".join(result["needsHuman"]))
        if proposals:
            type_approved_answers(page, proposals)
        print("\nSTOP. Review the page, solve any captcha, and press Submit yourself.")
        input("Press Enter here after you have submitted (Ctrl+C to abort without logging)... ")
        PROOF_DIR.mkdir(exist_ok=True)
        proof = PROOF_DIR / f"proof_{int(time.time())}.png"
        page.screenshot(path=str(proof))
        title = page.title() or url
        log_application(title, "see page", url)
        print(f"Saved {proof.name} and logged the application.")
        browser.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="job application URL (or a file:// URL)")
    ap.add_argument("--profile", type=Path, help="path to profile.json")
    ap.add_argument("--channel", default=None, help='browser channel, for example "chrome"')
    ap.add_argument(
        "--propose", action="append", default=[], metavar="FIELD=TEXT",
        help="draft an answer for a field; it is typed only after you approve the exact text",
    )
    args = ap.parse_args(argv)
    proposals = dict(p.split("=", 1) for p in args.propose if "=" in p)
    return run(args.url, args.profile, args.channel, proposals)


if __name__ == "__main__":
    sys.exit(main())
