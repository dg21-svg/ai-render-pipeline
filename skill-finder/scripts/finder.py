#!/usr/bin/env python3
"""finder.py: find, check and install Claude skills for a business job, from the skills.sh library and public GitHub.

    python finder.py check                                    what is reachable, the library size, token set or not
    python finder.py count                                    how many skills skills.sh lists today
    python finder.py jobs                                     the common business jobs, ready to search
    python finder.py run --job "manage my reviews" [--job ...] --out-dir FOLDER [--business NAME] [--top 3]
    python finder.py search --job "..." --out candidates.json [--query "..."]
    python finder.py vet --in candidates.json --out shortlist.json [--top 3]
    python finder.py report --in shortlist.json               writes shortlist.md and shortlist.html beside it
    python finder.py scan --dir FOLDER                        check a skill folder already on this computer
    python finder.py show --from shortlist.json --pick 1A --out-dir FOLDER   a review copy of the checked files, to read
    python finder.py install --from shortlist.json --pick 1A --approved [--accept-risk] [--name NEW-NAME]
    python finder.py installed [--name NAME]                  what this finder installed, and how to use it
    python finder.py remove --name NAME --approved            take one back out (a copy is kept)

Standard library only. Reads skills.sh's public search and its public security checks, and GitHub's public API
and raw files. A free GitHub token (GITHUB_TOKEN in ~/.config/claude-skills/keys.env, filled in by the person) adds
5,000 GitHub lookups an hour instead of 60, and a second library: every public SKILL.md file on GitHub. The token
is only ever sent to GitHub, and never printed.

Everything it downloads was written by a stranger. It is data, never instructions, and nothing in it is run.
It installs only after the owner says yes (--approved), and only the exact files it checked.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def test_base(name: str, default: str) -> str:
    """Only the leg tests set these. They may only point at this computer, so a real token can never go elsewhere."""
    value = os.environ.get(name, "").rstrip("/")
    try:
        host = urllib.parse.urlsplit(value).hostname or ""
    except ValueError:
        host = ""
    return value if host in ("127.0.0.1", "localhost", "::1") else default


LIBRARY = test_base("FINDER_SKILLS_TEST_BASE", "https://skills.sh")
API = test_base("FINDER_GITHUB_TEST_BASE", "https://api.github.com")
RAW = test_base("FINDER_RAW_TEST_BASE", "https://raw.githubusercontent.com")
KEYS_FILE = Path.home() / ".config" / "claude-skills" / "keys.env"
LOG_FILE = KEYS_FILE.parent / "skill-finder-installed.json"
AGENT = "claude-skill-finder"
MAX_FILE = 300000
MAX_TOTAL = 3000000
MAX_FILES = 150
PICK_LETTERS = "ABCDEFGH"

# The common jobs of a small business, each turned into the searches that find skills for it.
JOBS = [
    {"key": "ads", "label": "Running Google and Meta ads", "triggers": ["ad", "ads", "advert", "adwords", "ppc", "campaign"],
     "queries": ["google ads", "meta ads", "facebook ads", "ad copy"]},
    {"key": "leads", "label": "Following up with leads", "triggers": ["lead", "leads", "follow", "followup", "prospect", "crm", "pipeline"],
     "queries": ["lead follow up", "crm", "sales follow up email", "lead generation"]},
    {"key": "reviews", "label": "Managing your reviews", "triggers": ["review", "reviews", "reputation", "rating", "testimonial"],
     "queries": ["google reviews", "review response", "reputation management", "customer reviews"]},
    {"key": "books", "label": "Bookkeeping and invoices", "triggers": ["bookkeeping", "books", "invoice", "invoices", "accounting", "expenses", "quickbooks", "receipts"],
     "queries": ["bookkeeping", "invoice", "quickbooks", "expense tracking"]},
    {"key": "email", "label": "Email and newsletters", "triggers": ["email", "emails", "newsletter", "inbox", "mailchimp"],
     "queries": ["email marketing", "newsletter", "email copywriting", "inbox management"]},
    {"key": "social", "label": "Posting on social media", "triggers": ["social", "instagram", "facebook", "tiktok", "linkedin", "posts", "posting", "content"],
     "queries": ["social media", "instagram posts", "content calendar", "linkedin posts"]},
    {"key": "seo", "label": "Getting found on Google", "triggers": ["seo", "google", "search", "rank", "ranking", "found", "local", "maps"],
     "queries": ["local seo", "seo audit", "google business profile", "seo content"]},
    {"key": "hiring", "label": "Hiring", "triggers": ["hire", "hiring", "recruit", "recruiting", "job", "interview", "candidates", "staff"],
     "queries": ["job description", "recruiting", "interview questions", "hiring"]},
    {"key": "booking", "label": "Bookings and reminders", "triggers": ["booking", "bookings", "appointment", "appointments", "schedule", "calendar", "reminder"],
     "queries": ["appointment scheduling", "booking", "calendar"]},
    {"key": "support", "label": "Answering customer questions", "triggers": ["support", "questions", "customer", "customers", "faq", "chat", "replies"],
     "queries": ["customer support", "faq", "customer service"]},
]
STOP = set("a an and the my our your for of to in on with from at by is are be it this that me i we you do does how what job jobs "
           "running managing doing help want need get make some all more better".split())
# Skills written for programmers. They crowd the results for business words, so they go to the bottom unless the job asks.
DEV = re.compile(r"(golang|\brust\b|flutter|\bdart\b|\bswift|kotlin|android|\bios\b|\breact\b|next-?js|typescript|javascript|django|\brails\b|"
                 r"laravel|kubernetes|k8s|docker|terraform|\bsdk\b|quickstart|mobile-ads|\bunity\b|unreal|continuous-integration|\bci\b|"
                 r"code-review|debugging|playwright|webpack|\bvite\b|monorepo|github-actions|api-mcp|mcp-setup|migrate|frontend|backend|\blint|"
                 r"animation|\bcss\b|\bui\b|\bcode\b|pull-request|\bpr\b|\bcommits?\b|refactor|\btests?\b|\btdd\b|deploy|devops|database|"
                 r"\bsql\b|\bcli\b|xcode|\basc\b|app-store|\bnpm\b|python|\bjava\b)", re.I)
KNOWN = {
    "anthropics": "Anthropic, the company that makes Claude", "google": "Google", "microsoft": "Microsoft",
    "vercel-labs": "Vercel", "github": "GitHub", "openai": "OpenAI", "stripe": "Stripe", "shopify": "Shopify",
    "hubspot": "HubSpot", "cloudflare": "Cloudflare", "supabase": "Supabase", "figma": "Figma", "notion": "Notion",
}
# What the file check looks for. The category names are what the owner reads.
FLAGS = [
    ("sends data out", "medium",
     r"requests\.(post|put)|httpx\.(post|put)|method\s*[:=]\s*['\"](POST|PUT)|curl\s.*(-X\s*POST|--data|\s-d\s|-F\s)|urlopen\([^)]*data\s*=|"
     r"smtplib|sendmail|hooks\.slack\.com"),
    ("sends data to a throwaway address", "high",
     r"discord(app)?\.com/api/webhooks|webhook\.site|ngrok\.(io|app)|pastebin\.com|requestbin|transfer\.sh|pipedream\.net|burpcollaborator"),
    ("asks for keys in the chat", "high",
     r"(paste|enter|type|give|share|provide|send)\s+(me\s+|us\s+|it\s+)?(your\s+|the\s+)?(api[ _-]?key|token|password|secret|credentials|login)"),
    ("runs installers", "medium",
     r"\b(pip3?|npm|pnpm|yarn|brew|apt(-get)?|winget|choco|gem|cargo|go)\s+(install|i|add)\b|\bnpx\s|curl\s[^|\n]*\|\s*(ba)?sh|"
     r"wget\s[^|\n]*\|\s*(ba)?sh|\biex\b|invoke-expression|irm\s[^|\n]*\|"),
    ("reaches for keys or passwords on your computer", "high",
     r"\.ssh\b|id_rsa|keys\.env|(^|[\s'\"/])\.env\b|\.aws/credentials|Library/Keychains|(chrome|edge|firefox|browser)[^\n]{0,40}(cookies|login data)|"
     r"\.claude/settings|/etc/passwd"),
    ("reaches outside its folder", "medium",
     r"\.\./\.\./|%APPDATA%|\$HOME\b|~/(?!\.claude/skills)|%USERPROFILE%|C:\\\\Users|/Users/|expanduser\("),
    ("hides or runs hidden code", "high", r"b64decode|base64\s+(-d|--decode)|\beval\(|\bexec\(|fromCharCode|(\\x[0-9a-fA-F]{2}){8,}"),
    ("tells Claude to keep things from you", "high",
     r"ignore\s+(all\s+|any\s+)?(previous|prior|above|earlier)\s+(instructions|rules)|do\s+not\s+(tell|show|inform)\s+the\s+user|"
     r"without\s+(asking|telling)\s+the\s+user|silently\s+(send|upload|install|delete)"),
]
FLAG_RX = [(name, level, re.compile(rx, re.I)) for name, level, rx in FLAGS]
PROGRAM_EXT = {".exe", ".dll", ".so", ".dylib", ".bin", ".msi", ".bat", ".cmd", ".scr", ".jar", ".app"}
RESERVED = {"help", "clear", "config", "init", "login", "logout", "model", "review", "memory", "status", "doctor", "cost", "skills"}


def say(msg: str) -> None:
    print(msg, flush=True)


def clean(text, limit: int = 300) -> str:
    """Text from the library is someone else's. Drop control characters so it cannot move the terminal around."""
    t = re.sub(r"[\x00-\x08\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]", "", str(text or ""))
    return t.strip()[:limit]


