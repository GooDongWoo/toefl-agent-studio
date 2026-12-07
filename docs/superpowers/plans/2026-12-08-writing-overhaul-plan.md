# TOEFL Writing Overhaul Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `subagent-driven-development` (recommended) or `executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Expand `toefl-agent-studio`'s writing prompt bank to 50 `write_an_email` + 50 `academic_discussion` prompts, add deterministic CLI prompt/progress/upgrade commands to `scripts/drill.py`, and standardize `.agents/skills/toefl-writing/SKILL.md` into a chat-only 2-turn coaching workflow with deep sentence-by-sentence grammar, article, and word-choice diagnosis.

**Architecture:** Decouple work into two file-disjoint parallel streams that share an exact JSON & CLI contract: **Stream A** generates and peer-reviews the 50+50 prompts in `data/prompt_bank.json` plus schema tests in `tests/test_seed_data.py`, while **Stream B** (one independent subagent) implements `scripts/drill.py` writing CLI commands/bugfixes, `tests/test_drill.py`, `.agents/skills/toefl-writing/SKILL.md`, `AGENTS.md`, `README.md`, and `tests/test_skills_integrity.py`. A final coordinator gate verifies full-suite integration and live CLI behavior.

**Tech Stack:** Python 3.10+ Standard Library (`argparse`, `json`, `pathlib`, `random`, `re`, `datetime`, `unittest`), Markdown (`SKILL.md`, `AGENTS.md`, `README.md`).

**Spec:** [docs/superpowers/specs/2026-12-08-writing-overhaul-design.md](../specs/2026-12-08-writing-overhaul-design.md)

## Global Constraints

- Runtime code in `scripts/drill.py` and `tests/` MUST use only the Python 3.10+ standard library (zero external dependencies).
- All file I/O MUST explicitly pass `encoding="utf-8"`.
- `data/prompt_bank.json` MUST contain exactly `50` `write_an_email` (`email_001`–`email_050`), `50` `academic_discussion` (`acad_001`–`acad_050`), `>= 3` `build_a_sentence`, and `>= 3` `take_an_interview` items.
- Existing prompts `email_001`–`email_003` and `acad_001`–`acad_003` MUST be preserved (only enriched with `domain` and, for email, `register`).
- `data/my_weakness_log.json` MUST remain backward-compatible with older files missing `writing_progress`.
- `.agents/skills/toefl-writing/SKILL.md` MUST forbid direct `read_file` on `data/prompt_bank.json`, enforce chat-only 2-turn `<HARD-GATE>`, show only 2–3 reusable functional expression frames during Turn 1, and enforce the Full Standard 6-Part Conservative ETS Report with deep sentence-by-sentence grammar/article/word-choice diagnosis.
- All skills MUST keep CWD-first + `C:\Users\dongwoo\vs_proj\toefl-agent-studio` fallback resolution.

---

## Execution Topology & File Ownership (Zero Overlap Between Streams)

```text
Stream A (Prompt Bank: Subagent Generation + Dedicated Reviewer)
 ├── Subagent A1: Generate 47 Email prompts (email_004..email_050) -> scratch/emails_new.json
 ├── Subagent A2: Generate 47 Discussion prompts (acad_004..acad_050) -> scratch/discussions_new.json
 ├── Coordinator/Merger: Merge into data/prompt_bank.json + update tests/test_seed_data.py
 └── Subagent A3 (Reviewer): Quality, realism, domain balance, word count & duplicate audit

Stream B (CLI + Skill + Docs: Single Independent Subagent, runs in parallel with Stream A)
 ├── scripts/drill.py
 ├── tests/test_drill.py
 ├── .agents/skills/toefl-writing/SKILL.md
 ├── AGENTS.md
 ├── README.md
 └── tests/test_skills_integrity.py

Gate C (Coordinator Final Verification)
 └── Full unittest discovery + live CLI smoke tests against merged 50+50 prompt_bank.json
```

---

## Stream A: Prompt Bank Expansion (50 Email + 50 Academic Discussion)

### Task A1: Generate 47 New `write_an_email` Prompts (Subagent A1)

**Files:**
- Read: `data/prompt_bank.json` (reference style of `email_001`–`email_003`)
- Create (scratch): `<artifact_dir>/scratch/emails_new.json`

**Interfaces:**
- Produces JSON array of 47 email objects (`email_004`–`email_050`) adhering to exact schema:
  ```json
  {
    "id": "email_004",
    "domain": "academic | campus_admin | campus_life | workplace_internship | community_service",
    "register": "formal | semi-formal",
    "title": "...",
    "scenario": "2-3 sentence realistic 2026 TOEFL scenario",
    "recipient": "Name, Role (email@domain.edu)",
    "subject": "...",
    "bullet_points": ["Requirement 1", "Requirement 2", "Requirement 3"],
    "sample_answer": "80-145 word polished Band 5.5-6.0 email with salutation and sign-off"
  }
  ```

