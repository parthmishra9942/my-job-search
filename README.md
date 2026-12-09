# Parth Mishra — Autonomous Placement & Job Search Workflow Engine 🚀

> **Engineered by [Parth Mishra](https://github.com/parthmishra9942)**  
> *Final-Year B.Tech Computer Science Engineering (AI/ML) @ VIT Bhopal University*  
> **Connect:** [LinkedIn](https://linkedin.com/in/parth-mishra-cse) | [Portfolio](https://parthh.runs-on.dev/) | [LeetCode](https://leetcode.com/u/parth213g) | [Email](mailto:parthmishra9942@gmail.com)

<p align="center">
  <img src="assets/mascot/pip_flight_loop.gif" alt="Autonomous Career Engine Mascot" width="160">
</p>

<p align="center">
  <a href="https://parthh.runs-on.dev"><img src="https://img.shields.io/badge/Portfolio-parthh.runs--on.dev-0284c7?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Portfolio"></a>
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.12-blue.svg" alt="Python 3.12"></a>
  <a href="https://miktex.org"><img src="https://img.shields.io/badge/LaTeX-XeTeX-navy.svg" alt="LaTeX Engine"></a>
  <a href="https://github.com/parthmishra9942/my-job-search"><img src="https://img.shields.io/badge/AI-Antigravity%20%7C%20Claude-orange.svg" alt="Agentic AI"></a>
  <a href="documents/cv/Parth_Mishra_Resume.pdf"><img src="https://img.shields.io/badge/ATS-1--Page%20Resume-green.svg" alt="One-page resume"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License"></a>
</p>

---

## 🎬 Autopilot Showcase

<div align="center">
  <img src="media/demo.gif" alt="Autonomous Career Engine Showcase" width="800">
  <p><i>Job sourcing → Eligibility filtering → Application workflow support → Tracking and notifications.</i></p>
</div>

> 📹 **Full Showcase Video:** [media/showcase.mp4](media/showcase.mp4)

---

## 🚀 Overview

An autonomous career operations project built by **Parth Mishra** to streamline campus placement monitoring and off-campus job-search workflows.

The repository brings together email monitoring, job sourcing, resume generation, application tracking, and notification tools. Its goal is to reduce repetitive work while preserving control over candidate information and application quality.

The system combines Python automation, email protocols, TypeScript-based portal CLI tools, and a LaTeX resume workflow.

---

## 💡 The Problem & Genesis

As a Computer Science (AI/ML) undergraduate at VIT Bhopal, managing campus placement announcements alongside off-campus opportunities can involve several repetitive tasks:

1. **Information overload:** Placement announcements, eligibility lists, registration forms, and application deadlines arrive through multiple channels.
2. **Missed deadlines:** Important registration links can get buried under routine email.
3. **Application fatigue:** Finding suitable roles, preparing tailored documents, and tracking submissions takes time.
4. **Fragmented tracking:** Application responses, interview invitations, and next steps can be difficult to manage in one workflow.

### The solution

This project provides a collection of automation tools for job discovery, campus placement email monitoring, document generation, and application tracking.

The architecture emphasizes deterministic workflows and configurable rules rather than blindly submitting generic applications.

---

## 🏗️ System Architecture

```text
                 +------------------------------------------+
                 | AUTONOMOUS CAREER OPERATIONS ENGINE      |
                 |              Parth Mishra                |
                 +------------------------------------------+
                                  |
          +-----------------------+-----------------------+
          |                       |                       |
          v                       v                       v
+---------------------+ +---------------------+ +---------------------+
| 1. JOB SOURCING     | | 2. PLACEMENT INBOX  | | 3. RESUME COMPILER  |
|                     | |    MONITOR           | |                     |
+---------------------+ +---------------------+ +---------------------+
| Portal CLI tools    | | IMAP over SSL       | | XeLaTeX             |
| Job search scripts  | | Notice detection    | | ATS-readable PDF    |
| Role matching       | | Eligibility checks  | | PDF verification    |
| Duplicate filtering | | Deadline extraction | | One-page validation |
+---------------------+ +---------------------+ +---------------------+
          |                       |                       |
          +-----------------------+-----------------------+
                                  |
                                  v
                     +--------------------------+
                     | 4. TRACKING & ALERTS     |
                     +--------------------------+
                     | Application tracking     |
                     | Email response monitoring|
                     | Interview notifications  |
                     | Optional voice alerts    |
                     +--------------------------+
```

---

## 🧭 How It Works: Agents Prepare, a Human Decides

The agents (Claude Code, with Google Antigravity as a second agent driver) do the routine work. Every action that is hard to undo waits for an explicit approval.

| Step | What the agent does | Who decides |
|:--|:--|:--|
| 📥 **Read** | Reads the college and personal inboxes **read-only**, pulls out deadlines, eligibility and shortlists | Nobody. Reading never changes anything |
| 🔎 **Source** | Polls Ashby, Greenhouse and Lever JSON APIs, scores each role for fit, drops roles under the pay floor | You shortlist |
| 📋 **Queue** | Writes one line per job to an approval queue with what is still missing | You approve by number |
| ✍️ **Fill** | Fills the application form from a verified profile and **stops before Submit** | You sign in, solve captchas and press Submit |
| ✅ **Confirm** | Reads the confirmation email and marks the tracker row *Applied* | Automatic, only on a matching email |
| 📬 **Follow up** | Sends due follow-ups and skips anyone who replied, bounced or has another message on the thread | Standing approval, with those skips as the safety net |

**Ground rules the agents follow:** never type or store passwords or OTPs, never create accounts, never invent facts for a resume or form, never submit or send without approval, never take tests for the candidate.

### 🛡️ When it went wrong, and what changed

Real failures from running this pipeline. Each one became a permanent guardrail.

| What went wrong | What changed |
|:--|:--|
| Two confirmation emails for one role marked **three** roles at that company as *Applied* | The matcher now reads the role named in the email and marks only matching rows |
| After a browser tab vanished, the agent offered to **refill forms that were already submitted** | The tracker is the source of truth. Check confirmations and the queue first, then ask once. Never refill |
| A hand-off note listed **benchmark numbers that were never measured** as my own metrics | The resume uses only numbers that were run and are backed by code. Unverified claims are marked "do not use" |
| A misaligned ID column in a sheet matched **the wrong student** | Shortlists match on ID, roll number and name together |
| A job poller sorted by *updated* time, so old edited jobs looked new | It now uses first-published time. The "fresh" count dropped by half |
| A salary estimator listed roles as paid that the posting showed as unpaid | The posting decides, not the estimate |

---

## ⚡ Core Modules

### 1. Multi-Platform Job Scraper

**File:** `tools/multi_platform_scraper.py`

- Supports job discovery workflows across configured job platforms.
- Helps identify roles relevant to software development, Python, backend engineering, and AI/ML.
- Supports profile-alignment and keyword-based matching.
- Helps reduce duplicate or irrelevant opportunities.

The availability and behavior of individual sources depend on their current interfaces and local configuration.

### 2. Campus Placement Inbox Monitor

**File:** `tools/college_placement_inbox_monitor.py`

Monitors configured college placement emails to help identify relevant campus opportunities and time-sensitive announcements.

- **Secure email access:** Uses IMAP over SSL to connect to the configured mailbox.
- **Placement notice detection:** Identifies relevant PAT announcements using supported email patterns and signatures.
- **Opportunity extraction:** Helps identify company names, job roles, eligibility criteria, compensation details, and deadlines when present in the message.
- **Eligibility checks:** Compares extracted requirements with the configured candidate profile.
- **Shortlist assistance:** Supports inspection of relevant spreadsheet attachments and linked registration information where implemented.
- **Deadline awareness:** Helps surface urgent registration windows and placement announcements.

**Related workflow:** `tools/run_all_monitors.py`

Configure email credentials locally before running the monitor. Do not commit passwords, mailbox contents, student records, or other private data.

### 3. One-Page XeLaTeX Resume Engine

**Primary source:** `documents/cv/Parth_Mishra_Resume.tex`

- Uses LaTeX to generate a consistently formatted resume.
- Targets a compact, one-page layout.
- Supports a clean typographic design and navy-blue styling.
- Provides PDF verification through `tools/verify_pdf.py`.

The generated PDF should be checked after each resume change to confirm its page count, layout, and extractable text.

### 4. Application Tracking & Response Monitoring

**Related files:**
- `tools/personal_inbox_monitor.py`
- `tools/run_all_monitors.py`

The monitoring workflow helps manage job-search communications and follow-up tasks.

- Monitors configured inboxes for relevant application responses.
- Helps surface interview invitations and meeting information.
- Supports application tracking through `job_search_tracker.csv`.
- Can integrate with optional text-to-speech notifications where configured.

### 5. Confirmation Sync, To-Do List and ATS Poller

**Files:** `tools/sync_applied.py`, `tools/todo.py`, `tools/ats_api_poller.py`

- **`sync_applied.py`:** reads confirmation emails (read-only) and marks the matching tracker row as applied. It matches on the company **and** the role named in the email, and each message is used only once. Set `JOB_HUNT_DIR` to point it at your private data folder.
- **`todo.py`:** a markdown checklist (`TODO.md`, kept out of git) with `show`, `add`, `done` and `undo`. A prompt hook hands the list to the agent on every message, so deadlines are not forgotten.
- **`ats_api_poller.py`:** polls the Ashby, Greenhouse and Lever JSON endpoints directly, with no HTML scraping, and de-duplicates against a local SQLite table of seen jobs.

### 6. Human-in-the-Loop Autofill (runnable example)

**Folder:** [`examples/antigravity_autofill/`](examples/antigravity_autofill/)

A sanitized, tested version of the form-fill step: React-safe autofill that never guesses and stops before Submit. Includes a demo form, a recorded video and behaviour tests, all using a placeholder profile.

![autofill demo](media/autofill_demo.gif)

### 7. Portal CLI Type Checking

**Portal configurations:**
- `.agents/skills/jobbank-search/cli/tsconfig.json`
- `.agents/skills/jobdanmark-search/cli/tsconfig.json`
- `.agents/skills/jobindex-search/cli/tsconfig.json`
- `.agents/skills/jobnet-search/cli/tsconfig.json`

These TypeScript configurations include the `DOM` library alongside `ESNext` to provide the browser API type definitions required by the relevant CLI checks.

---

## 🛠️ Tech Stack

| Area | Technologies |
|---|---|
| Core automation | Python 3.12 |
| Email workflows | IMAP over SSL, SMTP |
| Job discovery | Python scripts and configured portal CLI tools |
| TypeScript tooling | TypeScript, Bun, DOM type definitions |
| Resume generation | XeLaTeX, MiKTeX |
| Data processing | JSON, CSV, OpenPyXL |
| Media and notifications | FFmpeg, Microsoft Edge-TTS |
| Database and data integrations | PostgreSQL and configured APIs |
| Development workflow | Git, GitHub Actions, Claude Code, Google Antigravity |

The exact dependencies and supported commands are defined by the relevant project configuration files.

---

## ✅ Continuous Integration & Quality Checks

The repository uses GitHub Actions to validate supported workflows.

Checks include portal CLI validation and example document compilation, among other configured jobs.

### Latest verified CI result

- **16 successful checks**
- **2 skipped checks**
- **Overall result:** All checks passed

[View GitHub Actions workflows](https://github.com/parthmishra9942/my-job-search/actions)

### TypeScript DOM compatibility fix

The following portal CLI TypeScript configurations were updated to include `"DOM"` alongside `"ESNext"` in the `lib` option:

```json
"lib": ["ESNext", "DOM"]
```

Affected portal configurations:

- `jobbank-search`
- `jobdanmark-search`
- `jobindex-search`
- `jobnet-search`

This supplies TypeScript definitions for APIs such as `Response`, `Headers`, `URL`, and `URLSearchParams` used by the relevant code and tests.

---

## 🚀 Quickstart Guide

### 1. Fork and clone

```bash
gh repo fork parthmishra9942/my-job-search --clone
cd my-job-search
```

> > [!IMPORTANT]
> A fork of this public repository is public by default. Also, `/setup` writes personal information into tracked files.
>
> If you are using this project for your own job search, review [SETUP.md](SETUP.md) and see [Section 8 of SETUP.md](SETUP.md#8-pulling-upstream-updates-into-your-fork) for instructions on pulling upstream updates while keeping your personal data private. Use a private repository for private candidate information.
=======
> **A fork of this repo is always public** — GitHub does not allow private forks of
> public repositories — and `/setup` writes your real personal data (name,
> contact details, employment history) into **tracked** files.
> If this copy is for your own job search rather than for contributing changes back,
see [Section 8 of SETUP.md](SETUP.md#8-pulling-upstream-updates-into-your-fork)
for instructions on configuring a private remote.
>>>>>>> 023df9f (docs: fix fork privacy guidance)

### 2. Set up the Python environment

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On systems where PowerShell script activation is unavailable, you can invoke the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Compile the resume

Ensure XeLaTeX is installed and available on your `PATH`.

```powershell
cd documents/cv
xelatex -interaction=nonstopmode Parth_Mishra_Resume.tex
python ../../tools/verify_pdf.py Parth_Mishra_Resume.pdf
```

Review the generated PDF to verify the layout and extracted text.

### 4. Configure and run the placement inbox monitor

From the repository root:

```powershell
python tools/college_placement_inbox_monitor.py --help
```

Review the available options, then configure the required email credentials using the setup command supported by your version of the script.

If your version supports the setup option shown below:

```powershell
python tools/college_placement_inbox_monitor.py --setup
```

Run a scan using the supported command:

```powershell
python tools/college_placement_inbox_monitor.py
```

Keep mailbox credentials in local, gitignored configuration. Never commit credentials or private email data.

### 5. Run the multi-platform scraper

Check the script's available options:

```powershell
python tools/multi_platform_scraper.py --help
```

If your installed version supports the target and role arguments:

```powershell
python tools/multi_platform_scraper.py --target linkedin --role "SDE Intern"
```

### 6. Generate the LinkedIn showcase video

Review the available options first:

```powershell
python tools/generate_linkedin_video.py --help
```

If no command-line options are required:

```powershell
python tools/generate_linkedin_video.py
```

---

## 👤 Candidate Profile & Credentials

This repository's showcased candidate profile is configured for **Parth Mishra**.

- **Education:** B.Tech Computer Science & Engineering (AI/ML), VIT Bhopal University (2023–2027)
- **CGPA:** **8.70**
- **Competitive programming:** 350+ algorithmic problems solved across LeetCode, GeeksforGeeks, and HackerRank, covering topics such as two pointers, sliding windows, trees, graphs, and dynamic programming.

### Certifications

- *Oracle Certified Foundations Associate — Agentic AI* — Oracle University, 2026
- *Applied Machine Learning in Python* — University of Michigan / Coursera  
  Credential: `G1Q6ZYPKPWP4`

### Selected projects

- **[VectorDB](https://github.com/parthmishra9942/vectordb-python):** In-memory vector database featuring HNSW graph traversal and a retrieval-augmented generation (RAG) pipeline.
- **[Insta Insights](https://github.com/parthmishra9942/insta-insights-api):** Full-stack mobile analytics and license management project using React Native, Node.js, and PostgreSQL.
- **[Autonomous Placement Engine](https://github.com/parthmishra9942/my-job-search):** Career workflow automation for job sourcing, campus placement monitoring, and application tracking.

---

## 🔐 Privacy & Security

This project may interact with personal emails, candidate profiles, resumes, job application records, and student information.

Follow these precautions:

- Never commit API keys, passwords, email credentials, session cookies, or access tokens.
- Keep private candidate information and application records out of public repositories.
- Review `git status` and `git diff --cached` before committing.
- Stage only the files required for a change instead of blindly using `git add .`.
- Use a private repository for personal job-search data.
- Verify what a script reads, writes, sends, or uploads before running it against real accounts.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