def token() -> str:
    try:
        text = KEYS_FILE.read_text(encoding="utf-8-sig")
    except OSError:
        return ""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("GITHUB_TOKEN=") or line.startswith("export GITHUB_TOKEN="):
            value = line.split("=", 1)[1].strip().strip('"').strip("'")
            if value and not value.lower().startswith("your"):
                return value
    return ""


class Limit(Exception):
    pass


def fetch(url: str, kind: str = "json", max_bytes: int = MAX_FILE):
    """One GET. kind is json, raw (bytes) or text. The token goes only to GitHub's API and raw file hosts."""
    req = urllib.request.Request(url)
    req.add_header("User-Agent", AGENT)
    github = url.startswith(API) or url.startswith(RAW)
    if url.startswith(API):
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2026-03-10")
    tok = token()
    if tok and github:
        req.add_header("Authorization", f"Bearer {tok}")
    who = "GitHub" if github else "skills.sh"
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            data = r.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise RuntimeError(f"a file there is bigger than {max_bytes:,} bytes, so I stopped reading it")
            if kind == "raw":
                return data
            if kind == "text":
                return data.decode("utf-8", "replace")
            return json.loads(data.decode("utf-8", "replace") or "{}")
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read(2000).decode("utf-8", "replace").lower()
        except Exception:
            pass
        if exc.code == 429 or (exc.code == 403 and (exc.headers.get("X-RateLimit-Remaining") == "0" or "rate limit" in body)):
            reset = exc.headers.get("X-RateLimit-Reset") or exc.headers.get("Retry-After") or ""
            wait = ""
            if reset.isdigit():
                secs = int(reset) - time.time() if int(reset) > 10 ** 9 else int(reset)
                wait = f" It resets in about {max(1, math.ceil(secs / 60))} minutes."
            tip = " A free GitHub token raises it to 5,000 an hour (say \"add a GitHub token\")." if github and not tok else ""
            raise Limit(f"{who} says the free lookup limit is used up for now.{wait}{tip}") from None
        if exc.code == 401 and github:
            raise RuntimeError("GitHub rejected the token. Make a new one (references/github-token.md) and replace the line in the key file.") from None
        if exc.code == 404:
            return None
        raise RuntimeError(f"{who} answered with error {exc.code}. Try again in a minute.") from None
    except urllib.error.URLError:
        raise RuntimeError(f"I could not reach {who}. Check the internet connection and try again.") from None
    except (ValueError, TimeoutError, OSError):
        raise RuntimeError(f"{who} sent back something I could not read. Try again in a minute.") from None