- [ ] **Step 1: Verify exact domain quotas for the 47 new email items**
  - Existing 3 items occupy: `email_001` (`academic`, `formal`), `email_002` (`campus_admin`, `formal`), `email_003` (`campus_life`, `formal`).
  - Required counts among the 47 new items (`email_004`–`email_050`):
    - `academic`: **9** items (`email_004`–`email_012`) — e.g., office hours reschedule, recommendation letter, lab safety issue, grading rubric clarification, independent study proposal, dataset access, group project role imbalance, guest lecture inquiry, thesis committee meeting
    - `campus_admin`: **9** items (`email_013`–`email_021`) — e.g., library interlibrary loan delay, course registration override, scholarship renewal docs, parking permit billing error, campus Wi-Fi outage in dorm, graduation audit discrepancy, dining plan adjustment, transit shuttle route feedback, disability exam accommodation
    - `campus_life`: **9** items (`email_022`–`email_030`) — e.g., club budget reimbursement, auditorium booking conflict, hackathon sponsor outreach, intramural schedule swap, student newspaper interview request, campus gym equipment repair, orientation mentor application, cultural night catering update, study group room reservation
    - `workplace_internship`: **10** items (`email_031`–`email_040`) — e.g., internship onboarding docs, software bug escalation to QA lead, sprint demo reschedule, conference travel approval, remote work day request, cross-team API spec clarification, client workshop follow-up, lab server maintenance window, mentor feedback request, project handoff checklist
    - `community_service`: **10** items (`email_041`–`email_050`) — e.g., local museum exhibition inquiry, public library tutoring schedule, apartment maintenance leak report, neighborhood park cleanup coordination, charity run registration fix, coworking space membership freeze, local clinic appointment reschedule, online order damaged delivery, city transit lost-and-found claim, community coding workshop venue inquiry
  - Register distribution across all 50: **30–35 `formal`** and **15–20 `semi-formal`** (so 27–32 `formal` and 15–20 `semi-formal` in the 47 new items).

- [ ] **Step 2: Dispatch Subagent A1 to write `<artifact_dir>/scratch/emails_new.json`**
  - Prompt Subagent A1 with the exact schema, domain quotas, register mix, and strict quality rules:
    - Every `bullet_points` array has **exactly 3** distinct, concrete tasks.
    - Every `sample_answer` has **80–145 words** (verified programmatically via Python word count before completing), directly satisfies all 3 bullets, matches the item's `register`, and uses varied realistic names (no repetitive template names).
    - No duplicate scenarios, titles, or recycled openings (`I hope this email finds you well.` used at most 3 times total).

- [ ] **Step 3: Validate `<artifact_dir>/scratch/emails_new.json` with Python one-liner**
  - Run a quick Python check verifying count == 47, IDs `email_004`–`email_050`, domain counts `{9, 9, 9, 10, 10}`, register balance, `len(bullet_points) == 3`, and `80 <= word_count(sample_answer) <= 145`.

---

### Task A2: Generate 47 New `academic_discussion` Prompts (Subagent A2, Parallel with A1)

**Files:**
- Read: `data/prompt_bank.json` (reference style of `acad_001`–`acad_003`)
- Create (scratch): `<artifact_dir>/scratch/discussions_new.json`

**Interfaces:**
- Produces JSON array of 47 discussion objects (`acad_004`–`acad_050`) adhering to exact schema:
  ```json
  {
    "id": "acad_004",
    "domain": "tech_ai | education | environment_urban | business_work | health_psychology | society_media | science_ethics | culture_policy",
    "course": "Realistic University Course Title",
    "professor_question": "Open-ended 2026 TOEFL academic discussion question (2-4 sentences)",
    "student_a": { "name": "NameA", "stance": "Clear 1-2 sentence viewpoint" },
    "student_b": { "name": "NameB", "stance": "Distinct/opposing 1-2 sentence viewpoint" },
    "sample_answer": "110-170 word Band 5.5-6.0 response citing at least one student by name + original argument"
  }
  ```

- [ ] **Step 1: Verify exact domain quotas for the 47 new discussion items**
  - Existing 3 items occupy: `acad_001` (`business_work`), `acad_002` (`environment_urban`), `acad_003` (`tech_ai`).
  - Required counts among the 47 new items (`acad_004`–`acad_050`):
    - `tech_ai`: **6** (`acad_004`–`acad_009`) — total 7
    - `education`: **7** (`acad_010`–`acad_016`) — total 7
    - `environment_urban`: **6** (`acad_017`–`acad_022`) — total 7
    - `business_work`: **6** (`acad_023`–`acad_028`) — total 7
    - `health_psychology`: **6** (`acad_029`–`acad_034`) — total 6
    - `society_media`: **6** (`acad_035`–`acad_040`) — total 6
    - `science_ethics`: **5** (`acad_041`–`acad_045`) — total 5
    - `culture_policy`: **5** (`acad_046`–`acad_050`) — total 5

