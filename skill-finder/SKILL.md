---
name: skill-finder
description: Find the best Claude skill for a business job, check it thoroughly, and install it on your yes. Tell me a job in plain words (running ads, managing reviews, following up with leads) and I search the skills.sh library and GitHub for it, check each candidate by reading its files, its security checks, and who built it, then install only the exact files I checked after you approve.
---

# Skill Finder

Find and install Claude skills for your business.

## Setup

```bash
python3 scripts/setup_check.py
```

Choose basic or full (full adds GitHub lookups). Give me your website if you have one, and that's it.

## Use

```bash
python3 scripts/finder.py jobs
```

See the common business jobs ready to search, or tell me any job in plain words.