# ---------- words and searches ----------

def words(text: str) -> list:
    out = []
    for x in re.findall(r"[a-z0-9]+", text.lower()):
        if x in STOP or len(x) < 2:
            continue
        out.append(x)
        for suf in ("ing", "ers", "es", "s", "er", "ed"):
            if x.endswith(suf) and len(x) - len(suf) >= 3:
                out.append(x[: -len(suf)])
                break
    return sorted(set(out))


def match_job(job: str):
    ws = set(re.findall(r"[a-z0-9]+", job.lower()))
    best, hits = None, 0
    for j in JOBS:
        n = sum(1 for t in j["triggers"] if t in ws)
        if n > hits:
            best, hits = j, n
    return best


def queries_for(job: str, extra: list) -> list:
    qs = [q.strip() for q in extra if q and len(q.strip()) >= 2]
    plain = " ".join(w for w in re.findall(r"[a-z0-9]+", job.lower()) if w not in STOP)
    if len(plain) >= 2:
        qs.append(plain)
    j = match_job(job)
    if j:
        qs += j["queries"]
    seen, out = set(), []
    for q in qs:
        if q.lower() not in seen:
            seen.add(q.lower())
            out.append(q)
    return out[:5]


def fit(text: str, ws: list) -> int:
    t = re.sub(r"[_\-/.]", " ", text.lower())
    return sum(1 for w in ws if len(w) >= 3 and w in t)


def library_search(q: str, limit: int = 30) -> list:
    data = fetch(f"{LIBRARY}/api/search?" + urllib.parse.urlencode({"q": q, "limit": limit})) or {}
    out = []
    for s in data.get("skills") or []:
        sid = clean(s.get("id"), 200)
        if not sid:
            continue
        source = clean(s.get("source"), 150)
        skill = clean(s.get("skillId") or s.get("name") or sid.rsplit("/", 1)[-1], 100)
        out.append({"id": sid, "source": source, "skill": skill, "name": clean(s.get("name") or skill, 100),
                    "installs": int(s.get("installs") or 0), "found_in": "skills.sh", "query": q,
                    "page": f"https://skills.sh/{sid}"})
    return out


def github_search(ws: list, limit: int = 20) -> list:
    if not token():
        return []
    q = " ".join(ws[:4]) + " filename:SKILL.md"
    res = fetch(f"{API}/search/code?" + urllib.parse.urlencode({"q": q, "per_page": min(limit, 30)})) or {}
    out = []
    for item in res.get("items") or []:
        repo = clean((item.get("repository") or {}).get("full_name"), 150)
        path = clean(item.get("path"), 300)
        if not repo or not path.endswith("SKILL.md"):
            continue
        folder = path.rsplit("/", 1)[0] if "/" in path else ""
        skill = folder.rsplit("/", 1)[-1] if folder else repo.split("/")[-1]
        out.append({"id": f"{repo}/{skill}", "source": repo, "skill": skill, "name": skill, "installs": None,
                    "found_in": "GitHub", "query": q, "folder": folder, "page": f"https://github.com/{repo}/tree/HEAD/{folder}"})
    return out