- [ ] **Step 2: Dispatch Subagent A2 to write `<artifact_dir>/scratch/discussions_new.json`**
  - Prompt Subagent A2 with the exact schema, domain quotas, and strict quality rules:
    - `student_a["name"] != student_b["name"]` on every item, with diverse international first names.
    - Every `sample_answer` has **110–170 words** (verified programmatically), explicitly references at least one classmate by exact name (`student_a["name"]` or `student_b["name"]`), and introduces an original supporting argument or example beyond what the students stated.
    - Avoid overlapping topics with `acad_001`–`acad_003` (remote work, EV subsidies vs transit, university AI bans).

- [ ] **Step 3: Validate `<artifact_dir>/scratch/discussions_new.json` with Python one-liner**
  - Run a quick Python check verifying count == 47, IDs `acad_004`–`acad_050`, exact domain counts, distinct student names, classmate name cited in `sample_answer`, and `110 <= word_count(sample_answer) <= 170`.

---

### Task A3: Merge into `data/prompt_bank.json`, Update `tests/test_seed_data.py`, and Run Independent Prompt Review (Subagent A3)

**Files:**
- Modify: `data/prompt_bank.json`
- Modify: `tests/test_seed_data.py:89-97`

**Interfaces:**
- Consumes: `<artifact_dir>/scratch/emails_new.json`, `<artifact_dir>/scratch/discussions_new.json`, existing `data/prompt_bank.json`.
- Produces: Validated `data/prompt_bank.json` (50 email + 50 discussion + 3 sentence + 3 interview) and strict schema assertions in `tests/test_seed_data.py`.

- [ ] **Step 1: Write the failing prompt bank schema tests in `tests/test_seed_data.py`**

Replace `test_prompt_bank_schema` in `tests/test_seed_data.py` with:

```python
    def test_prompt_bank_schema(self):
        self.assertTrue(PROMPT_PATH.exists(), "prompt_bank.json must exist")
        prompts = json.loads(PROMPT_PATH.read_text(encoding="utf-8"))
        for section in ("write_an_email", "academic_discussion", "build_a_sentence", "take_an_interview"):
            self.assertIn(section, prompts)
            self.assertGreaterEqual(len(prompts[section]), 3, f"{section} must have at least 3 prompts")

        # Email: exact 50 prompts across 5 balanced domains
        emails = prompts["write_an_email"]
        self.assertEqual(len(emails), 50, "write_an_email must have exactly 50 prompts")
        email_domains = Counter()
        email_registers = Counter()
        email_ids = set()
        expected_email_domains = {
            "academic",
            "campus_admin",
            "campus_life",
            "workplace_internship",
            "community_service",
        }
        for idx, item in enumerate(emails, 1):
            expected_id = f"email_{idx:03d}"
            self.assertEqual(item.get("id"), expected_id)
            self.assertNotIn(item["id"], email_ids)
            email_ids.add(item["id"])
            self.assertIn(item.get("domain"), expected_email_domains)
            email_domains[item["domain"]] += 1
            self.assertIn(item.get("register"), {"formal", "semi-formal"})
            email_registers[item["register"]] += 1
            for field in ("title", "scenario", "recipient", "subject", "sample_answer"):
                self.assertTrue(str(item.get(field, "")).strip(), f"Empty {field} in {expected_id}")
            self.assertEqual(len(item.get("bullet_points", [])), 3, f"{expected_id} must have 3 bullet_points")
            wc = len(item["sample_answer"].split())
            self.assertTrue(80 <= wc <= 155, f"{expected_id} sample_answer word count out of range: {wc}")
        for dom in expected_email_domains:
            self.assertEqual(email_domains[dom], 10, f"Email domain {dom} must have 10 items")
        self.assertGreaterEqual(email_registers["formal"], 25)
        self.assertGreaterEqual(email_registers["semi-formal"], 15)

        # Academic Discussion: exact 50 prompts across 8 balanced domains
        discussions = prompts["academic_discussion"]
        self.assertEqual(len(discussions), 50, "academic_discussion must have exactly 50 prompts")
        expected_disc_domains = {
            "tech_ai": 7,
            "education": 7,
            "environment_urban": 7,
            "business_work": 7,
            "health_psychology": 6,
            "society_media": 6,
            "science_ethics": 5,
            "culture_policy": 5,
        }
        disc_domains = Counter()
        disc_ids = set()
        for idx, item in enumerate(discussions, 1):
            expected_id = f"acad_{idx:03d}"
            self.assertEqual(item.get("id"), expected_id)
            self.assertNotIn(item["id"], disc_ids)
            disc_ids.add(item["id"])
            self.assertIn(item.get("domain"), expected_disc_domains)
            disc_domains[item["domain"]] += 1
            for field in ("course", "professor_question", "sample_answer"):
                self.assertTrue(str(item.get(field, "")).strip(), f"Empty {field} in {expected_id}")
            sa, sb = item.get("student_a", {}), item.get("student_b", {})
            self.assertTrue(sa.get("name") and sa.get("stance"), f"Invalid student_a in {expected_id}")
            self.assertTrue(sb.get("name") and sb.get("stance"), f"Invalid student_b in {expected_id}")
            self.assertNotEqual(sa["name"].strip().lower(), sb["name"].strip().lower())
            wc = len(item["sample_answer"].split())
            self.assertTrue(105 <= wc <= 175, f"{expected_id} sample_answer word count out of range: {wc}")
            ans_text = item["sample_answer"]
            self.assertTrue(
                sa["name"] in ans_text or sb["name"] in ans_text,
                f"{expected_id} sample_answer must reference a classmate by name",
            )
        self.assertEqual(dict(disc_domains), expected_disc_domains)

        for interview in prompts["take_an_interview"]:
            self.assertEqual(len(interview["questions"]), 4, "Take an Interview must have 4 sequential questions")
```

