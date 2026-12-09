# Human-in-the-loop application autofill

A small, runnable version of the "Fill" step in the pipeline: it fills an application form from a profile and **stops before Submit**. A person reviews, solves any captcha and presses Submit.

![demo](../../media/autofill_demo.gif)

Full video: [media/autofill_demo.mp4](../../media/autofill_demo.mp4)

## What it does
- Matches form fields to profile values by label, name and placeholder.
- Sets values through the browser's native setter and fires `input` and `change` events, so React-style controlled forms register the edit (a plain `el.value = x` is often wiped).
- Never guesses: an empty or missing profile value leaves the field alone, and required fields still empty are outlined amber for the human.
- Never overwrites text already in a field, never clicks Submit, never signs in, never types a password or one-time code.
- Drafted answers (for example an essay question) are typed only after you approve the exact text: `--propose "why=Your draft"` prints it and waits for a literal `yes`.
- Skips a URL already in `applications_log.csv`. A job is logged only when you press Enter after submitting yourself, so filling alone does not mark it done.

## Try it (no personal data needed)
```powershell
python examples/antigravity_autofill/run_demo.py        # records media/autofill_demo.*
python -m pytest tests/test_antigravity_autofill.py      # behaviour tests in headless Chromium
```
Requires `pip install playwright` and `playwright install chromium`; ffmpeg for the video conversion.

## Use it for real
1. Copy `profile.example.json` to `profile.json` and fill in your own verified details (gitignored).
2. `python examples/antigravity_autofill/autofill_engine.py <application_url>`
3. Review the page, solve any captcha, press Submit yourself, then press Enter in the terminal to save a proof screenshot and log it.

Or build a one-click bookmarklet: `python examples/antigravity_autofill/build_bookmarklet.py`, open `bookmarklet.html`, drag the button to your bookmarks bar.

Only the placeholder profile ("Alex Sample") is in this repo. The private working version stays local.
