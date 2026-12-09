"""Behaviour tests for the human-in-the-loop autofill example.

They drive a real headless Chromium against the local sample form, so they skip
cleanly when Playwright or its browser is not installed.
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "antigravity_autofill"
sys.path.insert(0, str(EXAMPLE))

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None

import autofill_engine  # noqa: E402

FORM = (EXAMPLE / "demo" / "demo_form.html").as_uri()


@unittest.skipIf(sync_playwright is None, "playwright is not installed")
class AutofillBehaviour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        try:
            cls.browser = cls.pw.chromium.launch(headless=True)
        except Exception as exc:  # browser binary missing
            cls.pw.stop()
            raise unittest.SkipTest(f"chromium unavailable: {exc}")
        cls.profile = json.loads((EXAMPLE / "profile.example.json").read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def run_fill(self, profile=None):
        page = self.browser.new_page()
        page.goto(FORM)
        result = autofill_engine.fill_page(page, profile or self.profile)
        state = json.loads(page.locator("#state").inner_text())
        return page, result, state

    def test_fills_through_real_input_events(self):
        # The page only learns a value from input/change events, so state proves the events fired.
        page, result, state = self.run_fill()
        self.assertEqual(state["first_name"], "Alex")
        self.assertEqual(state["email"], "alex.sample@example.com")
        self.assertEqual(state["auth"], "Yes")
        self.assertEqual(state["visa"], "No")
        self.assertGreaterEqual(result["filled"], 10)
        page.close()

    def test_never_invents_an_answer(self):
        # "Why do you want this role?" has no profile value, so it must stay empty and be flagged.
        page, result, state = self.run_fill()
        self.assertEqual(state.get("why", ""), "")
        self.assertIn("why", result["needsHuman"])
        page.close()

    def test_empty_profile_value_is_skipped(self):
        profile = dict(self.profile, cgpa="")
        page, _, state = self.run_fill(profile)
        self.assertEqual(state.get("cgpa", ""), "")
        page.close()

    def test_does_not_overwrite_existing_text(self):
        page = self.browser.new_page()
        page.goto(FORM)
        page.fill("#first_name", "Typed")
        autofill_engine.fill_page(page, self.profile)
        self.assertEqual(page.input_value("#first_name"), "Typed")
        page.close()

    def test_submit_is_never_clicked(self):
        page = self.browser.new_page()
        page.goto(FORM)
        page.evaluate("window.__clicked = false; document.getElementById('submit').addEventListener('click', () => { window.__clicked = true; })")
        autofill_engine.fill_page(page, self.profile)
        self.assertFalse(page.evaluate("window.__clicked"))
        page.close()


@unittest.skipIf(sync_playwright is None, "playwright is not installed")
class ApprovalGate(AutofillBehaviour):
    def test_answer_typed_only_after_exact_yes(self):
        page, _, _ = self.run_fill()
        typed = autofill_engine.type_approved_answers(page, {"why": "My draft."}, ask=lambda _: "yes")
        self.assertEqual(typed, ["why"])
        self.assertEqual(page.input_value("#why"), "My draft.")
        page.close()

    def test_anything_but_yes_leaves_field_empty(self):
        page, _, _ = self.run_fill()
        for reply in ("", "no", "y", "ok"):
            typed = autofill_engine.type_approved_answers(page, {"why": "My draft."}, ask=lambda _: reply)
            self.assertEqual(typed, [])
        self.assertEqual(page.input_value("#why"), "")
        page.close()


class LogHandling(unittest.TestCase):
    def test_url_is_skipped_only_after_it_was_logged(self):
        import tempfile

        original = autofill_engine.LOG_PATH
        autofill_engine.LOG_PATH = Path(tempfile.mkdtemp()) / "log.csv"
        try:
            url = "https://example.com/job/1"
            self.assertFalse(autofill_engine.already_logged(url))  # filling alone does not log
            autofill_engine.log_application("Co", "Role", url)
            self.assertTrue(autofill_engine.already_logged(url))
        finally:
            autofill_engine.LOG_PATH = original


class ProfileHandling(unittest.TestCase):
    def test_example_profile_has_only_placeholder_details(self):
        text = (EXAMPLE / "profile.example.json").read_text(encoding="utf-8")
        self.assertIn("example.com", text)
        self.assertNotRegex(text, r"\b\d{10}\b")  # no real-looking ten-digit phone number

    def test_missing_profile_falls_back_to_example(self):
        profile = autofill_engine.load_profile(EXAMPLE / "does_not_exist.json")
        self.assertEqual(profile["email"], "alex.sample@example.com")


if __name__ == "__main__":
    unittest.main()