- [ ] **Step 2: Run test to verify it fails before merge**
  - Run: `python -m unittest tests.test_seed_data.TestSeedData.test_prompt_bank_schema -v`
  - Expected: FAIL (`AssertionError: 3 != 50 : write_an_email must have exactly 50 prompts`).

- [ ] **Step 3: Merge `emails_new.json` and `discussions_new.json` into `data/prompt_bank.json`**
  - Enrich existing `email_001` (`domain="academic"`, `register="formal"`), `email_002` (`domain="campus_admin"`, `register="formal"`), `email_003` (`domain="campus_life"`, `register="formal"`), `acad_001` (`domain="business_work"`), `acad_002` (`domain="environment_urban"`), `acad_003` (`domain="tech_ai"`).
  - Append `email_004`..`email_050` and `acad_004`..`acad_050` while keeping `build_a_sentence` and `take_an_interview` untouched.

- [ ] **Step 4: Run `tests/test_seed_data.py` to verify schema passes**
  - Run: `python -m unittest tests.test_seed_data -v`
  - Expected: PASS (2 tests).

- [ ] **Step 5: Dispatch Subagent A3 (Dedicated Reviewer) to review `data/prompt_bank.json`**
  - Review checklist for Subagent A3:
    1. No near-duplicate scenarios, titles, or professor questions across all 100 prompts.
    2. Realistic 2026 Revised TOEFL iBT tone/difficulty (authentic campus/workplace emails and balanced two-sided academic debates).
    3. Every Email `sample_answer` fulfills all 3 bullet points cleanly and matches its declared `register` (`formal` vs `semi-formal`).
    4. Every Academic Discussion `sample_answer` genuinely engages a classmate AND adds a fresh argument/example (not just paraphrasing the student).
    5. Fix any flagged items immediately and re-run `python -m unittest tests.test_seed_data -v`.

---

## Stream B: CLI, Skill, Docs & Integrity Tests (Single Independent Subagent)

### Task B1: Writing CLI Commands, State Persistence & Bugfixes in `scripts/drill.py`

**Files:**
- Modify: `scripts/drill.py`
- Test: `tests/test_drill.py`

**Interfaces:**
- Consumes: `PROMPT_BANK_PATH`, `WEAKNESS_LOG_PATH`, `SESSIONS_DIR`, Python stdlib (`random`, `json`, `argparse`, `pathlib`, `re`, `datetime`).
- Produces (exported from `scripts.drill`):
  - `WRITING_TYPE_ALIASES: Dict[str, str]` (`email`/`write_an_email` -> `write_an_email`, `discussion`/`academic_discussion` -> `academic_discussion`)
  - `DEFAULT_WRITING_PROGRESS: Dict[str, Any]`
  - `load_weakness_log(log_path: Path) -> Dict[str, Any]` (extended backward-compatibly with `writing_progress`)
  - `evaluate_word_count(words: int, task_type: str) -> tuple[str, str]`
  - `select_next_writing_prompt(prompt_bank: Dict[str, Any], log_data: Dict[str, Any], task_type: str, domain: Optional[str] = None, prompt_id: Optional[str] = None, pick_random: bool = False, include_sample: bool = False) -> Dict[str, Any]`
  - `record_writing_result(log_path: Path, task_type: str, prompt_id: str, band: float, words: int, today_iso: str, upgrades: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]`
  - CLI subcommands: `cmd_writing_next`, `cmd_record_writing`, updated `cmd_check`, updated `cmd_stats`, fixed `_format_prompt_details` (no `context_sentence` spoiler for `build_a_sentence`).

- [ ] **Step 1: Write failing unit & CLI tests in `tests/test_drill.py`**

