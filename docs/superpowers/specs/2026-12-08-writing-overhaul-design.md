# TOEFL Writing Overhaul Design Spec (`toefl-writing`)

**Date:** 2026-12-08  
**Status:** Approved via `/grill-me` interview  
**Target Repo:** `c:\Users\dongwoo\vs_proj\toefl-agent-studio`

---

## 1. Objective

Overhaul the `$toefl-writing` coaching workflow, prompt bank, and CLI integration so that:
1. `data/prompt_bank.json` scales from 3 prompts per task to **50 `write_an_email` + 50 `academic_discussion`** prompts across balanced 2026 TOEFL iBT domains (while preserving `build_a_sentence` at 3 items).
2. `scripts/drill.py` mirrors `$toefl-vocab`'s deterministic CLI architecture (`writing-next`, `record-writing`, `stats` writing dashboard) to avoid context bloat and spoiler leaks.
3. `.agents/skills/toefl-writing/SKILL.md` enforces a **chat-only**, **2-turn strict `<HARD-GATE>`** coaching format with **reusable functional frames only** during prompting and a **Full Standard 6-Part Conservative ETS Evaluation Report** featuring **deep sentence-by-sentence grammar, article, and word-choice diagnosis**.

---

## 2. Locked Design Decisions

| # | Area | Decision |
| :---: | :--- | :--- |
| 1 | **Practice Mode** | **Chat-only** (no `sessions/*.md` worksheet round-trips during normal `$toefl-writing` runs; existing `new-session` & `check` remain backward-compatible with bugfixes). |
| 2 | **Prompt Bank Size** | `write_an_email`: **50** (`email_001`–`email_050`), `academic_discussion`: **50** (`acad_001`–`acad_050`), `build_a_sentence`: **3** (unchanged), `take_an_interview`: **3** (unchanged). |
| 3 | **Session Unit & Prompt Guide** | Single task per run (user selects `email` or `discussion`; ask if unspecified). Auto-select next unseen prompt via CLI. Show **only 2–3 reusable functional expression frames** with the prompt (no paragraph walkthrough, no content ideas, no `sample_answer`). |
| 4 | **Evaluation Format** | **Full Standard 6-Part Report (1-shot complete)**: (1) Score Summary + 4-Dimension Rubric Table + Word Count/Time Check, (2) Prompt Requirement Checklist (`✅/⚠️/❌`), (3) Deep Sentence-by-Sentence `diff` Diagnosis, (4) User-Logic Band 5.5+ Rewrite + `prompt_bank.json` `sample_answer` Comparison, (5) Korean Pedagogical Coaching, (6) Deterministic CLI Weakness/Progress Sync. |
| 5 | **Sentence-Level Correction Depth** | For every imperfect sentence (`S1`, `S2`, ...), attach granular tags (`[관사]`, `[전치사]`, `[시제]`, `[수일치]`, `[문장구조]`, `[어휘/연어]`, `[어조]`, `[논리]`, `[콩글리시]`), a `diff` block, explicit diagnosis of **exact grammar rule violated**, **why an article (`a/an/the`/zero) is wrong or required** (countability, specificity, prior reference), **why a word/collocation/register fails**, and a 1-line **재사용 규칙 (Takeaway)**. Mark clean sentences `✅ SN: 문법·어휘 정확 (교정 불필요)`. |
| 6 | **Calibration & Input Rule** | **Conservative real-exam ETS calibration** (so Band 5.0 here reliably yields 25+/30 for Georgia Tech OMSCS). Users paste raw English text directly in chat; optional first-line timer tag (e.g., `[6m 20s]`) enables pacing feedback. |
| 7 | **CLI Integration** | Full CLI parity with `$toefl-vocab`: `writing-next` (single-prompt JSON, anti-spoiler by default), `record-writing` (tracks `writing_progress`, Band/word history, and top 3 `expression_upgrades`), and expanded `stats`. |

---

## 3. Shared Data Schema (`data/prompt_bank.json`)

### `write_an_email` (50 items)
- **Domains (5 domains × 10 items = 50):**
  - `academic` (`email_001` + 9 new)
  - `campus_admin` (`email_002` + 9 new)
  - `campus_life` (`email_003` + 9 new)
  - `workplace_internship` (10 new)
  - `community_service` (10 new)
- **Registers:** `"formal"` (30–35 items) and `"semi-formal"` (15–20 items)
- **Fields:** `id` (`email_001`..`email_050`), `domain`, `register`, `title`, `scenario`, `recipient`, `subject`, `bullet_points` (exact length 3), `sample_answer` (80–145 words)

### `academic_discussion` (50 items)
- **Domains (8 balanced domains = 50):**
  - `tech_ai` (7, incl. `acad_003`)
  - `education` (7)
  - `environment_urban` (7, incl. `acad_002`)
  - `business_work` (7, incl. `acad_001`)
  - `health_psychology` (6)
  - `society_media` (6)
  - `science_ethics` (5)
  - `culture_policy` (5)
- **Fields:** `id` (`acad_001`..`acad_050`), `domain`, `course`, `professor_question`, `student_a` (`{name, stance}`), `student_b` (`{name, stance}`), `sample_answer` (110–170 words)

---

## 4. Global Constraints

- Pure Python 3.10+ standard library only in `scripts/drill.py` and `tests/` (zero third-party dependencies).
- Explicit `encoding="utf-8"` on all file I/O.
- Full backward compatibility for `data/my_weakness_log.json` files lacking `writing_progress`.
- `.agents/skills/toefl-writing/SKILL.md` MUST forbid direct `read_file` on `data/prompt_bank.json` and require `python scripts/drill.py writing-next ... --json`.
- Fix existing `drill.py` defects: `_format_prompt_details` for `build_a_sentence` MUST NOT print `context_sentence` (answer spoiler); `cmd_check` MUST distinguish Email (`80–140` words) vs Discussion (`100+` words).
