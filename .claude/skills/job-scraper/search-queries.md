# Search Queries for Job Scraper

<!-- SETUP: Customize these queries based on your skills, target roles, and location -->

## Installed portal CLIs (primary for `/scrape`)

`/scrape` discovers every portal skill under `.agents/skills/*/SKILL.md` and runs its CLI first. None ship with AI Job Search: copy the ones for your market from [community-portals](https://github.com/ai-job-search-dev/community-portals) (e.g. `linkedin-search`, `freehire-search` under `portals/global/`), or build one with `/add-portal`. You do **not** need a matching `site:` line below for those CLIs to run.

The `site:` query templates in this file are the **WebSearch fallback** — for portals without a CLI, company career pages, or when a CLI fails.

**Language scope:** write every query category in every language listed in your CLAUDE.md Languages table (typically 1-2, sometimes more). A posting requiring a language you have *not* declared, as a job condition, is excluded before scoring; a posting requiring a *higher level* than you declared in a language you *do* work in is flagged for your own judgment, not excluded — see `04-job-evaluation.md`'s Language Gate, the single source of truth for this rule. Translate each category's keywords rather than machine-translating word-for-word (e.g. "Frontend Developer" -> "Desarrollador Frontend", not a literal word-for-word translation) if you work in more than one language.

## Search Sites

<!-- Drafted 2026-12-18 from the resume. Location assumption: Baguio City + remote (PH-based or worldwide).
     Confirmed: on-site/hybrid in Baguio only; remote from anywhere (PH or foreign employers). -->

Primary:
- **linkedin.com/jobs** - LinkedIn job listings (filter: Philippines / Baguio City, plus Remote); also covered by the community `linkedin-search` CLI once installed
- **jobstreet.com.ph** - largest general job board in the Philippines
- **onlinejobs.ph** - remote roles for Philippine-based workers (common for foreign startups)
- **kalibrr.com** - PH tech / startup job board (optional)

Secondary (company career pages via Google):
- Direct Google searches with `site:` filters for known target companies

## Query Categories

Queries are grouped by priority. Working languages are English, Filipino and Ilocano, but PH tech postings are written in English, so queries are English only. Combine each query with location terms (Baguio, Philippines, Remote) where the site supports it.

Each priority has two kinds of block. **Plain terms** blocks are what the portal CLIs consume: one term per line, one CLI call per term, no `OR`, no `site:` prefix, and no location (the CLI's location flag carries it). **WebSearch-only** blocks are Google syntax for the fallback path and are never passed to a CLI.

### Priority 1: Full-stack / JavaScript web development

Strongest and most recent experience (Falter Media, Forhu): Node.js, TypeScript, React, PostgreSQL, Prisma, Supabase.

#### Plain terms (portal CLIs)

```
Full Stack Developer
Software Engineer
Node.js Developer
React Developer
TypeScript Developer
Junior Software Engineer
```

#### WebSearch-only (`site:` fallback)

```
site:jobstreet.com.ph "Full Stack Developer" Baguio
site:jobstreet.com.ph "Node.js" developer Philippines remote
site:linkedin.com/jobs "Full Stack Developer" Philippines remote
site:linkedin.com/jobs "React Developer" Baguio OR remote Philippines
site:onlinejobs.ph "Full Stack Developer" React Node
site:kalibrr.com "Software Engineer" Node React
```

### Priority 2: Backend / automation

Backend APIs, PostgreSQL, PHP/Laravel (Baguio City government internship), n8n workflow automation.

#### Plain terms (portal CLIs)

```
Backend Developer
Laravel Developer
PHP Developer
Automation Developer
n8n
```

#### WebSearch-only (`site:` fallback)

```
site:jobstreet.com.ph "Backend Developer" Node OR Laravel Philippines
site:linkedin.com/jobs "Laravel Developer" Philippines
site:onlinejobs.ph n8n automation developer
site:onlinejobs.ph "Backend Developer" PostgreSQL
```

### Priority 3: Network engineering / cybersecurity

Degree specialization in Cisco Networking, two Cisco certificates, Best in Research thesis on network security, CTF competitions.

#### Plain terms (portal CLIs)

```
Network Engineer
Junior Network Engineer
Network Administrator
Cybersecurity Analyst
SOC Analyst
```

#### WebSearch-only (`site:` fallback)

```
site:jobstreet.com.ph "Network Engineer" Baguio
site:jobstreet.com.ph "SOC Analyst" Philippines
site:linkedin.com/jobs "Network Engineer" Baguio OR Philippines
site:linkedin.com/jobs "Cybersecurity Analyst" Philippines junior
```

### Priority 4: Broader technical

Wider net for general IT / web roles.

#### Plain terms (portal CLIs)

```
Web Developer
IT Support Engineer
Frontend Developer
```

#### WebSearch-only (`site:` fallback)

```
site:jobstreet.com.ph "Web Developer" Baguio
site:linkedin.com/jobs "Web Developer" Philippines remote
site:jobstreet.com.ph "IT Support" Baguio
```

## Location Filter

When evaluating results, verify the job location is acceptable:
- Baguio City and surrounding areas (La Trinidad, Itogon, Tuba)
- Remote (Philippines-based or worldwide remote that hires from the Philippines)
- Hybrid based in Baguio
- Pangasinan / La Union / Metro Manila on-site or hybrid (too far, exclude)
- Remote roles from foreign employers are fine as long as they hire Philippines-based workers (no relocation or visa)

## Language Filter

Your working languages and levels are in CLAUDE.md's Languages table. When filtering scraped results, apply `04-job-evaluation.md`'s Language Gate: a posting requiring a language you haven't declared at all is excluded; a posting requiring a higher level than you declared in a language you do work in is not excluded, flag it clearly instead (see `job-scraper/SKILL.md`'s Step 3 "Quick Fit Assessment" for how the flag surfaces in `/scrape` output). Postings simply *written* in a language you don't work in, that don't require it on the job, are fine.

## Date Filter

Only include jobs posted within the last 14 days, matching `/scrape` Step 1b.3: use a supported recency filter or filter the returned publication dates client-side. A future application deadline does not bypass this discovery window; `/rank` handles deadline expiry and urgency separately after discovery. If a posting date cannot be determined, include it but flag as "date unknown".

## Adapting Queries

If the user specifies a focus area, select queries from the matching category and also generate 2-3 custom queries for that focus. For example:
- "/scrape [focus_area]" -> relevant category queries + custom focus-specific queries