Add imports and test methods to `TestDrillCLI` in `tests/test_drill.py`:

```python
from scripts.drill import (
    mask_word_in_sentence,
    count_response_words,
    record_missed_vocab,
    create_session_file,
    load_weakness_log,
    record_correct_vocab,
    mark_day_completed,
    select_daily_vocab,
    evaluate_word_count,
    select_next_writing_prompt,
    record_writing_result,
)
```

Add test methods:

```python
    def _sample_prompt_bank(self):
        return {
            "write_an_email": [
                {
                    "id": "email_001",
                    "domain": "academic",
                    "register": "formal",
                    "title": "Extension Request",
                    "scenario": "Lab failed.",
                    "recipient": "Prof. A",
                    "subject": "Extension",
                    "bullet_points": ["B1", "B2", "B3"],
                    "sample_answer": "Dear Prof. A, sample email answer one.",
                },
                {
                    "id": "email_002",
                    "domain": "workplace_internship",
                    "register": "semi-formal",
                    "title": "Sprint Demo",
                    "scenario": "Move demo.",
                    "recipient": "Alex",
                    "subject": "Demo Time",
                    "bullet_points": ["B1", "B2", "B3"],
                    "sample_answer": "Hi Alex, sample email answer two.",
                },
            ],
            "academic_discussion": [
                {
                    "id": "acad_001",
                    "domain": "tech_ai",
                    "course": "CS Ethics",
                    "professor_question": "Should AI be regulated?",
                    "student_a": {"name": "Mia", "stance": "Yes."},
                    "student_b": {"name": "Liam", "stance": "No."},
                    "sample_answer": "While Mia raises valid points, sample discussion answer.",
                },
                {
                    "id": "acad_002",
                    "domain": "education",
                    "course": "Education Policy",
                    "professor_question": "Should exams be open-book?",
                    "student_a": {"name": "Noah", "stance": "Yes."},
                    "student_b": {"name": "Eva", "stance": "No."},
                    "sample_answer": "I agree with Noah because sample discussion two.",
                },
            ],
            "build_a_sentence": [
                {
                    "id": "sentence_001",
                    "context_sentence": "Urban green spaces reduce heat.",
                    "scrambled_chunks": ["reduce heat.", "Urban green spaces"],
                    "answer": "Urban green spaces reduce heat.",
                }
            ],
        }

    def test_load_weakness_log_includes_writing_progress_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "my_weakness_log.json"
            log_path.write_text(json.dumps({"missed_vocab": [], "expression_upgrades": []}), encoding="utf-8")
            loaded = load_weakness_log(log_path)
            wp = loaded["writing_progress"]
            self.assertEqual(wp["completed_ids"]["write_an_email"], [])
            self.assertEqual(wp["completed_ids"]["academic_discussion"], [])
            self.assertEqual(wp["history"], [])
            self.assertIsNone(wp["last_practiced"])

    def test_select_next_writing_prompt_anti_spoiler_progression_and_domain(self):
        bank = self._sample_prompt_bank()
        log_data = load_weakness_log(Path(tempfile.gettempdir()) / "nonexistent_writing_log.json")

        # 1. Default omits sample_answer and returns first unseen
        res1 = select_next_writing_prompt(bank, log_data, "email")
        self.assertEqual(res1["prompt"]["id"], "email_001")
        self.assertNotIn("sample_answer", res1["prompt"])
        self.assertEqual(res1["progress"]["completed_count"], 0)
        self.assertEqual(res1["progress"]["total_count"], 2)
        self.assertEqual(res1["progress"]["prompt_number"], 1)
        self.assertFalse(res1["progress"]["all_completed"])

        # 2. Marking email_001 completed advances to email_002
        log_data["writing_progress"]["completed_ids"]["write_an_email"] = ["email_001"]
        res2 = select_next_writing_prompt(bank, log_data, "email")
        self.assertEqual(res2["prompt"]["id"], "email_002")
        self.assertEqual(res2["progress"]["prompt_number"], 2)

        # 3. Domain filter selects matching prompt
        res_dom = select_next_writing_prompt(bank, log_data, "discussion", domain="education")
        self.assertEqual(res_dom["prompt"]["id"], "acad_002")

        # 4. include_sample=True returns sample_answer for Turn 2 grading
        res_sample = select_next_writing_prompt(
            bank, log_data, "email", prompt_id="email_001", include_sample=True
        )
        self.assertIn("sample_answer", res_sample["prompt"])

        # 5. Wrap-around when all prompts completed
        log_data["writing_progress"]["completed_ids"]["write_an_email"] = ["email_001", "email_002"]
        res_wrap = select_next_writing_prompt(bank, log_data, "email")
        self.assertTrue(res_wrap["progress"]["all_completed"])
        self.assertEqual(res_wrap["prompt"]["id"], "email_001")

    def test_record_writing_result_and_cli_commands_and_stats(self):
        bank = self._sample_prompt_bank()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            prompt_path = tmp / "prompt_bank.json"
            log_path = tmp / "my_weakness_log.json"
            sessions_dir = tmp / "sessions"
            sessions_dir.mkdir()
            prompt_path.write_text(json.dumps(bank), encoding="utf-8")

            with (
                mock.patch.object(drill_mod, "PROMPT_BANK_PATH", prompt_path),
                mock.patch.object(drill_mod, "WEAKNESS_LOG_PATH", log_path),
                mock.patch.object(drill_mod, "SESSIONS_DIR", sessions_dir),
            ):
                parser = drill_mod.build_parser()

                # writing-next --type email --json
                buf = io.StringIO()
                with redirect_stdout(buf):
                    drill_mod.cmd_writing_next(parser.parse_args(["writing-next", "--type", "email", "--json"]))
                payload = json.loads(buf.getvalue())
                self.assertEqual(payload["prompt"]["id"], "email_001")
                self.assertNotIn("sample_answer", payload["prompt"])

                # record-writing with upgrades
                upgrades = [
                    {
                        "my_draft": "I want to ask makeup quiz.",
                        "native_upgrade": "I would like to respectfully request a makeup quiz.",
                        "key_takeaway": "단수 가산명사 앞 관사 a 필수 + 격식 동사 request 사용",
                    }
                ]
                with redirect_stdout(io.StringIO()):
                    drill_mod.cmd_record_writing(
                        parser.parse_args(
                            [
                                "record-writing",
                                "--type",
                                "email",
                                "--id",
                                "email_001",
                                "--band",
                                "5.0",
                                "--words",
                                "115",
                                "--upgrades-json",
                                json.dumps(upgrades, ensure_ascii=False),
                            ]
                        )
                    )

                saved = load_weakness_log(log_path)
                self.assertEqual(saved["writing_progress"]["completed_ids"]["write_an_email"], ["email_001"])
                self.assertEqual(len(saved["writing_progress"]["history"]), 1)
                self.assertEqual(saved["writing_progress"]["history"][0]["band"], 5.0)
                self.assertEqual(len(saved["expression_upgrades"]), 1)
                self.assertEqual(saved["expression_upgrades"][0]["task_type"], "write_an_email")

                # stats includes Writing Progress section
                stats_buf = io.StringIO()
                with redirect_stdout(stats_buf):
                    drill_mod.cmd_stats(parser.parse_args(["stats"]))
                stats_out = stats_buf.getvalue()
                self.assertIn("[Writing Progress]", stats_out)
                self.assertIn("1 / 2", stats_out)
                self.assertIn("5.00", stats_out)

    def test_evaluate_word_count_and_sentence_no_spoiler(self):
        self.assertEqual(evaluate_word_count(75, "email")[0], "NEEDS_WORK")
        self.assertEqual(evaluate_word_count(110, "email")[0], "PASS")
        self.assertEqual(evaluate_word_count(150, "email")[0], "WARNING")
        self.assertEqual(evaluate_word_count(95, "discussion")[0], "NEEDS_WORK")
        self.assertEqual(evaluate_word_count(130, "discussion")[0], "PASS")

        with tempfile.TemporaryDirectory() as tmpdir:
            bank = self._sample_prompt_bank()
            out_path = create_session_file(
                Path(tmpdir), "sentence", bank["build_a_sentence"][0], "2026-12-08 09:00:00"
            )
            content = out_path.read_text(encoding="utf-8")
            self.assertNotIn("Urban green spaces reduce heat.", content)
            self.assertIn("Scrambled Chunks", content)
```