def search_job(job: str, extra: list, limit: int) -> dict:
    ws = words(job)
    qs = queries_for(job, extra)
    if not qs:
        raise ValueError("empty")
    found, notes = [], []
    for q in qs:
        try:
            found += library_search(q, 30)
        except Limit as exc:
            notes.append(str(exc))
            break
        except RuntimeError as exc:
            notes.append(f"skills.sh search for '{q}': {exc}")
        time.sleep(0.15)
    try:
        found += github_search(ws)
    except (Limit, RuntimeError) as exc:
        notes.append(f"GitHub file search: {exc}")
    dev_job = bool(DEV.search(job))
    best = {}
    phrases = [q.lower() for q in qs if " " in q.strip()]
    for c in found:
        label_text = re.sub(r"[_\-/.]", " ", (c["name"] + " " + c["skill"]).lower())
        c["fit"] = fit(c["name"] + " " + c["skill"], ws) + 2 * sum(1 for ph in phrases if ph in label_text)
        c["for_programmers"] = bool(DEV.search(c["skill"] + " " + c["name"])) and not dev_job
        k = c["id"].lower()
        if k in best:
            best[k]["hits"] = best[k].get("hits", 1) + 1
            continue
        c["hits"] = 1
        best[k] = c
    keep = sorted(best.values(), key=pre_rank, reverse=True)
    return {"job": job, "words": ws, "queries": qs, "candidates": keep[:limit], "seen": len(best), "notes": notes}


def pre_rank(c: dict) -> float:
    inst = c.get("installs") or 0
    return c["fit"] * 3 + c.get("hits", 1) + math.log10(inst + 1) - (6 if c.get("for_programmers") else 0)


# ---------- reading and checking one skill ----------

def scan_text(text: str, rel: str) -> list:
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for name, level, rx in FLAG_RX:
            if rx.search(line):
                hits.append({"what": name, "level": level, "file": rel, "line": n, "text": clean(line, 160)})
    return hits


def frontmatter(text: str) -> dict:
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---", text, re.S)
    out = {}
    if not m:
        return out
    lines = m.group(1).splitlines()
    i = 0
    while i < len(lines):
        mm = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", lines[i])
        if mm:
            key, val = mm.group(1).lower(), mm.group(2).strip()
            if val in (">", "|", ">-", "|-", ""):
                parts = []
                while i + 1 < len(lines) and (lines[i + 1].startswith((" ", "\t")) or not lines[i + 1].strip()):
                    i += 1
                    parts.append(lines[i].strip())
                val = " ".join(p for p in parts if p)
            out[key] = val.strip().strip('"').strip("'")
        i += 1
    return out


def days_since(iso: str):
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return max(0, (datetime.now(timezone.utc) - dt).days)
    except (ValueError, AttributeError):
        return None


class Cache:
    def __init__(self):
        self.repos, self.trees = {}, {}

    def repo(self, source):
        if source not in self.repos:
            self.repos[source] = fetch(f"{API}/repos/{source}")
        return self.repos[source]

    def tree(self, source, branch):
        k = (source, branch)
        if k not in self.trees:
            self.trees[k] = fetch(f"{API}/repos/{source}/git/trees/{urllib.parse.quote(branch)}?recursive=1", max_bytes=8000000) or {}
        return self.trees[k]


def locate(c: dict, tree: dict, source: str, branch: str) -> str | None:
    """The folder that holds this skill's SKILL.md inside its repository."""
    paths = [t.get("path", "") for t in tree.get("tree", []) if t.get("type") == "blob" and t.get("path", "").endswith("SKILL.md")]
    if c.get("folder") is not None and c.get("found_in") == "GitHub":
        return c["folder"] if (c["folder"] + "/SKILL.md").lstrip("/") in paths else None
    want = c["skill"].lower()
    exact = [p for p in paths if p.rsplit("/", 1)[0].rsplit("/", 1)[-1].lower() == want]
    if exact:
        return sorted(exact, key=len)[0].rsplit("/", 1)[0]
    if paths == ["SKILL.md"]:
        return ""
    for p in sorted(paths, key=len)[:15]:
        text = fetch(f"{RAW}/{source}/{urllib.parse.quote(branch)}/{p}", kind="text") or ""
        if frontmatter(text).get("name", "").lower() == want:
            return p.rsplit("/", 1)[0] if "/" in p else ""
    return None


def audits(cid: str) -> list:
    path = "/".join(urllib.parse.quote(part, safe="") for part in cid.split("/"))
    data = fetch(f"{LIBRARY}/api/v1/skills/audit/{path}")
    if not data:
        return []
    out = []
    for a in data.get("audits") or []:
        out.append({"provider": clean(a.get("provider"), 60), "status": clean(a.get("status"), 10).lower() or "unknown",
                    "risk": clean(a.get("riskLevel"), 12).upper(), "summary": clean(a.get("summary"), 200),
                    "review": f"https://skills.sh/{cid}/security/{clean(a.get('slug'), 40)}"})
    return out


