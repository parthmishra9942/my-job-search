"""Auto-mark jobs as Applied when the candidate submits them.

Trigger: the confirmation email most job sites send right after Submit ("Thank you for applying",
"We received your application", Indeed/Naukri "application sent", ...). Every run:
  1. reads both inboxes (read-only, last --hours) for confirmation emails,
  2. matches the sender/subject/body to companies still waiting in
     Job Hunt/approval_queue.md (Pending) or in the tracker with a Shortlisted status,
  3. marks the tracker row "Applied (Receipt Confirmed)" (date applied = email date, follow-up +7 days),
     moves the queue line to Done, and logs it to reports/<today>_run.md and forge/data/sync_applied.log.
Idempotent: a message is only used once (forge/data/sync_applied_seen.json).

Manual fallback for sites that send no email:  python tools/sync_applied.py --mark "Company"
Usage:  PYTHONIOENCODING=utf-8 python tools/sync_applied.py [--hours 24] [--dry-run]
"""
import argparse, email, imaplib, json, os, re, sys
from datetime import datetime, timedelta, date
from email.header import decode_header, make_header
from email.utils import parsedate_to_datetime

if sys.stdout is None:  # running under pythonw.exe (Windows Task Scheduler, no console window)
    sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUNT = os.environ.get("JOB_HUNT_DIR", r"C:\Users\parth\Job Hunt")  # private data folder, kept out of git
TRACKER = os.path.join(HUNT, "Job Applications Tracker.xlsx")
QUEUE = os.path.join(HUNT, "approval_queue.md")
SEEN = os.path.join(ROOT, "forge", "data", "sync_applied_seen.json")
LOG = os.path.join(ROOT, "forge", "data", "sync_applied.log")
CONFIRM = re.compile(
    r"thank(s| you)? for (applying|your application|your interest)|we('ve| have)? received your application|"
    r"application (has been |was )?(received|submitted|sent)|your application (to|for|at)|we got your application|"
    r"received your application|indeed application:|application successfully submitted|successfully applied|"
    r"applied successfully|your job application", re.I)
NOT_CONFIRM = re.compile(r"unfortunately|not (to )?move forward|regret|other candidates|reject|interview|assessment|"
                         r"job alert|recommended jobs|jobs you may|newsletter|webinar|verify your email|otp", re.I)
STOP = {"inc", "ltd", "pvt", "private", "limited", "technologies", "technology", "labs", "ai", "the", "india", "data",
        "software", "solutions", "services", "group", "careers", "hq", "co", "company", "(qktech)", "and", "&"}


def dh(s):
    try:
        return str(make_header(decode_header(s or "")))
    except Exception:
        return s or ""


def body(m):
    out = []
    if not m.is_multipart() and isinstance(m.get_payload(), str):
        raw = m.get_payload()
        raw = re.sub(r"=\r?\n", "", raw)
        return re.sub(r"\s+", " ", re.sub(r"<style.*?</style>|<[^>]+>", " ", raw, flags=re.S))[:6000]
    for p in m.walk():
        if p.get_content_type() in ("text/plain", "text/html"):
            try:
                out.append(p.get_payload(decode=True).decode(p.get_content_charset() or "utf-8", "ignore"))
            except Exception:
                pass
    t = re.sub(r"<style.*?</style>|<[^>]+>", " ", " ".join(out), flags=re.S)
    return re.sub(r"\s+", " ", t)[:6000]


def keys_for(company):
    """Distinctive lowercase tokens for a company name, e.g. 'Hevo Data' -> ['hevo data', 'hevo']."""
    c = re.sub(r"\(.*?\)", "", company or "").strip().lower()
    toks = [t for t in re.findall(r"[a-z0-9.]+", c) if t not in STOP and len(t) >= 3]
    ks = [c] if len(c) >= 3 else []
    if toks:
        ks.append(toks[0])
    return list(dict.fromkeys(ks))