- [ ] **Step 2: Run `tests/test_drill.py` to confirm new tests fail**
  - Run: `python -m unittest tests.test_drill -v`
  - Expected: FAIL (`ImportError: cannot import name 'evaluate_word_count'`).

- [ ] **Step 3: Implement writing state helpers, CLI commands, and bugfixes in `scripts/drill.py`**
  - Add `import random` at top of `scripts/drill.py`.
  - Define `WRITING_TYPE_ALIASES` and `DEFAULT_WRITING_PROGRESS`.
  - Update `load_weakness_log` to normalize `writing_progress` (`completed_ids.write_an_email`, `completed_ids.academic_discussion`, `history`, `last_practiced`) while preserving backward compatibility.
  - Implement `evaluate_word_count(words, task_type)`, `select_next_writing_prompt(...)`, and `record_writing_result(...)`.
  - Fix `_format_prompt_details` for `sentence`/`build_a_sentence` to omit `context_sentence` (anti-spoiler) and show only an instruction + `scrambled_chunks`.
  - Update `cmd_check` to infer task type (`email` vs `discussion`) from filename/header and use `evaluate_word_count`.
  - Implement `cmd_writing_next` and `cmd_record_writing` (supporting both `--upgrades-json` and `--upgrades-file`, capping upgrades at 3 per call if desired or storing passed items cleanly with `date` and `task_type`).
  - Update `cmd_stats` to display `[Writing Progress]` (completed counts against `prompt_bank.json` totals, average Band per type, last practiced date, and 5 most recent history entries).
  - Register `writing-next` and `record-writing` in `build_parser()` and dispatch them in `main()`.