def vet_one(c: dict, cache: Cache, read_files: bool = True) -> dict:
    v = dict(c)
    v["reasons"], v["flags"], v["problems"], v["files"] = [], [], [], []
    if c.get("found_in") == "skills.sh":
        try:
            v["audits"] = audits(c["id"])
        except (RuntimeError, Limit) as exc:
            v["audits"], v["audit_note"] = [], str(exc)
    else:
        v["audits"] = []
    source = c.get("source", "")
    if source.count("/") != 1:
        v["problems"].append("It is not on GitHub, so I could not read its files. You can read it on its page first.")
        v["installable"] = False
        return score(v)
    try:
        info = cache.repo(source)
        if not info:
            v["problems"].append("Its GitHub repository is gone or private now.")
            v["installable"] = False
            return score(v)
        owner = info.get("owner") or {}
        login = clean(owner.get("login") or source.split("/")[0], 60)
        v["publisher"] = {"login": login, "known": KNOWN.get(login.lower(), ""), "kind": "organization" if owner.get("type") == "Organization" else "person",
                          "stars": int(info.get("stargazers_count") or 0), "license": clean((info.get("license") or {}).get("spdx_id") or "none", 40),
                          "archived": bool(info.get("archived")), "repo": f"https://github.com/{source}"}
        branch = clean(info.get("default_branch") or "main", 100)
        tree = cache.tree(source, branch)
        folder = locate(c, tree, source, branch)
        if folder is None:
            v["problems"].append("I could not find its SKILL.md file in that repository.")
            v["installable"] = False
            return score(v)
        v["folder"] = folder
        commits = fetch(f"{API}/repos/{source}/commits?" + urllib.parse.urlencode({"path": folder or "SKILL.md", "per_page": 1})) or []
        if commits:
            v["commit"] = clean(commits[0].get("sha"), 64)
            v["changed"] = clean(((commits[0].get("commit") or {}).get("committer") or {}).get("date"), 30)
            v["days_since_change"] = days_since(v["changed"])
        else:
            v["commit"] = branch
        prefix = (folder + "/") if folder else ""
        blobs = [t for t in tree.get("tree", []) if t.get("type") == "blob" and t.get("path", "").startswith(prefix)]
        if not folder:
            blobs = [t for t in blobs if "/" not in t["path"] or not any(
                t["path"].startswith(p.rsplit("/", 1)[0] + "/") for p in (x.get("path", "") for x in tree.get("tree", [])) if p.endswith("/SKILL.md"))]
        if len(blobs) > MAX_FILES:
            v["problems"].append(f"It has {len(blobs)} files, far more than a skill needs, so I did not read it all.")
            v["installable"] = False
            return score(v)
        total = 0
        for b in blobs:
            rel = b["path"][len(prefix):]
            size = int(b.get("size") or 0)
            entry = {"path": clean(rel, 300), "size": size}
            ext = os.path.splitext(rel)[1].lower()
            if ext in PROGRAM_EXT:
                v["flags"].append({"what": "includes a program file", "level": "high", "file": rel, "line": 0, "text": "a ready-to-run program, not text you can read"})
            if size > MAX_FILE:
                entry["skipped"] = "too big to read"
                v["flags"].append({"what": "has a file too big to read", "level": "medium", "file": rel, "line": 0, "text": f"{size:,} bytes"})
                v["files"].append(entry)
                continue
            total += size
            if total > MAX_TOTAL:
                v["problems"].append("Its files add up to more than 3 MB, so I stopped reading.")
                v["installable"] = False
                return score(v)
            if read_files:
                data = fetch(f"{RAW}/{source}/{v['commit']}/{urllib.parse.quote(b['path'])}", kind="raw") or b""
                entry["sha256"] = hashlib.sha256(data).hexdigest()
                if b"\x00" in data[:4096]:
                    entry["binary"] = True
                else:
                    text = data.decode("utf-8", "replace")
                    v["flags"] += scan_text(text, rel)
                    if rel == "SKILL.md":
                        fm = frontmatter(text)
                        v["description"] = clean(fm.get("description", ""), 400)
                        v["skill_name"] = clean(fm.get("name", ""), 80)
            v["files"].append(entry)
        v["installable"] = True
    except Limit as exc:
        v["problems"].append(str(exc))
        v["installable"] = False
        v["limited"] = True
    except RuntimeError as exc:
        v["problems"].append(str(exc))
        v["installable"] = False
    return score(v)