def pending_targets():
    """(company, role, source) still waiting: queue Pending FORM/ONE-CLICK lines + tracker Shortlisted rows."""
    targets = []
    if os.path.exists(QUEUE):
        q = open(QUEUE, encoding="utf-8").read()
        pend = q.split("## Pending", 1)[-1].split("## Done", 1)[0]
        for line in pend.splitlines():
            m = re.match(r"- \[ \] (Q\d+) \| (FORM|ONE-CLICK)[^|]*\| ([^|]+)\| ([^|]+)\|", line)
            if m:
                targets.append((m.group(3).strip(), m.group(4).strip(), "queue:" + m.group(1)))
    import openpyxl
    ws = openpyxl.load_workbook(TRACKER, read_only=True)["Applications"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[4] and str(r[14] or "").lower().startswith("shortlisted"):
            targets.append((str(r[4]), str(r[5] or ""), "tracker"))
    return targets


ROLE_NAMED = re.compile(r"(?:applying|applied|application|interest)\s+(?:for|to)\s+(?:the\s+|our\s+)?(?:position\s+of\s+)?"
                        r"(.{3,90}?)\s+(?:role|position|job|opening|vacancy)\b", re.I)


def named_role(text):
    """Role the confirmation email names, e.g. 'AI Solutions Engineer', or ''."""
    m = ROLE_NAMED.search(text or "")
    return m.group(1).strip(" '\"") if m else ""


def role_matches(role, named):
    """True if the tracker role and the role named in the email are the same job (word overlap)."""
    words = lambda s: {w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) >= 3} - {"the", "and", "for", "intern", "engineer"}
    a, b = words(role), words(named)
    if not a or not b:
        return role.lower() in named.lower() or named.lower() in role.lower()
    return len(a & b) >= max(1, min(len(a), len(b)) // 2 + (1 if min(len(a), len(b)) > 2 else 0))


def mark(company, role_hint, when, evidence, dry, body_text=""):
    """Update tracker rows + queue for this company. Returns list of what changed.
    If the email names a role, only rows/queue lines for that role are marked (2026-12-02 fix: a Bolna
    'AI Solutions Engineer' receipt had wrongly marked two other Bolna roles as applied)."""
    import openpyxl
    changed = []
    named = named_role(body_text)
    wb = openpyxl.load_workbook(TRACKER)
    ws = wb["Applications"]
    ks = keys_for(company)
    for r in range(2, ws.max_row + 1):
        co = str(ws.cell(r, 5).value or "").lower()
        st = str(ws.cell(r, 15).value or "")
        if not co or not st.lower().startswith("shortlisted"):
            continue
        if not any(k == co or k in co for k in ks):
            continue
        role = str(ws.cell(r, 6).value or "")
        if named and not role_matches(role, named):
            continue
        if not named and role_hint and role_hint.lower() not in (role.lower() + " " + evidence.lower()) and \
                sum(1 for x in range(2, ws.max_row + 1) if any(k in str(ws.cell(x, 5).value or "").lower() for k in ks)
                    and str(ws.cell(x, 15).value or "").lower().startswith("shortlisted")) > 1:
            # several shortlisted rows for this company: only mark the one whose role is named in the email
            if not any(w in evidence.lower() for w in re.findall(r"[a-z]{4,}", role.lower())[:3]):
                continue
        if not dry:
            ws.cell(r, 15).value = "Applied (Receipt Confirmed)"
            ws.cell(r, 3).value = when.strftime("%Y-%m-%d")
            ws.cell(r, 19).value = (when + timedelta(days=7)).strftime("%Y-%m-%d")
            ws.cell(r, 23).value = "Follow up " + (when + timedelta(days=7)).strftime("%Y-%m-%d")
            note = str(ws.cell(r, 18).value or "")
            ws.cell(r, 18).value = (note + " | " if note else "") + "Auto-marked applied from confirmation email " + when.strftime("%d-%b %H:%M")
        changed.append(f"tracker row {ws.cell(r, 1).value}: {ws.cell(r, 5).value} – {role}")
    if changed and not dry:
        wb.save(TRACKER)
    if os.path.exists(QUEUE):
        q = open(QUEUE, encoding="utf-8").read()
        head, _, rest = q.partition("## Pending")
        pend, _, done = rest.partition("## Done")
        keep, moved = [], []
        for line in pend.splitlines():
            m = re.match(r"- \[ \] (Q\d+) \| (FORM|ONE-CLICK)[^|]*\| ([^|]+)\| ([^|]+)\|", line)
            if m and any(k == m.group(3).strip().lower() or k in m.group(3).strip().lower() for k in ks) \
                    and (not named or role_matches(m.group(4), named)):
                moved.append(line)
            else:
                keep.append(line)
        if moved:
            changed += ["queue " + l.split("|")[0][6:].strip() for l in moved]
            if not dry:
                stamp = when.strftime("%Y-%m-%d %H:%M")
                done_lines = "".join(f"- {stamp}: SUBMITTED (auto-detected from confirmation email) {l[6:]}\n" for l in moved)
                q = head + "## Pending" + "\n".join(keep) + "\n## Done\n" + done_lines + done.lstrip("\n")
                open(QUEUE, "w", encoding="utf-8").write(q)
    return changed


def log(lines):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(LOG, "a", encoding="utf-8") as f:
        for l in lines:
            f.write(f"{stamp} {l}\n")
    rep = os.path.join(HUNT, "reports", date.today().isoformat() + "_run.md")
    with open(rep, "a", encoding="utf-8") as f:
        for l in lines:
            f.write(f"- [auto-sync {stamp}] {l}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--mark", help="manually mark this company as applied (sites that send no email)")
    a = ap.parse_args()
    if a.mark:
        ch = mark(a.mark, "", datetime.now(), "manual", a.dry_run)
        print("\n".join(ch) or "nothing pending for " + a.mark)
        if ch and not a.dry_run:
            log([f"MANUAL {a.mark}: " + "; ".join(ch)])
        return
    targets = pending_targets()
    if not targets:
        print("nothing pending")
        return
    seen = set(json.load(open(SEEN))) if os.path.exists(SEEN) else set()
    since_dt = datetime.now().astimezone() - timedelta(hours=a.hours)
    found = []
    for cfg in ("personal_email_config.json", "college_email_config.json"):
        p = os.path.join(ROOT, cfg)
        if not os.path.exists(p):
            continue
        c = json.load(open(p))
        try:
            M = imaplib.IMAP4_SSL(c.get("imap_server", "imap.gmail.com"), 993, timeout=60)
            M.login(c["email"], c["password"])
            M.select("INBOX", readonly=True)
        except Exception as e:
            print(f"{cfg}: could not connect ({e}); skipping this inbox")
            continue
        # pass 1: let Gmail search server-side (fast) for likely confirmation mails
        days = max(1, int(a.hours // 24) + 1)
        gm = (f'newer_than:{days}d (subject:(applying OR application OR applied OR "thank you" OR thanks OR received) '
              f'OR from:(ashbyhq.com OR lever.co OR greenhouse-mail.io OR greenhouse.io OR workablemail.com OR '
              f'smartrecruiters.com OR indeed.com OR zohorecruit.com OR zohorecruit.in OR myworkday.com OR keka.com OR '
              f'darwinbox.com OR recruitee.com OR hackerrankcareers.com OR naukri.com))')
        try:
            typ, data = M.search(None, "X-GM-RAW", '"' + gm.replace('"', '\\"') + '"')
            cand = data[0].split() if typ == "OK" else []
        except Exception as e:
            print(f"{cfg}: search failed ({e})")
            cand = []
        # pass 2: first ~6 KB of each candidate
        for uid in cand[-150:]:
            try:
                parts = [p for p in M.fetch(uid, "(BODY.PEEK[HEADER] BODY.PEEK[TEXT]<0.6000>)")[1] if isinstance(p, tuple)]
            except Exception:
                continue
            hdr = next((p[1] for p in parts if b"HEADER" in p[0]), None)
            txt = next((p[1] for p in parts if b"TEXT" in p[0]), b"")
            for _ in ([hdr] if hdr else []):
                m = email.message_from_bytes(hdr)
                m.set_payload(txt.decode("utf-8", "ignore"))
                mid = (m["Message-ID"] or "").strip()
                if not mid or mid in seen:
                    continue
                try:
                    when = parsedate_to_datetime(m["Date"])
                    if when.tzinfo is None:
                        when = when.astimezone()
                except Exception:
                    continue
                if when < since_dt:
                    continue
                subj, frm = dh(m["Subject"]), dh(m["From"])
                txt = subj + " " + body(m)
                if not CONFIRM.search(txt[:1500]) or NOT_CONFIRM.search(subj):
                    continue
                hay = (frm + " " + txt[:2500]).lower()
                for co, role, src in targets:
                    if any(re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", hay) for k in keys_for(co)):
                        found.append((co, role, when.astimezone().replace(tzinfo=None), f"{frm[:40]} | {subj[:80]}", mid, txt[:2500]))
                        break
        M.logout()
    out = []
    for co, role, when, ev, mid, btxt in found:
        ch = mark(co, role, when, ev, a.dry_run, btxt)
        if ch:
            out.append(f"{co}: {'; '.join(ch)}  ← {ev}")
        seen.add(mid)
    if not a.dry_run:
        json.dump(sorted(seen), open(SEEN, "w"))
        if out:
            log(out)
    print("\n".join(out) if out else f"no new confirmations for {len(targets)} pending jobs")


if __name__ == "__main__":
    main()
