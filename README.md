# 🎯 TOEFL Agent Studio (`toefl-agent-studio`)

> **Stealth AI-Powered 2026 Revised TOEFL iBT Studio for Work PCs**
> Target: **Band 5.0+ / 100+ (Section 25+)** for Georgia Tech OMSCS Admission.
> Zero External Dependencies | Pure Python Stdlib | Local Markdown & Agent Skills

---

## 🌟 Overview & Design Philosophy

`toefl-agent-studio` is a self-contained training studio designed for practicing the **2026 Revised TOEFL iBT** directly inside a modern IDE (VS Code or Antigravity) on a corporate work PC without drawing unnecessary attention or violating enterprise security policies.

### Core Architectural Principles
1. **Zero External Dependencies**: Built 100% on the Python 3.10+ standard library (`json`, `argparse`, `pathlib`, `re`, `datetime`, `random`, `unittest`). No `pip install`, virtual environment, or external wheels required.
2. **One-Way Deployment**: Clone and pull from GitHub (`https://github.com/GooDongWoo/toefl-agent-studio.git`) on your work PC. Runtime training logs (`sessions/*.md`, `data/my_weakness_log.json`) are strictly `.gitignore`d, ensuring zero personal data leaks.
3. **Stealth Office Workflows**:
   - **Writing**: Chat-only 2-turn coaching across 100 prompts (50 Email + 50 Academic Discussion) with optional Markdown worksheets (`sessions/YYYY-MM-DD_<type>_<id>.md`).
   - **Speaking (`Take an Interview`)**: Practiced silently via **Speed-Typing** (45–60 seconds per response) to hone English sentence formulation reflexes without speaking aloud.
   - **Vocabulary**: 2026-format `Complete the Words` spelling masks and collocations.
4. **Agent Constitution & Skills**: Governed by `AGENTS.md` and 3 specialized skills in `.agents/skills/` (`$toefl-vocab`, `$toefl-speaking`, `$toefl-writing`).

---

## 🚀 1-Minute Quick Start (Company PC)

### 1. Clone the Repository
```bash
git clone https://github.com/GooDongWoo/toefl-agent-studio.git
cd toefl-agent-studio
```

### 2. Verify System Integrity
Run the built-in unit test suite (15 tests, zero dependencies):
```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 📅 Recommended 30-Minute Daily Office Routine

| Time Window | Duration | Drill Type | Method / Tool |
| :--- | :---: | :--- | :--- |
| **09:00 – 09:10** | 10 min | **Morning Vocab Warmup** | Trigger `$toefl-vocab` (20 fresh + up to 5 review words) or run `python scripts/drill.py today` / `python scripts/drill.py ctest --count 20`. |
| **12:40 – 12:55** | 15 min | **Silent Speaking Interview** | Trigger `$toefl-speaking` for 4 sequential speed-typing questions (0s prep). |
| **17:30 – 17:45** | 15 min | **Afternoon Writing Drill** | Trigger `$toefl-writing` in chat (`email` 7 min or `discussion` 10 min), paste your raw draft, and receive a conservative 6-part ETS evaluation synced via `writing-next` & `record-writing`. |

---

## 🛠️ CLI Trainer Reference (`scripts/drill.py`)

All commands use only the Python standard library:

### 1. Daily Vocabulary Bundle & State Sync (`today`, `record-vocab`)
Fetches today's 20 tiered fresh words (`core`, `band5`, `band6`) plus up to 5 active review words from `data/my_weakness_log.json`, and atomically logs drill outcomes:
```bash
# View today's 20 fresh + up to 5 review words (supports --day N, --section core|band5|band6, --json)
python scripts/drill.py today
python scripts/drill.py today --json

# Record missed/passed words and mark the day completed
python scripts/drill.py record-vocab --missed <word1> --passed <rev1> --complete-day 1
```

### 2. Complete the Words Vocabulary Quiz (`ctest`)
Generates 2026 iBT in-context spelling fill-ins (prioritizing previously missed words from `data/my_weakness_log.json`, default `--count 20`):
```bash
python scripts/drill.py ctest --count 20
# Filter by tier, target day, or drill only active missed review words:
python scripts/drill.py ctest --section band5 --count 20
python scripts/drill.py ctest --day 1 --section core --count 20
python scripts/drill.py ctest --review --count 20
```

### 3. Writing Prompt Selection & Progress Sync (`writing-next`, `record-writing`)
Fetches the next unseen Email or Academic Discussion prompt from the 50+50 bank (`sample_answer` omitted by default to prevent spoilers) and records Band scores, word counts, and up to 3 upgrades to `data/my_weakness_log.json`:
```bash
# Fetch next unseen prompt (supports --domain, --id, --random, --json)
python scripts/drill.py writing-next --type email --json
python scripts/drill.py writing-next --type discussion --domain tech_ai --json

# Reveal sample_answer after drafting
python scripts/drill.py writing-next --type email --id email_001 --include-sample --json