- [ ] **Step 4: Run `tests/test_drill.py` to confirm all tests pass**
  - Run: `python -m unittest tests.test_drill -v`
  - Expected: PASS (all existing + new tests green).

---

### Task B2: Overhaul `.agents/skills/toefl-writing/SKILL.md`, Update `AGENTS.md` / `README.md`, and Add Integrity Tests

**Files:**
- Modify: `.agents/skills/toefl-writing/SKILL.md`
- Modify: `AGENTS.md`
- Modify: `README.md`
- Modify: `tests/test_skills_integrity.py`

**Interfaces:**
- Consumes: CLI commands `writing-next` and `record-writing` from Task B1.
- Produces: Strict chat-only 2-turn `toefl-writing` skill contract verified by `tests/test_skills_integrity.py`.

- [ ] **Step 1: Write failing contract tests in `tests/test_skills_integrity.py`**

Add `test_toefl_writing_chat_workflow_and_diagnosis_contracts` to `TestSkillsIntegrity`:

```python
    def test_toefl_writing_chat_workflow_and_diagnosis_contracts(self):
        writing_text = (ROOT / ".agents" / "skills" / "toefl-writing" / "SKILL.md").read_text(encoding="utf-8")
        for token in (
            "HARD-GATE",
            "writing-next",
            "record-writing",
            "--include-sample",
            "Never Open `data/prompt_bank.json` Directly",
            "범용 기능 표현",
            "보수적",
            "필수 조건 충족 체크리스트",
            "문장별 정밀 해부",
            "[관사]",
            "[전치사]",
            "[시제]",
            "[어휘/연어]",
            "가산",
            "재사용 규칙",
            "Band 5.5+",
            "expression_upgrades",
        ):
            self.assertIn(token, writing_text)

        agents_text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("writing-next", agents_text)
        self.assertIn("record-writing", agents_text)
```

- [ ] **Step 2: Run `tests/test_skills_integrity.py` to verify it fails**
  - Run: `python -m unittest tests.test_skills_integrity -v`
  - Expected: FAIL (`AssertionError: 'HARD-GATE' not found`).

