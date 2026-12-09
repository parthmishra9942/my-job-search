"""
First-Party ATS API Poller (Ashby, Greenhouse, Lever) for Parth Mishra.
Polls structured JSON APIs directly — zero HTML scraping, zero Cloudflare blocks, zero stale jobs.
Dedupes against SQLite seen_jobs table.
"""

import sqlite3
import httpx
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "forge" / "data" / "jobs.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# 1. Initialize Dedupe Table
def init_seen_jobs_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS seen_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ats TEXT NOT NULL,
            company TEXT NOT NULL,
            job_id TEXT NOT NULL,
            title TEXT NOT NULL,
            location TEXT,
            url TEXT NOT NULL,
            published_at TEXT,
            fit_score INTEGER DEFAULT 0,
            global_score INTEGER DEFAULT 0,
            status TEXT DEFAULT 'new',
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(company, job_id)
        )
    """)
    try:
        c.execute("ALTER TABLE seen_jobs ADD COLUMN global_score INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE seen_jobs ADD COLUMN normalized_title TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        c.execute("ALTER TABLE seen_jobs ADD COLUMN applied_at TIMESTAMP")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()

init_seen_jobs_db()

# 2. Watchlist of Top AI Companies across Ashby, Greenhouse, Lever
WATCHLIST = {
    "ashby": [
        "bolna", "outmarket", "apas", "brm.ai", "reacher", "composio",
        "meraki-labs", "tensordyne", "supabase", "modal", "braintrust",
        "perplexity", "replit", "glean", "pinecone", "together", "cohere",
        "tldraw", "anysphere", "dbtlabs", "langfuse", "sentry", "dust",
        "decagon", "cartesia", "vapi", "hume", "bland", "groq", "cerebras",
        "elevenlabs", "tavus", "runway", "characterai", "phidata", "mem0",
        "unstructured", "langchain", "deepgram", "speechify", "assemblyai",
        "truefoundry", "baseten", "fireworks-ai", "deepinfra", "vellum",
        "cursor", "cognition", "harvey", "sierra", "pika", "writer",
        "sarvamai", "sarvam", "superteams", "gushwork", "yellowai",
        "qdrant", "turbopuffer", "marqo", "lancedb", "weaviate", "replicate",
        "browserbase", "stagehand", "llamaindex", "chroma", "neon", "motherduck", "axiom"
    ],
    "greenhouse": [
        "karya", "emergentlabsinc", "anthropic", "scaleai", "character",
        "huggingface", "cohere", "instabase", "runwayml", "stripe", "figma",
        "databricks", "openai", "mistral", "cursor", "perplexityai", "adept",
        "poolside", "writer", "synthesia", "jasper", "shieldai", "cognition",
        "wandb", "labelbox", "snorkelaibuilder", "snorkelai", "moveworks",
        "zilliz", "dagster-labs"
    ],
    "lever": [
        "hevodata", "mindtickle", "insiderone", "drivetrain", "palantir", "synthesia", "writer",
        "adept", "jasper", "assemblyai", "deepgram", "speechify", "langchain",
        "datarobot", "cohere", "haptik", "marqo", "weaviate"
    ]
}

GLOBAL_WHITELIST = [
    r"\bdeel\b", r"\bremote\.com\b", r"\boyster\b", r"\beor\b", r"\bemployer of record\b",
    r"\bcontractor\b", r"\bindependent contractor\b", r"\bw-?8ben\b",
    r"\banywhere in the world\b", r"\bwork from anywhere\b", r"\bglobal remote\b",
    r"\bremote \(global\)\b", r"\bremote \(worldwide\)\b", r"\bworldwide\b", r"\banywhere\b",
    r"\basync\b", r"\bgmt[\+\-]\d+\b", r"\butc[\+\-]\d+\b", r"\boverlap with\b",
    r"\bglobal\b", r"\bindia\b", r"\bbengaluru\b", r"\bbangalore\b"
]

GLOBAL_BLACKLIST = [
    r"\bauthorized to work in\b", r"\bmust be located in\b", r"\bus-based\b",
    r"\bus only\b", r"\busa only\b", r"\bunited states only\b", r"\bwithin us timezones\b",
    r"\bcannot sponsor\b", r"\bno sponsorship\b", r"\btax-residency\b",
    r"\bemea only\b", r"\buk only\b", r"\bcanada only\b", r"\beu only\b",
    r"\bno contractors\b", r"\bcannot hire contractors\b", r"\bnot open to contractors\b"
]

NEGATION_PATTERNS = [
    r"no\s+(?:independent\s+)?contractors?",
    r"cannot\s+(?:hire|contract)\s+(?:internationally|abroad)",
    r"not\s+(?:eligible|open)\s+(?:for\s+contractors?|outside\s+the\s+us)",
    r"us\s+citizenship\s+required"
]

def calculate_global_score(text: str) -> int:
    t_lower = text.lower()
    
    # 1. Immediate negative check for explicit negation
    for neg in NEGATION_PATTERNS:
        if re.search(neg, t_lower):
            return -5

    score = 0
    for pat in GLOBAL_WHITELIST:
        if re.search(pat, t_lower):
            score += 2
    for pat in GLOBAL_BLACKLIST:
        if re.search(pat, t_lower):
            score -= 3
            
    # Location signal
    if re.search(r"\bremote\b", t_lower) and not re.search(r"\bremote\s*[\-\(]\s*(?:us|usa|united states|uk|canada|eu)\b", t_lower):
        if score >= 0:
            score += 1
            
    return score

def normalize_title(title: str) -> str:
    """Normalizes title for fine-grained deduplication so applying to one role doesn't block other roles."""
    cleaned = re.sub(r"\b(junior|senior|sr|lead|staff|intern|internship|associate|i|ii|iii)\b", "", title.lower())
    cleaned = re.sub(r"[^a-z0-9]", "", cleaned)
    return cleaned