# Record completed writing session and up to 3 expression upgrades
python scripts/drill.py record-writing --type email --id email_001 --band 5.0 --words 115 --upgrades-json '[...]'
```

### 4. Create an Optional Timed Worksheet (`new-session`)
Generates a timestamped practice file in `sessions/`:
```bash
# Task 1: Write an Email (7 minutes, 80-140 words, 3 bullets)
python scripts/drill.py new-session --type email

# Task 2: Academic Discussion (10 minutes, 100+ words)
python scripts/drill.py new-session --type discussion

# Speaking: Take an Interview worksheet
python scripts/drill.py new-session --type interview
```

### 5. Verify Word Count and Timing (`check`)
Inspects your response under `## ✍️ My Response` (automatically checking `80–140` words for Email vs `100+` words for Discussion):
```bash
python scripts/drill.py check --file sessions/YYYY-MM-DD_email_email_001.md
```

### 6. View Cumulative Weakness Statistics (`stats`)
Summarizes daily vocab progress (`Day X / 300`, 6,000-word tier breakdown), writing completion & average Band (`[Writing Progress]`), completed sessions, top 10 missed vocabulary words, and recent native expression upgrades:
```bash
python scripts/drill.py stats
```

---

## 🤖 Dedicated Agent Coaching Skills

When interacting with Antigravity / Claude / Gemini inside your IDE:

- **`$toefl-vocab`**: Conducts daily 20+N (`20` fresh across `Core` / `Band 5.0` / `Band 6.0` + up to `5` review) strictly separated 3-phase drills (`Phase 1: Complete the Words` with full per-word meaning & 2 extra examples $\rightarrow$ `Phase 2: 5-word-grouped Synonym Match` $\rightarrow$ `Phase 3: 2–3 Sentence Collocation Production`) via `today --json` and `record-vocab`.
- **`$toefl-speaking`**: Acts as the dynamic 2026 interviewer, presenting **one question at a time** (Q1 $\rightarrow$ Q2 $\rightarrow$ Q3 $\rightarrow$ Q4), grading on Band 1.0–6.0, generating a side-by-side comparison table, and logging top 3 upgrades.
- **`$toefl-writing`**: Chat-only 2-turn coach across **50 `Write an Email` + 50 `Academic Discussion`** prompts. Turn 1 serves an unseen prompt via `writing-next --json` with **2–3 reusable functional frames only** (no spoilers/walkthroughs); Turn 2 delivers a conservative 6-part ETS evaluation with deep sentence-by-sentence grammar/article/word-choice `diff` diagnosis, a Band 5.5+ rewrite + `sample_answer` comparison, and deterministic `record-writing` sync to `data/my_weakness_log.json`.

---

## 📊 2026 TOEFL iBT Band Scale & Score Conversion

| Band | Section Score (0–30) | Total Equivalent (0–120) | Proficiency Level & Target |
| :---: | :---: | :---: | :--- |
| **Band 6.0** | 29 – 30 | 116 – 120 | Expert / Native-like precision |
| **Band 5.5** | 27 – 28 | 108 – 115 | Advanced High |
| **Band 5.0** | **24 – 26** | **96 – 107** | **Target: Georgia Tech OMSCS (100+)** |
| **Band 4.5** | 21 – 23 | 84 – 95 | Intermediate High |
| **Band 4.0** | 18 – 20 | 72 – 83 | Intermediate |
| **Band 3.0** | 12 – 17 | 48 – 71 | Modest |
| **Band 1.0–2.0**| 0 – 11 | 0 – 47 | Extremely Limited |

---

## 📁 Repository Directory Structure

```text
toefl-agent-studio/
├── AGENTS.md                        # AI coach constitution & grading rubrics
├── README.md                        # Quick start & daily office routine guide
├── .gitignore                       # Excludes sessions/ and local weakness logs
├── .agents/
│   └── skills/
│       ├── toefl-vocab/SKILL.md     # 20+N-word 3-phase vocab, extra-example & spelling drill
│       ├── toefl-speaking/SKILL.md  # 4-question speed-typing interview
│       └── toefl-writing/SKILL.md   # Email & Academic Discussion coach
├── data/
│   ├── vocab_seed.json              # 6,000+ tiered academic words across 300 days (Core, Band 5.0, Band 6.0)
│   ├── prompt_bank.json             # 50 Email + 50 Academic Discussion + Speaking/Sentence prompts
│   └── my_weakness_log.json         # (Runtime) Auto-accumulated errors & upgrades
├── sessions/
│   └── .gitkeep                     # Local practice worksheets (git-ignored)
├── scripts/
│   └── drill.py                     # Zero-dependency CLI trainer
└── tests/
    ├── test_seed_data.py            # Validates 6,000-word / 300-day & 50+50 prompt bank schemas
    ├── test_drill.py                # Tests daily bundle, ctest, writing-next, record-writing & CLI helpers
    └── test_skills_integrity.py     # Verifies skills, docs & path-fallback contracts
```