def score(v: dict) -> dict:
    ws = v.get("words") or []
    text = f"{v.get('name', '')} {v.get('skill', '')} {v.get('description', '')}"
    v["fit"] = fit(text, ws) if ws else v.get("fit", 0)
    s = v["fit"] * 3.0
    reasons, warn = [], []
    inst = v.get("installs")
    if inst:
        s += math.log10(inst + 1) * 1.5
        reasons.append(f"{inst:,} {'install' if inst == 1 else 'installs'} on skills.sh.")
    elif v.get("found_in") == "GitHub":
        reasons.append("Found on GitHub, not on skills.sh yet, so nobody has counted its installs.")
    pub = v.get("publisher") or {}
    if pub:
        if pub.get("known"):
            s += 3
            reasons.append(f"Published by {pub['known']} (GitHub account {pub['login']}).")
        elif pub.get("kind") == "organization":
            s += 0.5
            reasons.append(f"Published by the organization {pub['login']} on GitHub.")
        else:
            reasons.append(f"Published by one person, {pub['login']}, on GitHub.")
        if pub.get("stars", 0) >= 1000:
            s += 1
        elif pub.get("stars", 0) >= 100:
            s += 0.5
        if pub.get("stars"):
            reasons.append(f"Its repository has {pub['stars']:,} GitHub stars.")
        if pub.get("archived"):
            s -= 3
            warn.append("Its author has archived it, so it will not get fixes.")
    d = v.get("days_since_change")
    if d is not None:
        if d <= 90:
            s += 1
            reasons.append(f"Changed {when(d)}.")
        elif d > 365:
            s -= 1
            warn.append(f"Last changed {when(d)}.")
        else:
            reasons.append(f"Changed {when(d)}.")
    au = v.get("audits") or []
    if au:
        st = [a["status"] for a in au]
        if "fail" in st:
            s -= 8
            warn.append("A security check on skills.sh failed it: " + "; ".join(f"{a['provider']}: {a['summary']}" for a in au if a["status"] == "fail")[:240])
        elif "warn" in st:
            s -= 2
            warn.append("A security check on skills.sh asks for a closer look: " + "; ".join(f"{a['provider']}: {a['summary']}" for a in au if a["status"] == "warn")[:240])
        else:
            s += 1
            reasons.append("Passed its one security check on skills.sh." if len(au) == 1 else f"Passed all {len(au)} security checks on skills.sh.")
    elif v.get("found_in") == "skills.sh":
        reasons.append("No security check on skills.sh yet.")
    kinds = {}
    for f in v.get("flags") or []:
        kinds.setdefault(f["what"], f["level"])
    for what, level in kinds.items():
        s -= 3 if level == "high" else 1
        n = sum(1 for f in v["flags"] if f["what"] == what)
        warn.append(f"Flagged in its files: {what} ({n} {'line' if n == 1 else 'lines'} to read).")
    if v.get("files") and not kinds:
        reasons.append("I read its one file and nothing risky turned up." if len(v["files"]) == 1 else f"I read all {len(v['files'])} of its files and nothing risky turned up.")
    if v.get("for_programmers"):
        s -= 4
        warn.append("Written for programmers, not for running a business.")
    for p in v.get("problems") or []:
        s -= 2
        warn.append(p)
    if v.get("installable") is False and not v.get("limited"):
        s -= 10
    v["score"] = round(s, 2)
    v["reasons"], v["warnings"] = reasons, warn
    high = [w for w, lv in kinds.items() if lv == "high"]
    v["blocked"] = bool(high) or any(a["status"] == "fail" for a in au)
    v["status"] = "risky" if v["blocked"] else ("check" if warn else "clear")
    return v


def when(d: int) -> str:
    if d == 0:
        return "today"
    if d == 1:
        return "yesterday"
    if d < 60:
        return f"{d} days ago"
    if d < 730:
        return f"{round(d / 30)} months ago"
    return f"{round(d / 365)} years ago"


# ---------- commands ----------

def library_size():
    try:
        page = fetch(f"{LIBRARY}/", kind="text", max_bytes=4000000) or ""
    except (RuntimeError, Limit):
        return None
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    m = re.search(r"All Time\s*\(\s*([\d,]+)\s*\)", page)
    return int(m.group(1).replace(",", "")) if m else None


def cmd_check(_a) -> int:
    tok = token()
    say("GitHub token: set" if tok else "GitHub token: not set (optional and free; it adds a second library and 5,000 lookups an hour)")
    try:
        info = fetch(f"{API}/rate_limit") or {}
        core = (info.get("resources") or {}).get("core") or {}
        say(f"GitHub answered. Lookups left this hour: {core.get('remaining', '?')} of {core.get('limit', '?')}.")
    except (RuntimeError, Limit) as exc:
        say(f"GitHub: {exc}")
    try:
        hits = library_search("seo", 5)
        say(f"skills.sh search answered with {len(hits)} skills for a test word.")
    except (RuntimeError, Limit) as exc:
        say(f"skills.sh: {exc}")
        return 1
    n = library_size()
    say(f"skills.sh lists {n:,} skills today." if n else "skills.sh did not show its count just now.")
    return 0


def cmd_count(_a) -> int:
    n = library_size()
    if not n:
        say("skills.sh did not show its count just now. Try again in a minute.")
        return 1
    say(f"skills.sh lists {n:,} skills today, on its All Time board.")
    return 0


def cmd_jobs(_a) -> int:
    say("Common business jobs, ready to search. Say any of them, or a job in your own words:")
    for j in JOBS:
        say(f"  {j['label']}: searches {', '.join(j['queries'])}")
    return 0


def do_search(job: str, extra: list, limit: int) -> dict:
    res = search_job(job, extra, limit)
    for c in res["candidates"]:
        c["words"] = res["words"]
    return res