- [ ] **Step 3: Rewrite `.agents/skills/toefl-writing/SKILL.md`**
  Structure `.agents/skills/toefl-writing/SKILL.md` with exact, copy-ready formatting templates:
  1. **Frontmatter & Purpose**: Chat-only 2026 Revised TOEFL iBT Writing Coach (`Write an Email` 50 prompts / `Academic Discussion` 50 prompts, conservative ETS Band 1.0–6.0 calibration).
  2. **Repository Resolution & Context Guardrail**:
     - CWD-first + `C:\Users\dongwoo\vs_proj\toefl-agent-studio` fallback.
     - **CRITICAL — Never Open `data/prompt_bank.json` Directly**: Always query 1 prompt via `python scripts/drill.py writing-next --type <email|discussion> --json` (and add `--include-sample` ONLY after the user submits their draft).
  3. **Strict 2-Turn Isolation & Anti-Spoiler `<HARD-GATE>`**:
     - Turn 1: Fetch 1 prompt without `--include-sample` → render the fixed Turn 1 briefing with **ONLY 2–3 reusable functional expression frames** (`범용 기능 표현`) — NO paragraph walkthrough, NO content/argument brainstorming hints, NO `sample_answer` → **STOP**.
     - Turn 2: Accept raw English text pasted in chat (optional leading `[6m 20s]` timer tag) → fetch reference `sample_answer` with `--id <id> --include-sample --json` → grade under **보수적·실전 ETS 캘리브레이션** → output the **Full Standard 6-Part Evaluation Report** → sync via `python scripts/drill.py record-writing ...`.
  4. **Exact Turn 1 Prompt Briefing Template** (Markdown blocks for both Email and Academic Discussion showing domain, register, time limit, word target, scenario/bullets or professor/students, 2–3 reusable functional frames, and paste-to-submit prompt).
  5. **Exact Turn 2 Full Standard 6-Part Evaluation Report Template**:
     - **1. Score Summary & 4대 영역 루브릭 표**: Overall Band (`X.X / 6.0`, `Section Score: XX / 30`), exact word count verdict (`80–140` for Email, `100+` / sweet spot `120–160` for Discussion), optional pacing verdict, and 4-row Markdown rubric table (`Task Achievement`, `Coherence & Cohesion`, `Lexical Resource`, `Grammar & Mechanics`).
     - **2. 필수 조건 충족 체크리스트 (`✅ / ⚠️ / ❌`)**:
       - Email: 3 bullets individually audited + `Subject`/Salutation/Sign-off/Register check.
       - Discussion: Clear Stance + Classmate Direct Engagement + Original Substantive Contribution.
     - **3. 문장별 정밀 해부 & `diff` 교정 (Sentence-by-Sentence Deep Diagnosis)**:
       - Mandatory per-sentence structure (`S1`, `S2`, ...) with granular tags: `[관사]`, `[전치사]`, `[시제]`, `[수일치]`, `[문장구조]`, `[어휘/연어]`, `[어조]`, `[논리]`, `[콩글리시]`.
       - Exact `diff` block (`-` user sentence, `+` corrected sentence).
       - **세부 진단** (mandatory bullet breakdown):
         - Exact grammar rule violated (tense, subject-verb agreement, transitivity, clause structure, preposition binding).
         - Explicit **관사(`a/an` vs `the` vs 무관사)** rationale whenever articles are added/removed/changed: 가산·불가산 명사 구분, 특정성(specific vs generic), 문맥상 선행 지시 여부.
         - Explicit **어휘/연어(collocation)·어조(register)** rationale: 왜 원래 단어·표현이 어색하거나 격식에 맞지 않는지(뉘앙스, 한국어 직역 간섭), 대체 표현이 왜 자연스러운지.
       - **재사용 규칙 (Takeaway)**: 1-line reusable rule to prevent repeat mistakes.
       - Clean sentences explicitly marked: `✅ SN: 문법·어휘 정확 (교정 불필요)`.
       - Include a complete concrete example (like `S1` with `Professor Davis` / `am writing` / `respectfully request a makeup quiz`).
     - **4. Band 5.5+ 리라이트 + 모범답안 비교**:
       - User-logic-preserving Band 5.5+ rewrite.
       - `prompt_bank.json` reference `sample_answer` + 2–3 bullet comparison takeaways.
     - **5. 한국어 핵심 코칭**:
       - 치명적 감점 요인 Top 3
       - 꼭 암기할 표현 3개
       - 다음 세션 집중 포인트 1개
     - **6. 약점 로그·진행도 자동 동기화**:
       - Run `python scripts/drill.py record-writing --type <email|discussion> --id <id> --band <band> --words <words> --upgrades-json '<top 3 JSON>'` (or `--upgrades-file` if shell quoting is safer).
       - Display updated completion count (`X / 50`) and saved top 3 upgrades, plus `python scripts/drill.py stats` reminder.
  6. **Conservative ETS Calibration Rules**: Explicitly state deduction guidelines (missing/partial bullet point caps Task Achievement at Band 4.0–4.5; register mismatch or repeated article/Konglish errors cap Band at 4.5; Band 5.0+ requires all requirements fully addressed with clear progression and controlled grammar).

- [ ] **Step 4: Update `AGENTS.md` and `README.md`**
  - Update `$toefl-writing` rows and CLI Integration sections in `AGENTS.md` and `README.md` to document `writing-next`, `record-writing`, 50+50 prompt bank, and chat-only 6-part deep diagnosis workflow (keep existing `today --json` and `6,000` tokens intact so existing integrity tests stay green).

- [ ] **Step 5: Run `tests/test_skills_integrity.py` to verify all checks pass**
  - Run: `python -m unittest tests.test_skills_integrity -v`
  - Expected: PASS (3 tests).

---

## Gate C: Coordinator Integration & End-to-End Verification

### Task C1: Full Test Suite & Live CLI Smoke Verification

**Files:**
- Read-only verification across repo; no temporary files left in repo.

- [ ] **Step 1: Run full unit test suite**
  - Run: `python -m unittest discover -s tests -p "test_*.py" -v`
  - Expected: All tests in `test_drill.py`, `test_seed_data.py`, and `test_skills_integrity.py` PASS with 0 failures/errors.

- [ ] **Step 2: Run live CLI smoke tests against real 50+50 `data/prompt_bank.json`**
  - `python scripts/drill.py writing-next --type email --json` → verify `total_count == 50`, `sample_answer` absent.
  - `python scripts/drill.py writing-next --type discussion --domain tech_ai --json` → verify `domain == "tech_ai"`, `total_count == 50`, `sample_answer` absent.
  - `python scripts/drill.py writing-next --type email --id email_001 --include-sample --json` → verify `sample_answer` present.
  - `python scripts/drill.py stats` → verify `[Writing Progress]` renders `0 / 50` cleanly without errors.

- [ ] **Step 3: Check `git status` and review clean diff**
  - Ensure no temporary scratch files were written inside `c:\Users\dongwoo\vs_proj\toefl-agent-studio` and `data/my_weakness_log.json` was not polluted by smoke tests.