def calculate_fit_score(title: str, location: str, company: str) -> int:
    score = 0
    t_lower = title.lower()
    l_lower = location.lower() if location else ""
    
    # Negative patterns (Word bounded)
    has_senior = bool(re.search(r"\b(senior|sr|lead|staff|principal|director|vp|head of|manager)\b", t_lower))
    has_junior = bool(re.search(r"\b(intern|internship|junior|entry|associate|new grad|fresher)\b", t_lower))
    
    # Disqualify senior-only roles
    if has_senior and not has_junior:
        return 0
        
    # AI & Core Stack match (0 to 5 points)
    if re.search(r"\b(agent|agents|rag|vector|vectordb|llm|llms|generative ai|genai|gen ai|inference)\b", t_lower):
        score += 5
    elif re.search(r"\b(ai engineer|machine learning|ml engineer|deep learning|nlp|computer vision)\b", t_lower):
        score += 4
    elif re.search(r"\b(ai|ml|python|backend|systems engineer)\b", t_lower):
        score += 3
    elif re.search(r"\b(software engineer|developer|solutions engineer|full stack)\b", t_lower):
        score += 2

    # Seniority match (0 to 3 points)
    if has_junior:
        score += 3
    else:
        # Standard unlabelled roles at startups are entry-accessible
        score += 2
        
    # Location match (0 to 2 points)
    if re.search(r"\b(india|bengaluru|bangalore|delhi|noida|gurgaon|pune|hyderabad|mumbai|remote|anywhere|worldwide|global)\b", l_lower):
        score += 2
        
    return min(score, 10)

# 3. Filtering Heuristics (Strict Word Boundaries)
INCLUDE_KEYWORDS = [
    r"\bai\b", r"\bml\b", r"\bmachine learning\b", r"\bllm\b", r"\bagent\b",
    r"\bbackend\b", r"\bsoftware engineer\b", r"\bpython\b", r"\bintern\b",
    r"\binternship\b", r"\bdeveloper\b", r"\bfull stack\b", r"\bforward deployed\b",
    r"\bfde\b", r"\bsolutions engineer\b", r"\bsystems engineer\b"
]

EXCLUDE_SENIORITY = [
    r"\bsenior\b", r"\bsr\b", r"\bstaff\b", r"\bprincipal\b",
    r"\bdirector\b", r"\bvp\b", r"\bhead of\b", r"\blead\b", r"\bmanager\b"
]

LOCATION_WHITELIST = [
    r"\bremote\b", r"\banywhere\b", r"\bworldwide\b", r"\bglobal\b", r"\bindia\b",
    r"\bbengaluru\b", r"\bbangalore\b", r"\bdelhi\b", r"\bpune\b", r"\bhyderabad\b", r"\bmumbai\b"
]

def is_title_match(title: str) -> bool:
    t_lower = title.lower()
    # Check exclude
    for pat in EXCLUDE_SENIORITY:
        if re.search(pat, t_lower) and not any(w in t_lower for w in ["intern", "junior", "associate"]):
            return False
    # Check include
    for pat in INCLUDE_KEYWORDS:
        if re.search(pat, t_lower):
            return True
    return False

def is_location_match(location_str: str) -> bool:
    if not location_str:
        return True # Default to inspect
    l_lower = location_str.lower()
    for pat in LOCATION_WHITELIST:
        if re.search(pat, l_lower):
            return True
    return False
    return False

# 4. ATS Pollers
def poll_ashby(client: httpx.Client, company: str):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{company}?includeCompensation=true"
    try:
        resp = client.get(url, timeout=10)
        if resp.status_code != 200:
            return []
        data = resp.json()
        jobs = data.get("jobs", [])
        results = []
        for j in jobs:
            title = j.get("title", "")
            if not is_title_match(title):
                continue
            
            loc = j.get("location", "")
            sec_locs = [s.get("location", "") for s in j.get("secondaryLocations", []) if isinstance(s, dict)]
            full_loc = ", ".join(filter(None, [loc] + sec_locs))
            if not is_location_match(full_loc):
                continue

            results.append({
                "ats": "ashby",
                "company": company,
                "job_id": str(j.get("id")),
                "title": title,
                "location": full_loc or "Remote / Not Listed",
                "url": j.get("jobUrl", f"https://jobs.ashbyhq.com/{company}/{j.get('id')}"),
                "published_at": j.get("publishedAt", "")
            })
        return results
    except Exception as e:
        return []