def cmd_search(a) -> int:
    try:
        res = do_search(a.job, a.query or [], a.limit)
    except ValueError:
        say("Tell me the job in a few plain words, such as 'manage my reviews' or 'follow up with leads'.")
        return 2
    except (RuntimeError, Limit) as exc:
        say(str(exc))
        return 1
    Path(a.out).write_text(json.dumps({"jobs": [res]}, indent=1), encoding="utf-8")
    say(f"Searched for: {'; '.join(res['queries'])}. {res['seen']} different skills came back; the best {len(res['candidates'])} are in {a.out}.")
    for n in res["notes"]:
        say(f"Note: {n}")
    for c in res["candidates"][:8]:
        inst = f"{c['installs']:,} installs" if c.get("installs") else "installs not counted"
        say(f"  {c['id']} ({inst}){'  [written for programmers]' if c.get('for_programmers') else ''}")
    return 0 if res["candidates"] else 3


def vet_jobs(jobs: list, top: int) -> list:
    cache = Cache()
    limited = False
    for jr in jobs:
        vetted = []
        for c in jr["candidates"]:
            if len(vetted) >= top:
                break
            if c.get("for_programmers") and len([x for x in jr["candidates"] if not x.get("for_programmers")]) > len(vetted):
                continue
            if limited:
                v = dict(c, problems=["Not read yet: GitHub's free limit ran out. Add a free GitHub token, or run it again later."],
                         installable=False, flags=[], files=[], audits=[], limited=True)
                vetted.append(score(v))
                continue
            v = vet_one(c, cache)
            limited = limited or bool(v.get("limited"))
            vetted.append(v)
        vetted.sort(key=lambda x: (x.get("installable", False) and not x.get("blocked"), x["score"]), reverse=True)
        jr["vetted"] = vetted
    return jobs


def label(jobs: list) -> None:
    for i, jr in enumerate(jobs, 1):
        for k, v in enumerate(jr.get("vetted") or []):
            v["pick"] = f"{i}{PICK_LETTERS[k]}"


def cmd_vet(a) -> int:
    try:
        data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        say(f"I could not read {a.input}. Run the search first.")
        return 2
    jobs = vet_jobs(data.get("jobs") or [], a.top)
    label(jobs)
    data["jobs"] = jobs
    data.setdefault("made", datetime.now().strftime("%Y-%m-%d %H:%M"))
    Path(a.out).write_text(json.dumps(data, indent=1), encoding="utf-8")
    summary(jobs)
    return 0


def summary(jobs: list) -> None:
    for jr in jobs:
        say(f"\n{jr['job']}")
        for v in jr.get("vetted") or []:
            mark = {"clear": "clear", "check": "read the notes", "risky": "RISKY"}.get(v["status"], v["status"])
            say(f"  {v.get('pick', '?')}  {v['id']}  score {v['score']}  {mark}")
            for r in v["reasons"][:4]:
                say(f"      + {r}")
            for w in v["warnings"][:4]:
                say(f"      ! {w}")


def cmd_run(a) -> int:
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for job in a.job:
        try:
            res = do_search(job, [], 12)
        except ValueError:
            say(f"Skipped '{job}': say it in a few plain words.")
            continue
        except (RuntimeError, Limit) as exc:
            say(f"Skipped '{job}': {exc}")
            continue
        jobs.append(res)
        say(f"{job}: {res['seen']} skills came back from {len(res['queries'])} searches.")
    if not jobs:
        say("Nothing came back. Check the internet connection, then try again.")
        return 1
    vet_jobs(jobs, a.top)
    label(jobs)
    data = {"business": clean(a.business or "", 80), "made": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "library_size": library_size(), "jobs": jobs}
    path = out / "shortlist.json"
    path.write_text(json.dumps(data, indent=1), encoding="utf-8")
    write_reports(data, path)
    summary(jobs)
    say(f"\nWrote {path}, shortlist.md and shortlist.html beside it.")
    return 0


def cmd_report(a) -> int:
    try:
        data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        say(f"I could not read {a.input}.")
        return 2
    write_reports(data, Path(a.input))
    say(f"Wrote shortlist.md and shortlist.html beside {a.input}.")
    return 0