def poll_greenhouse(client: httpx.Client, company: str):
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs?content=true"
    try:
        resp = client.get(url, timeout=10)
        if resp.status_code != 200:
            return []
        data = resp.json()
        jobs = data.get("jobs", [])
        results = []
        for j in jobs:
            title = j.get("title", "")
            if not is_title_match(title):
                continue
            
            loc = j.get("location", {}).get("name", "") if isinstance(j.get("location"), dict) else ""
            if not is_location_match(loc):
                continue

            results.append({
                "ats": "greenhouse",
                "company": company,
                "job_id": str(j.get("id")),
                "title": title,
                "location": loc or "Remote / Not Listed",
                "url": j.get("absolute_url", f"https://job-boards.greenhouse.io/{company}/jobs/{j.get('id')}"),
                "published_at": j.get("updated_at", "")
            })
        return results
    except Exception as e:
        return []

def poll_lever(client: httpx.Client, company: str):
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    try:
        resp = client.get(url, timeout=10)
        if resp.status_code != 200:
            return []
        jobs = resp.json()
        if not isinstance(jobs, list):
            return []
        results = []
        for j in jobs:
            title = j.get("text", "")
            if not is_title_match(title):
                continue
            
            cats = j.get("categories", {})
            loc = cats.get("location", "") if isinstance(cats, dict) else ""
            all_locs = cats.get("allLocations", []) if isinstance(cats, dict) else []
            full_loc = ", ".join(filter(None, [loc] + all_locs))
            if not is_location_match(full_loc):
                continue

            created_epoch = j.get("createdAt")
            created_str = datetime.fromtimestamp(created_epoch / 1000, tz=timezone.utc).isoformat() if created_epoch else ""

            results.append({
                "ats": "lever",
                "company": company,
                "job_id": str(j.get("id")),
                "title": title,
                "location": full_loc or "Remote / Not Listed",
                "url": j.get("hostedUrl", f"https://jobs.lever.co/{company}/{j.get('id')}"),
                "published_at": created_str
            })
        return results
    except Exception as e:
        return []

def record_and_filter_new(jobs):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    new_jobs = []
    
    for j in jobs:
        fit = calculate_fit_score(j["title"], j["location"], j["company"])
        global_s = calculate_global_score(j["title"] + " " + j["location"])
        norm_title = normalize_title(j["title"])
        j["fit_score"] = fit
        j["global_score"] = global_s
        j["normalized_title"] = norm_title
        try:
            c.execute("""
                INSERT INTO seen_jobs (ats, company, job_id, title, location, url, published_at, fit_score, global_score, normalized_title)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (j["ats"], j["company"], j["job_id"], j["title"], j["location"], j["url"], j["published_at"], fit, global_s, norm_title))
            new_jobs.append(j)
        except sqlite3.IntegrityError:
            # Already seen, but update fit_score and global_score if needed
            c.execute("UPDATE seen_jobs SET fit_score = ?, global_score = ?, normalized_title = ? WHERE company = ? AND job_id = ?", (fit, global_s, norm_title, j["company"], j["job_id"]))
            continue
            
    conn.commit()
    conn.close()
    return new_jobs

def run_poller():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "application/json"
    }
    client = httpx.Client(headers=headers, follow_redirects=True, timeout=12)
    
    all_discovered = []
    print("=== Polling First-Party ATS APIs (Ashby, Greenhouse, Lever) ===")
    
    # 1. Ashby
    for comp in WATCHLIST["ashby"]:
        res = poll_ashby(client, comp)
        if res:
            print(f"  [Ashby] {comp}: Found {len(res)} matching roles")
            all_discovered.extend(res)
            
    # 2. Greenhouse
    for comp in WATCHLIST["greenhouse"]:
        res = poll_greenhouse(client, comp)
        if res:
            print(f"  [Greenhouse] {comp}: Found {len(res)} matching roles")
            all_discovered.extend(res)
            
    # 3. Lever
    for comp in WATCHLIST["lever"]:
        res = poll_lever(client, comp)
        if res:
            print(f"  [Lever] {comp}: Found {len(res)} matching roles")
            all_discovered.extend(res)
            
    # Record and dedupe in SQLite
    fresh_new = record_and_filter_new(all_discovered)
    print(f"\nTotal Matching Active Roles: {len(all_discovered)}")
    print(f"Brand New (Unseen) Roles Added to Pipeline: {len(fresh_new)}")
    
    return all_discovered, fresh_new

if __name__ == "__main__":
    discovered, new_jobs = run_poller()
    if new_jobs:
        print("\n--- Fresh Qualified Roles Ready for AutoFill ---")
        for i, j in enumerate(new_jobs[:10], 1):
            print(f"{i}. [{j['company'].upper()}] {j['title']} ({j['location']})")
            print(f"   URL: {j['url']}")