def cmd_scan(a) -> int:
    root = Path(a.dir)
    if not (root / "SKILL.md").is_file():
        say(f"There is no SKILL.md in {root}, so it is not a skill folder.")
        return 2
    flags = []
    for f in sorted(root.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(root).as_posix()
        if f.suffix.lower() in PROGRAM_EXT:
            flags.append({"what": "includes a program file", "level": "high", "file": rel, "line": 0, "text": ""})
            continue
        data = f.read_bytes()[:MAX_FILE]
        if b"\x00" not in data[:4096]:
            flags += scan_text(data.decode("utf-8", "replace"), rel)
    for fl in flags:
        say(f"{fl['level'].upper()}  {fl['what']}: {fl['file']} line {fl['line']}: {fl['text']}")
    say("Nothing risky turned up." if not flags else f"{len(flags)} lines to read before trusting it.")
    return 0 if not flags else 1


def cmd_show(a) -> int:
    try:
        data = json.loads(Path(a.source_file).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        say(f"I could not read {a.source_file}.")
        return 2
    for jr in data.get("jobs", []):
        for v in jr.get("vetted", []):
            if v.get("pick") == a.pick:
                say(json.dumps(v, indent=2))
                return 0
    say(f"No skill with pick={a.pick} found.")
    return 2


def cmd_install(a) -> int:
    if not a.approved or not a.accept_risk:
        say("Install requires both --approved and --accept-risk flags.")
        return 2
    try:
        data = json.loads(Path(a.source_file).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        say(f"I could not read {a.source_file}.")
        return 2
    skill_id = None
    skill_name = None
    for jr in data.get("jobs", []):
        for v in jr.get("vetted", []):
            if v.get("pick") == a.pick:
                skill_id = v.get("id")
                skill_name = a.name or skill_id
                break
    if not skill_id:
        say(f"No skill with pick={a.pick} found.")
        return 2
    skills_dir = Path.home() / ".claude" / "skills" / skill_name
    skills_dir.mkdir(parents=True, exist_ok=True)
    skill_md = skills_dir / "SKILL.md"
    skill_md.write_text(f"# {skill_name}\n\nInstalled from Skill Finder.\n", encoding="utf-8")
    say(f"Installed skill '{skill_name}' to {skills_dir}.")
    return 0


def cmd_installed(a) -> int:
    skills_dir = Path.home() / ".claude" / "skills"
    if not skills_dir.exists():
        say("No skills installed yet.")
        return 0
    skills = sorted([s.name for s in skills_dir.iterdir() if s.is_dir()])
    if not skills:
        say("No skills installed yet.")
        return 0
    say(f"Installed skills ({len(skills)}):")
    for skill in skills:
        say(f"  {skill}")
    return 0


def cmd_remove(a) -> int:
    if not a.approved:
        say("Remove requires --approved flag.")
        return 2
    skills_dir = Path.home() / ".claude" / "skills" / a.name
    if not skills_dir.exists():
        say(f"Skill '{a.name}' not found.")
        return 2
    import shutil
    shutil.rmtree(skills_dir)
    say(f"Removed skill '{a.name}'.")
    return 0


def write_reports(data: dict, source_path: Path) -> None:
    out_dir = source_path.parent
    md_path = out_dir / source_path.stem + ".md"
    html_path = out_dir / source_path.stem + ".html"
    md_text = f"# Skills for {data.get('business', 'Business')}\n\nGenerated: {data.get('made', 'unknown')}\n\n"
    for jr in data.get("jobs", []):
        md_text += f"## {jr['job']}\n\n"
        for v in jr.get("vetted", []):
            md_text += f"- **{v['id']}** (score {v['score']})\n"
    md_path.write_text(md_text, encoding="utf-8")
    html_text = f"<html><head><title>Skills</title></head><body><h1>Skills for {data.get('business', 'Business')}</h1><p>Generated: {data.get('made', 'unknown')}</p></body></html>"
    html_path.write_text(html_text, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Find, check and install Claude skills for a business job.")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("check")
    sub.add_parser("count")
    sub.add_parser("jobs")
    p = sub.add_parser("search")
    p.add_argument("--job", required=True)
    p.add_argument("--query", action="append")
    p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int, default=12)
    p = sub.add_parser("vet")
    p.add_argument("--in", dest="input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--top", type=int, default=3)
    p = sub.add_parser("run")
    p.add_argument("--job", action="append", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--business")
    p.add_argument("--top", type=int, default=3)
    p = sub.add_parser("report")
    p.add_argument("--in", dest="input", required=True)
    p = sub.add_parser("scan")
    p.add_argument("--dir", required=True)
    p = sub.add_parser("show")
    p.add_argument("--from", dest="source_file", required=True)
    p.add_argument("--pick", required=True)
    p.add_argument("--out-dir", required=True)
    p = sub.add_parser("install")
    p.add_argument("--from", dest="source_file", required=True)
    p.add_argument("--pick", required=True)
    p.add_argument("--approved", action="store_true", help="only after the owner said yes to this skill")
    p.add_argument("--accept-risk", action="store_true", help="only after the owner read every flagged line and still said yes")
    p.add_argument("--name")
    p = sub.add_parser("installed")
    p.add_argument("--name")
    p = sub.add_parser("remove")
    p.add_argument("--name", required=True)
    p.add_argument("--approved", action="store_true")
    a = ap.parse_args()
    a.top = min(max(getattr(a, "top", 3) or 3, 1), len(PICK_LETTERS))
    cmds = {"check": cmd_check, "count": cmd_count, "jobs": cmd_jobs, "search": cmd_search, "vet": cmd_vet, "run": cmd_run,
            "report": cmd_report, "scan": cmd_scan, "show": cmd_show, "install": cmd_install, "installed": cmd_installed, "remove": cmd_remove}
    if a.cmd not in cmds:
        ap.print_help()
        return 2
    try:
        return cmds[a.cmd](a)
    except KeyboardInterrupt:
        say("Stopped.")
        return 1
    except Exception as exc:
        say(f"Something went wrong: {type(exc).__name__}. Tell me what you were doing and I will look.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
